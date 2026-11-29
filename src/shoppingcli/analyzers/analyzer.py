from ..decorators import log_calls, count_calls, retry

@count_calls
@log_calls
def total_price(items):
    total = 0
    for item in items:
        total += item["price"]
    return round(total, 2)

times=3
def check_order(items):
    if not items:
        raise ValueError("Корзина пустая")
    return "Заказ успешно обработан"
