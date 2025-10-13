import configparser
import requests
import pandas as pd
import numpy as np
import time
import calendar
import re
import json
from utilities import get_token, create_file_name, command_line_flags

# Set up command line flags
args = command_line_flags()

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

    if bool(parsed_response):
        all_data.append(parsed_response)
    else:
        print(f"No data found for cal id {calendar} in year {year}")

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
    # set urls
    base_url = config['Events']['events_url']
    event_ids = event_ids
    url = f"{base_url}/{event_ids}/registrations"

    # set params
    params = {"custom_answers" : 1}

    # call api
    response = requests.get(url, headers=headers, params=params)
    parsed_response = response.json()
    # raise errors if the API call was not successful, return status code from json
    if response.status_code != 200:
        print(f"Failed to get registrations for event ids {event_ids}. Failed with status code {response.status_code}")
    
    if bool(parsed_response):
        df = pd.DataFrame(parsed_response)
    else:
        print(f"No data found for event ids {event_ids}")
    
    # Replace empty lists in "registrants" column with None
    df.loc[df['registrants'].apply(len) == 0, 'registrants'] = None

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

def calc_json(entry):
    return json.loads(entry)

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
category_dummies = pd.get_dummies(final_df['category'].explode(), prefix="category", prefix_sep=".", dtype=int)
category_dummies = category_dummies.groupby(category_dummies.index).agg("sum")
audience_dummies = pd.get_dummies(final_df['audience'].explode(), prefix="audience", prefix_sep='.', dtype=int)
audience_dummies = audience_dummies.groupby(audience_dummies.index).agg("sum")
event_df = final_df.join(category_dummies)
event_df = event_df.join(audience_dummies)

# Replace spaces with underscores in column titles, replace special characters in col titles
for col in event_df.columns:
    new_col = re.sub(">", "", col)
    new_col = re.sub("&", "", new_col)
    new_col = re.sub(r"[\s]+", "_", new_col)
    event_df.rename(columns={col:new_col.lower()}, inplace=True)

# calculate parent_id 
parent_id_dict = {}
for i in range(len(event_df.index)):
    event_id = event_df["id"].iloc[i]
    future_dates = event_df["future_dates"].iloc[i]
    if event_id not in parent_id_dict.keys():
        if len(future_dates) > 0:
            for j in range(len(future_dates)):
                print(future_dates[j])
                parent_id_dict[future_dates[j]["event_id"]] = event_id
        parent_id_dict[event_id] = event_id

def calc_parent_id(entry, parent_id_dict = parent_id_dict):
    return parent_id_dict[entry]

event_df["parent_id"] = event_df["id"].apply(calc_parent_id)


# Remove description column -- FUTURE CHANGES: parse description column with beautifulsoup
event_df.drop(columns=["description"], inplace=True)

# Rename `id` column to `event_id` for future joining
event_df.rename(columns={'id':'event_id'}, inplace=True)

# create filenames
filename = create_file_name("events", years=years, short = args.short_file_name)

# save events to csv
event_df.to_csv(filename, index=False, sep=";")

# make the "id" column of final_df into a string that has each element 
# of the list separated by a comma and no spaces
if final_df is not None and not final_df.empty:
    event_ids = ','.join(final_df['id'].astype(str))

# call function to query event registrations using list of event ids
event_registrations = query_event_registrations(event_ids)

# determine university affiliation
def search_answers_for(entry):

    # universityAffiliation
    university_affiliation = str(np.nan)
    qids = [35293,24884,24864,66610,70422]
    for item in entry:
        if item["qid"] in qids:
            university_affiliation = item["answer"]
    
    return university_affiliation

event_registrations["universityAffiliation"] = event_registrations['answers'].apply(search_answers_for).str.strip().str.replace(" Student", repl="")

# transfrom attendance column to bool
event_registrations['attendance'] = event_registrations['attendance'].map({"-" : 0,
                                                                               "no" : 0,
                                                                               "yes" : 1})

# parse dashes in relevant columns
event_registrations['universityAffiliation'] = event_registrations["universityAffiliation"].str.replace("-", "unregistered")

# write csv
if event_registrations is not None and not event_registrations.empty:
    # create filenames
    filename = create_file_name("event_registrations", years=years, short=args.short_file_name)
    # save event_registrations dataframe to csv file
    event_registrations.to_csv(filename, index=False)

else:
    print("No event registrations found")