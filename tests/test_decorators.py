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
