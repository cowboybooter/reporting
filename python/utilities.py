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
