import requests
import json
import time

# TCGplayer Category 62 = Flesh and Blood
BASE_URL = "https://tcgcsv.com/tcgplayer/62"

def get_tcgplayer_data():
    print("Fetching Flesh and Blood Sets...")
    headers = {"User-Agent": "AFABS_Project/1.0.0"}
    groups_resp = requests.get(f"{BASE_URL}/groups", headers=headers)
    groups = groups_resp.json()['results']
    
    mapping = {}
    
    for group in groups:
        group_id = group['groupId']
        group_name = group['name']
        print(f"Syncing: {group_name}...")
        
        # Pull products for this set
        prod_resp = requests.get(f"{BASE_URL}/{group_id}/products", headers=headers)
        products = prod_resp.json()['results']
        
        for p in products:
            # We map by "Name" + "Set" to ensure uniqueness
            key = f"{p['name']}|{group_name}".lower()
            mapping[key] = {
                "tcgplayer_id": p['productId'],
                "name": p['name'],
                "set": group_name
            }
        
        # Respectful delay for the TCGCSV entrypoint
        time.sleep(0.5) 
        
    return mapping

# RUN THE SYNC
if __name__ == "__main__":
    tcg_map = get_tcgplayer_data()

    # SAVE THE ENRICHED CACHE
    with open('tcgplayer_mapping.json', 'w') as f:
        json.dump(tcg_map, f, indent=4)

    print(f"Successfully mapped {len(tcg_map)} cards with TCGplayer IDs!")
