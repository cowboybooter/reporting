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
def query_appointments(year):
    # set parameters
    headers = {
        "Authorization": f"Bearer {query_appointments.access_token}"
    }
    url = config['Appointments']['bookings_url']
    limit = 500
    user_id = config['Appointments']['user_id']
    date = f"{year}-01-01"  # set the date to the beginning of the year
    days = 365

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
    
    # raise error if API returns no data
    if len(parsed_response) == 0:
        raise Exception('API call returned no data')
    
    # Save response to file in data folder
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    filename = f'data/appt_bookings_{timestamp}.json'
    with open(filename, 'w') as f:
        json.dump(parsed_response, f)
    
    df = pd.DataFrame(parsed_response)
    df_fixed = df.join(pd.json_normalize(df['answers'])).drop('answers', axis='columns')
    df_fixed.to_csv(f'data/appt_bookings_{timestamp}.csv', index=False)
    print(f'API call successful. Data saved to {filename}')

# Call function that uses access token for every year since 2019
for year in range(2019, 2023):
    query_appointments(year)
    time.sleep(1)  # add a delay of 1 second to avoid hitting API rate limit

"""
Explanation:

    The decorator refresh_access_token takes a function func as argument, and 
    returns a new function wrapper that does the following:
        If the time elapsed since the last access token update is less
        than 1 hour, the function wrapper simply calls func with the same 
        arguments and returns its output.
        Otherwise, the function wrapper refreshes the access token by making
        a POST request to the access token URL with the client ID, client 
        secret, and grant type as payload. It then updates the access_token, 
        scope, and last_update attributes of wrapper, and calls func with the 
        same arguments and returns its output.
    The function use_access_token is decorated with refresh_access_token, so that 
    every time it is called, it automatically refreshes the access token if needed, 
    and then makes API calls with headers containing the access token.

Note that in this implementation, the access token, scope, and last update time 
are stored as attributes of the wrapper function, so that they can be accessed 
and updated by the decorator. This allows the access token to be shared across 
multiple function calls, while ensuring that it is always up-to-date.
"""