import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone

def parse_list(url):
    r = requests.get(url, timeout=20, headers={
        "User-Agent": "Mozilla/5.0 (compatible; OfferMonitor/1.0)"
    })
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    items = []
    for card in soup.select('[data-cy="l-card"]'):
        a = card.find("a", href=True)
        title_tag = card.find(["h6","h3"])
        price_tag = card.select_one('[data-testid="ad-price"]')
        if not a or not title_tag:
            continue
        href = a["href"]
        link = href if href.startswith("http") else "https://www.olx.pl" + href
        title = title_tag.get_text(strip=True)
        price_text = price_tag.get_text(strip=True) if price_tag else ""
        price_digits = "".join(ch for ch in price_text if ch.isdigit())
        price_pln = int(price_digits) if price_digits else None
        item = {
            "platform": "OLX",
            "title": title,
            "price_pln": price_pln,
            "price": price_text,
            "url": link,
            "posted_at": datetime.now(timezone.utc).isoformat(),
        }
        items.append(item)
    return items

def fetch_offers(urls):
    out = []
    for u in urls:
        u = u.strip()
        if not u:
            continue
        try:
            out.extend(parse_list(u))
        except Exception as e:
            print("[SCRAPER ERROR]", u, e)
    uniq = {o["url"]: o for o in out}
    return list(uniq.values())
