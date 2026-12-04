# Подключение стандартных библиотек Python
import argparse
import json
import logging
import math
import sys

# Работа с путями к файлам и папкам
from pathlib import Path

# Управление выводом информации в консоль
from contextlib import redirect_stdout
from io import StringIO

# Импорт функций и классов из лабораторной работы №8
from src.shoppingcli import (
    create_discount_applier,
    create_category_filter,
    create_tax_calculator,
    ShoppingCart,
    CheckoutPipeline,
    show_items,
    __version__,
)

# Настройка журнала работы программы
def setup_logging(verbose):
    log_path = Path("data/app.log")

    # Создание папки для журнала, если она отсутствует
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Настройка формата и уровня логирования
    logging.basicConfig(
        filename=log_path,
        filemode="a",
        encoding="utf-8",
        level=logging.DEBUG if verbose else logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

# Запись сообщения в журнал
def write_log(message, level=logging.INFO):
    logging.log(level, message)

# Обработка аргументов командной строки
def parse_args():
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

    # Включение подробного вывода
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
        print("Предупреждение: входной файл пуст")
        write_log("Входной файл пуст", logging.WARNING)
        return []

    # Преобразование JSON в объекты Python
    items = json.loads(text)

    # Проверка типа входных данных
    if not isinstance(items, list):
        raise ValueError("JSON должен содержать список товаров")

    # Проверка каждого товара
    for item in items:
        # Товар должен быть представлен словарём
        if not isinstance(item, dict):
            raise ValueError("Товар должен быть словарём")

        # Проверка наличия обязательных полей
        if not all(
            key in item for key in ("name", "price", "category")
        ):
            raise ValueError("Отсутствуют обязательные поля товара")

        # Проверка названия товара
        if not isinstance(item["name"], str):
            raise ValueError("Название должно быть строкой")

        if not item["name"].strip():
            raise ValueError("Название не может быть пустым")

        # Проверка категории товара
        if not isinstance(item["category"], str):
            raise ValueError("Категория должна быть строкой")

        if not item["category"].strip():
            raise ValueError("Категория не может быть пустой")

        # Проверка цены товара
        price = item["price"]

        if type(price) not in (int, float):
            raise ValueError("Цена должна быть числом")

        # Запрет отрицательных и бесконечных значений
        if not math.isfinite(price) or price < 0:
            raise ValueError("Некорректная цена товара")

    return items

# Сохранение обработанных товаров в JSON-файл
def save_data(path, items):

    # Создание выходной папки при необходимости
    path.parent.mkdir(parents=True, exist_ok=True)

    # Запись результата в файл
    with path.open("w", encoding="utf-8") as file:
        json.dump(
            items,
            file,
            ensure_ascii=False,
            indent=4,
            allow_nan=False,
        )

# Формирование списка операций обработки товаров
def build_operations(args):
    operations = []

    # Добавление операции применения скидки
    if args.percent is not None:
        operations.append(
            create_discount_applier(args.percent)
        )

    # Добавление фильтрации по категории
    if args.category is not None:
        operations.append(
            create_category_filter(args.category)
        )

    # Добавление операции начисления налога
    if args.rate is not None:
        operations.append(
            create_tax_calculator(args.rate)
        )

    # Предупреждение при отсутствии операций
    if not operations:
        message = (
            "Фильтры не заданы — возвращаются исходные данные"
        )
        print("Предупреждение:", message)
        write_log(message, logging.WARNING)

    return operations

# Режим обработки данных через конвейер
def mode_process(data, args):

    # Получение списка операций
    operations = build_operations(args)
    result = data

    # Последовательное выполнение операций
    for operation in operations:
        pipeline = CheckoutPipeline([operation])

        # Подробный вывод при наличии флага verbose
        if args.verbose:
            result = pipeline.process(result)
        else:
            # Скрытие промежуточных результатов
            with redirect_stdout(StringIO()):
                result = pipeline.process(result)

        # Запись результата операции в журнал
        write_log(
            f"Операция {operation.__name__}: "
            f"товаров осталось {len(result)}"
        )

    return result

# Режим анализа корзины покупок
def mode_analyze(data, args):
    operations = build_operations(args)

    # Создание объекта класса ShoppingCart
    cart = ShoppingCart(data)

    # Применение операций к корзине
    for operation in operations:
        cart(operation)

        # Запись информации об операции
        write_log(
            f"Операция {operation.__name__}: "
            f"товаров осталось {len(cart)}"
        )

        # Вывод промежуточных результатов
        if args.verbose:
            print("\nОперация:", operation.__name__)
            show_items(cart.get_items())

    # Вывод информации о корзине
    print(cart)
    print("Количество товаров:", len(cart))
    print("История операций:", ", ".join(cart.history()))

    # Возвращение обработанного списка товаров
    return cart.get_items()

# Главная функция программы
def main() -> int:

    # Получение аргументов командной строки
    args = parse_args()

    # Настройка журнала
    try:
        setup_logging(args.verbose)
    except OSError as error:
        print("Ошибка создания журнала:", error)
        return 2

    # Запись информации о запуске программы
    write_log(f"Запуск Shopping CLI {__version__}")
    write_log(f"Аргументы: {vars(args)}")

    # Создание объектов путей
    input_path = Path(args.input)
    output_path = Path(args.output)

    # Код успешного завершения программы
    exit_code = 0

    try:

        # Загрузка входных данных
        try:
            data = load_data(input_path)

        # Обработка ошибки чтения файла
        except OSError as error:
            print("Ошибка чтения:", error)
            write_log(str(error), logging.ERROR)
            exit_code = 1
            return exit_code

        # Обработка неправильного формата данных
        except (ValueError, OverflowError) as error:
            print("Ошибка формата данных:", error)
            write_log(str(error), logging.ERROR)
            exit_code = 3
            return exit_code

        # Запись информации о загруженных данных
        write_log(f"Загружен файл: {input_path}")
        write_log(f"Количество загруженных товаров: {len(data)}")
        write_log(f"Режим работы: {args.mode}")

        # Выбор режима работы
        if args.mode == "process":
            result = mode_process(data, args)
        else:
            result = mode_analyze(data, args)

        # Вывод итогового списка товаров
        print("\nИтоговые товары:")
        show_items(result)

        # Сохранение результата
        try:
            save_data(output_path, result)

        # Обработка ошибки записи
        except (OSError, ValueError) as error:
            print("Ошибка записи:", error)
            write_log(str(error), logging.ERROR)
            exit_code = 2
            return exit_code

        # Сообщение об успешном сохранении
        print(f"\nРезультат сохранён в {output_path}")
        write_log(f"Результат сохранён: {output_path}")

        return exit_code

    # Запись информации о завершении программы
    finally:
        write_log(f"Завершение программы. Код выхода: {exit_code}")

# Точка входа в программу
if __name__ == "__main__":
    sys.exit(main())
