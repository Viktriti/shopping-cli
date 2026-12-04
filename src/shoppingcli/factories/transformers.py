from typing import Callable

def create_discount_applier(percent: float) -> Callable:
    """Создаёт функцию применения скидки."""

    def apply_discount(items: list[dict]) -> list[dict]:
        result = []

        for item in items:
            product = item.copy()
            product["price"] = round(
                product["price"] * (1 - percent / 100), 2
            )
            result.append(product)

        return result

    return apply_discount

def create_category_filter(category: str) -> Callable:
    """Создаёт функцию фильтрации по категории."""

    def filter_category(items: list[dict]) -> list[dict]:
        result = []

        for item in items:
            if item["category"].lower() == category.lower():
                result.append(item.copy())

        return result

    return filter_category

def create_tax_calculator(rate: float) -> Callable:
    """Создаёт функцию начисления налога."""

    def calculate_tax(items: list[dict]) -> list[dict]:
        result = []

        for item in items:
            product = item.copy()
            product["price"] = round(
                product["price"] * (1 + rate), 2
            )
            result.append(product)

        return result

    return calculate_tax

def create_pipeline(operations: list[Callable]) -> Callable:
    """Создаёт последовательность операций."""

    def pipeline(items: list[dict]) -> list[dict]:
        for operation in operations:
            items = operation(items)

        return items

    return pipeline