import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def fetch_html(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        print(f"[FOUT] Kon pagina niet ophalen: {e}")
        return None


def scrape_source(source):
    url = source["url"]
    html = fetch_html(url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    results = []

    for a in soup.find_all("a", href=True):
        title = a.get_text(strip=True)
        link = a["href"]

        if not title or len(title) < 5:
            continue

        if link.startswith("/"):
            base = url.split("/")[0] + "//" + url.split("/")[2]
            link = base + link

        if not link.startswith("http"):
            continue

        results.append({
            "id": link,
            "title": title[:120],
            "url": link
        })

    unique = {}
    for r in results:
        unique[r["id"]] = r

    return list(unique.values())