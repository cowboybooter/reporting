import configparser
import requests
import pandas as pd
import time
import json

# Read the config file
config = configparser.ConfigParser()
config.read('config.ini')

# Set URL, client ID, client secret, grant type
access_url = config['Access Token']['url_access']
client_id = config['Default']['client_id']
client_secret = config['Default']['client_secret']
grant_type = "client_credentials"

# Write payload
payload = {
    "client_id": client_id,
    "client_secret": client_secret,
    "grant_type": grant_type
}

# Define decorator to refresh access token if needed
def refresh_access_token(func):
    def wrapper(*args, **kwargs):
        if time.time() - wrapper.last_update > 3300:  # if access token is about to expire (less than 1 hour)
            response = requests.post(access_url, data=payload)
            wrapper.access_token = response.json()['access_token']
            wrapper.scope = response.json()['scope']
            wrapper.last_update = time.time()
        return func(*args, **kwargs)
    wrapper.last_update = time.time()  # initialize last update time
    response = requests.post(access_url, data=payload)
    wrapper.access_token = response.json()['access_token']  # initialize access token
    wrapper.scope = response.json()['scope']
    return wrapper

# Define function that uses access token
@refresh_access_token
def query_appointments(user_ids, year):
    headers = {
        "Authorization": f"Bearer {query_appointments.access_token}"
    }
    # set parameters
    url = config['Appointments']['bookings_url']
    limit = 500
    date = f"{year}-01-01"  # set the date to the beginning of the year
    days = 365

    all_data = []

    for user_id in user_ids:
        params = {
            'user_id': user_id,
            'limit': limit,
            'date': date,
            'days': days
        }

        # make API calls with headers containing access token
        # Make GET request
        response = requests.get(url, headers=headers, params=params)
        parsed_response = response.json()

        # raise errors if the API call was not successful, return status code from json
        if response.status_code != 200:
            raise Exception(f'API call failed with status code {response.status_code}')
            print(response.status_code)
            print(response.json())
            print(response.text)
      
        all_data.append(parsed_response)

        time.sleep(1)  # add a delay of 1 second to avoid hitting API rate limit

    # concatenate data from all user_ids into one dataframe
    df = pd.concat([pd.DataFrame(data) for data in all_data])

    # transform dataframe
    df_fixed = df.join(pd.json_normalize(df['answers'])).drop('answers', axis='columns')

    # save dataframe to csv file
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    filename = f'data/appt_bookings_{year}_{timestamp}.csv'
    df_fixed.to_csv(filename, index=False)
    print(f'API call successful for {year}. Data saved to {filename}')

# Call function that uses access token for every year since 2019 and multiple user_ids
user_ids = json.loads(config['Appointments']['stats_consulting_user_ids'])

for year in range(2019, 2023):
    query_appointments(user_ids, year)

"""
The error message indicates that df['answers'] is NaN. 
If this is the case, then calling pd.json_normalize on this 
column would return an error. To address this, you can 
check if df['answers'] is NaN before calling pd.json_normalize. 
If df['answers'] is NaN, then you can simply drop the column. 
Here's a modified version of your code that checks if 
df['answers'] is NaN before calling pd.json_normalize:
"""