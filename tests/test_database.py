"""Автоматические проверки операций каталога на временной базе."""
import tempfile
import unittest
from pathlib import Path

import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "test.db"

    def tearDown(self):
        self.temp.cleanup()

    def test_init_db_and_seed_once(self):
        database.init_db(self.db)
        self.assertEqual(len(database.get_products(db_path=self.db)), 12)
        database.add_product("Мой товар", "Прочее", "", 10, 1, self.db)
        database.init_db(self.db)
        self.assertEqual(len(database.get_products(db_path=self.db)), 13)

    def test_add_and_get(self):
        database.init_db(self.db)
        product_id = database.add_product("Тестовая книга", "Книги", "Автор", "12.5", "2", self.db)
        product = next(p for p in database.get_products(db_path=self.db) if p[0] == product_id)
        self.assertEqual(product[1:4], ("Тестовая книга", "Книги", "Автор"))
        self.assertEqual((product[4], product[5]), (12.5, 2))

    def test_search_is_case_insensitive(self):
        database.init_db(self.db)
        self.assertEqual(len(database.get_products(search="мАСтЕР", db_path=self.db)), 1)

    def test_update_and_delete(self):
        database.init_db(self.db)
        product_id = database.add_product("До", "Прочее", "", 1, 1, self.db)
        database.update_product(product_id, "После", "Бумага", "Автор", 2, 6, self.db)
        item = next(p for p in database.get_products(db_path=self.db) if p[0] == product_id)
        self.assertEqual(item[1:], ("После", "Бумага", "Автор", 2.0, 6))
        database.delete_product(product_id, self.db)
        self.assertNotIn(product_id, [p[0] for p in database.get_products(db_path=self.db)])

    def test_rejects_invalid_values_and_missing_records(self):
        database.init_db(self.db)
        for values in (("", "Книги", "", 1, 1), ("A", "Книги", "", -1, 1),
                       ("A", "Книги", "", "bad", 1), ("A", "Книги", "", 1, -1),
                       ("A", "Книги", "", 1, 1.5)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                database.add_product(*values, db_path=self.db)
        with self.assertRaises(ValueError):
            database.delete_product(99999, self.db)

    def test_filter_stats_and_stock_status(self):
        database.init_db(self.db)
        products = database.get_products(category="Тетради", db_path=self.db)
        self.assertEqual(len(products), 2)
        self.assertEqual(database.get_statistics(self.db), {"items": 12, "units": 176, "low_stock": 4})
        self.assertEqual([database.stock_status(n) for n in (0, 1, 5, 6)],
                         ["Нет в наличии", "Мало", "Мало", "В наличии"])


if __name__ == "__main__":
    unittest.main()
