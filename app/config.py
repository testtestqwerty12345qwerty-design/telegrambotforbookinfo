"""
Loyihaning barcha sozlamalari shu yerdan o'qiladi.
Railway'da bu qiymatlar "Variables" bo'limida o'rnatiladi,
lokal kompyuterda esa .env faylidan o'qiladi.
"""
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Railway PostgreSQL odatda DATABASE_URL beradi, ba'zan "postgres://" prefiksi bilan
# keladi, lekin SQLAlchemy "postgresql://" talab qiladi - shu yerda tuzatamiz.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///local.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Admin Telegram ID lari: "111,222" -> [111, 222]
_admin_ids_raw = os.getenv("ADMIN_IDS", "")
ADMIN_IDS = [int(x.strip()) for x in _admin_ids_raw.split(",") if x.strip().isdigit()]

WEB_ADMIN_USERNAME = os.getenv("WEB_ADMIN_USERNAME", "admin")
WEB_ADMIN_PASSWORD = os.getenv("WEB_ADMIN_PASSWORD", "admin")

PORT = int(os.getenv("PORT", "8000"))
CURRENCY = os.getenv("CURRENCY", "so'm")


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS
