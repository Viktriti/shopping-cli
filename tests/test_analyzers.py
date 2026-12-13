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

# Дополнительные тесты для лабораторной работы 12
import pytest

# Проверка общей стоимости всех товаров из фикстуры.
# Складываются цены пяти товаров:
# 2000 + 5000 + 1500 + 8000 + 3500 = 20000.
def test_total_price_all_items(sample_items):
    assert total_price(sample_items) == 20000.0

# Проверка вычисления стоимости пустой корзины.
# Если товары отсутствуют, общая стоимость равна нулю.
def test_total_price_empty():
    assert total_price([]) == 0

# Проверка округления итоговой стоимости.
# Результат должен содержать не более двух
# знаков после десятичной точки.
def test_total_price_rounding():
    items = [
        {"price": 10.123},
        {"price": 20.456}
    ]

    assert total_price(items) == pytest.approx(30.58)

# Проверка стоимости корзин с разным количеством товаров.
# prices — список цен товаров.
# expected — ожидаемая общая стоимость.
@pytest.mark.parametrize("prices, expected", [
    ([100], 100),
    ([100, 200], 300),
    ([0, 0], 0),
    ([10.5, 20.5, 30], 61)
])
def test_total_price_parameters(prices, expected):

    # Преобразуем список цен в список словарей,
    # поскольку анализатор получает товары в виде словарей.
    items = [{"price": price} for price in prices]

    assert total_price(items) == pytest.approx(expected)

# Проверка работы декоратора count_calls
# при использовании функции total_price.
def test_total_price_call_count(sample_items):

    # Запоминаем текущее значение счётчика,
    # поскольку функция уже могла вызываться другими тестами.
    before = total_price.call_count

    total_price(sample_items)
    total_price(sample_items)

    # После двух вызовов счётчик должен увеличиться на два.
    assert total_price.call_count == before + 2

# Проверка успешной обработки непустого заказа.
# При наличии товаров функция должна вернуть
# сообщение об успешной обработке.
def test_check_order_success(sample_items):
    result = check_order(sample_items)

    assert result == "Заказ успешно обработан"

# Проверка исключения при обработке пустого заказа.
# Проверяется не только тип исключения,
# но и содержание сообщения об ошибке.
def test_check_order_error_message():
    with pytest.raises(ValueError, match="Корзина пустая"):
        check_order([])
