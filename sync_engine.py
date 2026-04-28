import json
import os
import urllib.request
import socket

FAB_JSON_URL = "https://raw.githubusercontent.com/the-fab-cube/flesh-and-blood-cards/main/json/english/cards.json"
CACHE_FILE = "cards_cache.json"

def download_fab_database():
    print("1. Connecting to The FAB Cube...")
    
    try:
        req = urllib.request.Request(FAB_JSON_URL, headers={'User-Agent': 'AFABS-Machine'})
        
        # We added a 15-second timeout here
        with urllib.request.urlopen(req, timeout=15) as response:
            print("2. Download started... (this may take a minute)")
            raw_data = response.read()
            print(f"3. Download complete ({len(raw_data) / 1024:.2f} KB received).")
            
            print("4. Parsing JSON data... (crunching the numbers)")
            data = json.loads(raw_data.decode())
            
            print(f"5. Success! {len(data)} cards processed.")
            
            with open(CACHE_FILE, "w") as f:
                json.dump(data, f, indent=4)
            return data
            
    except socket.timeout:
        print("Error: The connection timed out. GitHub is taking too long to respond.")
    except Exception as e:
        print(f"Sync failed with error: {e}")
        
    if os.path.exists(CACHE_FILE):
        print("Falling back to local cache.")
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return []

if __name__ == "__main__":
    download_fab_database()