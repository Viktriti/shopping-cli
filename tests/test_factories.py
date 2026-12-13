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

# Дополнительные тесты для лабораторной работы №12
import pytest

# Проверка корректности применения скидки.
# Фабрика создаёт функцию, уменьшающую цену товаров на 15%.
# Ожидаемая цена футболки: 2000 - 2000 * 0.15 = 1700.
def test_discount_reduces_price(sample_items):
    result = create_discount_applier(15)(sample_items)

    # approx используется для сравнения вещественных чисел
    # с учётом возможной погрешности вычислений.
    assert result[0]["price"] == pytest.approx(1700.0)

# Проверка сохранения исходных данных.
# Применение скидки не должно изменять первоначальный
# список товаров. Исходная цена должна остаться равной 2000.
def test_discount_preserves_original(sample_items):
    create_discount_applier(15)(sample_items)
    assert sample_items[0]["price"] == 2000.0

# Проверка фильтрации товаров по категории.
# В исходном списке два товара категории "Одежда":
# футболка и джинсы. Остальные товары должны быть исключены.
def test_filter_selects_clothes(sample_items):
    result = create_category_filter("Одежда")(sample_items)
    assert len(result) == 2

# Проверка правильности начисления налога.
# Ставка 0.2 соответствует налогу 20%.
# Ожидаемая цена: 2000 + 2000 * 0.2 = 2400.
def test_tax_increases_price(sample_items):
    result = create_tax_calculator(0.2)(sample_items)
    assert result[0]["price"] == pytest.approx(2400.0)

# Проверка граничного случая — пустого списка.
# При отсутствии товаров функция должна вернуть
# пустой список, не вызывая исключений.
def test_discount_empty_input():
    assert create_discount_applier(15)([]) == []

# Проверка независимости замыканий.
# Создаются две функции с разными процентами скидки.
# Каждая функция должна хранить собственное значение
# процента и не зависеть от другой функции.
def test_independent_factories(sample_items):
    discount10 = create_discount_applier(10)
    discount20 = create_discount_applier(20)

    assert discount10(sample_items)[0]["price"] == 1800.0
    assert discount20(sample_items)[0]["price"] == 1600.0

# Параметризация позволяет выполнить один тест
# несколько раз с разными входными данными.
# percent — процент скидки.
# expected — ожидаемая стоимость первого товара.
# Проверяются обычные и граничные значения скидки.
@pytest.mark.parametrize("percent, expected", [
    (0, 2000.0),
    (10, 1800.0),
    (50, 1000.0),
    (100, 0.0)
])
def test_discount_parameters(sample_items, percent, expected):
    result = create_discount_applier(percent)(sample_items)
    assert result[0]["price"] == pytest.approx(expected)

# Проверка совместной работы нескольких преобразователей.
# Конвейер последовательно выполняет три операции:
# 1. Применяет скидку 10%.
# 2. Оставляет только товары категории "Одежда".
# 3. Начисляет налог 20%.
def test_pipeline_operations(sample_items):
    pipeline = create_pipeline([
        create_discount_applier(10),
        create_category_filter("Одежда"),
        create_tax_calculator(0.2)
    ])

    result = pipeline(sample_items)

    # После фильтрации должно остаться два товара.
    assert len(result) == 2

    # Цена футболки после всех операций:
    # 2000 * 0.9 * 1.2 = 2160.
    assert result[0]["price"] == pytest.approx(2160.0)

# Проверка порядка выполнения преобразователей.
# Используются две простые функции, результат которых
# зависит от последовательности их применения.
def test_pipeline_order():

    # Увеличение каждого элемента списка на единицу.
    def add_one(values):
        return [value + 1 for value in values]

    # Умножение каждого элемента списка на два.
    def multiply_two(values):
        return [value * 2 for value in values]

    pipeline = create_pipeline([
        add_one,
        multiply_two
    ])

    # При правильном порядке: (2 + 1) * 2 = 6.
    # При обратном порядке получилось бы 2 * 2 + 1 = 5.
    assert pipeline([2]) == [6]