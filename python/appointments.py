"""
Code queries all appointment bookings made by Data Services folks.
Right now we compile that list manually; unclear if it would be possible to 
create a dynamic list, given that we 
need to query older users who are not longer "in" Data Services
"""
import configparser
import requests
import pandas as pd
import numpy as np
import time
import json
import calendar
from utilities import question_mapping_to_column_name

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
    url = config['Appointments']['appointments_url']
    limit = 500
    date = f"{year}-01-01"  # set the date to the beginning of the year
    # check for leap year to avoid duplication
    if calendar.isleap(year) == True:
        days = 366
    else:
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
            print(response.status_code)
            print(response.json())
            print(response.text)
            print(f"Failed to get appointments for user {user_id} in year {year}. Failed with status code {response.status_code}")
            continue
      
        if bool(parsed_response):
            all_data.append(parsed_response)
        else:
            print(f"No data found for user id {user_id} in year {year}")
        #all_data.append(parsed_response)
  
        time.sleep(2)  # add a delay of 1 second to avoid hitting API rate limit

  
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


@refresh_access_token
def query_appointment_questions(question_ids):
    question_mappings = {}
    headers = {
        "Authorization": f"Bearer {query_appointments.access_token}"
    }
    # set parameters
    for question_id in question_ids:
        url = config['Appointments']['questions_url'] + question_id
        params = {
            'id': question_id
        }
        parsed_response = requests.get(url, headers=headers, params=params).json()
        for r in parsed_response:
            # TODO(cowboybooter): Add options column for questions with radio button options
            question_metadata = {}
            question_metadata['label'] = r['label']
            if 'options' in r:
                question_metadata['options'] = r['options']
            question_mappings[question_id] = question_metadata
        time.sleep(2)

    print(f"API call successful for {len(question_mappings)} questions.")
    return question_mappings  

# Call function that uses access token for every year
staff_ids = dict(config['Staff'])
student_ids = dict(config['Students'])

# Query both staff and student consultations
user_ids = list(staff_ids.keys()) + list(student_ids.keys())
years = [2023, 2024, 2025]
full_results = pd.DataFrame()  # initialize an empty DataFrame to store the results

# Concatenate results for each year together
for year in years:
    year_results = query_appointments(user_ids, year)
    if year_results is not None and not year_results.empty:
        full_results = pd.concat([full_results, year_results], ignore_index=True)

# Get question mappings for all questions in the results
question_ids = full_results.columns[full_results.columns.str.startswith('q')]
question_ids = question_ids.str.lstrip('q')
question_mappings = query_appointment_questions(question_ids)
print(f"Question mappings: {question_mappings}")
mapping_info = question_mapping_to_column_name(question_mappings)
column_mappings = mapping_info["map"]
duplicates = mapping_info["duplicates"]

# Aggregate common columns, renames columns to human-readable
print(f"column name mappings: {column_mappings}")
for column_name in duplicates:
    if duplicates[column_name]["count"] > 1:
        full_results[column_name] = full_results[duplicates[column_name]['question_ids']].astype(str).agg('_'.join, axis=1)
        full_results.drop(columns=duplicates[column_name]["question_ids"], inplace=True) 
full_results = full_results.rename(columns=column_mappings, errors = "ignore") # need to ignore error
full_results.replace(regex="_nan", value=" ", inplace=True)

# Save final dataframe to csv file
timestamp = time.strftime('%Y%m%d')
if len(years)==1:
    filename = f'results/appts_{years[0]}_{timestamp}.csv'
else:
    filename = f'results/appts_all_{years[0]}-{years[len(years)-1]}_{timestamp}.csv'

# Join employee names back into results
staff_ids.update(student_ids)
full_results['userId'] = full_results['userId'].astype(str)  # ensure userId is string for mapping
full_results['consultantName'] = full_results['userId'].map(staff_ids)
full_results.to_csv(filename, index=False)