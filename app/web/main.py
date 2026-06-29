"""
Admin uchun web panel (brauzer orqali boshqarish).
Bot bilan bir xil PostgreSQL bazasidan foydalanadi (app/services.py orqali).

Lokal test: uvicorn app.web.main:app --reload --port 8000
Railway'da: shu fayl asosiy ilova sifatida ishga tushadi (Procfile orqali).
"""
import secrets
from datetime import datetime

from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import WEB_ADMIN_USERNAME, WEB_ADMIN_PASSWORD, CURRENCY
from app.db import init_db
from app.services import (
    list_products, create_product, update_product, delete_product, get_product,
    record_sale, get_sales_report, get_top_products,
)

app = FastAPI(title="Do'kon admin paneli")

templates = Jinja2Templates(directory="app/web/templates")
app.mount("/static", StaticFiles(directory="app/web/static"), name="static")

security = HTTPBasic()

init_db()


def check_auth(credentials: HTTPBasicCredentials = Depends(security)):
    """Brauzerning standart Basic Auth oynasi orqali login/parol so'raydi."""
    correct_username = secrets.compare_digest(credentials.username, WEB_ADMIN_USERNAME)
    correct_password = secrets.compare_digest(credentials.password, WEB_ADMIN_PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login yoki parol noto'g'ri",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


def format_price(price: float) -> str:
    return f"{price:,.0f}".replace(",", " ")


templates.env.filters["price"] = format_price


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, period: str = "today", user: str = Depends(check_auth)):
    sales, total_sum, total_qty = get_sales_report(period)
    top_products = get_top_products(period="month", limit=5)
    products = list_products(only_active=True)
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "active": "dashboard",
        "currency": CURRENCY,
        "sales": sales[:20],
        "total_sum": total_sum,
        "total_qty": total_qty,
        "sales_count": len(sales),
        "top_products": top_products,
        "products_count": len(products),
        "period": period,
    })


@app.get("/products", response_class=HTMLResponse)
async def products_page(request: Request, user: str = Depends(check_auth)):
    products = list_products(only_active=True)
    return templates.TemplateResponse("products.html", {
        "request": request,
        "active": "products",
        "currency": CURRENCY,
        "products": products,
    })


@app.post("/products/create")
async def products_create(
    name: str = Form(...),
    price: float = Form(...),
    unit: str = Form("dona"),
    description: str = Form(""),
    user: str = Depends(check_auth),
):
    create_product(name=name, price=price, unit=unit, description=description or None)
    return RedirectResponse(url="/products", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/products/{product_id}/update")
async def products_update(
    product_id: int,
    name: str = Form(...),
    price: float = Form(...),
    unit: str = Form("dona"),
    description: str = Form(""),
    user: str = Depends(check_auth),
):
    update_product(product_id, name=name, price=price, unit=unit, description=description or None)
    return RedirectResponse(url="/products", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/products/{product_id}/delete")
async def products_delete(product_id: int, user: str = Depends(check_auth)):
    delete_product(product_id)
    return RedirectResponse(url="/products", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/sales", response_class=HTMLResponse)
async def sales_page(request: Request, period: str = "today", user: str = Depends(check_auth)):
    products = list_products(only_active=True)
    sales, total_sum, total_qty = get_sales_report(period)
    return templates.TemplateResponse("sales.html", {
        "request": request,
        "active": "sales",
        "currency": CURRENCY,
        "products": products,
        "sales": sales,
        "total_sum": total_sum,
        "total_qty": total_qty,
        "period": period,
    })


@app.post("/sales/create")
async def sales_create(
    product_id: int = Form(...),
    quantity: float = Form(...),
    note: str = Form(""),
    user: str = Depends(check_auth),
):
    record_sale(product_id=product_id, quantity=quantity, admin_name=f"Web ({user})", note=note or None)
    return RedirectResponse(url="/sales", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/health")
async def health():
    """Railway health check uchun - autentifikatsiyasiz ochiq endpoint."""
    return {"status": "ok", "time": datetime.utcnow().isoformat()}
