def create_discount_applier(percent: float):
    def apply_discount(items):
        result = []
        for item in items:
            product = item.copy()
            product["price"] = round(
                product["price"] * (1 - percent / 100), 2
            )
            result.append(product)
        return result
    return apply_discount

def create_category_filter(category: str):
    def filter_category(items):
        result = []
        for item in items:
            if item["category"].lower() == category.lower():
                result.append(item.copy())
        return result
    return filter_category

def create_tax_calculator(rate: float):
    def calculate_tax(items):
        result = []
        for item in items:
            product = item.copy()
            product["price"] = round(
                product["price"] * (1 + rate), 2
            )
            result.append(product)
        return result
    return calculate_tax

def create_pipeline(operations):
    def pipeline(items):
        for operation in operations:
            items = operation(items)
        return items
    return pipeline
