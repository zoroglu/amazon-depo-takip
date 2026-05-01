import logging
import sys

import config
import database as db
from bot import build_application
from scheduler import start_scheduler

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


def seed_default_keywords():
    """Varsayılan arama terimlerini veritabanına ekle (yoksa)."""
    for kw in config.DEFAULT_KEYWORDS:
        added = db.add_keyword(kw)
        if added:
            logger.info(f"Varsayılan arama eklendi: '{kw}'")


def main():
    if not config.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN ayarlanmamış! .env dosyasını kontrol et.")
        sys.exit(1)

    db.init_db()
    seed_default_keywords()
    logger.info("Veritabanı hazır.")

    app = build_application()
    scheduler = start_scheduler()

    logger.info("Amazon Depo Stok Takipçisi başlatıldı! 🚀")
    logger.info(f"Tarama aralığı: her {config.CHECK_INTERVAL_MINUTES} dakika")

    try:
        app.run_polling(drop_pending_updates=True)
    except KeyboardInterrupt:
        logger.info("Kapatılıyor...")
    finally:
        scheduler.shutdown()


if __name__ == "__main__":
    main()
