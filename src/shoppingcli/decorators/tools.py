# Подключение модуля логирования
import logging

# Подключение wraps для сохранения имени исходной функции
from functools import wraps

# Получение логгера проекта
logger = logging.getLogger("shoppingcli")

# Декоратор для логирования вызовов функций
def log_calls(func):

    # Сохранение имени и метаданных исходной функции
    func
    def wrapper(*args, **kwargs):

        # Запись имени вызываемой функции
        logger.debug("Вызов функции: %s", func.__name__)

        # Запись переданных аргументов
        logger.debug("Аргументы: %s, %s", args, kwargs)

        # Выполнение исходной функции
        result = func(*args, **kwargs)

        # Запись результата выполнения
        logger.debug("Результат: %s", result)

        # Возвращение результата
        return result

    # Возвращение функции-обёртки
    return wrapper

# Декоратор для подсчёта количества вызовов функции
def count_calls(func):

    func
    def wrapper(*args, **kwargs):

        # Увеличение счётчика при каждом вызове
        wrapper.call_count += 1

        # Выполнение исходной функции
        return func(*args, **kwargs)

    # Начальное значение счётчика
    wrapper.call_count = 0

    # Возвращение функции-обёртки
    return wrapper

# Декоратор повторного выполнения функции при ошибке
def retry(times=3):

    # Проверка допустимого количества попыток
    if times < 1:
        raise ValueError(
            "Количество попыток должно быть положительным"
        )

    # Создание декоратора
    def decorator(func):

        func
        def wrapper(*args, **kwargs):

            # Цикл повторных попыток
            for i in range(times):

                try:
                    # Выполнение исходной функции
                    return func(*args, **kwargs)

                except Exception as e:

                    # Запись предупреждения о неудачной попытке
                    logger.warning(
                        "Попытка %s: %s", i + 1, e
                    )

                    # Проверка последней попытки
                    if i == times - 1:

                        # Запись сообщения об ошибке
                        logger.error(
                            "Все попытки исчерпаны"
                        )

                        # Передача исключения дальше
                        raise

        # Возвращение функции-обёртки
        return wrapper

    # Возвращение декоратора
    return decorator