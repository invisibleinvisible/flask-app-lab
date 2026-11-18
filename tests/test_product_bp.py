
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from tinydb import TinyDB

from app import create_app
from app.products import views


class ProductBlueprintTests(unittest.TestCase):

    def setUp(self):
        # Створюємо тимчасову директорію
        self.temp_dir = TemporaryDirectory()

        db_path = Path(self.temp_dir.name) / "test_products.json"

        # Створюємо тестову базу TinyDB
        self.db = TinyDB(str(db_path))
        self.table = self.db.table("products")

        # Зберігаємо оригінальну таблицю
        self.original_table = views.products_table

        # Підміняємо робочу таблицю тестовою
        views.products_table = self.table

        # Додаємо тестові товари
        self.table.insert({
            "id": 1,
            "name": "Laptop",
            "content": "Потужний ноутбук для роботи та навчання.",
            "price": "1200.00",
            "category": "electronics",
            "quantity": 5,
            "image": None,
            "created_at": "2026-01-01T12:00:00"
        })

        self.table.insert({
            "id": 2,
            "name": "Phone",
            "content": "Сучасний смартфон.",
            "price": "800.00",
            "category": "electronics",
            "quantity": 10,
            "image": None,
            "created_at": "2026-01-02T12:00:00"
        })

        # Створюємо тестовий застосунок
        self.app = create_app("testing")

        self.app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=False
        )

        self.client = self.app.test_client()

    def tearDown(self):
        # Відновлюємо оригінальну таблицю
        views.products_table = self.original_table

        # Закриваємо базу
        self.db.close()

        # Видаляємо тимчасову директорію
        self.temp_dir.cleanup()

    def test_products_list(self):
        response = self.client.get("/product/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)
        self.assertIn(b"Phone", response.data)

    def test_product_detail(self):
        response = self.client.get("/product/1")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)
        self.assertIn(b"1200.00", response.data)

    def test_product_not_found(self):
        response = self.client.get("/product/999")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
