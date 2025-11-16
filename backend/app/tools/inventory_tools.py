"""Inventory-related database query tools"""

from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from loguru import logger


def get_inventory_count(db: Session, product_name: str) -> str:
    """
    Get inventory count for a specific product by name (Persian or English).

    This tool searches for a product by name and returns the available quantity.
    Supports both Persian and English product names.

    Args:
        product_name: Name of the product (e.g., "کوکاکولا" or "Coca-Cola")

    Returns:
        String describing the inventory count
    """
    try:
        result = db.execute(
            text("""
                SELECT p.name_fa, p.name_en, i.quantity, i.location
                FROM products p
                JOIN inventory i ON p.id = i.product_id
                WHERE LOWER(p.name_fa) LIKE LOWER(:name)
                   OR LOWER(p.name_en) LIKE LOWER(:name)
            """),
            {"name": f"%{product_name}%"}
        ).fetchone()

        if result:
            name_fa, name_en, quantity, location = result
            return (
                f"محصول: {name_fa} ({name_en})\n"
                f"تعداد موجودی: {quantity} عدد\n"
                f"محل انبار: {location}"
            )
        else:
            return f"محصول '{product_name}' در سیستم یافت نشد."

    except Exception as e:
        logger.error(f"Error in get_inventory_count: {e}")
        return f"خطا در دریافت اطلاعات موجودی: {str(e)}"


def get_low_stock_products(db: Session, threshold: int = 10) -> str:
    """
    Get list of products with stock below a certain threshold.

    Args:
        threshold: Minimum quantity threshold (default: 10)

    Returns:
        String with list of low-stock products
    """
    try:
        results = db.execute(
            text("""
                SELECT p.name_fa, p.name_en, i.quantity, i.location
                FROM products p
                JOIN inventory i ON p.id = i.product_id
                WHERE i.quantity < :threshold
                ORDER BY i.quantity ASC
            """),
            {"threshold": threshold}
        ).fetchall()

        if results:
            products_list = []
            for name_fa, name_en, quantity, location in results:
                products_list.append(
                    f"• {name_fa} ({name_en}): {quantity} عدد در {location}"
                )

            return (
                f"محصولات با موجودی کمتر از {threshold}:\n" +
                "\n".join(products_list)
            )
        else:
            return f"هیچ محصولی با موجودی کمتر از {threshold} یافت نشد."

    except Exception as e:
        logger.error(f"Error in get_low_stock_products: {e}")
        return f"خطا در دریافت اطلاعات: {str(e)}"


def get_total_inventory_value(db: Session) -> str:
    """
    Calculate total inventory value across all products.

    Returns:
        String with total inventory value and breakdown
    """
    try:
        results = db.execute(
            text("""
                SELECT
                    p.name_fa,
                    p.name_en,
                    i.quantity,
                    p.price,
                    (i.quantity * p.price) as total_value
                FROM products p
                JOIN inventory i ON p.id = i.product_id
                ORDER BY total_value DESC
            """)
        ).fetchall()

        if results:
            total_value = sum(row[4] for row in results)
            breakdown = []

            for name_fa, name_en, quantity, price, value in results[:5]:  # Top 5
                breakdown.append(
                    f"• {name_fa}: {quantity} × ${price:.2f} = ${value:.2f}"
                )

            return (
                f"ارزش کل موجودی: ${total_value:.2f}\n\n"
                f"پرارزش‌ترین محصولات:\n" +
                "\n".join(breakdown)
            )
        else:
            return "هیچ موجودی یافت نشد."

    except Exception as e:
        logger.error(f"Error in get_total_inventory_value: {e}")
        return f"خطا در محاسبه ارزش موجودی: {str(e)}"


def check_product_availability(db: Session, product_name: str, required_quantity: int) -> str:
    """
    Check if a product is available in the required quantity.

    Args:
        product_name: Name of the product
        required_quantity: Required quantity to check

    Returns:
        String indicating availability status
    """
    try:
        result = db.execute(
            text("""
                SELECT p.name_fa, p.name_en, i.quantity, i.location
                FROM products p
                JOIN inventory i ON p.id = i.product_id
                WHERE LOWER(p.name_fa) LIKE LOWER(:name)
                   OR LOWER(p.name_en) LIKE LOWER(:name)
            """),
            {"name": f"%{product_name}%"}
        ).fetchone()

        if result:
            name_fa, name_en, available_qty, location = result

            if available_qty >= required_quantity:
                return (
                    f"✅ {name_fa} ({name_en})\n"
                    f"تعداد درخواستی: {required_quantity}\n"
                    f"موجودی فعلی: {available_qty}\n"
                    f"وضعیت: موجود است"
                )
            else:
                shortage = required_quantity - available_qty
                return (
                    f"❌ {name_fa} ({name_en})\n"
                    f"تعداد درخواستی: {required_quantity}\n"
                    f"موجودی فعلی: {available_qty}\n"
                    f"کمبود: {shortage} عدد"
                )
        else:
            return f"محصول '{product_name}' در سیستم یافت نشد."

    except Exception as e:
        logger.error(f"Error in check_product_availability: {e}")
        return f"خطا در بررسی موجودی: {str(e)}"
