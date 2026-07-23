import os
import time
import requests
from telegram import Bot

# === ENV VARIABLES (Railway) ===
TELEGRAM_TOKEN = os.getenv("8768470082:AAF25LdCkMbPiqEyn_byqjW6PEY0cGS3G8U")
TELEGRAM_CHAT_ID = os.getenv("1332649303")

bot = Bot(token=TELEGRAM_TOKEN)

# === CONFIG ===
CHECK_INTERVAL = 180  # 5 minuten
MAX_PRICE = 5000

# === SIMPELE TEST SCRAPER (Marktplaats zoekpagina) ===
SEARCH_URL = "https://www.marktplaats.nl/l/auto-s/q/aygo/"

seen_links = set()


def get_listings():
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(SEARCH_URL, headers=headers)
    html = response.text

    listings = []

    parts = html.split('/v/auto')

    for part in parts[1:6]:  # pak eerste 5
        link = "https://www.marktplaats.nl/v/auto" + part.split('"')[0]
        listings.append(link)

    return listings


def send_telegram(message):
    bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)


def run():
    print("Bot gestart...")

    while True:
        try:
            print("Scanning...")
            listings = get_listings()

            for link in listings:
                if link not in seen_links:
                    seen_links.add(link)

                    send_telegram(f"🚗 Nieuwe listing gevonden:\n{link}")

            time.sleep(CHECK_INTERVAL)

        except Exception as e:
            print("Error:", e)
            time.sleep(30)


if __name__ == "__main__":
    run()