import configparser # to read config file
import requests # for API calls
import json # to parse json
import pandas as pd  # to convert XML to dataframes
import time # to add timestamp to csv file names
from utilities import get_token

# Read the config file
config = configparser.ConfigParser()
config.read('config.ini')

# Set the API URLs
appointments_booking_url = config['Appointments']['appointments_form_url']
events_booking_url = config['Events']['events_form_url']
spaces_booking_url = config['Spaces']['spaces_form_url']

# Get access token
access_token = get_token(config)

# Set headers
headers = {
    'Authorization': f'Bearer {access_token}'
}

# Workaround for a tedious issue wrt booking forms linked to spaces
# Retrieves a question given an ID, slower than retrieving an entire booking form
def get_question_by_id(qid):
    response = requests.get(f"https://uoregon.libcal.com/1.1/appointments/question/{qid}",headers=headers)


def get_booking_forms(type="appointments"):
    response = requests.get(appointments_booking_url, headers=headers)

    # raise errors if the API call was not successful, return status code from json
    if response.status_code != 200:
        print(response.status_code)
        print(response.json())
        print(response.text)
        raise Exception(f'API call failed with status code {response.status_code}')

    # Parse response
    parsed_response = response.json()
    print(parsed_response)

    # Save response to file in data folder
    with open('data/events.json', 'w') as f:
        json.dump(parsed_response, f)

    # Insert questions into a DataFrame indexed by booking form ID
    frames, form_ids = [], []
    for booking_form in parsed_response:
        print(booking_form)
        form = pd.json_normalize(booking_form['questions']).set_index('id')
        frames.append(form)
        form_ids.append(booking_form['id'])

    bookings = pd.concat(frames, keys=form_ids)
    print(bookings)