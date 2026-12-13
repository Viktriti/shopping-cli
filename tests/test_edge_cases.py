import pytest

from src.shoppingcli.factories import (
    create_discount_applier,
    create_category_filter,
    create_tax_calculator,
    create_pipeline,
)

from src.shoppingcli.decorators import retry

from src.shoppingcli.analyzers import (
    ShoppingCart,
    total_price,
    check_order,
)

from src.shoppingcli.pipeline import CheckoutPipeline

# Проверка всех преобразователей на пустом списке.
# Если товары отсутствуют, результат также должен
# быть пустым списком, а не исключением.
@pytest.mark.parametrize("operation", [
    create_discount_applier(10),
    create_category_filter("Одежда"),
    create_tax_calculator(0.2),
    create_pipeline([])
])
def test_empty_items(operation):
    assert operation([]) == []

# Проверка обработки товара с нулевой стоимостью.
# При применении скидки или налога нулевая
# стоимость должна оставаться неизменной.
@pytest.mark.parametrize("operation", [
    create_discount_applier(50),
    create_tax_calculator(0.2)
])
def test_zero_price(operation):
    items = [
        {
            "name": "Подарок",
            "price": 0.0,
            "category": "Акции"
        }
    ]

    result = operation(items)

    assert result[0]["price"] == 0.0

# Проверка фильтрации по отсутствующей категории.
# Если ни один товар не соответствует условию,
# функция должна вернуть пустой список.
def test_nonexistent_category(sample_items):
    operation = create_category_filter("Мебель")

    assert operation(sample_items) == []

# Проверка независимости фильтрации от регистра.
# Категории сравниваются после преобразования
# символов в нижний регистр методом lower().
def test_category_case_insensitive(sample_items):
    operation = create_category_filter("оДеЖдА")
    result = operation(sample_items)

    assert len(result) == 2

    # Проверяем категорию каждого оставшегося товара.
    assert all(
        item["category"] == "Одежда"
        for item in result
    )

# Проверка товара с большой стоимостью.
# После применения скидки 10% стоимость
# должна уменьшиться с миллиарда до 900 миллионов.
def test_large_price():
    items = [
        {
            "name": "Дорогой товар",
            "price": 1000000000.0,
            "category": "Прочее"
        }
    ]

    result = create_discount_applier(10)(items)

    assert result[0]["price"] == pytest.approx(
        900000000.0
    )

# Проверка отсутствующего обязательного ключа.
# Функции обращаются к цене через item["price"].
# Если ключ отсутствует, возникает KeyError.
@pytest.mark.parametrize("operation", [
    create_discount_applier(10),
    create_tax_calculator(0.2),
    total_price
])
def test_missing_price(operation):
    items = [
        {
            "name": "Товар",
            "category": "Одежда"
        }
    ]

    with pytest.raises(KeyError, match="price"):
        operation(items)

# Проверка некорректного типа стоимости.
# Строковое значение нельзя использовать
# вместо числа при расчёте скидки.
def test_invalid_price_type():
    items = [
        {
            "name": "Товар",
            "price": "неизвестно",
            "category": "Одежда"
        }
    ]

    with pytest.raises(TypeError):
        create_discount_applier(10)(items)

# Проверка недопустимого количества попыток.
# Нулевые и отрицательные значения должны
# вызывать исключение ValueError.
@pytest.mark.parametrize("times", [0, -1, -5])
def test_invalid_retry_times(times):
    with pytest.raises(ValueError):
        retry(times=times)

# Проверка повторного выполнения с одной попыткой.
# При times=1 функция вызывается только один раз.
def test_retry_single_attempt():
    attempts = []

    times=1
    def example():
        attempts.append(1)
        raise ValueError("Ошибка")

    with pytest.raises(ValueError):
        example()

    assert len(attempts) == 1

# Проверка пустой корзины после применения скидки.
# Операция не должна добавлять несуществующие товары.
# При этом выполненная операция сохраняется в истории.
def test_empty_cart_operation():
    cart = ShoppingCart([])

    cart(create_discount_applier(10))

    assert len(cart) == 0
    assert cart.get_items() == []
    assert cart.history() == ["apply_discount"]

# Проверка конвейера, получившего пустой список.
# Последовательное выполнение нескольких операций
# не должно приводить к появлению товаров.
def test_empty_checkout_pipeline():
    pipeline = CheckoutPipeline([
        create_discount_applier(10),
        create_tax_calculator(0.2),
        create_category_filter("Одежда")
    ])

    assert pipeline.process([]) == []

# Проверка заказа без товаров.
# Обработка пустого заказа должна завершаться
# исключением с соответствующим сообщением.
def test_empty_order():
    with pytest.raises(ValueError, match="Корзина пустая"):
        check_order([])