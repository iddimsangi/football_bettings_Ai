#!/usr/bin/env python3

import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_FOOTBALL_KEY")
BASE = "https://v3.football.api-sports.io"

def test_api_connection():
    print(f"API Key: {API_KEY}")
    print(f"Testing API connection...")
    
    try:
        # Test basic API access
        url = f"{BASE}/teams"
        params = {"search": "Arsenal"}
        headers = {"x-apisports-key": API_KEY}
        
        print(f"Making request to: {url}")
        print(f"Headers: {headers}")
        print(f"Params: {params}")
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        print(f"Response status: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response data keys: {list(data.keys())}")
            if 'response' in data and data['response']:
                team = data['response'][0]['team']
                print(f"Found team: {team['name']} (ID: {team['id']})")
            else:
                print("No teams found in response")
        else:
            print(f"Error response: {response.text}")
            
    except Exception as e:
        print(f"Error testing API: {e}")

if __name__ == "__main__":
    test_api_connection()
