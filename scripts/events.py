"""
The error message indicates that df['answers'] is NaN. 
If this is the case, then calling pd.json_normalize on this 
column would return an error. To address this, you can 
check if df['answers'] is NaN before calling pd.json_normalize. 
If df['answers'] is NaN, then you can simply drop the column. 
Here's a modified version of your code that checks if 
df['answers'] is NaN before calling pd.json_normalize:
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
def query_events(cal_id, year):
    headers = {
        "Authorization": f"Bearer {query_events.access_token}"
    }
    # set parameters
    url = config['Events']['events_url']
    limit = 500
    date = f"{year}-01-01"  # set the date to the beginning of the year
    # check for leap year to avoid duplication
    if calendar.isleap(year) == True:
        days = 365
    else:
        days = 364

    all_data = []
   
    params = {
        'cal_id': cal_id,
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
        print(f"Failed to get event ids for cal {cal_id} in year {year}. Failed with status code {response.status_code}")
        #continue
        #raise Exception(f'API call failed with status code {response.status_code}')
        #print(response.status_code)
        #print(response.json())
        #print(response.text)

    if bool(parsed_response):
        all_data.append(parsed_response)
    else:
        print(f"No data found for cal id {calendar} in year {year}")
    #all_data.append(parsed_response)
    time.sleep(1)  # add a delay of 1 second to avoid hitting API rate limit

    # check if all_data is empty
    if not all_data:
        print(f"No events found for year {year}")
        return
    
    # concatenate data from all user_ids into one dataframe
    df = pd.concat([pd.DataFrame(data) for data in all_data])

    # Replace empty lists in "events" column with None
    df.loc[df['events'].apply(len) == 0, 'events'] = None

    # check if df['answers'] is NaN
    if df['events'].isna().all():
        df_fixed = df.drop('events', axis='columns')
    else:
        df_fixed = df_fixed = df.join(pd.json_normalize(df['events'])).drop('events', axis='columns')


    return df_fixed

# Define function to query event registrations using list of event ids
@refresh_access_token
def query_event_registrations(event_ids):
    # set header
    headers = {
        "Authorization": f"Bearer {query_events.access_token}"
    }
    # set parameters
    base_url = config['Events']['events_url']
    event_ids = event_ids
    url = f"{base_url}/{event_ids}/registrations"

    # call api
    response = requests.get(url, headers=headers)
    parsed_response = response.json()
    # raise errors if the API call was not successful, return status code from json
    if response.status_code != 200:
        print(f"Failed to get registrations for event ids {event_ids}. Failed with status code {response.status_code}")
        #continue
    
    if bool(parsed_response):
        df = pd.DataFrame(parsed_response)
    else:
        print(f"No data found for event ids {event_ids}")
    
    # Replace empty lists in "registrants" column with None
    df.loc[df['registrants'].apply(len) == 0, 'registrants'] = None
    # select rows with NaN registrants and create a new dataframe
    df_dropped = df.loc[df['registrants'].isna()]
    print(df_dropped)
    # drop the rows with NaN registrants from the original dataframe
    df = df.loc[~df['registrants'].isna()]

    # check if df['registrants'] is NaN
    if df is not None and not df.empty:
        event_registrations = pd.concat(
            # Create a DataFrame from the result of json_normalize() applied to each item in the 'registrants' column of the current row
            [pd.DataFrame(pd.json_normalize(x, max_level=1))
            # Add a new column to the resulting DataFrame with the value from the 'event_id' column of the current row
            .assign(event_id=row['event_id']) 
            # Iterate over each row of the input DataFrame and each item in the 'registrants' column of that row
            for idx, row in df.iterrows() 
            for x in row['registrants']
            ])

    time.sleep(1)  # add a delay of 1 second to avoid hitting API rate limit
    
    return event_registrations

# Call function that uses access token for every year since 2019 and multiple user_ids
#_ids = json.loads(config['Appointments']['stats_consulting_user_ids'])
years = [2019, 2020, 2021, 2022, 2023]
cal_id = config['Events']['ds_cal_id'] 
final_df = pd.DataFrame()  # initialize an empty DataFrame to store the results
df = pd.DataFrame()  # initialize an empty DataFrame to store the results

for year in years:
    df = query_events(cal_id, year)
    if df is not None and not df.empty:
        # final_df = final_df.append(df_fixed, ignore_index=True)
        final_df = pd.concat([final_df, df], ignore_index=True)

# save final_df dataframe to csv file
timestamp = time.strftime('%Y%m%d-%H%M%S')
if len(years)==1:
    filename = f"results/events_{years[0]}_{timestamp}.csv"
else:
    filename = f"results/events_{years[0]}-{years[len(years)-1]}_{timestamp}.csv"
final_df.to_csv(filename, index=False)


# make the "id" column of final_df into a string that has each element 
# of the list separated by a comma and no spaces
if final_df is not None and not final_df.empty:
    event_ids = ','.join(final_df['id'].astype(str))

# call function to query event registrations using list of event ids
event_registrations = query_event_registrations(event_ids)

if event_registrations is not None and not event_registrations.empty:
    # save event_registrations dataframe to csv file
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    filename = f"results/event_registrations_{timestamp}.csv"
    event_registrations.to_csv(filename, index=False)
else:
    print("No event registrations found")

print(event_registrations)