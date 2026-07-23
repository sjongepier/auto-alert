import json
import time
import os
import requests
from scraper import scrape_source

CONFIG_FILE = "config.json"
SEEN_FILE = "seen_articles.json"


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_seen():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_seen(seen):
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(list(seen), f)


def send_telegram(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    requests.post(url, data=data)


def match_filters(title, filters):
    t = title.lower()

    if not any(model in t for model in filters["models"]):
        return False

    return True


def main():
    print("🚗 Smart Auto Alert gestart!")

    config = load_config()
    token = config["BOT_TOKEN"]
    chat_id = config["CHAT_ID"]
    interval = config["CHECK_INTERVAL_SECONDS"]
    filters = config["FILTERS"]

    send_telegram(token, chat_id, "✅ Smart Auto Alert draait!")

    seen = load_seen()

    while True:
        print("🔎 Controleren...")

        for source in config["SOURCES"]:
            if not source["enabled"]:
                continue

            items = scrape_source(source)
            print(f"{len(items)} items gevonden")

            for item in items:
                if item["id"] in seen:
                    continue

                if not match_filters(item["title"], filters):
                    continue

                seen.add(item["id"])

                message = (
                    f"🚗 Nieuwe match!\n\n"
                    f"{item['title']}\n"
                    f"{item['url']}"
                )

                send_telegram(token, chat_id, message)
                time.sleep(1)

        save_seen(seen)
        time.sleep(interval)


if __name__ == "__main__":
    main()