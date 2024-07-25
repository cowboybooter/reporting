# queries the API for the booking forms and brings back the questions
# this would be good to incorporate into the events script if we ever
# get booking form information added to the API

# TODO(emwin): Rewrite to query the booking form API to get accurate attendance records
"""
{
    "client_id": 92,
    "client_secret": "d323...bd39",
    "grant_type": "client_credentials"
}
"""
# and get the access token

import configparser # to read config file
import requests # for API calls
import json # to parse json
import pandas as pd  # to convert XML to dataframes
import time # to add timestamp to csv file names

# Read the config file
config = configparser.ConfigParser()
config.read('config.ini')

# Set URL
url = config['Access Token']['url_access']

# Set client ID
client_id = config['Default']['client_id']

# Set client secret
client_secret = config['Default']['client_secret']

#set grant type
grant_type = "client_credentials"

# Write payload
payload = {
    "client_id": client_id,
    "client_secret": client_secret,
    "grant_type": grant_type
}

# Make POST request
response = requests.post(url, data=payload)

# Get access token
# Access tokens always expire in 3600 seconds (1 hour)
access_token = response.json()['access_token']
scope = response.json()['scope']

# Set headers
headers = {
    'Authorization': f'Bearer {access_token}'
}

# Set the API URL
url = config['Events']['events_form_url']

# Make GET request
response = requests.get(url, headers=headers)

# raise errors if the API call was not successful, return status code from json
if response.status_code != 200:
    raise Exception(f'API call failed with status code {response.status_code}')
    print(response.status_code)
    print(response.json())
    print(response.text)

# Parse response
parsed_response = response.json()

# Save response to file in data folder
with open('data/events.json', 'w') as f:
    json.dump(parsed_response, f)

# need to rewrite this part based on simpler examples
# save parsed response to two dataframes,
# one for each id
for booking_form in parsed_response:
    form = booking_form['questions'].json()
    for attribute, value in form.items():
        print(attribute, value) # example usage
"""
# print the keys and values
for key in parsed_response:
    value = parsed_response[key]
    print("The key and value are ({}) = ({})".format(key, value))
"""
"""
if booking_form['id'] == 1:
    df1 = pd.DataFrame(booking_form['fields'])
if booking_form['id'] == 2:
    df2 = pd.DataFrame(booking_form['fields'])
"""
# Create dataframe
df = pd.DataFrame(parsed_response)
