import requests

# Returns a Springshare access token
def get_token(config):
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

    # Make POST request
    response = requests.post(access_url, data=payload)

    # Get access token
    # Access tokens always expire in 3600 seconds (1 hour)
    access_token = response.json()['access_token']
    return access_token

def question_mapping_to_column_name(question_mapping):
    """
    Args: question mapping: dict of question ids and dict of labels, options
    returns a dict compatable with pandas' .rename(columns = {old : new})
    """

    
    result = {}
    column_name = ""
    try:
        for key in question_mapping.keys():
            logic_table = {
                ("Are you" in question_mapping[key]['label']) : "universityAffiliation",
                ("UO ID" in question_mapping[key]["label"]) : "consulteeID",
                ("descri" in question_mapping[key]["label"]) : "description",
                (question_mapping[key]["label"] == "Would you like to meet in person or via Zoom?") : "inPerson",
                (question_mapping[key]["label"] == "Department, course number or lab") : "courseOrDept",
                ("announcements" in question_mapping[key]["label"]) : "subsribed",
             }
            column_name = logic_table[True]
            print(f"key: {key}, label: {question_mapping[key]} and column name: {column_name}")
            result["q"+key] = column_name
        return result
    except: 
        AttributeError("One of the labels is not compatiable with current logic tables")