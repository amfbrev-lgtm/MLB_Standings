import requests
import statsapi

base_url = "https://statsapi.mlb.com/api/v1/"

def get_team_info(teamId):
    url = f"{base_url}/teams/{teamId}"
    response = requests.get(url)
    
    if response.status_code == 200:
        team_data = response.json()
        print(team_data)
    else:
        print(f"failed to retreive data {response.status_code}")


teamId = 137
get_team_info(teamId)