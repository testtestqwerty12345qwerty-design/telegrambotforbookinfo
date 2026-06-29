"""
Admin uchun mahsulot boshqaruvi: qo'shish, narxini o'zgartirish, o'chirish.
Har biri bosqichma-bosqich savol-javob (ConversationHandler) orqali ishlaydi.
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from app.config import is_admin, CURRENCY
from app.services import create_product, list_products, update_product, delete_product, get_product
from app.handlers.user import format_price

# ConversationHandler bosqichlari
ADD_NAME, ADD_PRICE, ADD_UNIT = range(3)
EDIT_CHOOSE, EDIT_PRICE = range(10, 12)
DELETE_CHOOSE = 20


def admin_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("⛔ Bu buyruq faqat adminlar uchun.")
            return ConversationHandler.END
        return await func(update, context)
    return wrapper


# ---------------- MAHSULOT QO'SHISH ----------------

@admin_only
async def add_product_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Yangi mahsulot nomini kiriting:")
    return ADD_NAME


async def add_product_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["new_product_name"] = update.message.text.strip()
    await update.message.reply_text("Narxini kiriting (faqat raqam, masalan: 25000):")
    return ADD_PRICE


async def add_product_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "")
    if not text.replace(".", "", 1).isdigit():
        await update.message.reply_text("❗ Iltimos, faqat raqam kiriting. Masalan: 25000")
        return ADD_PRICE
    context.user_data["new_product_price"] = float(text)
    await update.message.reply_text("O'lchov birligini kiriting (masalan: dona, kg, litr):")
    return ADD_UNIT


async def add_product_unit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    unit = update.message.text.strip()
    name = context.user_data.pop("new_product_name")
    price = context.user_data.pop("new_product_price")
    product = create_product(name=name, price=price, unit=unit)
    await update.message.reply_text(
        f"✅ Mahsulot qo'shildi:\n*{product.name}* — {format_price(product.price)} {CURRENCY} / {product.unit}",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


# ---------------- MAHSULOT NARXINI TAHRIRLASH ----------------

@admin_only
async def edit_product_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    products = list_products(only_active=True)
    if not products:
        await update.message.reply_text("Mahsulotlar mavjud emas.")
        return ConversationHandler.END

    keyboard = [
        [InlineKeyboardButton(f"{p.name} — {format_price(p.price)} {CURRENCY}", callback_data=f"edit_{p.id}")]
        for p in products
    ]
    await update.message.reply_text(
        "Qaysi mahsulotni tahrirlamoqchisiz?", reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return EDIT_CHOOSE


async def edit_product_choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_id = int(query.data.split("_")[1])
    context.user_data["edit_product_id"] = product_id
    product = get_product(product_id)
    await query.edit_message_text(
        f"*{product.name}* uchun yangi narxni kiriting (hozirgi: {format_price(product.price)} {CURRENCY}):",
        parse_mode="Markdown",
    )
    return EDIT_PRICE


async def edit_product_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "")
    if not text.replace(".", "", 1).isdigit():
        await update.message.reply_text("❗ Iltimos, faqat raqam kiriting.")
        return EDIT_PRICE
    product_id = context.user_data.pop("edit_product_id")
    product = update_product(product_id, price=float(text))
    await update.message.reply_text(
        f"✅ Yangilandi: *{product.name}* — {format_price(product.price)} {CURRENCY}",
        parse_mode="Markdown",
    )
    return ConversationHandler.END


# ---------------- MAHSULOTNI O'CHIRISH ----------------

@admin_only
async def delete_product_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    products = list_products(only_active=True)
    if not products:
        await update.message.reply_text("Mahsulotlar mavjud emas.")
        return ConversationHandler.END

    keyboard = [
        [InlineKeyboardButton(p.name, callback_data=f"del_{p.id}")] for p in products
    ]
    await update.message.reply_text(
        "Qaysi mahsulotni o'chirmoqchisiz?", reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return DELETE_CHOOSE


async def delete_product_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_id = int(query.data.split("_")[1])
    product = delete_product(product_id)
    await query.edit_message_text(f"🗑 *{product.name}* o'chirildi.", parse_mode="Markdown")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Amal bekor qilindi.")
    return ConversationHandler.END


def get_add_product_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("add_product", add_product_start)],
        states={
            ADD_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_product_name)],
            ADD_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_product_price)],
            ADD_UNIT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_product_unit)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )


def get_edit_product_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("edit_product", edit_product_start)],
        states={
            EDIT_CHOOSE: [CallbackQueryHandler(edit_product_choose, pattern=r"^edit_\d+$")],
            EDIT_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, edit_product_price)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )


def get_delete_product_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("delete_product", delete_product_start)],
        states={
            DELETE_CHOOSE: [CallbackQueryHandler(delete_product_confirm, pattern=r"^del_\d+$")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
