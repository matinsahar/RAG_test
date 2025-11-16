"""Product-related database query tools"""

from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from loguru import logger


def get_product_info(db: Session, product_name: str) -> str:
    """
    Get detailed information about a product.

    Retrieves product details including name, SKU, category, price, and description.
    Supports both Persian and English product names.

    Args:
        product_name: Name of the product in Persian or English

    Returns:
        String with product information
    """
    try:
        result = db.execute(
            text("""
                SELECT
                    p.name_fa,
                    p.name_en,
                    p.sku,
                    c.name_fa as category_fa,
                    c.name_en as category_en,
                    p.description,
                    p.price
                FROM products p
                LEFT JOIN product_categories c ON p.category_id = c.id
                WHERE LOWER(p.name_fa) LIKE LOWER(:name)
                   OR LOWER(p.name_en) LIKE LOWER(:name)
            """),
            {"name": f"%{product_name}%"}
        ).fetchone()

        if result:
            name_fa, name_en, sku, cat_fa, cat_en, desc, price = result
            return (
                f"📦 اطلاعات محصول:\n"
                f"نام: {name_fa} ({name_en})\n"
                f"SKU: {sku}\n"
                f"دسته‌بندی: {cat_fa} ({cat_en})\n"
                f"قیمت: ${price:.2f}\n"
                f"توضیحات: {desc if desc else 'ندارد'}"
            )
        else:
            return f"محصول '{product_name}' در سیستم یافت نشد."

    except Exception as e:
        logger.error(f"Error in get_product_info: {e}")
        return f"خطا در دریافت اطلاعات محصول: {str(e)}"


def search_products_by_category(db: Session, category_name: str) -> str:
    """
    Search for all products in a specific category.

    Args:
        category_name: Category name in Persian or English (e.g., "نوشیدنی" or "Beverages")

    Returns:
        String with list of products in the category
    """
    try:
        results = db.execute(
            text("""
                SELECT p.name_fa, p.name_en, p.price, i.quantity
                FROM products p
                LEFT JOIN product_categories c ON p.category_id = c.id
                LEFT JOIN inventory i ON p.id = i.product_id
                WHERE LOWER(c.name_fa) LIKE LOWER(:category)
                   OR LOWER(c.name_en) LIKE LOWER(:category)
                ORDER BY p.name_fa
            """),
            {"category": f"%{category_name}%"}
        ).fetchall()

        if results:
            products_list = []
            for name_fa, name_en, price, quantity in results:
                qty_text = f"{quantity} عدد" if quantity is not None else "موجودی ثبت نشده"
                products_list.append(
                    f"• {name_fa} ({name_en}) - ${price:.2f} - {qty_text}"
                )

            return (
                f"محصولات در دسته '{category_name}':\n" +
                "\n".join(products_list)
            )
        else:
            return f"هیچ محصولی در دسته '{category_name}' یافت نشد."

    except Exception as e:
        logger.error(f"Error in search_products_by_category: {e}")
        return f"خطا در جستجو: {str(e)}"


def get_all_categories(db: Session) -> str:
    """
    Get list of all product categories.

    Returns:
        String with list of all categories
    """
    try:
        results = db.execute(
            text("""
                SELECT c.name_fa, c.name_en, COUNT(p.id) as product_count
                FROM product_categories c
                LEFT JOIN products p ON c.id = p.category_id
                GROUP BY c.id, c.name_fa, c.name_en
                ORDER BY c.name_fa
            """)
        ).fetchall()

        if results:
            categories_list = []
            for name_fa, name_en, count in results:
                categories_list.append(
                    f"• {name_fa} ({name_en}): {count} محصول"
                )

            return "دسته‌بندی‌های موجود:\n" + "\n".join(categories_list)
        else:
            return "هیچ دسته‌بندی یافت نشد."

    except Exception as e:
        logger.error(f"Error in get_all_categories: {e}")
        return f"خطا در دریافت دسته‌بندی‌ها: {str(e)}"


def search_products_by_price_range(db: Session, min_price: float, max_price: float) -> str:
    """
    Search for products within a price range.

    Args:
        min_price: Minimum price
        max_price: Maximum price

    Returns:
        String with list of products in the price range
    """
    try:
        results = db.execute(
            text("""
                SELECT p.name_fa, p.name_en, p.price, c.name_fa as category
                FROM products p
                LEFT JOIN product_categories c ON p.category_id = c.id
                WHERE p.price BETWEEN :min_price AND :max_price
                ORDER BY p.price
            """),
            {"min_price": min_price, "max_price": max_price}
        ).fetchall()

        if results:
            products_list = []
            for name_fa, name_en, price, category in results:
                products_list.append(
                    f"• {name_fa} ({name_en}) - ${price:.2f} - {category}"
                )

            return (
                f"محصولات در بازه قیمت ${min_price:.2f} - ${max_price:.2f}:\n" +
                "\n".join(products_list)
            )
        else:
            return f"هیچ محصولی در این بازه قیمت یافت نشد."

    except Exception as e:
        logger.error(f"Error in search_products_by_price_range: {e}")
        return f"خطا در جستجو: {str(e)}"


def get_product_by_sku(db: Session, sku: str) -> str:
    """
    Get product information by SKU.

    Args:
        sku: Product SKU code

    Returns:
        String with product information
    """
    try:
        result = db.execute(
            text("""
                SELECT p.name_fa, p.name_en, p.sku, p.price, i.quantity, i.location
                FROM products p
                LEFT JOIN inventory i ON p.id = i.product_id
                WHERE UPPER(p.sku) = UPPER(:sku)
            """),
            {"sku": sku}
        ).fetchone()

        if result:
            name_fa, name_en, sku, price, quantity, location = result
            qty_text = f"{quantity} عدد در {location}" if quantity is not None else "موجودی ثبت نشده"

            return (
                f"📦 محصول با SKU '{sku}':\n"
                f"نام: {name_fa} ({name_en})\n"
                f"قیمت: ${price:.2f}\n"
                f"موجودی: {qty_text}"
            )
        else:
            return f"محصولی با SKU '{sku}' یافت نشد."

    except Exception as e:
        logger.error(f"Error in get_product_by_sku: {e}")
        return f"خطا در جستجو: {str(e)}"
