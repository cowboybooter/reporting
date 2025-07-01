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
import numpy as np
import time
import json
import calendar
import re
from utilities import get_token


# Read the config file
config = configparser.ConfigParser()
config.read('config.ini')

def query_events(cal_id, year):
    # refresh token
    access_token = get_token(config)
    # set header
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    # set parameters
    url = config['Events']['events_url']
    limit = 500
    date = f"{year}-01-01"  # set the date to the beginning of the year
    # check for leap year to avoid duplication
    if calendar.isleap(year) == True:
        days = 366
    else:
        days = 365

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
def query_event_registrations(event_ids):
    # refresh token
    access_token = get_token(config)
    # set header
    headers = {
        "Authorization": f"Bearer {access_token}"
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

    time.sleep(2)  # add a delay of 1 second to avoid hitting API rate limit
    
    return event_registrations

def unnest_json(entry, key = 'name'):
    result = []
    # print(f"Entry: {entry}")
    if entry is not np.nan and entry is not None:
        for item in entry:
            # print(item)
            if item is not np.nan and entry is not None:
                # print(item[key])
                result.append(item[key])
    # print(f"result is {result}")
    return result

# Call function that uses access token for every year since 2019 and multiple user_ids
#_ids = json.loads(config['Appointments']['stats_consulting_user_ids'])
years = [2023, 2024, 2025]
cal_id = config['Events']['ds_cal_id'] 
final_df = pd.DataFrame()  # initialize an empty DataFrame to store the results
df = pd.DataFrame()  # initialize an empty DataFrame to store the results

for year in years:
    df = query_events(cal_id, year)
    if df is not None and not df.empty:
        final_df = pd.concat([final_df, df], ignore_index=True)

# Unnest categories
final_df["category"] = final_df["category"].apply(unnest_json)

# Unnest audience column
final_df["audience"] = final_df["audience"].apply(unnest_json)

# Transform category and audience to dummies
category_dummies = pd.get_dummies(final_df['category'].explode(), prefix="category", prefix_sep=".")
audience_dummies = pd.get_dummies(final_df['audience'].explode(), prefix="audience", prefix_sep='.')
event_df = final_df.join(category_dummies)
event_df = event_df.join(audience_dummies)

# Remove special characters
event_df = event_df.replace(">", "").replace("&", "")

# Replace spaces with underscores in column titles, replace special characters in col titles
for col in event_df.columns:
    new_col = re.sub(">", "", col)
    new_col = re.sub("&", "", new_col)
    new_col = re.sub(r"[\s]+", "_", new_col)
    print(f"col = {col}, new column = {new_col.lower()}")
    event_df.rename(columns={col:new_col.lower()}, inplace=True)

# save final_df dataframe to csv file
timestamp = time.strftime('%Y%m%d')
if len(years)==1:
    filename = f"results/events_{years[0]}_{timestamp}.csv"
else:
    filename = f"results/events_{years[0]}-{years[len(years)-1]}_{timestamp}.csv"
event_df.to_csv(filename, index=False)

print(final_df.columns)

# make the "id" column of final_df into a string that has each element 
# of the list separated by a comma and no spaces
if final_df is not None and not final_df.empty:
    event_ids = ','.join(final_df['id'].astype(str))

# call function to query event registrations using list of event ids
event_registrations = query_event_registrations(event_ids)

if event_registrations is not None and not event_registrations.empty:
    # save event_registrations dataframe to csv file
    timestamp = time.strftime('%Y%m%d')
    filename = f"results/event_registrations_{timestamp}.csv"
    event_registrations.to_csv(filename, index=False)
else:
    print("No event registrations found")

print(event_registrations.columns)