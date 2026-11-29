import unittest
from src.shoppingcli.analyzers import (
    total_price,
    check_order,
)

class TestAnalyzers(unittest.TestCase):

    def setUp(self):
        self.items = [
            {
                "name": "Футболка",
                "price": 1000,
                "category": "Одежда",
            },
            {
                "name": "Книга",
                "price": 500,
                "category": "Книги",
            },
        ]

    def test_total_price(self):
        self.assertEqual(
            total_price(self.items), 1500
        )

    def test_check_order(self):
        self.assertEqual(
            check_order(self.items),
            "Заказ успешно обработан"
        )

    def test_empty_order(self):
        with self.assertRaises(ValueError):
            check_order([])

if __name__ == "__main__":
    unittest.main()
