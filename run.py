"""
Railway'da BIR XIL servis ichida ham Telegram bot, ham web panelni
birga ishga tushiradi.

MUHIM: python-telegram-bot'ning application.run_polling() metodi signal
handler (Ctrl+C kabi) o'rnatishga harakat qiladi, va bu FAQAT asosiy
thread'da ishlaydi. Shuning uchun botni alohida Python thread'ida unga
to'g'ridan-to'g'ri run_polling() bilan ishga tushirib bo'lmaydi
("set_wakeup_fd only works in main thread" xatosi shundan kelib chiqadi).

Yechim: ikkisini ham BITTA asyncio event loop'da, asosiy thread ichida,
signal handlerlarsiz ishga tushiramiz.

Ishga tushirish: python run.py
"""
import asyncio
import logging

import uvicorn
from telegram.ext import Application

from app.config import PORT
from app.bot import build_application
from app.db import init_db

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def run_bot(application: Application):
    """Botni signal handlersiz ishga tushiradi (asosiy thread band bo'lgani uchun kerak)."""
    await application.initialize()
    await application.start()
    await application.updater.start_polling(allowed_updates=["message", "callback_query"])
    logger.info("Telegram bot polling rejimida ishga tushdi.")


async def run_web():
    """Web panelni (FastAPI/uvicorn) signal handlersiz ishga tushiradi."""
    config = uvicorn.Config("app.web.main:app", host="0.0.0.0", port=PORT, log_level="info")
    server = uvicorn.Server(config)
    server.install_signal_handlers = lambda: None  # asosiy thread'dagi signal handlerga aralashmasin
    logger.info(f"Web panel {PORT} portda ishga tushmoqda...")
    await server.serve()


async def main():
    init_db()
    application = build_application()

    await run_bot(application)
    try:
        await run_web()
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
