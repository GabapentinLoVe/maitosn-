from __future__ import annotations

import re
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook


ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
PRODUCT_IMAGES_DIR = ASSETS_DIR / "products"
DB_PATH = DATA_DIR / "shoe_store.db"


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id INTEGER NOT NULL REFERENCES roles(id),
    full_name TEXT NOT NULL,
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS manufacturers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS units (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES units(id),
    price REAL NOT NULL CHECK(price >= 0),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
    manufacturer_id INTEGER NOT NULL REFERENCES manufacturers(id),
    category_id INTEGER NOT NULL REFERENCES categories(id),
    discount INTEGER NOT NULL DEFAULT 0 CHECK(discount >= 0),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK(stock_quantity >= 0),
    description TEXT NOT NULL DEFAULT '',
    photo_path TEXT
);

CREATE TABLE IF NOT EXISTS pickup_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    address TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    order_date TEXT,
    delivery_date TEXT,
    pickup_point_id INTEGER NOT NULL REFERENCES pickup_points(id),
    user_id INTEGER REFERENCES users(id),
    receive_code TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Новый', 'Завершен'))
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL CHECK(quantity > 0)
);
"""


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def ensure_database() -> None:
    if not DB_PATH.exists():
        source = ROOT_DIR.parent.parent / "02_База_данных" / "shoe_store.db"
        if source.exists():
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, DB_PATH)
        else:
            raise FileNotFoundError("База данных не найдена. Запустите импорт или проверьте папку data.")


def scalar_id(conn: sqlite3.Connection, table: str, name: str) -> int:
    value = str(name).strip()
    conn.execute(f"INSERT OR IGNORE INTO {table}(name) VALUES (?)", (value,))
    row = conn.execute(f"SELECT id FROM {table} WHERE name = ?", (value,)).fetchone()
    return int(row["id"])


def parse_date(value, notes: list[str], context: str) -> str | None:
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    text = str(value).strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    notes.append(f"{context}: дата '{text}' некорректна, в базе сохранено NULL.")
    return None


def parse_order_items(raw: str) -> list[tuple[str, int]]:
    parts = [p.strip() for p in str(raw).split(",") if p and p.strip()]
    items: list[tuple[str, int]] = []
    for index in range(0, len(parts), 2):
        article = parts[index]
        qty = int(parts[index + 1]) if index + 1 < len(parts) else 1
        items.append((article, qty))
    return items


def import_from_excel(import_dir: Path, db_path: Path = DB_PATH) -> list[str]:
    notes: list[str] = []
    if db_path.exists():
        db_path.unlink()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PRODUCT_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    for asset_name in ("picture.png", "Icon.png", "Icon.ico", "Icon.JPG"):
        source = import_dir / asset_name
        if source.exists():
            shutil.copy2(source, ASSETS_DIR / asset_name)

    conn = connect(db_path)
    conn.executescript(SCHEMA_SQL)

    user_wb = load_workbook(import_dir / "user_import.xlsx", data_only=True)
    ws = user_wb.active
    for role_name, full_name, login, password in ws.iter_rows(min_row=2, values_only=True):
        if not login:
            continue
        role_id = scalar_id(conn, "roles", role_name)
        conn.execute(
            "INSERT INTO users(role_id, full_name, login, password) VALUES (?, ?, ?, ?)",
            (role_id, str(full_name).strip(), str(login).strip(), str(password).strip()),
        )

    points_wb = load_workbook(import_dir / "Пункты выдачи_import.xlsx", data_only=True)
    for (address,) in points_wb.active.iter_rows(values_only=True):
        if address:
            conn.execute("INSERT OR IGNORE INTO pickup_points(address) VALUES (?)", (str(address).strip(),))

    product_wb = load_workbook(import_dir / "Tovar.xlsx", data_only=True)
    ws = product_wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        article, name, unit, price, supplier, manufacturer, category, discount, stock, description, photo = row[:11]
        photo_path = None
        if photo and (import_dir / str(photo)).exists():
            shutil.copy2(import_dir / str(photo), PRODUCT_IMAGES_DIR / str(photo))
            photo_path = f"assets/products/{photo}"
        unit_id = scalar_id(conn, "units", unit)
        supplier_id = scalar_id(conn, "suppliers", supplier)
        manufacturer_id = scalar_id(conn, "manufacturers", manufacturer)
        category_id = scalar_id(conn, "categories", category)
        conn.execute(
            """
            INSERT INTO products(article, name, unit_id, price, supplier_id, manufacturer_id,
                                 category_id, discount, stock_quantity, description, photo_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(article).strip(),
                str(name).strip(),
                unit_id,
                float(price),
                supplier_id,
                manufacturer_id,
                category_id,
                int(discount or 0),
                int(stock or 0),
                str(description or "").strip(),
                photo_path,
            ),
        )

    order_wb = load_workbook(import_dir / "Заказ_import.xlsx", data_only=True)
    ws = order_wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        order_id, raw_items, order_date, delivery_date, point_id, full_name, receive_code, status = row[:8]
        user = conn.execute("SELECT id FROM users WHERE full_name = ? ORDER BY id LIMIT 1", (str(full_name).strip(),)).fetchone()
        conn.execute(
            """
            INSERT INTO orders(id, order_date, delivery_date, pickup_point_id, user_id, receive_code, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(order_id),
                parse_date(order_date, notes, f"Заказ {order_id}, дата заказа"),
                parse_date(delivery_date, notes, f"Заказ {order_id}, дата доставки"),
                int(point_id),
                user["id"] if user else None,
                str(receive_code).strip(),
                str(status).strip(),
            ),
        )
        for article, qty in parse_order_items(raw_items):
            product = conn.execute("SELECT id FROM products WHERE article = ?", (article,)).fetchone()
            if product:
                conn.execute(
                    "INSERT INTO order_items(order_id, product_id, quantity) VALUES (?, ?, ?)",
                    (int(order_id), int(product["id"]), int(qty)),
                )
            else:
                notes.append(f"Заказ {order_id}: товар с артикулом '{article}' не найден.")

    conn.commit()
    conn.close()
    return notes


def product_rows(conn: sqlite3.Connection, search: str = "", supplier: str = "Все поставщики", sort_mode: str = "Без сортировки"):
    query = """
        SELECT p.*, c.name AS category, s.name AS supplier, m.name AS manufacturer, u.name AS unit
        FROM products p
        JOIN categories c ON c.id = p.category_id
        JOIN suppliers s ON s.id = p.supplier_id
        JOIN manufacturers m ON m.id = p.manufacturer_id
        JOIN units u ON u.id = p.unit_id
    """
    where: list[str] = []
    params: list[str] = []
    if search.strip():
        pattern = f"%{search.strip().lower()}%"
        where.append(
            "(lower(p.article) LIKE ? OR lower(p.name) LIKE ? OR lower(p.description) LIKE ? "
            "OR lower(c.name) LIKE ? OR lower(s.name) LIKE ? OR lower(m.name) LIKE ? OR lower(u.name) LIKE ?)"
        )
        params.extend([pattern] * 7)
    if supplier and supplier != "Все поставщики":
        where.append("s.name = ?")
        params.append(supplier)
    if where:
        query += " WHERE " + " AND ".join(where)
    if sort_mode == "Количество по возрастанию":
        query += " ORDER BY p.stock_quantity ASC, p.name"
    elif sort_mode == "Количество по убыванию":
        query += " ORDER BY p.stock_quantity DESC, p.name"
    else:
        query += " ORDER BY p.id"
    return conn.execute(query, params).fetchall()


def order_rows(conn: sqlite3.Connection):
    return conn.execute(
        """
        SELECT o.*, pp.address, u.full_name,
               group_concat(p.article || ' x' || oi.quantity, ', ') AS items
        FROM orders o
        JOIN pickup_points pp ON pp.id = o.pickup_point_id
        LEFT JOIN users u ON u.id = o.user_id
        LEFT JOIN order_items oi ON oi.order_id = o.id
        LEFT JOIN products p ON p.id = oi.product_id
        GROUP BY o.id
        ORDER BY o.id
        """
    ).fetchall()


def next_article(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM products").fetchone()
    return f"NEW{int(row['next_id']):04d}"


def sanitize_filename(value: str) -> str:
    return re.sub(r"[^A-Za-zА-Яа-я0-9_.-]+", "_", value).strip("_") or "image"
