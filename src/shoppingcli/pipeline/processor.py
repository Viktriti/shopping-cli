def show_items(items):
    if not items:
        print("Товары не найдены.")
        return

    for i, item in enumerate(items, 1):
        print(
            f"{i}. {item['name']} — "
            f"{item['price']:.2f} ({item['category']})"
        )

class ShoppingCart:
    def __init__(self, items):
        self._items = [item.copy() for item in items]
        self._history = []

    def __call__(self, operation):
        self._items = operation(self._items)
        self._history.append(operation.__name__)
        return self

    def __len__(self):
        return len(self._items)

    def __str__(self):
        if not self._items:
            return "Корзина пустая"

        result = []
        for item in self._items[:3]:
            result.append(
                f"{item['name']} — {item['price']:.2f}"
            )

        return "Корзина: " + ", ".join(result)

    def history(self):
        return self._history.copy()

    def get_items(self):
        return [item.copy() for item in self._items]

class CheckoutPipeline:
    def __init__(self, operations):
        self.operations = list(operations)

    def process(self, items):
        for operation in self.operations:
            items = operation(items)
            print("\nОперация:", operation.__name__)
            show_items(items)
        return items

    def __len__(self):
        return len(self.operations)

    def __iter__(self):
        return iter(self.operations)
