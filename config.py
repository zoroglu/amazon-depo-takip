import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "")

# Kaç dakikada bir Amazon taransın?
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "10"))

# Varsayılan arama terimleri (bot ilk çalıştığında otomatik eklenir)
DEFAULT_KEYWORDS = [
    "mouse",
    "DJI drone",
    "laptop",
    "Stanley termos",
    "dalış maskesi",
]
