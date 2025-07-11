"""
Script queries all appointment bookings made by Data Services folks.
"""
import configparser
import requests
import pandas as pd
import numpy as np
import time
import json
import calendar
import re
from utilities import question_mapping_to_column_name, get_token

# Read the config file
config = configparser.ConfigParser()
config.read('config.ini')

def query_appointments(user_ids, year):
    """
    Args: user_ids - a list of consulter ids
          year - int
    Returns: dataframe that contains information for appointments for a calendar year
    """
    access_token = get_token(config)
    headers = {
        "Authorization": f"Bearer {access_token}"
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
    df = pd.concat([pd.DataFrame(data).set_index("id") for data in all_data])
    # Replace empty lists in "answers" column with None
    df.loc[df['answers'].apply(len) == 0, 'answers'] = None

    # check if df['answers'] is NaN.
    if df['answers'].isna().all():
        # select rows with NaN registrants and create a new dataframe
        df_dropped = df.loc[df['registrants'].isna()]
        # drop the rows with NaN registrants from the original dataframe
        df = df.loc[~df['registrants'].isna()]
    # now unnest the answers column
    
    df_fixed = df.join(pd.json_normalize(df['answers']).set_index(df.index)).drop('answers', axis='columns')
    print(f'API call successful for {year}.')
    

    return df_fixed

def query_appointment_questions(question_ids):
    """
    Args: question_ids - pd.Series of question_ids derived from appointments information
    Returns: a dict of {question_id : {labels : question asked, options : answers if radio question}}
    """
    access_token = get_token(config)
    question_mappings = {}
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    # set parameters
    for question_id in question_ids:
        url = config['Appointments']['questions_url'] + question_id
        params = {
            'id': question_id
        }
        parsed_response = requests.get(url, headers=headers, params=params).json()
        for r in parsed_response:
            question_metadata = {}
            question_metadata['label'] = r['label']
            if 'options' in r:
                question_metadata['options'] = r['options']
            question_mappings[question_id] = question_metadata
        time.sleep(2)

    print(f"API call successful for {len(question_mappings)} questions.")
    return question_mappings  

def ai_associated(entry):
    """
    This function is used with Pandas' .apply() function.
    """
    expressions = [r"\bai\b", 
                   r"\bchatgpt\b",
                   r"\bchat gpt\b",
                   r"\bllm\b",
                   r"\bartifical\b",
                   r"claude", 
                   r"gemini" 
                   # r"\bml\b", 
                   # r"\bmachine learning\b", # \b is wordboundry in regex
                   # r"\bnueral\b",
                   ]
    for exp in expressions:
        if re.search(exp, entry.lower()):
            return True
    return False

### main -------------------------------------------------------------------------

# Create dicts of consulter ids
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
        full_results = pd.concat([full_results, year_results], ignore_index=False)

# Get question mappings for all questions in the results
question_ids = full_results.columns[full_results.columns.str.startswith('q')]
question_ids = question_ids.str.lstrip('q')
question_mappings = query_appointment_questions(question_ids)
# print(f"Question mappings: {question_mappings}")
mapping_info = question_mapping_to_column_name(question_mappings)
column_mappings = mapping_info["map"]
duplicates = mapping_info["duplicates"]

## Data Wrangling -------------------------------------------------------------

# Aggregate common columns, renames columns to human-readable
print(f"column name mappings: {column_mappings}")
for column_name in duplicates:
    if duplicates[column_name]["count"] > 1:
        full_results[column_name] = full_results[duplicates[column_name]["question_ids"][0]].str.cat(others=full_results[duplicates[column_name]["question_ids"][1:]], na_rep = "")
        full_results.drop(columns=duplicates[column_name]["question_ids"], inplace=True) 
full_results = full_results.rename(columns=column_mappings, errors = "ignore") # need to ignore error

# Create AI-associated dummy variable
full_results["ai"] = full_results["description"].apply(ai_associated)
print(sum(full_results['ai'].astype(int)))


# Create File name
timestamp = time.strftime('%Y%m%d')
if len(years)==1:
    filename = f'results/appts_{years[0]}_{timestamp}.csv'
else:
    filename = f'results/appts_all_{years[0]}-{years[len(years)-1]}_{timestamp}.csv'

# Join employee names back into results
staff_ids.update(student_ids)
full_results['userId'] = full_results['userId'].astype(str)  # ensure userId is string for mapping
full_results['consultantName'] = full_results['userId'].map(staff_ids)

# Save file as csv
full_results.to_csv(filename, index=True, sep=";")
