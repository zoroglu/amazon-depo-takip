"""
Amazon Türkiye - Amazon Depo satıcısı stok takipçisi.
Satıcı: Amazon Depo — https://www.amazon.com.tr/b?node=44219324031
"""

import re
import time
import random
import logging
import urllib.parse

import requests
from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)

# Geniş User-Agent havuzu — her istekte farklısı seçilir
UA_POOL = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_3) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.4 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1",
]

ACCEPT_LANGS = [
    "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "tr-TR,tr;q=0.9,en;q=0.8",
    "tr,en-US;q=0.9,en;q=0.8",
]

BASE_URL = "https://www.amazon.com.tr"
AMAZON_DEPO_NODE = "44219324031"
SEARCH_URL = BASE_URL + "/s"

# Aynı session içinde cookie'leri taşı — daha gerçek tarayıcı gibi görünür
_session = requests.Session()


def _get_headers() -> dict:
    """Her istekte farklı, rastgele header kombinasyonu döndür."""
    return {
        "User-Agent": random.choice(UA_POOL),
        "Accept-Language": random.choice(ACCEPT_LANGS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Cache-Control": "max-age=0",
    }


def _smart_delay(base: float = 4.0):
    """
    Rastgele gecikme — Amazon bot tespitini zorlaştırır.
    Ara sıra daha uzun bekleme ekler (gerçek kullanıcı davranışı).
    """
    delay = base + random.uniform(0, 3.0)
    # %15 ihtimalle ekstra uzun bekle
    if random.random() < 0.15:
        delay += random.uniform(5.0, 10.0)
    time.sleep(delay)


def _parse_price(card: Tag) -> str:
    price_whole = card.find("span", class_="a-price-whole")
    if price_whole:
        fraction = card.find("span", class_="a-price-fraction")
        frac = fraction.get_text(strip=True) if fraction else "00"
        return f"{price_whole.get_text(strip=True)},{frac} ₺"
    return "Fiyat yok"


def _parse_card(card: Tag) -> dict | None:
    asin = card.get("data-asin", "")
    if not asin or len(asin) != 10:
        return None

    title_el = (
        card.find("span", class_="a-text-normal") or
        card.find("h2")
    )
    if not title_el:
        return None
    title = title_el.get_text(strip=True)
    if not title:
        return None

    # Stokta yok kontrolü
    if re.search(r"stokta yok|tükendi|satışa sunulmuyor", card.get_text(), re.I):
        return None

    link = card.find("a", class_="a-link-normal", href=re.compile(r"/dp/"))
    if not link:
        return None
    href = link["href"]
    product_url = BASE_URL + href if href.startswith("/") else href
    product_url = re.sub(r"\?.*|/ref=.*", "", product_url)

    return {
        "asin": asin,
        "title": title,
        "price": _parse_price(card),
        "url": product_url,
    }


def search_amazon_depot(keyword: str, max_pages: int = 2) -> list[dict]:
    """
    Amazon Depo satıcısında keyword ile arama yapar.
    me= parametresi ile sadece Amazon Depo ürünleri listelenir.
    """
    results = []
    seen_asins: set[str] = set()

    for page in range(1, max_pages + 1):
        params = {
            "k": keyword,
            "me": AMAZON_DEPO_NODE,
            "page": page,
        }
        url = SEARCH_URL + "?" + urllib.parse.urlencode(params)

        logger.info(f"Taranıyor: '{keyword}' sayfa {page}")
        _smart_delay(4.0)

        try:
            resp = _session.get(url, headers=_get_headers(), timeout=20)
            resp.raise_for_status()
        except requests.RequestException as e:
            logger.error(f"İstek hatası ({keyword} s.{page}): {e}")
            break

        if re.search(r"robot|captcha", resp.text, re.I):
            logger.warning(f"Amazon bot engeli: '{keyword}' — bu taramayı atlıyorum.")
            break

        soup = BeautifulSoup(resp.content, "html.parser")
        cards = soup.find_all("div", {"data-component-type": "s-search-result"})

        if not cards:
            logger.info(f"'{keyword}' s.{page}: sonuç yok.")
            break

        for card in cards:
            if card.find("span", string=re.compile(r"sponsorlu|sponsored", re.I)):
                continue
            product = _parse_card(card)
            if product and product["asin"] not in seen_asins:
                seen_asins.add(product["asin"])
                results.append(product)

        logger.info(f"'{keyword}' s.{page}: {len(cards)} kart → {len(results)} ürün")

    return results
