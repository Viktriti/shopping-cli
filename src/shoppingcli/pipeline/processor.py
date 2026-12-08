# Подключение модуля логирования
import logging

# Импорт класса корзины покупок
from ..analyzers import ShoppingCart

# Получение логгера проекта
logger = logging.getLogger("shoppingcli")

# Функция вывода списка товаров
def show_items(items: list[dict]) -> None:
    """Выводит список товаров."""

    # Проверка наличия товаров
    if not items:

        # Запись предупреждения
        logger.warning("Товары не найдены.")
        return

    # Перебор товаров с нумерацией
    for i, item in enumerate(items, 1):

        # Запись названия, цены и категории товара
        logger.info(
            "%s. %s — %.2f (%s)",
            i,
            item["name"],
            item["price"],
            item["category"]
        )

# Класс конвейера обработки товаров
class CheckoutPipeline:
    """Конвейер обработки корзины покупок."""

    # Конструктор класса
    def __init__(self, operations):

        # Сохранение списка операций
        self.operations = list(operations)

    # Метод последовательной обработки товаров
    def process(self, items: list[dict]) -> list[dict]:

        # Запись информации о начале обработки
        logger.debug(
            "Начало обработки. Товаров: %s",
            len(items)
        )

        # Перебор всех операций конвейера
        for operation in self.operations:

            # Выполнение текущей операции
            items = operation(items)

            # Запись названия выполненной операции
            logger.debug(
                "Операция: %s",
                operation.__name__
            )

            # Запись количества товаров после обработки
            logger.debug(
                "Количество товаров: %s",
                len(items)
            )

            # Запись промежуточного результата
            logger.debug(
                "Результат: %s",
                items
            )

        # Запись информации о завершении обработки
        logger.debug("Обработка завершена")

        # Возвращение итогового списка товаров
        return items

    # Метод определения количества операций
    def __len__(self) -> int:
        return len(self.operations)

    # Метод для перебора операций конвейера
    def __iter__(self):
        return iter(self.operations)