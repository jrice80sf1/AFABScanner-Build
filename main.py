from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
import json
import os

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# GLOBAL VARIABLES
UI_DATA = {"hero_types": [], "card_types": [], "sets": [], "rarities": [], "pitches": [], "names": []}
TOTAL_CARDS = 0

def force_debug_load():
    global UI_DATA, TOTAL_CARDS
    print("\n" + "*"*50)
    print("AFABS DATA INSPECTOR STARTING...")
    print("*"*50)

    if not os.path.exists("cards_cache.json"):
        print("!!! FILE MISSING: cards_cache.json not found in AFABS_Project !!!")
        return

    try:
        with open("cards_cache.json", "r") as f:
            data = json.load(f)

        # Let's find where the cards are hiding
        if isinstance(data, dict):
            # Try common keys
            cards = data.get("cards") or data.get("data") or list(data.values())[0]
            if not isinstance(cards, list): # If it's still a dict, just take all values
                cards = list(data.values())
        else:
            cards = data

        TOTAL_CARDS = len(cards)
        print(f"FOUND {TOTAL_CARDS} ENTRIES IN JSON")

        if TOTAL_CARDS > 0:
            first_card = cards[0]
            print(f"SAMPLE CARD KEYS: {list(first_card.keys())}")
            # This line is the 'truth'—it shows us what the names of the fields are
            print(f"SAMPLE CARD DATA: {first_card}")

            # Collect everything
            names = {str(c.get('name', '')) for c in cards if c.get('name')}
            
            hero_types = set()
            card_types = set()
            
            HT_KEYWORDS = {
                'Adjudicator', 'Assassin', 'Bard', 'Brute', 'Chaos', 'Draconic', 'Earth', 
                'Elemental', 'Guardian', 'Ice', 'Illusionist', 'Light', 'Lightning', 
                'Mechanologist', 'Merchant', 'Mystic', 'Necromancer', 'Ninja', 'Pirate', 
                'Ranger', 'Runeblade', 'Shadow', 'Shapeshifter', 'Warrior', 'Wizard', 
                'Royal', 'Revered', 'Reviled', 'High Seas', 'Generic'
            }
            IGNORE_KEYWORDS = {'1H', '2H', 'Base', 'Head', 'Chest', 'Arms', 'Legs', 'Off-Hand', 'Placeholder Card', 'Young', 'Gem', 'Arakni', 'Puffin', 'Scurv'}
            
            for c in cards:
                types_list = c.get('types') or c.get('class') or c.get('classes') or []
                if not isinstance(types_list, list):
                    types_list = [types_list]
                    
                ht_parts = []
                ct_parts = []
                for t in types_list:
                    if str(t) in HT_KEYWORDS:
                        ht_parts.append(str(t))
                    elif str(t) not in IGNORE_KEYWORDS:
                        ct_parts.append(str(t))
                        
                ht = ' '.join(ht_parts).strip()
                if ht:
                    hero_types.add(ht)
                elif ct_parts:
                    hero_types.add('Generic')
                    
                for ct in ct_parts:
                    card_types.add(ct)
            
            sets = set()
            for c in cards:
                if c.get('printings'):
                    for p in c.get('printings', []):
                        if p.get('set_id'): sets.add(str(p.get('set_id')))
                elif c.get('set_name'):
                    sets.add(str(c.get('set_name')))
                elif c.get('set'):
                    sets.add(str(c.get('set')))
            
            rarities_raw = set()
            for c in cards:
                if c.get('printings'):
                    for p in c.get('printings', []):
                        if p.get('rarity'): rarities_raw.add(str(p.get('rarity')))
                elif c.get('rarity'):
                    rarities_raw.add(str(c.get('rarity')))
                    
            RARITY_MAP = {
                'F': 'Fabled', 'L': 'Legendary', 'M': 'Majestic', 'S': 'Super Rare', 
                'R': 'Rare', 'C': 'Common', 'T': 'Token', 'P': 'Promo', 'V': 'Marvel', 'B': 'Base'
            }
            rarities = {RARITY_MAP.get(r, r) for r in rarities_raw}
                    
            pitches = {str(c.get('pitch', '')) for c in cards if c.get('pitch')}

            UI_DATA = {
                "names": sorted([n for n in names if n]),
                "hero_types": sorted([ht for ht in hero_types if ht]),
                "card_types": sorted([ct for ct in card_types if ct]),
                "sets": sorted([s for s in sets if s]),
                "rarities": sorted([r for r in rarities if r]),
                "pitches": sorted([p for p in pitches if p])
            }

            print(f"SUCCESS: Processed {len(UI_DATA['names'])} Names, {len(UI_DATA['hero_types'])} Hero Types, {len(UI_DATA['card_types'])} Card Types")
        
    except Exception as e:
        print(f"CRITICAL ERROR DURING LOAD: {e}")
    
    print("*"*50 + "\n")

# Run diagnostic BEFORE starting the server
force_debug_load()

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "status": f"SYNCED: {TOTAL_CARDS} Cards",
            "names": UI_DATA["names"],
            "hero_types": UI_DATA["hero_types"],
            "card_types": UI_DATA["card_types"],
            "sets": UI_DATA["sets"],
            "rarities": UI_DATA["rarities"],
            "pitches": UI_DATA["pitches"]
        }
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)