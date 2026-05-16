import requests
import sys
import os

# Add parent directory to path to import the logger middleware
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from logging_middleware.logger import Log
except ImportError:
    def Log(*args, **kwargs): pass

DEPOT_URL = "http://4.224.186.213/evaluation-service/depots"
VEHICLES_URL = "http://4.224.186.213/evaluation-service/vehicles"

# Add your authorization headers here
HEADERS = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJNYXBDbGFpbXMiOnsiYXVkIjoiaHR0cDovLzIwLjI0NC41Ni4xNDQvZXZhbHVhdGlvbi1zZXJ2aWNlIiwiZW1haWwiOiJoaW1hY2hhcmFuMDNAZ21haWwuY29tIiwiZXhwIjoxNzc4OTI4NDYwLCJpYXQiOjE3Nzg5Mjc1NjAsImlzcyI6IkFmZm9yZCBNZWRpY2FsIFRlY2hub2xvZ2llcyBQcml2YXRlIExpbWl0ZWQiLCJqdGkiOiJjYzAzMTM5NS0yMmJmLTQ1YjItOTFhNS04ZjE1MjJjMjcwMzIiLCJsb2NhbGUiOiJlbi1JTiIsIm5hbWUiOiJoaW1hIGNoYXJhbiIsInN1YiI6IjQ0YzVhNDNlLTE3YjUtNGM0MC1hMDYzLWU4MjE5NTcwNGM4YyJ9LCJlbWFpbCI6ImhpbWFjaGFyYW4wM0BnbWFpbC5jb20iLCJuYW1lIjoiaGltYSBjaGFyYW4iLCJyb2xsTm8iOiIyMm1pczA1NDQiLCJhY2Nlc3NDb2RlIjoiU2ZGdVdnIiwiY2xpZW50SUQiOiI0NGM1YTQzZS0xN2I1LTRjNDAtYTA2My1lODIxOTU3MDRjOGMiLCJjbGllbnRTZWNyZXQiOiJzeUhWRHFVZGVWY1NqRE5iIn0.UQt834OWXk8UNINBzNp92tlhjGODX1gNG5-I5fRECH4"
}

def knapsack(budget, tasks):
    n = len(tasks)
    dp = [[0 for x in range(budget + 1)] for x in range(n + 1)]

    for i in range(n + 1):
        for w in range(budget + 1):
            if i == 0 or w == 0:
                dp[i][w] = 0
            elif tasks[i-1]['Duration'] <= w:
                dp[i][w] = max(tasks[i-1]['Impact'] + dp[i-1][w-tasks[i-1]['Duration']],  dp[i-1][w])
            else:
                dp[i][w] = dp[i-1][w]
                
    # To find which tasks are included
    res = dp[n][budget]
    w = budget
    selected_tasks = []
    
    for i in range(n, 0, -1):
        if res <= 0:
            break
        if res == dp[i - 1][w]:
            continue
        else:
            selected_tasks.append(tasks[i - 1])
            res = res - tasks[i - 1]['Impact']
            w = w - tasks[i - 1]['Duration']
            
    return dp[n][budget], selected_tasks

def main():
    Log("backend", "info", "cron_job", "Starting scheduler run.")
    try:
        depots_response = requests.get(DEPOT_URL, headers=HEADERS)
        depots_response.raise_for_status()
        depots = depots_response.json().get('depots', [])
        Log("backend", "info", "service", f"Fetched {len(depots)} depots.")
        
        vehicles_response = requests.get(VEHICLES_URL, headers=HEADERS)
        vehicles_response.raise_for_status()
        vehicles = vehicles_response.json().get('vehicles', [])
        Log("backend", "info", "service", f"Fetched {len(vehicles)} vehicles.")
        
        print("Total Vehicles:", len(vehicles))
        
        for depot in depots:
            depot_id = depot.get('ID')
            budget = depot.get('MechanicHours')
            
            print(f"\\n--- Depot ID: {depot_id} | Budget: {budget} hours ---")
            max_impact, selected = knapsack(budget, vehicles)
            print(f"Maximum Impact: {max_impact}")
            print(f"Selected Tasks Count: {len(selected)}")
            total_duration = sum(task['Duration'] for task in selected)
            print(f"Total Duration Used: {total_duration} / {budget} hours")
            # print([t['TaskID'] for t in selected]) # uncomment to see list
            
        Log("backend", "info", "cron_job", "Completed scheduler run.")
            
    except Exception as e:
        Log("backend", "error", "handler", "Scheduler failed with exception.")
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
