"""Хранение каталога магазина «Графит» в SQLite."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("grafit.db")
CATEGORIES = (
    "Книги", "Тетради", "Ручки и карандаши", "Бумага",
    "Канцелярские принадлежности", "Прочее",
)
SAMPLE_PRODUCTS = [
    ("Мастер и Маргарита", "Книги", "Михаил Булгаков", 850, 8),
    ("Преступление и наказание", "Книги", "Фёдор Достоевский", 720, 4),
    ("Маленький принц", "Книги", "Антуан де Сент-Экзюпери", 550, 10),
    ("Тетрадь 48 листов", "Тетради", "", 90, 25),
    ("Тетрадь 96 листов", "Тетради", "", 150, 3),
    ("Ручка синяя", "Ручки и карандаши", "", 45, 50),
    ("Карандаш HB", "Ручки и карандаши", "", 30, 40),
    ("Бумага А4", "Бумага", "", 450, 7),
    ("Клей-карандаш", "Канцелярские принадлежности", "", 110, 0),
    ("Ластик", "Канцелярские принадлежности", "", 35, 15),
    ("Линейка 20 см", "Канцелярские принадлежности", "", 65, 2),
    ("Маркеры", "Канцелярские принадлежности", "", 180, 12),
]


def _connect(db_path=None):
    """Открывает соединение; путь можно переопределить для тестов."""
    return sqlite3.connect(str(db_path or DB_PATH))


def _validate(name, category, price, quantity):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Укажите название товара.")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Выберите категорию товара.")
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError("Цена должна быть числом.") from None
    if price < 0:
        raise ValueError("Цена не может быть отрицательной.")
    if isinstance(quantity, bool) or str(quantity).strip() != str(int(quantity)):
        raise ValueError("Количество должно быть целым неотрицательным числом.")
    quantity = int(quantity)
    if quantity < 0:
        raise ValueError("Количество не может быть отрицательным.")
    return name.strip(), category.strip(), price, quantity


def init_db(db_path=None):
    """Создаёт таблицу и один раз заполняет новую базу примерами."""
    with _connect(db_path) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, category TEXT NOT NULL, author TEXT,
            price REAL NOT NULL CHECK(price >= 0),
            quantity INTEGER NOT NULL CHECK(quantity >= 0)
        )""")
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO products(name,category,author,price,quantity) VALUES(?,?,?,?,?)",
                SAMPLE_PRODUCTS,
            )


def add_product(name, category, author="", price=0, quantity=0, db_path=None):
    """Проверяет поля и добавляет новую позицию; возвращает её ID."""
    name, category, price, quantity = _validate(name, category, price, quantity)
    with _connect(db_path) as conn:
        cur = conn.execute("INSERT INTO products(name,category,author,price,quantity) VALUES(?,?,?,?,?)",
                           (name, category, (author or "").strip(), price, quantity))
        return cur.lastrowid


def get_products(search="", category=None, db_path=None):
    """Возвращает позиции каталога с необязательным поиском и фильтром."""
    sql = "SELECT id,name,category,author,price,quantity FROM products"
    params = []
    clauses = []
    if category and category != "Все категории":
        clauses.append("category = ?")
        params.append(category)
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id"
    with _connect(db_path) as conn:
        products = conn.execute(sql, params).fetchall()
    # SQLite's built-in NOCASE only folds ASCII. Python casefold handles Russian.
    needle = (search or "").strip().casefold()
    return [product for product in products if needle in product[1].casefold()]


def update_product(product_id, name, category, author, price, quantity, db_path=None):
    """Обновляет существующую позицию после проверки значений."""
    name, category, price, quantity = _validate(name, category, price, quantity)
    with _connect(db_path) as conn:
        cur = conn.execute("UPDATE products SET name=?,category=?,author=?,price=?,quantity=? WHERE id=?",
                           (name, category, (author or "").strip(), price, quantity, product_id))
        if not cur.rowcount:
            raise ValueError("Товар не найден.")


def delete_product(product_id, db_path=None):
    """Удаляет позицию по ID."""
    with _connect(db_path) as conn:
        cur = conn.execute("DELETE FROM products WHERE id=?", (product_id,))
        if not cur.rowcount:
            raise ValueError("Товар не найден.")


def get_statistics(db_path=None):
    """Возвращает число позиций, сумму остатков и число позиций с остатком ≤5."""
    with _connect(db_path) as conn:
        row = conn.execute("SELECT COUNT(*), COALESCE(SUM(quantity),0), "
                           "COALESCE(SUM(CASE WHEN quantity<=5 THEN 1 ELSE 0 END),0) FROM products").fetchone()
        return {"items": row[0], "units": row[1], "low_stock": row[2]}


def stock_status(quantity):
    """Возвращает подпись остатка для таблицы."""
    return "Нет в наличии" if quantity == 0 else "Мало" if quantity <= 5 else "В наличии"
