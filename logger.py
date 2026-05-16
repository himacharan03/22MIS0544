import requests
import os

# Define strict types (conceptually, in Python we use strings but enforce checking)
VALID_STACKS = {"backend", "frontend"}
VALID_LEVELS = {"debug", "info", "warn", "error", "fatal"}
VALID_PACKAGES = {
    "cache", "controller", "cron_job", "db", "domain", 
    "handler", "repository", "route", "service", # backend
    "api", "component", "hook", "page", "state", "style", # frontend
    "auth", "config", "middleware", "utils" # both
}

def Log(stack: str, level: str, package: str, message: str) -> None:
    """
    Reusable Logging Middleware Function
    Sends log events to the central evaluation-service log API.
    """
    if stack not in VALID_STACKS:
        print(f"Log Error: Invalid stack '{stack}'")
        return
    if level not in VALID_LEVELS:
        print(f"Log Error: Invalid level '{level}'")
        return
    if package not in VALID_PACKAGES:
        print(f"Log Error: Invalid package '{package}'")
        return

    # Try to read the token from token.txt
    token = ""
    try:
        # Assumes running from the parent directory
        token_path = os.path.join(os.path.dirname(__file__), '..', 'token.txt')
        with open(token_path, "r") as f:
            token = f.read().strip()
    except Exception:
        print("Log WARNING: token.txt not found. Authentication missing.")

    url = 'http://4.224.186.213/evaluation-service/logs'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {token}'
    }
    payload = {
        "stack": stack,
        "level": level,
        "package": package,
        "message": message
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code in (200, 201):
            json_response = response.json()
            print(f"[Logger] Log Sent Successfully - ID: {json_response.get('logID')}")
        else:
            print(f"[Logger Failed] Status Code: {response.status_code} | Response: {response.text}")
    except Exception as e:
        print(f"[Logger Failed] Network Error: {str(e)}")
