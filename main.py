# Подключение стандартных библиотек Python
import argparse
import json
import logging
import math
import sys

# Подключение класса для работы с файлами и папками
from pathlib import Path

# Подключение нового модуля логирования
from src.shoppingcli.logger import setup_logging

# Импорт функций и классов проекта
from src.shoppingcli import (
    create_discount_applier,
    create_category_filter,
    create_tax_calculator,
    ShoppingCart,
    CheckoutPipeline,
    show_items,
    __version__,
)

# Получение логгера проекта
logger = logging.getLogger("shoppingcli")

# Обработка аргументов командной строки
def parse_args():

    # Создание обработчика аргументов
    parser = argparse.ArgumentParser(
        description="Shopping CLI — обработка корзины покупок",
        epilog="Пример: python main.py -i data/input.json --percent 10",
    )

    # Обязательный путь к входному файлу
    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Путь к входному JSON-файлу",
    )

    # Путь к файлу для сохранения результата
    parser.add_argument(
        "-o", "--output",
        default="data/output.json",
        help="Путь к выходному JSON-файлу",
    )

    # Выбор режима работы программы
    parser.add_argument(
        "-m", "--mode",
        choices=["process", "analyze"],
        default="process",
        help="Режим работы программы",
    )

    # Включение подробного логирования
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Подробный вывод операций",
    )

    # Процент скидки
    parser.add_argument(
        "--percent",
        type=float,
        default=None,
        help="Процент скидки от 0 до 100",
    )

    # Категория для фильтрации товаров
    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help="Категория товаров",
    )

    # Ставка налога
    parser.add_argument(
        "--rate",
        type=float,
        default=None,
        help="Ставка налога, например 0.2",
    )

    # Получение введённых аргументов
    args = parser.parse_args()

    # Проверка корректности процента скидки
    if args.percent is not None:
        if not math.isfinite(args.percent) or not 0 <= args.percent <= 100:
            parser.error("Скидка должна быть от 0 до 100")

    # Проверка корректности ставки налога
    if args.rate is not None:
        if not math.isfinite(args.rate) or args.rate < 0:
            parser.error("Налог должен быть неотрицательным числом")

    # Проверка названия категории
    if args.category is not None:
        if not args.category.strip():
            parser.error("Категория не может быть пустой")

    # Возвращение проверенных аргументов
    return args

# Загрузка товаров из входного JSON-файла
def load_data(path):

    # Проверка существования файла
    if not path.is_file():
        raise FileNotFoundError(
            f"Файл не найден или является папкой: {path}"
        )

    # Чтение файла в кодировке UTF-8
    text = path.read_text(encoding="utf-8")

    # Обработка пустого файла
    if not text.strip():
        logger.warning("Входной файл пуст")
        return []

    # Преобразование JSON в объекты Python
    items = json.loads(text)

    # Проверка типа входных данных
    if not isinstance(items, list):
        raise ValueError(
            "JSON должен содержать список товаров"
        )

    # Проверка каждого товара
    for item in items:

        # Товар должен быть представлен словарём
        if not isinstance(item, dict):
            raise ValueError(
                "Товар должен быть словарём"
            )

        # Проверка наличия обязательных полей
        if not all(
            key in item
            for key in ("name", "price", "category")
        ):
            raise ValueError(
                "Отсутствуют обязательные поля товара"
            )

        # Проверка типа названия товара
        if not isinstance(item["name"], str):
            raise ValueError(
                "Название должно быть строкой"
            )

        # Запрет пустого названия
        if not item["name"].strip():
            raise ValueError(
                "Название не может быть пустым"
            )

        # Проверка типа категории
        if not isinstance(item["category"], str):
            raise ValueError(
                "Категория должна быть строкой"
            )

        # Запрет пустой категории
        if not item["category"].strip():
            raise ValueError(
                "Категория не может быть пустой"
            )

        # Получение цены товара
        price = item["price"]

        # Проверка числового типа цены
        if type(price) not in (int, float):
            raise ValueError(
                "Цена должна быть числом"
            )

        # Запрет отрицательных и бесконечных значений
        if not math.isfinite(price) or price < 0:
            raise ValueError(
                "Некорректная цена товара"
            )

        # Запись подробной информации о проверке
        logger.debug(
            "Товар прошёл проверку: %s",
            item["name"]
        )

    # Возвращение проверенного списка товаров
    return items

# Сохранение обработанных товаров в JSON-файл
def save_data(path, items):

    # Создание выходной папки при необходимости
    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Запись результата в файл
    with path.open("w", encoding="utf-8") as file:
        json.dump(
            items,
            file,
            ensure_ascii=False,
            indent=4,
            allow_nan=False,
        )

    # Запись подробной информации о сохранении
    logger.debug(
        "Записано товаров: %s",
        len(items)
    )

