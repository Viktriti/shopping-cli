# Подключение модуля измерения времени
import timeit

# Подключение модуля логирования
import logging

# Импорт фабрик обработки товаров
from src.shoppingcli.factories.transformers import (
    create_discount_applier,
    create_category_filter,
    create_tax_calculator,
    create_pipeline
)

# Настройка вывода результатов измерений
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s"
)

# Создание логгера
logger = logging.getLogger("benchmark")

# Создание списка из 1000 тестовых товаров
items = [
    {
        "name": f"Товар {i}",
        "price": 1000 + i,
        "category": "Одежда"
    }
    for i in range(1000)
]

# Создание операции применения скидки 15%
discount = create_discount_applier(15)

# Создание операции фильтрации
category_filter = create_category_filter("Одежда")

# Создание операции начисления налога 20%
tax = create_tax_calculator(0.2)

# Создание конвейера из трёх операций
pipeline = create_pipeline([
    discount,
    category_filter,
    tax
])

# Функция измерения производительности
def measure(name, operation):

    # Количество вызовов за один замер
    number = 1000

    # Выполнение пяти независимых измерений
    results = timeit.repeat(
        lambda: operation(items),
        repeat=5,
        number=number
    )

    # Вычисление минимального времени одного вызова
    best_time = min(results) / number

    # Вычисление среднего времени одного вызова
    average_time = sum(results) / len(results) / number

    # Вывод названия операции
    logger.info("Операция: %s", name)

    # Вывод минимального времени
    logger.info(
        "Лучшее время: %.8f сек.",
        best_time
    )

    # Вывод среднего времени
    logger.info(
        "Среднее время: %.8f сек.",
        average_time
    )

    # Пустая строка между результатами
    logger.info("")

# Главная функция профилирования
def main():

    # Вывод количества тестовых товаров
    logger.info(
        "Количество товаров: %s",
        len(items)
    )

    # Измерение времени применения скидки
    measure("Скидка", discount)

    # Измерение времени фильтрации
    measure("Фильтрация", category_filter)

    # Измерение времени начисления налога
    measure("Налог", tax)

    # Измерение времени выполнения конвейера
    measure("Конвейер", pipeline)

# Точка входа в программу
if __name__ == "__main__":

    # Запуск профилирования
    main()