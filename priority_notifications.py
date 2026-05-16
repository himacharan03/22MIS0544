import requests
from datetime import datetime
import sys
import os

# Add parent directory to path to import the logger middleware
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from logging_middleware.logger import Log
except ImportError:
    def Log(*args, **kwargs): pass

NOTIFICATIONS_URL = "http://4.224.186.213/evaluation-service/notifications"

# Add your authorization headers here
HEADERS = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJNYXBDbGFpbXMiOnsiYXVkIjoiaHR0cDovLzIwLjI0NC41Ni4xNDQvZXZhbHVhdGlvbi1zZXJ2aWNlIiwiZW1haWwiOiJoaW1hY2hhcmFuMDNAZ21haWwuY29tIiwiZXhwIjoxNzc4OTI4NDYwLCJpYXQiOjE3Nzg5Mjc1NjAsImlzcyI6IkFmZm9yZCBNZWRpY2FsIFRlY2hub2xvZ2llcyBQcml2YXRlIExpbWl0ZWQiLCJqdGkiOiJjYzAzMTM5NS0yMmJmLTQ1YjItOTFhNS04ZjE1MjJjMjcwMzIiLCJsb2NhbGUiOiJlbi1JTiIsIm5hbWUiOiJoaW1hIGNoYXJhbiIsInN1YiI6IjQ0YzVhNDNlLTE3YjUtNGM0MC1hMDYzLWU4MjE5NTcwNGM4YyJ9LCJlbWFpbCI6ImhpbWFjaGFyYW4wM0BnbWFpbC5jb20iLCJuYW1lIjoiaGltYSBjaGFyYW4iLCJyb2xsTm8iOiIyMm1pczA1NDQiLCJhY2Nlc3NDb2RlIjoiU2ZGdVdnIiwiY2xpZW50SUQiOiI0NGM1YTQzZS0xN2I1LTRjNDAtYTA2My1lODIxOTU3MDRjOGMiLCJjbGllbnRTZWNyZXQiOiJzeUhWRHFVZGVWY1NqRE5iIn0.UQt834OWXk8UNINBzNp92tlhjGODX1gNG5-I5fRECH4"
}

# Priority mapping based on rules: placement > result > event
PRIORITY_MAP = {
    "Placement": 3,
    "Result": 2,
    "Event": 1
}

def get_notifications():
    Log("backend", "info", "service", "Attempting to fetch notifications.")
    try:
        response = requests.get(NOTIFICATIONS_URL, headers=HEADERS)
        response.raise_for_status()
        nots = response.json().get('notifications', [])
        Log("backend", "info", "service", f"Fetched {len(nots)} notifications")
        return nots
    except Exception as e:
        Log("backend", "error", "handler", "Error fetching notifications.")
        print(f"Error fetching notifications: {e}")
        return []

def get_top_n_notifications(notifications, n=10):
    """
    Sorts notifications based on:
    1. Priority (Higher is better)
    2. Recency (Newer timestamp is better)
    """
    def sort_key(notif):
        # Default priority to 0 if unknown type
        priority = PRIORITY_MAP.get(notif.get("Type", ""), 0)
        
        # Parse timestamp
        # Format assumed: "2026-04-22 17:51:30"
        timestamp_str = notif.get("Timestamp", "1970-01-01 00:00:00")
        try:
            dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            dt = datetime.min
            
        return (priority, dt)

    # Sort descending based on priority, then time
    sorted_notifications = sorted(notifications, key=sort_key, reverse=True)
    return sorted_notifications[:n]

def main():
    notifications = get_notifications()
    
    if not notifications:
        print("No notifications found or failed to fetch.")
        return
        
    top_10 = get_top_n_notifications(notifications, n=10)
    
    print("--- Top 10 Priority Notifications ---")
    for i, notif in enumerate(top_10, 1):
        print(f"{i}. [{notif.get('Type')}] {notif.get('Message')} (Time: {notif.get('Timestamp')})")

if __name__ == "__main__":
    main()
