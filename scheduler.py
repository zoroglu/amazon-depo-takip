import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler

import config
import database as db
from scraper import search_amazon_depot
from notifier import notify_batch, send_telegram

logger = logging.getLogger(__name__)


async def scan_all_keywords():
    """Tüm arama terimlerini tara, yeni Amazon depo ürünlerini bildir."""
    keywords = db.get_keywords()
    if not keywords:
        logger.info("Takipte arama terimi yok.")
        return

    logger.info(f"{len(keywords)} arama terimi taranıyor...")
    total_new = 0

    for kw in keywords:
        keyword = kw["keyword"]
        kid = kw["id"]

        logger.info(f"Tarıyorum: '{keyword}'")
        products = search_amazon_depot(keyword)

        new_products = []
        for p in products:
            if not db.is_notified(p["asin"]):
                new_products.append(p)
                db.mark_notified(p["asin"], kid, p["title"], p["price"], p["url"])

        if new_products:
            logger.info(f"'{keyword}': {len(new_products)} yeni ürün bulundu!")
            await notify_batch(keyword, new_products)
            total_new += len(new_products)
        else:
            logger.info(f"'{keyword}': Yeni ürün yok.")

    if total_new > 0:
        logger.info(f"Tarama tamamlandı. Toplam {total_new} yeni ürün bildirildi.")
    else:
        logger.info("Tarama tamamlandı. Yeni ürün bulunamadı.")


def start_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="Europe/Istanbul")
    scheduler.add_job(
        scan_all_keywords,
        trigger="interval",
        minutes=config.CHECK_INTERVAL_MINUTES,
        id="amazon_scan",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(f"Zamanlayıcı başlatıldı — her {config.CHECK_INTERVAL_MINUTES} dakikada tarama yapılacak.")
    return scheduler
