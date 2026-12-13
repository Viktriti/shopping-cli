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

# Дополнительные тесты для лабораторной работы 12
import pytest

from src.shoppingcli.factories import create_category_filter

# Проверка создания корзины.
# Метод __len__ должен возвращать количество товаров,
# переданных при создании объекта ShoppingCart.
def test_cart_initialization(sample_items):
    cart = ShoppingCart(sample_items)

    assert len(cart) == 5
    assert cart.get_items() == sample_items

# Проверка независимости корзины от исходного списка.
# Изменение первоначальных данных не должно
# изменять товары внутри созданной корзины.
def test_cart_preserves_data(sample_items):
    cart = ShoppingCart(sample_items)

    sample_items[0]["price"] = 100

    assert cart.get_items()[0]["price"] == 2000.0

# Проверка защиты внутренних данных корзины.
# Метод get_items должен возвращать копию товаров,
# а не предоставлять прямой доступ к данным объекта.
def test_cart_get_items_copy(sample_items):
    cart = ShoppingCart(sample_items)

    items = cart.get_items()
    items[0]["price"] = 0

    assert cart.get_items()[0]["price"] == 2000.0

# Проверка строкового представления корзины.
# Метод __str__ должен формировать текст,
# содержащий информацию о товарах.
def test_cart_string(sample_items):
    cart = ShoppingCart(sample_items)

    result = str(cart)

    assert "Корзина:" in result
    assert "Футболка" in result
    assert "2000.00" in result

# Проверка строкового представления пустой корзины.
def test_empty_cart_string():
    cart = ShoppingCart([])

    assert str(cart) == "Корзина пустая"

# Проверка последовательного применения операций.
# Сначала применяется скидка 10%, затем налог 20%.
# Метод __call__ возвращает сам объект корзины,
# поэтому операции можно объединять в цепочку.
def test_cart_operation_chain(sample_items):
    cart = ShoppingCart(sample_items)

    result = cart(create_discount_applier(10))(
        create_tax_calculator(0.2)
    )

    # Проверяем, что возвращается тот же объект корзины.
    assert result is cart

    # Итоговая цена: 2000 * 0.9 * 1.2 = 2160.
    assert cart.get_items()[0]["price"] == pytest.approx(2160)

# Проверка истории нескольких операций.
# История должна содержать названия преобразователей
# в порядке их фактического выполнения.
def test_cart_multiple_history(sample_items):
    cart = ShoppingCart(sample_items)

    discount = create_discount_applier(10)
    tax = create_tax_calculator(0.2)

    cart(discount)
    cart(tax)

    assert cart.history() == [
        discount.__name__,
        tax.__name__
    ]

# Проверка защиты истории от внешнего изменения.
# Метод history возвращает копию списка операций.
def test_cart_history_copy(sample_items):
    cart = ShoppingCart(sample_items)
    cart(create_discount_applier(10))

    history = cart.history()
    history.clear()

    assert cart.history() == ["apply_discount"]

# Проверка конвейера с тремя преобразователями.
# Операции выполняются последовательно:
# скидка 10%, фильтрация одежды, налог 20%.
def test_checkout_multiple_operations(sample_items):
    pipeline = CheckoutPipeline([
        create_discount_applier(10),
        create_category_filter("Одежда"),
        create_tax_calculator(0.2)
    ])

    result = pipeline.process(sample_items)

    # После фильтрации остаются футболка и джинсы.
    assert len(result) == 2

    # Проверяем итоговую стоимость обоих товаров.
    assert result[0]["price"] == pytest.approx(2160)
    assert result[1]["price"] == pytest.approx(5400)

# Проверка конвейера без операций.
# Если преобразователи отсутствуют,
# входные данные должны остаться без изменений.
def test_checkout_without_operations(sample_items):
    pipeline = CheckoutPipeline([])

    assert len(pipeline) == 0
    assert pipeline.process(sample_items) == sample_items

# Проверка возможности перебора операций конвейера.
# Метод __iter__ должен возвращать операции
# в том же порядке, в котором они были добавлены.
def test_checkout_iteration():
    discount = create_discount_applier(10)
    tax = create_tax_calculator(0.2)

    pipeline = CheckoutPipeline([discount, tax])

    assert list(pipeline) == [discount, tax]
    assert len(pipeline) == 2