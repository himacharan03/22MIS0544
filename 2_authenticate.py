import requests
import json
import os

def authenticate():
    if not os.path.exists("credentials.json"):
        print("Error: credentials.json not found. Please run 1_register.py successfully first.")
        return
        
    with open("credentials.json", "r") as f:
        creds = json.load(f)
        
    url = "http://4.224.186.213/evaluation-service/auth"
    
    # Send identically the same request body as register, just to auth endpoint
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(url, json=creds, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print("Response Body:")
    print(json.dumps(response.json(), indent=4))
    
    if response.status_code in (200, 201):
        token = response.json().get("access_token")
        with open("token.txt", "w") as f:
            f.write(token)
        print("\\nSUCCESS! Access token saved to token.txt")

if __name__ == "__main__":
    authenticate()
