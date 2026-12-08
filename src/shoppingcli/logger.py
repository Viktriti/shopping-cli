 # Подключение стандартного модуля логирования
import logging

# Подключение класса для работы с путями
from pathlib import Path

# Функция настройки логирования
# log_file — путь к файлу журнала
# verbose — включение подробного режима
def setup_logging(
    log_file: Path,
    verbose: bool = False
) -> logging.Logger:

    # Создание логгера проекта
    logger = logging.getLogger("shoppingcli")

    # Разрешение всех уровней логирования
    logger.setLevel(logging.DEBUG)

    # Предотвращение повторного вывода сообщений
    logger.propagate = False

    # Удаление старых обработчиков
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    # Выбор уровня логирования для консоли
    if verbose:
        console_level = logging.DEBUG
    else:
        console_level = logging.INFO

    # Настройка формата сообщений
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Создание обработчика для вывода в консоль
    console_handler = logging.StreamHandler()

    # Установка уровня логирования консоли
    console_handler.setLevel(console_level)

    # Установка формата сообщений консоли
    console_handler.setFormatter(formatter)

    # Создание папки для файла журнала
    log_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Создание обработчика для записи в файл
    # Режим a добавляет новые записи в конец файла
    file_handler = logging.FileHandler(
        log_file,
        mode="a",
        encoding="utf-8"
    )

    # В файл записываются сообщения всех уровней
    file_handler.setLevel(logging.DEBUG)

    # Установка формата записей в файле
    file_handler.setFormatter(formatter)

    # Подключение обработчика консоли
    logger.addHandler(console_handler)

    # Подключение файлового обработчика
    logger.addHandler(file_handler)

    # Возвращение настроенного логгера
    return logger