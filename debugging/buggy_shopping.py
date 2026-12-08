# Подключение необходимых библиотек
import functools
from typing import Callable, List, Dict, Any, Optional

# Определение типов товара и операции
Item = Dict[str, Any]
Operation = Callable[[List[Item]], List[Item]]

# Задание 1. Фабрики операций с товарами

# Фабрика применения скидки
def create_discount_applier(percent: float) -> Operation:

    # Функция обработки списка товаров
    def discount_applier(items: List[Item]) -> List[Item]:

        # Создание списка результатов
        result = []

        # Перебор товаров
        for item in items:

            # Создание копии товара
            new_item = dict(item)

            # Исправление ошибки 1:
            # уменьшение цены на процент скидки
            new_item['price'] = item['price'] * (1 - percent / 100)

            # Добавление товара в результат
            result.append(new_item)

        return result

    # Установка названия операции
    discount_applier.__name__ = f"discount_applier({percent}%)"

    return discount_applier

# Фабрика фильтрации товаров
def create_category_filter(category: str) -> Operation:

    # Функция отбора товаров
    def category_filter(items: List[Item]) -> List[Item]:

        # Исправление ошибки 2:
        # использование правильного ключа category
        return [
            item for item in items
            if item.get('category', '') == category
        ]

    # Установка названия операции
    category_filter.__name__ = f"category_filter('{category}')"

    return category_filter

# Фабрика начисления налога
def create_tax_calculator(rate: float) -> Operation:

    # Функция начисления налога
    def tax_calculator(items: List[Item]) -> List[Item]:

        # Создание списка результатов
        result = []

        # Перебор товаров
        for item in items:

            # Создание копии товара
            new_item = dict(item)

            # Исправление ошибки 3:
            # начисление налога в долях от цены
            new_item['price'] = item['price'] * (1 + rate)

            # Добавление обработанного товара
            result.append(new_item)

        return result

    # Установка названия операции
    tax_calculator.__name__ = f"tax_calculator(rate={rate})"

    return tax_calculator

# Фабрика конвейера операций
def create_pipeline(operations: List[Operation]) -> Operation:

    # Функция последовательной обработки
    def pipeline(items: List[Item]) -> List[Item]:

        # Получение исходного списка товаров
        result = items

        # Исправление ошибки 4:
        # выполнение каждой операции только один раз
        for op in operations:

            # Применение текущей операции
            result = op(result)

        return result

    # Установка названия конвейера
    pipeline.__name__ = "pipeline"

    return pipeline

# Задание 2. Декораторы

# Декоратор вывода информации о вызовах функций
def log_calls(func: Callable) -> Callable:

    # Сохранение имени и свойств исходной функции
    @functools.wraps(func)
    def wrapper(*args, **kwargs):

        # Выполнение исходной функции
        result = func(*args, **kwargs)

        # Вывод аргументов и результата
        print(
            f"[LOG] {func.__name__}"
            f"(args={args}, kwargs={kwargs}) -> {result}"
        )

        return result

    return wrapper

# Декоратор подсчёта вызовов функции
def count_calls(func: Callable) -> Callable:

    @functools.wraps(func)
    def wrapper(*args, **kwargs):

        # Увеличение счётчика вызовов
        wrapper.call_count += 1

        # Выполнение исходной функции
        return func(*args, **kwargs)

    # Начальное значение счётчика
    wrapper.call_count = 0

    return wrapper

# Декоратор повторного выполнения функции при ошибке
def retry(times: int = 3) -> Callable:

    # Получение декорируемой функции
    def decorator(func: Callable) -> Callable:

        @functools.wraps(func)
        def wrapper(*args, **kwargs):

            # Хранение последнего исключения
            last_exception = None

            # Выполнение заданного количества попыток
            for attempt in range(times):

                try:

                    # Попытка выполнения функции
                    return func(*args, **kwargs)

                except Exception as e:

                    # Сохранение возникшей ошибки
                    last_exception = e

                    # Вывод информации о неудачной попытке
                    print(
                        f"[RETRY] Попытка "
                        f"{attempt + 1}/{times} "
                        f"не удалась: {e}"
                    )

            # Повторное возбуждение последнего исключения
            raise last_exception

        return wrapper

    return decorator

# Задание 3. Класс корзины покупок

class ShoppingCart:
    """Корзина покупок, хранящая товары и историю операций."""

    # Конструктор корзины
    def __init__(
        self,
        items: List[Item],
        history: Optional[List[str]] = None
    ):

        # Создание копии списка товаров
        self._items = list(items)

        # Исправление ошибки 5:
        # создание независимой истории каждой корзины
        self._history = [] if history is None else list(history)

    # Применение операции к корзине
    def __call__(self, operation: Callable) -> None:

        # Обновление списка товаров
        self._items = operation(self._items)

        # Получение названия операции
        name = getattr(
            operation,
            '__name__',
            str(operation)
        )

        # Добавление операции в историю
        self._history.append(name)

    # Получение количества товаров
    def __len__(self) -> int:

        return len(self._items)

    # Текстовое представление корзины
    def __str__(self) -> str:

        # Проверка наличия товаров
        if not self._items:
            return "Корзина пустая"

        # Исправление ошибки 6:
        # вывод названий и цен первых трёх товаров
        return ", ".join(
            f"{item['name']} — {item['price']:.2f}"
            for item in self._items[:3]
        )

    # Получение копии истории операций
    def history(self) -> List[str]:

        return list(self._history)

    # Получение копии списка товаров
    @property
    def items(self) -> List[Item]:

        return list(self._items)

