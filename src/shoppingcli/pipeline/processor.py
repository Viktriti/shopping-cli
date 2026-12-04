from ..analyzers import ShoppingCart

def show_items(items: list[dict]) -> None:
    """Выводит список товаров."""
    if not items:
        print("Товары не найдены.")
        return

    for i, item in enumerate(items, 1):
        print(
            f"{i}. {item['name']} — "
            f"{item['price']:.2f} ({item['category']})"
        )

class CheckoutPipeline:
    """Конвейер обработки корзины покупок."""

    def __init__(self, operations):
        self.operations = list(operations)

    def process(self, items: list[dict]) -> list[dict]:
        for operation in self.operations:
            items = operation(items)

            print("\nОперация:", operation.__name__)
            show_items(items)

        return items

    def __len__(self) -> int:
        return len(self.operations)

    def __iter__(self):
        return iter(self.operations)
