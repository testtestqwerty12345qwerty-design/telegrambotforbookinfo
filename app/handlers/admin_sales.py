"""
Admin uchun:
  /sale   -> mahsulot tanlab, sotilgan miqdorni kiritib, sotuvni qayd qilish
  /report -> sotuvlar hisobotini ko'rish (bugun / hafta / oy / hammasi)
"""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from app.config import is_admin, CURRENCY
from app.services import list_products, get_product, record_sale, get_sales_report
from app.handlers.user import format_price

SALE_CHOOSE_PRODUCT, SALE_QUANTITY = range(30, 32)


def admin_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not is_admin(update.effective_user.id):
            await update.message.reply_text("⛔ Bu buyruq faqat adminlar uchun.")
            return ConversationHandler.END
        return await func(update, context)
    return wrapper


# ---------------- SOTUVNI QAYD QILISH ----------------

@admin_only
async def sale_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    products = list_products(only_active=True)
    if not products:
        await update.message.reply_text("Mahsulotlar mavjud emas. Avval /add_product orqali qo'shing.")
        return ConversationHandler.END

    keyboard = [
        [InlineKeyboardButton(f"{p.name} ({format_price(p.price)} {CURRENCY}/{p.unit})", callback_data=f"sale_{p.id}")]
        for p in products
    ]
    await update.message.reply_text(
        "Qaysi mahsulot sotildi?", reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return SALE_CHOOSE_PRODUCT


async def sale_choose_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_id = int(query.data.split("_")[1])
    product = get_product(product_id)
    context.user_data["sale_product_id"] = product_id
    await query.edit_message_text(
        f"*{product.name}* — qancha miqdor sotildi? (masalan: 3)",
        parse_mode="Markdown",
    )
    return SALE_QUANTITY


async def sale_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(",", ".")
    try:
        quantity = float(text)
        if quantity <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❗ Iltimos, musbat raqam kiriting. Masalan: 3")
        return SALE_QUANTITY

    product_id = context.user_data.pop("sale_product_id")
    user = update.effective_user
    sale = record_sale(
        product_id=product_id,
        quantity=quantity,
        admin_id=user.id,
        admin_name=user.first_name,
    )
    product = get_product(product_id)
    await update.message.reply_text(
        f"✅ Sotuv qayd qilindi:\n"
        f"📦 {product.name}\n"
        f"🔢 Miqdor: {quantity} {product.unit}\n"
        f"💰 Jami: {format_price(sale.total_price)} {CURRENCY}",
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Amal bekor qilindi.")
    return ConversationHandler.END


def get_sale_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("sale", sale_start)],
        states={
            SALE_CHOOSE_PRODUCT: [CallbackQueryHandler(sale_choose_product, pattern=r"^sale_\d+$")],
            SALE_QUANTITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, sale_quantity)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )


# ---------------- HISOBOT ----------------

PERIOD_LABELS = {
    "today": "Bugun",
    "week": "So'nggi 7 kun",
    "month": "So'nggi 30 kun",
    "all": "Hammasi",
}


async def report_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ Bu buyruq faqat adminlar uchun.")
        return

    keyboard = [
        [InlineKeyboardButton(label, callback_data=f"report_{key}") for key, label in PERIOD_LABELS.items()]
    ]
    await update.message.reply_text(
        "Qaysi davr uchun hisobot kerak?", reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def report_show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    period = query.data.split("_")[1]

    sales, total_sum, total_qty = get_sales_report(period)

    if not sales:
        await query.edit_message_text(f"📊 {PERIOD_LABELS[period]}: hech qanday sotuv topilmadi.")
        return

    lines = [f"📊 *Hisobot — {PERIOD_LABELS[period]}*\n"]
    # Eng so'nggi 15 tasini ko'rsatamiz, qolganini umumiy summaga qo'shamiz
    for s in sales[:15]:
        date_str = s["created_at"].strftime("%d.%m %H:%M")
        by_whom = f" ({s['sold_by_name']})" if s["sold_by_name"] else ""
        lines.append(
            f"• {date_str} — {s['product_name']} x{s['quantity']:g} = {format_price(s['total_price'])} {CURRENCY}{by_whom}"
        )

    if len(sales) > 15:
        lines.append(f"\n… va yana {len(sales) - 15} ta sotuv")

    lines.append(f"\n💰 *Jami summa:* {format_price(total_sum)} {CURRENCY}")
    lines.append(f"🔢 *Jami dona/miqdor:* {total_qty:g}")
    lines.append(f"🧾 *Sotuvlar soni:* {len(sales)}")

    await query.edit_message_text("\n".join(lines), parse_mode="Markdown")


def get_report_handlers():
    return [
        CommandHandler("report", report_start),
        CallbackQueryHandler(report_show, pattern=r"^report_\w+$"),
    ]