# Формирование списка операций обработки товаров
def build_operations(args):

    # Создание пустого списка операций
    operations = []

    # Добавление операции применения скидки
    if args.percent is not None:
        operations.append(
            create_discount_applier(args.percent)
        )

        # Запись информации о скидке
        logger.debug(
            "Добавлена скидка: %s%%",
            args.percent
        )

    # Добавление фильтрации по категории
    if args.category is not None:
        operations.append(
            create_category_filter(args.category)
        )

        # Запись информации о категории
        logger.debug(
            "Добавлена фильтрация: %s",
            args.category
        )

    # Добавление операции начисления налога
    if args.rate is not None:
        operations.append(
            create_tax_calculator(args.rate)
        )

        # Запись информации о налоге
        logger.debug(
            "Добавлена ставка налога: %s",
            args.rate
        )

    # Предупреждение при отсутствии операций
    if not operations:
        logger.warning(
            "Фильтры не заданы — "
            "возвращаются исходные данные"
        )

    # Запись количества созданных операций
    logger.debug(
        "Количество операций: %s",
        len(operations)
    )

    # Возвращение списка операций
    return operations

# Режим обработки данных через конвейер
def mode_process(data, args):

    # Запись информации о выбранном режиме
    logger.info("Запущен режим обработки")

    # Получение списка операций
    operations = build_operations(args)

    # Создание конвейера обработки
    pipeline = CheckoutPipeline(operations)

    # Последовательное выполнение операций
    result = pipeline.process(data)

    # Запись количества обработанных товаров
    logger.info(
        "Обработка завершена. Товаров: %s",
        len(result)
    )

    # Возвращение результата
    return result

# Режим анализа корзины покупок
def mode_analyze(data, args):

    # Запись информации о выбранном режиме
    logger.info("Запущен режим анализа")

    # Получение списка операций
    operations = build_operations(args)

    # Создание объекта класса ShoppingCart
    cart = ShoppingCart(data)

    # Применение операций к корзине
    for operation in operations:

        # Выполнение операции
        cart(operation)

        # Запись названия операции
        logger.debug(
            "Операция: %s",
            operation.__name__
        )

        # Запись количества оставшихся товаров
        logger.debug(
            "Товаров осталось: %s",
            len(cart)
        )

        # Запись промежуточного результата
        logger.debug(
            "Содержимое корзины: %s",
            cart.get_items()
        )

    # Вывод информации о корзине
    logger.info("Корзина: %s", cart)

    # Вывод количества товаров
    logger.info(
        "Количество товаров: %s",
        len(cart)
    )

    # Вывод истории выполненных операций
    logger.info(
        "История операций: %s",
        ", ".join(cart.history())
    )

    # Возвращение обработанного списка товаров
    return cart.get_items()

# Главная функция программы
def main() -> int:

    # Получение аргументов командной строки
    args = parse_args()

    # Настройка логирования в консоль и файл
    try:
        setup_logging(
            Path("data/app.log"),
            args.verbose
        )

    # Обработка ошибки создания журнала
    except OSError as error:
        logging.basicConfig(
            level=logging.ERROR,
            format="[%(levelname)s] %(message)s"
        )

        logging.error(
            "Ошибка создания журнала: %s",
            error
        )

        # Код ошибки записи
        return 2

    # Запись информации о запуске программы
    logger.info(
        "Запуск Shopping CLI %s",
        __version__
    )

    # Запись аргументов командной строки
    logger.debug(
        "Аргументы: %s",
        vars(args)
    )

    # Создание объектов путей
    input_path = Path(args.input)
    output_path = Path(args.output)

    # Начальный код успешного завершения
    exit_code = 0

    try:

        # Загрузка входных данных
        try:
            data = load_data(input_path)

        # Обработка ошибки чтения файла
        except OSError as error:
            logger.error(
                "Ошибка чтения: %s",
                error
            )

            exit_code = 1
            return exit_code

        # Обработка неправильного формата данных
        except (ValueError, OverflowError) as error:
            logger.error(
                "Ошибка формата данных: %s",
                error
            )

            exit_code = 3
            return exit_code

        # Запись информации о загруженном файле
        logger.info(
            "Загружен файл: %s",
            input_path
        )

        # Запись количества загруженных товаров
        logger.info(
            "Количество загруженных товаров: %s",
            len(data)
        )

        # Запись выбранного режима работы
        logger.info(
            "Режим работы: %s",
            args.mode
        )

        # Выбор режима обработки данных
        if args.mode == "process":
            result = mode_process(data, args)

        # Выбор режима анализа данных
        else:
            result = mode_analyze(data, args)

        # Вывод итогового списка товаров
        logger.info("Итоговые товары:")
        show_items(result)

        # Сохранение результата
        try:
            save_data(output_path, result)

        # Обработка ошибки записи
        except (OSError, ValueError) as error:
            logger.error(
                "Ошибка записи: %s",
                error
            )

            exit_code = 2
            return exit_code

        # Сообщение об успешном сохранении
        logger.info(
            "Результат сохранён: %s",
            output_path
        )

        # Возвращение кода завершения
        return exit_code

    # Запись информации о завершении программы
    finally:
        logger.info(
            "Завершение программы. Код выхода: %s",
            exit_code
        )

# Точка входа в программу
if __name__ == "__main__":

    # Запуск программы с кодом завершения
    sys.exit(main())
