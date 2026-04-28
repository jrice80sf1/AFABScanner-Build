import requests
import json
import time

# --- CONFIGURATION ---
INPUT_FILE = 'cards_cache.json'
OUTPUT_FILE = 'cards_cache_enriched.json'
CATEGORY_ID = 62  # Flesh and Blood

def get_tcgplayer_mapping():
    print("Connecting to TCGCSV to fetch Flesh and Blood catalog...")
    # Get all sets (Groups)
    groups = requests.get(f"https://tcgcsv.com/categories/{CATEGORY_ID}/groups").json()
    
    id_map = {}
    for group in groups:
        g_id = group['groupId']
        g_name = group['name']
        print(f"Processing set: {g_name}...")
        
        # Get all products in this set
        products = requests.get(f"https://tcgcsv.com/categories/{CATEGORY_ID}/groups/{g_id}/products").json()
        for p in products:
            # TCGplayer names are usually "Card Name (Color)"
            # We save the productId (this is the TCGplayer ID)
            id_map[p['name'].lower()] = p['productId']
        
        time.sleep(0.5) # Be kind to the API
    return id_map

def enrich_data():
    # 1. Load your existing 4,218 cards
    with open(INPUT_FILE, 'r') as f:
        user_cards = json.load(f)
    
    # 2. Get the master mapping from TCGplayer
    tcg_master = get_tcgplayer_mapping()
    
    # 3. Match and Enrich
    matched_count = 0
    for card in user_cards:
        # Construct the TCGplayer name: e.g. "10,000 Year Reunion (Red)"
        lookup_name = f"{card['name']} ({card['color']})".lower()
        
        if lookup_name in tcg_master:
            card['tcgplayer_id'] = tcg_master[lookup_name]
            matched_count += 1
    
    # 4. Save the "Enterprise" version of your JSON
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(user_cards, f, indent=4)
    
    print(f"\nDone! Enriched {matched_count} of {len(user_cards)} cards.")

if __name__ == "__main__":
    enrich_data()