# Задание 4. Класс конвейера оформления заказа

class CheckoutPipeline:
    """Последовательно применяет операции к товарам."""

    # Конструктор конвейера
    def __init__(self, operations: List[Operation]):

        # Сохранение списка операций
        self._operations = list(operations)

    # Метод обработки товаров
    def process(self, items: List[Item]) -> List[Item]:

        # Создание копии списка товаров
        current = list(items)

        # Перебор операций конвейера
        for op in self._operations:

            # Получение названия операции
            name = getattr(op, '__name__', str(op))

            # Выполнение операции
            current = op(current)

            # Вывод промежуточного результата
            print(f"[{name}] товаров: {len(current)}")

        # Вывод количества обработанных товаров
        print(
            f"[FINAL] Итоговый результат: "
            f"{len(current)} товаров"
        )

        # Исправление ошибки 7:
        # сохранение исходного порядка товаров
        return current

    # Получение количества операций
    def __len__(self) -> int:

        return len(self._operations)

    # Перебор операций конвейера
    def __iter__(self):

        return iter(self._operations)

# Исходные данные для проверки программы

ITEMS = [
    {
        "name": "Ноутбук",
        "category": "электроника",
        "price": 1000.0
    },
    {
        "name": "Мышка",
        "category": "электроника",
        "price": 50.0
    },
    {
        "name": "Книга",
        "category": "канцелярия",
        "price": 20.0
    },
    {
        "name": "Ручка",
        "category": "канцелярия","price": 5.0
    },
    {
        "name": "Монитор",
        "category": "электроника",
        "price": 300.0
    },
]

# Демонстрация работы исправленной программы

if __name__ == "__main__":

    print("Тестирование исправленного скрипта Closure_6")

    # Тест 1. Проверка скидки 20%
    print("\nТест 1. Скидка 20%")

    # Создание операции скидки
    discount = create_discount_applier(20.0)

    # Применение скидки к тестовому товару
    result = discount([
        {
            "name": "Тест",
            "category": "x",
            "price": 100.0
        }
    ])

    print(f"Цена после скидки: {result[0]['price']}")
    print("Ожидаем: 80.0")

    # Тест 2. Проверка фильтрации товаров
    print("\nТест 2. Фильтрация по категории")

    # Создание фильтра электроники
    cf = create_category_filter("электроника")

    # Применение фильтра
    result = cf(ITEMS)

    print(f"Товаров категории электроника: {len(result)}")
    print("Ожидаем: 3 товара")

    # Тест 3. Проверка начисления налога
    print("\nТест 3. Налог 20%")

    # Создание операции начисления налога
    tax = create_tax_calculator(0.2)

    # Начисление налога на тестовый товар
    result = tax([
        {
            "name": "Тест",
            "category": "x",
            "price": 100.0
        }
    ])

    print(f"Цена с налогом: {result[0]['price']}")
    print("Ожидаем: 120.0")

    # Тест 4. Проверка последовательности операций
    print("\nТест 4. Конвейер: скидка 10%, налог 20%")

    # Создание конвейера из двух операций
    pipeline = create_pipeline([
        create_discount_applier(10.0),
        create_tax_calculator(0.2),
    ])

    # Применение конвейера
    result = pipeline([
        {
            "name": "Тест",
            "category": "x",
            "price": 100.0
        }
    ])

    print(f"Итоговая цена: {result[0]['price']}")
    print("Ожидаем: 108.0")

    # Тест 5. Проверка независимости корзин
    print("\nТест 5. Независимость объектов")

    # Создание двух отдельных корзин
    cart1 = ShoppingCart(ITEMS)
    cart2 = ShoppingCart(ITEMS)

    # Применение скидки только к первой корзине
    cart1(create_discount_applier(10.0))

    # Сравнение истории двух корзин
    print(f"История cart1: {cart1.history()}")
    print(f"История cart2: {cart2.history()}")
    print("Ожидаем для cart2: []")

    # Тест 6. Проверка текстового представления
    print("\nТест 6. Метод __str__")

    # Создание корзины
    cart = ShoppingCart(ITEMS)

    # Вывод первых трёх товаров
    print(f"str(cart): {cart}")
    print("Ожидаем: названия первых трёх товаров")

    # Тест 7. Проверка сохранения порядка товаров
    print("\nТест 7. Сохранение порядка товаров")

    # Создание конвейера со скидкой
    cp = CheckoutPipeline([
        create_discount_applier(10.0)
    ])

    # Обработка товаров
    result = cp.process(ITEMS)

    # Получение списка названий
    names = [item['name'] for item in result]

    # Вывод фактического порядка товаров
    print(f"Порядок товаров: {names}")

    print(
        "Ожидаем: Ноутбук, Мышка, "
        "Книга, Ручка, Монитор"
    )