import unittest

from src.shoppingcli.pipeline import (
    ShoppingCart,
    CheckoutPipeline,
)

from src.shoppingcli.factories import (
    create_discount_applier,
    create_tax_calculator,
)

class TestPipeline(unittest.TestCase):

    def setUp(self):
        self.items = [
            {
                "name": "Футболка",
                "price": 1000,
                "category": "Одежда",
            }
        ]

    def test_shopping_cart(self):
        cart = ShoppingCart(self.items)
        cart(create_discount_applier(10))

        self.assertEqual(len(cart), 1)
        self.assertEqual(
            cart.get_items()[0]["price"], 900
        )

    def test_history(self):
        cart = ShoppingCart(self.items)
        cart(create_discount_applier(10))

        self.assertEqual(
            cart.history(), ["apply_discount"]
        )

    def test_checkout_pipeline(self):
        operations = [
            create_discount_applier(10),
            create_tax_calculator(0.2),
        ]

        pipeline = CheckoutPipeline(operations)
        result = pipeline.process(self.items)

        self.assertEqual(len(pipeline), 2)
        self.assertEqual(len(list(pipeline)), 2)
        self.assertEqual(result[0]["price"], 1080)

if __name__ == "__main__":
    unittest.main()
