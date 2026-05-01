import logging
import httpx
import config

logger = logging.getLogger(__name__)


async def send_telegram(text: str, parse_mode: str = "HTML") -> bool:
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        logger.warning("Telegram token/chat_id eksik.")
        return False

    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": False,
    }
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Telegram gönderme hatası: {e}")
        return False


async def notify_new_product(keyword: str, product: dict):
    """Yeni Amazon depo ürünü için bildirim gönder."""
    msg = (
        f"🆕 <b>Amazon Depo'da Stok!</b>\n\n"
        f"🔍 Arama: <i>{keyword}</i>\n"
        f"📦 <b>{product['title'][:80]}</b>\n"
        f"💰 {product['price']}\n\n"
        f'<a href="{product["url"]}">🛒 Amazon\'da Gör →</a>'
    )
    await send_telegram(msg)


async def notify_batch(keyword: str, products: list[dict]):
    """
    Birden fazla yeni ürün bulunduysa tek mesajda listele.
    5'ten fazlaysa gruplara böl.
    """
    if not products:
        return

    if len(products) == 1:
        await notify_new_product(keyword, products[0])
        return

    # Çok ürün varsa liste halinde gönder (max 5'li gruplar)
    for i in range(0, len(products), 5):
        chunk = products[i:i+5]
        lines = [f"🆕 <b>Amazon Depo – '{keyword}' ({len(products)} yeni ürün)</b>\n"]
        for p in chunk:
            lines.append(
                f"📦 <a href=\"{p['url']}\">{p['title'][:60]}</a>\n"
                f"    💰 {p['price']}"
            )
        await send_telegram("\n\n".join(lines))
