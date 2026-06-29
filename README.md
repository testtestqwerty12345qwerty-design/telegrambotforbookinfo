# 🛒 Do'kon Telegram bot + Web admin panel

Oddiy foydalanuvchilar Telegram bot orqali mahsulot va narxlarni ko'radi.
Adminlar bot orqali HAM, brauzerdagi web panel orqali HAM mahsulot qo'shadi,
narxni o'zgartiradi, sotuvni qayd qiladi va hisobotni ko'radi. Ikkisi bitta
PostgreSQL bazasidan foydalanadi, shuning uchun ma'lumotlar har doim sinxron.

## Loyiha tuzilishi

```
telegram-shop-bot/
├── app/
│   ├── config.py              # barcha sozlamalar (.env'dan o'qiydi)
│   ├── db.py                   # SQLAlchemy modellari (Product, Sale)
│   ├── services.py             # DB bilan ishlash funksiyalari (bot va web ikkisi ham shu yerdan foydalanadi)
│   ├── bot.py                  # Telegram bot kirish nuqtasi
│   ├── handlers/
│   │   ├── user.py             # oddiy foydalanuvchi: /start, /products
│   │   ├── admin_products.py   # admin: /add_product, /edit_product, /delete_product
│   │   └── admin_sales.py      # admin: /sale, /report
│   └── web/
│       ├── main.py             # FastAPI web panel
│       ├── templates/          # HTML sahifalar
│       └── static/style.css    # dizayn
├── run.py                      # bot + web panelni BIRGA ishga tushiradi (Railway shuni ishlatadi)
├── requirements.txt
├── Procfile
├── railway.toml
└── .env.example
```

## 1-qadam: Telegram bot yaratish

1. Telegram'da [@BotFather](https://t.me/BotFather) ga yozing
2. `/newbot` buyrug'ini yuboring, bot uchun nom va username tanlang
3. Sizga beriladigan **tokenni** saqlab qo'ying (masalan: `123456:AAxxxxx...`)

## 2-qadam: O'zingizning Telegram ID'ingizni bilish

1. [@userinfobot](https://t.me/userinfobot) ga `/start` yozing
2. U sizga ID raqamingizni qaytaradi (masalan: `123456789`)
3. Agar bir nechta admin bo'lsa, har birining ID'sini yig'ib oling

## 3-qadam: Railway'da loyiha yaratish

1. [railway.app](https://railway.app) ga kiring, **New Project** tugmasini bosing
2. **Deploy from GitHub repo** ni tanlang (avval bu kodni GitHub'ga yuklab qo'ying) —
   yoki Railway CLI orqali `railway up` qilib to'g'ridan-to'g'ri shu papkadan yuklashingiz mumkin
3. Railway loyihangizga **PostgreSQL** qo'shing: **+ New** → **Database** → **Add PostgreSQL**
   - Railway avtomatik `DATABASE_URL` o'zgaruvchisini yaratadi va uni servisingizga ulaydi

## 4-qadam: Muhit o'zgaruvchilarini (Variables) o'rnatish

Railway loyihangizning **Variables** bo'limiga kiring va quyidagilarni qo'shing:

| Nomi | Qiymati | Izoh |
|---|---|---|
| `BOT_TOKEN` | `123456:AAxxxxx...` | BotFather bergan token |
| `ADMIN_IDS` | `111111111,222222222` | Barcha adminlarning Telegram ID'lari, vergul bilan |
| `WEB_ADMIN_USERNAME` | `admin` | Web panelga kirish login |
| `WEB_ADMIN_PASSWORD` | `kuchli_parol_123` | Web panelga kirish parol — buni o'zgartirib qo'ying! |
| `CURRENCY` | `so'm` | Hisobotlarda ko'rsatiladigan pul birligi |

> ⚠️ `DATABASE_URL` ni qo'lda kiritmang — Railway PostgreSQL qo'shilgandagi
> avtomatik o'zgaruvchini ishlatadi. Agar Railway uni avtomatik ulamasa,
> PostgreSQL servisidan `DATABASE_URL` qiymatini ko'chirib, bot servisining
> Variables bo'limiga qo'lda qo'shing.

`PORT` o'zgaruvchisini Railway o'zi avtomatik beradi, qo'lda kiritmang.

## 5-qadam: Deploy

Railway avtomatik ravishda:
1. `requirements.txt` dan kutubxonalarni o'rnatadi
2. `railway.toml` dagi `startCommand` (`python run.py`) orqali ishga tushiradi
3. `run.py` ikkalasini ham — botni alohida thread'da, web panelni asosiy portda — ishga tushiradi

Deploy tugagach, Railway sizga ommaviy URL beradi (masalan `https://your-app.up.railway.app`).
Shu URL orqali brauzerdan web panelga kira olasiz (login/parol so'raladi).

## 6-qadam: Test qilish

**Bot:**
- Telegram'da botingizga `/start` yozing
- `/products` — mahsulotlar ro'yxati ko'rinishi kerak (boshida bo'sh bo'ladi)
- Admin bo'lsangiz: `/add_product` orqali birinchi mahsulotni qo'shing
- `/sale` orqali sotuvni qayd qiling, `/report` orqali hisobotni ko'ring

**Web panel:**
- `https://your-app.up.railway.app` ni ochib, login/parolni kiriting
- "Mahsulotlar" bo'limidan mahsulot qo'shing/tahrirlang
- "Sotuvlar" bo'limidan sotuvni qayd qiling, hisobotni ko'ring
- Bot va web panel bitta bazadan foydalanadi — biridagi o'zgarish ikkinchisida darrov ko'rinadi

## Lokal kompyuterda sinash (ixtiyoriy)

```bash
cd telegram-shop-bot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# .env faylini ochib, BOT_TOKEN va boshqa qiymatlarni to'ldiring
# DATABASE_URL ni bo'sh qoldirsangiz, lokal SQLite fayl ishlatiladi

python run.py
```

Web panel: http://localhost:8000
Bot: Telegram'da ishlay boshlaydi (polling rejimida)

## Qo'shimcha imkoniyatlar (keyinchalik qo'shish mumkin bo'lganlar)

- Mahsulotga rasm qo'shish
- Excel/PDF formatda hisobot eksport qilish
- Kategoriyalar bo'yicha mahsulotlarni guruhlash
- Har bir admin uchun alohida statistika
- Telegram orqali bildirishnoma (kunlik avtomatik hisobot yuborish)

Agar shulardan birortasi kerak bo'lsa, ayting — qo'shib beraman.
