import unittest

from src.shoppingcli.factories import (
    create_discount_applier,
    create_category_filter,
    create_tax_calculator,
    create_pipeline,
)

class TestFactories(unittest.TestCase):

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

    def test_discount(self):
        operation = create_discount_applier(10)
        result = operation(self.items)

        self.assertEqual(result[0]["price"], 900)
        self.assertEqual(result[1]["price"], 450)

    def test_category_filter(self):
        operation = create_category_filter("Одежда")
        result = operation(self.items)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Футболка")

    def test_tax(self):
        operation = create_tax_calculator(0.2)
        result = operation(self.items)

        self.assertEqual(result[0]["price"], 1200)

    def test_pipeline(self):
        pipeline = create_pipeline([
            create_discount_applier(10),
            create_category_filter("Одежда"),
            create_tax_calculator(0.2),
        ])

        result = pipeline(self.items)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["price"], 1080)

if __name__ == "__main__":
    unittest.main()
