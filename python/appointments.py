"""
Code queries all appointment bookings made by Data Services folks, 
not counting Kathy Stroud. Right now we compile that list manually;
unclear if it would be possible to create a dynamic list, given that we 
need to query older users who are not longer "in" Data Services
"""

import configparser
import requests
import pandas as pd
import time
import json
import calendar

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
            print("Access token refreshed")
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
    # check for leap year to avoid duplication
    if calendar.isleap(year) == True:
        days = 365
    else:
        days = 364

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
            print(f"Failed to get appointments for user {user_id} in year {year}. Failed with status code {response.status_code}")
            continue
            #raise Exception(f'API call failed with status code {response.status_code}')
            #print(response.status_code)
            #print(response.json())
            #print(response.text)
      
        if bool(parsed_response):
            all_data.append(parsed_response)
        else:
            print(f"No data found for user id {user_id} in year {year}")
        #all_data.append(parsed_response)
  
        time.sleep(1)  # add a delay of 1 second to avoid hitting API rate limit

  
    # check if all_data is empty
    if not all_data:
        print(f"No data found for year {year}")
        return
    
    # concatenate data from all user_ids into one dataframe
    df = pd.concat([pd.DataFrame(data) for data in all_data])
    # Replace empty lists in "answers" column with None
    df.loc[df['answers'].apply(len) == 0, 'answers'] = None

    # check if df['answers'] is NaN.
    if df['answers'].isna().all():
        # select rows with NaN registrants and create a new dataframe
        df_dropped = df.loc[df['registrants'].isna()]
        print(df_dropped)
        # drop the rows with NaN registrants from the original dataframe
        df = df.loc[~df['registrants'].isna()]
    else:
        pass
    
    # now unnest the answers column
    df_fixed = df.join(pd.json_normalize(df['answers'])).drop('answers', axis='columns')

    print(f'API call successful for {year}.')
    
    return df_fixed

# Call function that uses access token for every year since 2019 and multiple user_ids
user_ids = json.loads(config['Appointments']['stats_consulting_user_ids'])
years = [2019, 2020, 2021, 2022, 2023]
final_df = pd.DataFrame()  # initialize an empty DataFrame to store the results
df_fixed = pd.DataFrame()  # initialize an empty DataFrame to store the results

for year in years:
    df_fixed = query_appointments(user_ids, year)
    if df_fixed is not None and not df_fixed.empty:
        # final_df = final_df.append(df_fixed, ignore_index=True)
        final_df = pd.concat([final_df, df_fixed], ignore_index=True)

# save final dataframe to csv file
timestamp = time.strftime('%Y%m%d-%H%M%S')
if len(years)==1:
    filename = f'results/appts_{years[0]}_{timestamp}.csv'
else:
    filename = f'results/appts_all_{years[0]}-{years[len(years)-1]}_{timestamp}.csv'
final_df.to_csv(filename, index=False)

"""
chatgpt3 recommends using the following code to check if df['answers'] 
is NaN, slightly different from what I have above:
def query_appointments(user_ids, year):
    all_data = []
    for user_id in user_ids:
        # Make API request for user's appointments
        response = requests.get(API_ENDPOINT, params={
            "user_id": user_id,
            "year": year
        })
        if response.status_code != 200:
            print(f"Failed to get appointments for user {user_id} in year {year}")
            continue

        parsed_response = response.json()
        if parsed_response and isinstance(parsed_response, list):
            all_data.extend(parsed_response)

    # Convert all_data list to DataFrame
    if all_data:
        df = pd.DataFrame(all_data)
    else:
        df = pd.DataFrame()

    # Replace empty lists in "answers" column with None
    df.loc[df['answers'].apply(len) == 0, 'answers'] = None

    # Normalize nested "answers" column
    if not df.empty:
        df_fixed = df.join(pd.json_normalize(df['answers'])).drop('answers', axis='columns')
        df_fixed = df_fixed.dropna()  # drop any rows that contain None values
    else:
        df_fixed = pd.DataFrame()

    # Save dataframe to csv file
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    filename = f"appointments_{year}_{timestamp}.csv"
    df_fixed.to_csv(filename, index=False)

    return df_fixed

More notes on the df['answers'] issue:
The error message indicates that df['answers'] is NaN. 
If this is the case, then calling pd.json_normalize on this 
column would return an error. To address this, you can 
check if df['answers'] is NaN before calling pd.json_normalize. 
If df['answers'] is NaN, then you can simply drop the column. 
Here's a modified version of your code that checks if 
df['answers'] is NaN before calling pd.json_normalize:
"""