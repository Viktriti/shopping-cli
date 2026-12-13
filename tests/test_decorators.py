import unittest

from src.shoppingcli.decorators import (
    log_calls,
    count_calls,
    retry,
)

class TestDecorators(unittest.TestCase):

    def test_log_calls(self):
        @log_calls
        def add(a, b):
            return a + b

        self.assertEqual(add(2, 3), 5)

    def test_count_calls(self):
        @count_calls
        def example():
            return "OK"

        example()
        example()

        self.assertEqual(example.call_count, 2)

    def test_retry(self):
        attempts = []

        @retry(times=3)
        def example():
            attempts.append(1)

            if len(attempts) < 3:
                raise ValueError("Ошибка")

            return "OK"

        self.assertEqual(example(), "OK")
        self.assertEqual(len(attempts), 3)

if __name__ == "__main__":
    unittest.main()

# Дополнительные тесты для лабораторной работы 12
import pytest
import logging

# Проверка возвращаемого результата.
# Декоратор должен записывать информацию о вызове,
# не изменяя результат исходной функции.
def test_log_calls_returns_result():
    @log_calls
    def multiply(a, b):
        return a * b

    assert multiply(3, 4) == 12

# Проверка записи информации в журнал.
# caplog — встроенная фикстура pytest для перехвата логов.
# monkeypatch временно изменяет настройку логгера,
# чтобы pytest мог получить его сообщения.
def test_log_calls_writes_log(caplog, monkeypatch):
    logger = logging.getLogger("shoppingcli")
    monkeypatch.setattr(logger, "propagate", True)

    @log_calls
    def calculate():
        return 10

    # Перехватываем сообщения уровня DEBUG.
    with caplog.at_level(logging.DEBUG, logger="shoppingcli"):
        calculate()

    # Проверяем наличие имени функции и её результата
    # среди записанных сообщений.
    assert "Вызов функции: calculate" in caplog.text
    assert "Результат: 10" in caplog.text

# Проверка начального значения счётчика.
# До первого вызова функции количество вызовов
# должно быть равно нулю.
def test_count_calls_initial():
    @count_calls
    def example():
        return "OK"

    assert example.call_count == 0

# Проверка увеличения счётчика.
# После каждого вызова значение call_count
# должно увеличиваться на единицу.
def test_count_calls_increments():
    @count_calls
    def example():
        return "OK"

    example()
    assert example.call_count == 1

    example()
    example()
    assert example.call_count == 3

# Проверка независимости счётчиков.
# Каждая декорированная функция должна иметь
# собственный счётчик количества вызовов.
def test_count_calls_independent():
    @count_calls
    def first():
        return 1

    @count_calls
    def second():
        return 2

    first()
    first()
    second()

    assert first.call_count == 2
    assert second.call_count == 1

# Проверка успешного выполнения после ошибок.
# Первые две попытки завершаются исключением,
# третья должна вернуть результат.
def test_retry_succeeds_after_failures():
    attempts = []

    @retry(times=3)
    def example():
        attempts.append(1)

        if len(attempts) < 3:
            raise ValueError("Ошибка")

        return "OK"

    assert example() == "OK"
    assert len(attempts) == 3

# Проверка исчерпания всех попыток.
# Если функция постоянно вызывает исключение,
# декоратор должен передать его дальше после
# выполнения заданного количества попыток.
def test_retry_raises_after_all_attempts():
    attempts = []

    @retry(times=3)
    def example():
        attempts.append(1)
        raise ValueError("Ошибка")

    # pytest.raises проверяет, что при вызове
    # действительно возникает ожидаемое исключение.
    with pytest.raises(ValueError, match="Ошибка"):
        example()

    assert len(attempts) == 3

# Проверка недопустимого количества попыток.
# Количество попыток должно быть положительным.
def test_retry_invalid_attempts():
    with pytest.raises(ValueError):
        retry(times=0)

# Проверка сохранения метаданных исходной функции.
# Параметризация позволяет проверить все три декоратора.
# functools.wraps должен сохранять имя и документацию.
@pytest.mark.parametrize("decorator", [
    log_calls,
    count_calls,
    retry(times=3)
])
def test_decorator_preserves_metadata(decorator):
    @decorator
    def example():
        """Описание исходной функции."""
        return "OK"

    assert example.__name__ == "example"
    assert example.__doc__ == "Описание исходной функции."
