from ..decorators import log_calls, count_calls, retry

class ShoppingCart:
    """Класс корзины покупок."""

    def __init__(self, items: list[dict]):
        self._items = [item.copy() for item in items]
        self._history = []

    def __call__(self, operation):
        self._items = operation(self._items)
        self._history.append(operation.__name__)
        return self

    def __len__(self) -> int:
        return len(self._items)

    def __str__(self) -> str:
        if not self._items:
            return "Корзина пустая"

        result = []

        for item in self._items[:3]:
            result.append(
                f"{item['name']} — {item['price']:.2f}"
            )

        return "Корзина: " + ", ".join(result)

    def history(self) -> list[str]:
        return self._history.copy()

    def get_items(self) -> list[dict]:
        return [item.copy() for item in self._items]

@count_calls
@log_calls
def total_price(items: list[dict]) -> float:
    """Вычисляет общую стоимость товаров."""
    total = 0

    for item in items:
        total += item["price"]

    return round(total, 2)

times=3
def check_order(items: list[dict]) -> str:
    """Проверяет наличие товаров в корзине."""
    if not items:
        raise ValueError("Корзина пустая")

    return "Заказ успешно обработан"
