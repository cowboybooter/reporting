# libinsights query that can query any libinsights dataset
# for which we have set up an API configuration and added the information
# to the config.ini file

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
access_url = config['LibInsight']['url_access']
client_id = config['LibInsight']['client_id']
client_secret = config['LibInsight']['client_secret']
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

"""
Once you have an access token, send it via the Authorization header. 
Below is an example of an API authorization request.

GET /v1.0/finance/:id/categories HTTP/1.1
Host: uoregon.libinsight.com
Authorization: Bearer access_token

My API sample code
GET /v1.0/custom-dataset/12337/data-grid?request_id=36&from=2023-05-01&to=2023-05-31&entered_by=all&show_notes=false&show_ip=false&show_source=false&sort=asc&page=1
Host: uoregon.libinsight.com
Authorization: Bearer access_token 

Parameters
Key 	        Required? 	Type 	Value
request_id 	    Yes 	    Number 	36
from 	        Yes 	    String 	YYYY-MM-DD
to 	            Yes 	    String 	YYYY-MM-DD
entered_by 	    Optional 	String 	comma-separated first or last name of users in the system, defaults to all
show_notes 	    Optional 	Boolean 	true or false, defaults to false
show_ip 	    Optional 	Boolean 	true or false, defaults to false
show_source 	Optional 	Boolean 	true or false, defaults to false
sort 	        Optional 	String 	sorts start_date asc or desc, defaults to asc
page 	        ptional 	Number 	defaults to page 1, returns 100 records per page

To consume the API, you must call the API through HTTP GET and pass the required 
parameters. 
"""

# Define function that uses access token to query libinsights using the custom dataset API
# and a GET request
# to and from_dates are strings in the format YYYY-MM-DD
# query needs to page through the results
@refresh_access_token
def query_libinsights(from_date, to_date, request_id, entered_by):
    from_date = from_date
    to_date = to_date
    request_id = request_id
    entered_by = entered_by
    headers = {
            "Authorization": f"Bearer {query_libinsights.access_token}"
    }
    # set parameters
    # configure url so that it can be used for multiple datasets
    # url has a format string that needs to be filled in with the dataset number
    url = config['LibInsight']['url'].format(dataset = config['LibInsight Datasets'][f'{request_id}'])
    show_notes = True

    # need to rewrite for multiple pages once this works
    payload = {
        "request_id": request_id,
        "from": from_date,
        "to": to_date,
        "entered_by": entered_by,
        "show_notes": show_notes
    }

    parsed_response = requests.get(url, headers=headers, params=payload).json()
    print(parsed_response)
    
    no_pages = parsed_response['payload']['total_pages']
    df = pd.DataFrame(parsed_response['payload']['records'])
    
    for page in range(2, no_pages+1):
        payload = {
            "request_id": request_id,
            "from": from_date,
            "to": to_date,
            "entered_by": entered_by,
            "show_notes": show_notes,
            "page": page
        }
        parsed_response = requests.get(url, headers=headers, params=payload).json()
        df = pd.concat([df, pd.DataFrame(parsed_response['payload']['records'])], ignore_index=True)
    
    # save final dataframe to csv file
    timestamp = time.strftime('%Y%m%d-%H%M%S')
    filename = f'results/lib_insights_{request_id}_{from_date}_{to_date}_{timestamp}.csv'
    if df is not None and not df.empty:
        df.to_csv(filename, index=False)
   
    return df

now = time.strftime('%Y-%m-%d')

# query data services records
query_libinsights("2018-01-01", now, 36, "all")

# query instruction records (39)
query_libinsights("2018-01-01", now, 39, "all")

