# create POST request to the API using this example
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

# set parameters

limit = 500
user_id = config['Appointments']['user_id']
date = '2022-01-01'
days = 365

params = {
    'user_id': user_id,
    'limit': limit,
    'date': date,
    'days': days
}

# Set the API URL
url = config['Appointments']['bookings_url']

# Make GET request
response = requests.get(url, headers=headers, params=params)

# raise errors if the API call was not successful, return status code from json
if response.status_code != 200:
    raise Exception(f'API call failed with status code {response.status_code}')
    print(response.status_code)
    print(response.json())
    print(response.text)

# Parse response
parsed_response = response.json()

# Save response to file in data folder
with open('data/events_list.json', 'w') as f:
    json.dump(parsed_response, f)

# save parsed response to two dataframes,
# one for each id
for element in parsed_response:
    #subelement = element[''].json()
    for attribute, value in element.items():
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

print(df)