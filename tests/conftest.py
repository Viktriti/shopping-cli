# Подключение библиотеки тестирования
import pytest

# Фикстура для подготовки тестовых данных
@pytest.fixture
def sample_items():
    return [
        {
            "name": "Футболка",
            "price": 2000.0,
            "category": "Одежда"
        },
        {
            "name": "Джинсы",
            "price": 5000.0,
            "category": "Одежда"
        },
        {
            "name": "Книга",
            "price": 1500.0,
            "category": "Книги"
        },
        {
            "name": "Наушники",
            "price": 8000.0,
            "category": "Электроника"
        },
        {
            "name": "Рюкзак",
            "price": 3500.0,
            "category": "Аксессуары"
        }
    ]