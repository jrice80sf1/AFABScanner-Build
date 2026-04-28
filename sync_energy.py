import json
import os
import urllib.request

# The official raw JSON feed from The FAB Cube repository
FAB_JSON_URL = "https://raw.githubusercontent.com/the-fab-cube/flesh-and-blood-cards/main/json/english/cards.json"
CACHE_FILE = "cards_cache.json"

def download_fab_database():
    print("Initiating Smart Sync with The FAB Cube database...")
    
    try:
        # We use standard urllib to fetch the data
        req = urllib.request.Request(FAB_JSON_URL, headers={'User-Agent': 'AFABS-Machine'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            
        print(f"Success! Downloaded data for {len(data)} unique cards.")
        
        # Save it locally so the Pi can run offline
        with open(CACHE_FILE, "w") as f:
            json.dump(data, f, indent=4)
            
        print(f"Database cached locally as: {CACHE_FILE}")
        return data
        
    except Exception as e:
        print(f"Sync failed: {e}")
        # Fallback: If offline, try to load the existing cache
        if os.path.exists(CACHE_FILE):
            print("Loading from local cache instead.")
            with open(CACHE_FILE, "r") as f:
                return json.load(f)
        return []

if __name__ == "__main__":
    # If we run this file directly, execute the download
    download_fab_database()