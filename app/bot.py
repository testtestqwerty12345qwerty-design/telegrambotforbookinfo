"""
Telegram botning kirish nuqtasi.
Ishga tushirish: python -m app.bot
"""
import logging

from telegram.ext import Application, CommandHandler

from app.config import BOT_TOKEN
from app.db import init_db
from app.handlers.user import start, show_products
from app.handlers.admin_products import (
    get_add_product_handler,
    get_edit_product_handler,
    get_delete_product_handler,
)
from app.handlers.admin_sales import get_sale_handler, get_report_handlers

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def build_application() -> Application:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN topilmadi! .env faylida yoki Railway Variables'da BOT_TOKEN ni o'rnating.")

    application = Application.builder().token(BOT_TOKEN).build()

    # Oddiy foydalanuvchi komandalari
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("products", show_products))

    # Admin: mahsulot boshqaruvi (conversation handlerlar)
    application.add_handler(get_add_product_handler())
    application.add_handler(get_edit_product_handler())
    application.add_handler(get_delete_product_handler())

    # Admin: sotuv qayd qilish va hisobot
    application.add_handler(get_sale_handler())
    for handler in get_report_handlers():
        application.add_handler(handler)

    return application


def main():
    init_db()
    application = build_application()
    logger.info("Bot ishga tushdi (polling rejimida)...")
    application.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
