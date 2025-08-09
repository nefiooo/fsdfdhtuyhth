import os, threading, json, time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scraper import fetch_offers

SEARCH_URLS = [u for u in os.environ.get("SEARCH_URLS", "").splitlines() if u.strip()]            or [ "https://www.olx.pl/elektronika/telefony/iphone/q-iphone-14-pro/" ]
REFRESH_SECONDS = int(os.environ.get("REFRESH_SECONDS", "60"))
PRICE_THRESHOLD = int(os.environ.get("PRICE_THRESHOLD", "0"))

app = FastAPI(title="OLX Offers API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OFFERS = []
LOCK = threading.Lock()

def loop():
    global OFFERS
    while True:
        try:
            print("[SCRAPER] start")
            data = fetch_offers(SEARCH_URLS)
            if PRICE_THRESHOLD:
                data = [o for o in data if (o.get("price_pln") or 10**9) <= PRICE_THRESHOLD]
            with LOCK:
                OFFERS = data
            try:
                with open("/tmp/offers.json", "w", encoding="utf-8") as f:
                    json.dump(OFFERS, f, ensure_ascii=False)
            except Exception as e:
                print("[WRITE FILE ERROR]", e)
            print(f"[SCRAPER] got {len(OFFERS)} offers")
        except Exception as e:
            print("[SCRAPER LOOP ERROR]", e)
        time.sleep(REFRESH_SECONDS)

threading.Thread(target=loop, daemon=True).start()

@app.get("/")
def root():
    return {"ok": True, "count": len(OFFERS)}

@app.get("/offers")
def offers():
    with LOCK:
        return OFFERS
