import requests
from datetime import datetime
import time

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

# Cache
last_data = None
last_fetch_time = 0
MIN_INTERVAL = 30  # seconds (safe for free tier)

def fetch_crypto_prices():
    global last_data, last_fetch_time

    current_time = time.time()

    # Return cached data if called too soon
    if last_data and (current_time - last_fetch_time) < MIN_INTERVAL:
        return last_data

    params = {
        "ids": "bitcoin,ethereum",
        "vs_currencies": "usd"
    }

    headers = {
        "User-Agent": "crypto-dashboard/1.0"
    }

    try:
        response = requests.get(
            COINGECKO_URL,
            params=params,
            headers=headers,
            timeout=5
        )
        response.raise_for_status()
        data = response.json()

        last_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "bitcoin": data["bitcoin"]["usd"],
            "ethereum": data["ethereum"]["usd"]
        }

        last_fetch_time = current_time
        print("CoinGecko data:", last_data)  # DEBUG CONFIRMATION
        return last_data

    except Exception as e:
        print("API error:", e)
        return last_data
