"""
Mahsulot va sotuv bilan bog'liq barcha DB amallari shu yerda jamlangan.
Bot ham, web panel ham shu funksiyalarni chaqiradi - shunda mantiq bir joyda,
ikki marta yozilmaydi.
"""
from datetime import datetime, timedelta
from sqlalchemy import func

from app.db import get_session, Product, Sale


# ---------- MAHSULOTLAR ----------

def list_products(only_active: bool = True):
    session = get_session()
    try:
        q = session.query(Product)
        if only_active:
            q = q.filter(Product.is_active == True)
        return q.order_by(Product.name).all()
    finally:
        session.close()


def get_product(product_id: int):
    session = get_session()
    try:
        return session.query(Product).filter(Product.id == product_id).first()
    finally:
        session.close()


def create_product(name: str, price: float, unit: str = "dona", description: str = None):
    session = get_session()
    try:
        product = Product(name=name, price=price, unit=unit, description=description)
        session.add(product)
        session.commit()
        session.refresh(product)
        return product
    finally:
        session.close()


def update_product(product_id: int, **fields):
    session = get_session()
    try:
        product = session.query(Product).filter(Product.id == product_id).first()
        if not product:
            return None
        for key, value in fields.items():
            if value is not None and hasattr(product, key):
                setattr(product, key, value)
        product.updated_at = datetime.utcnow()
        session.commit()
        session.refresh(product)
        return product
    finally:
        session.close()


def delete_product(product_id: int):
    """Mahsulotni butunlay o'chirmaymiz (eski sotuvlar bog'liq), shunchaki nofaol qilamiz."""
    return update_product(product_id, is_active=False)


# ---------- SOTUVLAR ----------

def record_sale(product_id: int, quantity: float, admin_id: int = None, admin_name: str = None, note: str = None):
    session = get_session()
    try:
        product = session.query(Product).filter(Product.id == product_id).first()
        if not product:
            return None
        total = product.price * quantity
        sale = Sale(
            product_id=product_id,
            quantity=quantity,
            total_price=total,
            sold_by_admin_id=admin_id,
            sold_by_name=admin_name,
            note=note,
        )
        session.add(sale)
        session.commit()
        session.refresh(sale)
        return sale
    finally:
        session.close()


def get_sales_report(period: str = "today"):
    """
    period: 'today' | 'week' | 'month' | 'all'
    Qaytaradi: (sales_list, jami_summa, jami_dona)
    """
    session = get_session()
    try:
        q = session.query(Sale)
        now = datetime.utcnow()

        if period == "today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            q = q.filter(Sale.created_at >= start)
        elif period == "week":
            start = now - timedelta(days=7)
            q = q.filter(Sale.created_at >= start)
        elif period == "month":
            start = now - timedelta(days=30)
            q = q.filter(Sale.created_at >= start)
        # 'all' -> filtersiz

        sales = q.order_by(Sale.created_at.desc()).all()
        total_sum = sum(s.total_price for s in sales)
        total_qty = sum(s.quantity for s in sales)

        # Har bir sotuv uchun mahsulot nomini ham olib kelamiz
        result = []
        for s in sales:
            product = session.query(Product).filter(Product.id == s.product_id).first()
            result.append({
                "id": s.id,
                "product_name": product.name if product else "O'chirilgan mahsulot",
                "quantity": s.quantity,
                "total_price": s.total_price,
                "sold_by_name": s.sold_by_name,
                "note": s.note,
                "created_at": s.created_at,
            })
        return result, total_sum, total_qty
    finally:
        session.close()


def get_top_products(period: str = "month", limit: int = 5):
    """Eng ko'p sotilgan mahsulotlar ro'yxati (web dashboard uchun)."""
    session = get_session()
    try:
        now = datetime.utcnow()
        q = session.query(
            Product.name,
            func.sum(Sale.quantity).label("total_qty"),
            func.sum(Sale.total_price).label("total_sum"),
        ).join(Sale, Sale.product_id == Product.id)

        if period == "month":
            start = now - timedelta(days=30)
            q = q.filter(Sale.created_at >= start)
        elif period == "week":
            start = now - timedelta(days=7)
            q = q.filter(Sale.created_at >= start)

        q = q.group_by(Product.name).order_by(func.sum(Sale.total_price).desc()).limit(limit)
        return q.all()
    finally:
        session.close()
