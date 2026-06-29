"""
Oddiy foydalanuvchilar (xaridorlar) uchun komandalar.
Ular faqat mahsulot va narxlar ro'yxatini ko'ra oladi.
"""
from telegram import Update
from telegram.ext import ContextTypes

from app.config import CURRENCY, is_admin
from app.services import list_products


def format_price(price: float) -> str:
    """1500000 -> '1 500 000' qilib chiroyli formatlaydi."""
    return f"{price:,.0f}".replace(",", " ")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"Salom, {user.first_name}! 👋\n\n"
        "Bu bot orqali mahsulotlar va ularning narxlari bilan tanishishingiz mumkin.\n\n"
        "📦 /products — mahsulotlar va narxlar ro'yxati\n"
    )
    if is_admin(user.id):
        text += (
            "\n— ADMIN buyruqlari —\n"
            "➕ /add_product — yangi mahsulot qo'shish\n"
            "✏️ /edit_product — mahsulot narxini o'zgartirish\n"
            "🗑 /delete_product — mahsulotni o'chirish\n"
            "🧾 /sale — sotuvni qayd qilish\n"
            "📊 /report — sotuvlar hisoboti\n"
        )
    await update.message.reply_text(text)


async def show_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    products = list_products(only_active=True)
    if not products:
        await update.message.reply_text("Hozircha mahsulotlar mavjud emas.")
        return

    lines = ["📦 *Mahsulotlar va narxlar:*\n"]
    for p in products:
        lines.append(f"• {p.name} — *{format_price(p.price)} {CURRENCY}* / {p.unit}")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
