import requests
import re
import time
import argparse

# Returns a Springshare access token
def get_token(config, api = 'libcal'):
    # Set URL, client ID, client secret, grant type
    if api == "libcal":
        access_url = config['Access Token']['url_access']
        client_id = config['Default']['client_id']
        client_secret = config['Default']['client_secret']
        grant_type = "client_credentials"

    elif api == "libwizard":
        access_url = config['LibWizard']['url_access']
        client_id = config['LibWizard']['client_id']
        client_secret = config['LibWizard']['client_secret']
        grant_type = "client_credentials"

    # Write payload
    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": grant_type
    }

    # Make POST request
    response = requests.post(access_url, data=payload)

    # Get access token
    # Access tokens always expire in 3600 seconds (1 hour)
    access_token = response.json()['access_token']
    return access_token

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
                   r"gemini",
                   r"copilot" 
                   # r"\bml\b", 
                   # r"\bmachine learning\b", # \b is wordboundry in regex
                   # r"\bnueral\b",
                   ]
    for exp in expressions:
        if re.search(exp, entry.lower()):
            return True
    return False

def question_mapping_to_column_name(question_mapping):
    """
    Args: question mapping: dict of question ids and dict of labels, options
    returns: a dict{"map" : a dict compatable with pandas' .rename(columns = {old : new}),
            {"duplicates" : {"count" : a dict with counts of columns, "question_ids" : [list of duplicated question_ids]}}
    """
    mapping_info = {}
    duplicates = {}
    result = {}
    
    column_name = ""
    for key in question_mapping.keys():
        logic_table = {
            ("Are you" in question_mapping[key]['label']) : "universityAffiliation",
            ("UO ID" in question_mapping[key]["label"]) : "consulteeID",
            ("descri" in question_mapping[key]["label"]) : "description",
            (question_mapping[key]["label"] == "Would you like to meet in person or via Zoom?") : "inPerson",
            (question_mapping[key]["label"] == "Department, course number or lab") : "courseOrDept",
            ("announcements" in question_mapping[key]["label"]) : "subscribed",
            }
        column_name = logic_table[True]
        # print(f"key: {key}, label: {question_mapping[key]} and column name: {column_name}")
        result["q"+key] = column_name
        # print(f"column_name = {column_name}")
        if column_name in duplicates.keys():
            # print(f"{column_name} is in {duplicates.keys()}")
            duplicates[column_name]["count"] += 1
            # print(f"Count of {column_name} : {duplicates[column_name]["count"]}")
            duplicates[column_name]["question_ids"].append("q"+key)
            # print(f"question_ids associated with {column_name} : {duplicates[column_name]["question_ids"]}")
        elif column_name not in duplicates.keys():
            # print(f"{column_name} is NOT in {duplicates.keys()}")
            duplicates[column_name] = {"count" : 1, "question_ids" : ["q"+key]}
            # print(f"Count of {column_name} : {duplicates[column_name]["count"]}")
            # print(f"question_ids associated with {column_name} : {duplicates[column_name]["question_ids"]}")
    mapping_info["map"] = result
    mapping_info["duplicates"] = duplicates
    # print(f"map: {result}, duplicates: {duplicates}")
    return mapping_info

def create_file_name(report, years, short = False):
    """
    Args: report (a string), years (an int), short (default is False)
    Returns: string to name file
    """
    if short == True:
        return f"results/{report}.csv"
    
    timestamp = time.strftime('%Y%m%d')
    if len(years)==1:
        filename = f'results/{report}_{years[0]}_{timestamp}.csv'
    else:
        filename = f'results/{report}_all_{years[0]}-{years[len(years)-1]}_{timestamp}.csv'
    return filename

    
def command_line_flags():
    """
    Parses command flags, 
    returns parsed arguements: short_file_name, 
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--short-file-name", "-s",
                    action="store_true",
                    help="utilize concise file-naming scheme")
    return parser.parse_args()