import requests
import json

def register():
    url = "http://4.224.186.213/evaluation-service/register"
    # IMPORTANT: You must replace these values with your actual email and Roll Number
    # If the email and roll number don't match the Google Form, your submission will be ignored!
    payload = {
        "email": "himacharan03@gmail.com", # REPLACE THIS
        "name": "Hima Charan",                  # Replace with your actual name
        "mobileNo": "6363761624",         # Replace with your actual mobile number
        "githubUsername": "https://github.com/himacharan03", # JUST the username, not the link
        "rollNo": "22MIS0544",               
        "accessCode": "SfFuWg"
    }
    
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(url, json=payload, headers=headers)
    
    print(f"Status Code: {response.status_code}")
    print("Response Body:")
    print(json.dumps(response.json(), indent=4))
    
    # Save to a file so we don't lose the clientID and clientSecret
    if response.status_code == 200:
        with open("credentials.json", "w") as f:
            json.dump(response.json(), f, indent=4)
        print("\\nSUCCESS! Credentials saved to credentials.json")

if __name__ == "__main__":
    register()
