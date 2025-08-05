"""
This script queries LibWizard API to retrieve instances of drop-in Data 
Services consultations.
"""
import configparser
import requests
import pandas as pd
import time
import json
import re
from utilities import get_token, ai_associated, create_file_name, command_line_flags

# Set up command line flags
args = command_line_flags()

# read config file
config = configparser.ConfigParser()
config.read("config.ini")

def query_drop_ins(year):

    # refresh token
    access_token = get_token(config, api='libwizard')

    # set url
    id = config['LibWizard']['drop_ins_form_id']
    url = f"{config['LibWizard']['url']}public/submissions/{id}"

    # set headers 
    headers = {
        "Authorization" : f"Bearer {access_token}"
    }

    # set parameters
    params = {
        "limit" : "500",
        "start_date" : f"{year}-01-01",
        "end_date" : f"{year}-12-31"
    }

    # make API call / GET
    response = requests.get(url, headers = headers, params = params)
    parsed_response = response.json()

    # evaluate reponse
    if response.status_code != 200:
        raise response.raise_for_status()
    
    # initialize a check-yourself-before-you-wreck-yourself
    instances = []
    for entry in parsed_response:
        instances.append(entry["instanceId"])
    # print(f"Data should have {len(instances)} instances")

    # define a function to parse long-form question ids 
    def parse_fieldId(entry):
        return entry['fieldId']
    
    # define a function to parse long-form data
    def parse_data(entry):
        return entry['data']
    
    # create dataframe with results with instanceId to be used as index later
    query_data = pd.DataFrame(parsed_response).set_index('instanceId')["data"].explode().reset_index()

    # parse those results
    query_data['fieldId'] = query_data['data'].apply(parse_fieldId)
    query_data['data'] = query_data['data'].apply(parse_data) # overwrites original data column

    # pivot df to collapse on instanceId
    query_data = query_data.pivot(index = 'instanceId', columns = 'fieldId', values = 'data')
    # print(f"Data has {len(query_data.iloc[:,0])} instances")
    return query_data 


### main ----------------------------------------------------------------------

# intialize results df
full_results = pd.DataFrame()

# specify years to query
years = [2024,2025]

# query API
for year in years:
    year_results = query_drop_ins(year)
    time.sleep(2)
    full_results = pd.concat([full_results, year_results], ignore_index=False, axis = 'index')

# update column names
column_name_map = {
    4491311 : "clientName", 
    4491312 : "submissionDate", 
    4491313 : "description", 
    4491315 : "consultantName", 
    4491351 : "courseOrDept", 
    4491365 : "universityAffiliation", 
    5015698 : "consultType"
}
full_results.rename(columns = column_name_map, inplace = True)

# filter for generative AI issues
full_results['genAI'] = full_results["description"].apply(ai_associated)

# create file name
filename = create_file_name("drop_ins", years=years, short = args.short_file_name)

# save file as csv
full_results.to_csv(filename, index = True, sep = ";")
