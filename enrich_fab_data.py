import requests
import json
import time

# --- CONFIGURATION ---
INPUT_FILE = 'cards_cache.json'
OUTPUT_FILE = 'cards_cache_enriched.json'
CATEGORY_ID = 62  # Flesh and Blood

def get_tcgplayer_catalog():
    print("Connecting to TCGCSV... mapping the Flesh and Blood catalog.")
    headers = {"User-Agent": "AFABS_Project/1.0.0"}
    # Fetch all sets (Groups)
    groups = requests.get(f"https://tcgcsv.com/tcgplayer/{CATEGORY_ID}/groups", headers=headers).json()['results']
    
    catalog_map = {}
    for group in groups:
        g_id = group['groupId']
        g_name = group['name']
        print(f"Syncing set: {g_name}...")
        
        # Fetch all products in this set
        products = requests.get(f"https://tcgcsv.com/tcgplayer/{CATEGORY_ID}/{g_id}/products", headers=headers).json()['results']
        for p in products:
            # We normalize the name to lowercase for easier matching
            # TCGplayer format is usually "Card Name (Color)"
            catalog_map[p['name'].lower()] = p['productId']
        
        time.sleep(0.3) # Respect the public entrypoint
    return catalog_map

def run_enrichment():
    try:
        with open(INPUT_FILE, 'r') as f:
            my_cards = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {INPUT_FILE} in the current directory.")
        return

    tcg_catalog = get_tcgplayer_catalog()
    enriched_count = 0

    for card in my_cards:
        # Construct the likely TCGplayer display name
        # If the card has a color, TCGplayer usually lists it as "Name (Color)"
        card_name = card.get('name', '')
        card_color = card.get('color', '')
        
        lookup_names = []
        if card_color and card_color.lower() != 'none':
            lookup_names.append(f"{card_name} ({card_color})".lower())
        lookup_names.append(card_name.lower())
        
        # Some cards like split cards have "//" in TCGPlayer but not in our DB, or vice versa, but let's stick to basic name for now.

        # Match and update
        for lookup_name in lookup_names:
            if lookup_name in tcg_catalog:
                card['tcgplayer_id'] = tcg_catalog[lookup_name]
                enriched_count += 1
                break

    with open(OUTPUT_FILE, 'w') as f:
        json.dump(my_cards, f, indent=4)

    print(f"\nSuccess! Enriched {enriched_count} cards with TCGplayer IDs.")
    print(f"File saved as: {OUTPUT_FILE}")

if __name__ == "__main__":
    run_enrichment()