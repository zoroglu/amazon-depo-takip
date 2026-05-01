"""
Amazon Türkiye - Amazon Depo satıcısı stok takipçisi.
Satıcı adı: "Amazon Depo"
Satıcı sayfası: https://www.amazon.com.tr/b?node=44219324031
"""

import re
import time
import random
import logging
import urllib.parse

import requests
from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)

HEADERS_LIST = [
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/123.0.0.0 Safari/537.36",
        "Accept-Language": "tr-TR,tr;q=0.9",
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        "Connection": "keep-alive",
    },
]

BASE_URL = "https://www.amazon.com.tr"

# Amazon Depo satıcı node ID'si
# Kaynak: https://www.amazon.com.tr/b?node=44219324031
AMAZON_DEPO_NODE = "44219324031"

# Arama URL'si — me= parametresi satıcıyı filtreler
# Örnek: https://www.amazon.com.tr/s?k=mouse&me=44219324031
SEARCH_URL = BASE_URL + "/s"


def _parse_price(card: Tag) -> str:
    price_whole = card.find("span", class_="a-price-whole")
    if price_whole:
        fraction = card.find("span", class_="a-price-fraction")
        frac = fraction.get_text(strip=True) if fraction else "00"
        return f"{price_whole.get_text(strip=True)},{frac} ₺"
    return "Fiyat yok"


def _parse_card(card: Tag) -> dict | None:
    # ASIN
    asin = card.get("data-asin", "")
    if not asin or len(asin) != 10:
        return None

    # Başlık
    title_el = (
        card.find("span", class_="a-text-normal") or
        card.find("h2")
    )
    if not title_el:
        return None
    title = title_el.get_text(strip=True)
    if not title:
        return None

    # Stokta yok mu?
    if re.search(r"stokta yok|tükendi|satışa sunulmuyor", card.get_text(), re.I):
        return None

    # Ürün URL'si
    link = card.find("a", class_="a-link-normal", href=re.compile(r"/dp/"))
    if not link:
        return None
    href = link["href"]
    product_url = BASE_URL + href if href.startswith("/") else href
    # Temiz URL
    product_url = re.sub(r"\?.*|/ref=.*", "", product_url)

    return {
        "asin": asin,
        "title": title,
        "price": _parse_price(card),
        "url": product_url,
    }


def search_amazon_depot(keyword: str, max_pages: int = 2) -> list[dict]:
    """
    Amazon Depo satıcısının ürünleri arasında keyword ile arama yapar.
    me= parametresi ile sadece Amazon Depo satıcısının ürünleri listelenir.
    """
    results = []
    seen_asins: set[str] = set()

    for page in range(1, max_pages + 1):
        params = {
            "k": keyword,
            "me": AMAZON_DEPO_NODE,  # Amazon Depo satıcı filtresi
            "page": page,
        }
        url = SEARCH_URL + "?" + urllib.parse.urlencode(params)
        headers = random.choice(HEADERS_LIST)

        logger.info(f"Taranıyor: {url}")
        time.sleep(random.uniform(3.0, 6.0))

        try:
            resp = requests.get(url, headers=headers, timeout=20)
            resp.raise_for_status()
        except requests.RequestException as e:
            logger.error(f"İstek hatası ({keyword} sayfa {page}): {e}")
            break

        if re.search(r"robot|captcha", resp.text, re.I):
            logger.warning(f"Amazon bot engeli algılandı: {keyword}")
            break

        soup = BeautifulSoup(resp.content, "html.parser")
        cards = soup.find_all("div", {"data-component-type": "s-search-result"})

        if not cards:
            logger.info(f"'{keyword}' sayfa {page}: sonuç yok.")
            break

        for card in cards:
            # Sponsorlu ürünleri atla
            if card.find("span", string=re.compile(r"sponsorlu|sponsored", re.I)):
                continue

            product = _parse_card(card)
            if product and product["asin"] not in seen_asins:
                seen_asins.add(product["asin"])
                results.append(product)

        logger.info(f"'{keyword}' sayfa {page}: {len(cards)} kart, {len(results)} ürün")

    return results
