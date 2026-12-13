\# Shopping CLI



!\[Python](https://img.shields.io/badge/Python-3.13-blue)

!\[License](https://img.shields.io/badge/License-MIT-green)

!\[Version](https://img.shields.io/badge/Version-1.0.0-orange)



Консольное приложение для обработки корзины покупок.

Позволяет применять скидки, фильтровать товары по категориям,

начислять налог и анализировать содержимое корзины.



\## 1. Описание проекта



Лабораторная работа №10.

Рефакторинг лабораторной работы №8 и разработка

консольного приложения с использованием argparse.



\## 2. Вариант задания



\- Вариант: 12 (Closure\_6).

\- Предметная область: корзина покупок.

\- Входные данные: список словарей с информацией о товарах.

\- Операции: скидка, фильтрация по категории, начисление налога.



\## 3. Выбор формата данных



Для хранения данных используется JSON, поскольку этот формат

поддерживает списки и словари, удобен для чтения и обработки

средствами стандартной библиотеки Python.



\## 4. Структура проекта



text

shopping-cli/

├── data/

│   └── input.json

├── examples/

│   └── demo\_usage.sh

├── src/

│   └── shoppingcli/

│       ├── \_\_init\_\_.py

│       ├── factories/

│       │   ├── \_\_init\_\_.py

│       │   └── transformers.py

│       ├── decorators/

│       │   ├── \_\_init\_\_.py

│       │   └── tools.py

│       ├── analyzers/

│       │   ├── \_\_init\_\_.py

│       │   └── analyzer.py

│       └── pipeline/

│           ├── \_\_init\_\_.py

│           └── processor.py

├── tests/

│   ├── \_\_init\_\_.py

│   ├── test\_factories.py

│   ├── test\_decorators.py

│   ├── test\_analyzers.py

│   └── test\_pipeline.py

├── main.py

├── README.md

├── REPORT.md

├── requirements.txt

├── LICENSE

└── .gitignore



\## 5. Установка и требования



Для запуска рекомендуется Python 3.13.



Внешние библиотеки не требуются.

Используется стандартная библиотека Python.



Клонирование репозитория:

git clone https://github.com/Viktriti/shopping-cli.git

cd shopping-cli





Проверка версии Python:

python --version





\## 6. Примеры запуска



Получение справки:

python main.py --help





Применение скидки 10 процентов:

python main.py -i data/input.json --percent 10





Фильтрация по категории:

python main.py -i data/input.json --category "Одежда"





Начисление налога 20 процентов:

python main.py -i data/input.json --rate 0.2





Обработка корзины с подробным выводом:

python main.py -i data/input.json -m process --percent 10 --category "Одежда" --rate 0.2 -v





Анализ корзины:



python main.py -i data/input.json -m analyze --percent 15 -v





Сохранение результата в указанный файл:

python main.py -i data/input.json -o data/output.json





\## 7. Формат входных данных



Входной файл содержит список товаров в формате JSON.



Пример:



json

\[

&#x20;   {

&#x20;       "name": "Футболка",

&#x20;       "price": 2000,

&#x20;       "category": "Одежда"

&#x20;   },

&#x20;   {

&#x20;       "name": "Джинсы",

&#x20;       "price": 5000,

&#x20;       "category": "Одежда"

&#x20;   }

]





Поля товара:



\- name — название товара.

\- price — неотрицательная числовая цена.

\- category — категория товара.



Результат сохраняется в JSON-файл.

Журнал работы записывается в data/app.log.



\## 8. Аргументы командной строки



| Аргумент | Тип | Назначение | Значение по умолчанию |

|---|---|---|---|

| -i, --input | str | Входной файл | Обязательный |

| -o, --output | str | Выходной файл | data/output.json |

| -m, --mode | str | Режим process или analyze | process |

| -v, --verbose | flag | Подробный вывод | False |

| --percent | float | Процент скидки от 0 до 100 | None |

| --category | str | Категория товаров | None |

| --rate | float | Ставка налога | None |

| -h, --help | flag | Вывод справки | — |



Режим process выполняет последовательную обработку товаров.



Режим analyze использует класс ShoppingCart и выводит

информацию о корзине и историю операций.



\### Коды завершения



| Код | Значение |

|---|---|

| 0 | Успешное выполнение |

| 1 | Ошибка чтения входного файла |

| 2 | Ошибка записи или аргументов |

| 3 | Некорректный формат входных данных |



\##9. Тестирование



Для автоматического тестирования используется unittest.



Команда запуска:

python -m unittest discover -s tests -v





Тестируются фабрики, декораторы, класс ShoppingCart

и класс CheckoutPipeline.



Результаты проверок представлены в REPORT.md.



\##10.

Студент : Плюснина Виктория

Группа ИТ-3

Лабораторная работа №10.



Репозиторий:

https://github.com/Viktriti/shopping-cli



Лицензия: MIT.



\#Лабораторная работа №11



\##Логирование



Для ведения журнала работы программы используется стандартный модуль Python logging.



Настройка логирования реализована в файле src/shoppingcli/logger.py.



Поддерживаемые уровни логирования:



DEBUG — подробная информация о выполнении программы;



INFO — основные действия программы;



WARNING — предупреждения;



ERROR — сообщения об ошибках.



Сообщения записываются в консоль и файл data/app.log.



Формат сообщений:



\[YYYY-MM-DD HH:MM:SS] \[LEVEL] сообщение



Обычный запуск:



python main.py -i data/input.json -m process --percent 15



Запуск с подробным логированием:



python main.py -i data/input.json -m process --percent 15 -v



\##Отладка



Для обнаружения логических ошибок используется встроенный отладчик Python pdb.



Запуск отладчика:



python -m pdb debugging/buggy\_shopping.py



Основные команды отладчика:



b — установка точки останова;



c — продолжение выполнения;



n — пошаговое выполнение;



p — просмотр значений переменных;



l — просмотр исходного кода;



q — завершение отладки.



В предоставленном скрипте были обнаружены и исправлены семь логических ошибок.



Запуск исправленного скрипта:



python debugging/buggy\_shopping.py



Подробное описание ошибок приведено в REPORT\_DEBUGGING.md.



\##Профилирование



Для исследования производительности используются модули cProfile и timeit.



Профилирование режима обработки:



python -m cProfile -s cumulative main.py -i data/input.json -m process --percent 15



Профилирование режима анализа:



python -m cProfile -s cumulative main.py -i data/input.json -m analyze --percent 15



Измерение времени выполнения операций:



python benchmark.py



Результаты измерений приведены в REPORT\_PROFILING.md.



Проверка работоспособности



Запуск автоматических тестов:



python -m unittest discover -s tests -v



\# Лабораторная работа №12. Модульное тестирование



Для автоматического тестирования проекта используется библиотека pytest.



\### Установка зависимостей



python -m pip install -r requirements.txt





\###Тестирование



Запуск всех тестов проекта:



python -m pytest tests/ -v





Запуск тестов отдельных модулей:



python -m pytest tests/test\_factories.py -v

python -m pytest tests/test\_decorators.py -v

python -m pytest tests/test\_analyzers.py -v

python -m pytest tests/test\_pipeline.py -v

python -m pytest tests/test\_edge\_cases.py -v





\##Покрытие кода



Запуск тестирования с измерением покрытия:



python -m coverage run --source=src -m pytest tests/ -v



Просмотр результатов:



python -m coverage report -m



Создание HTML-отчёта:



python -m coverage html



Открытие HTML-отчёта в Windows:



start htmlcov\\index.html



\###Результаты



\- Всего тестов: 77.

\- Успешно пройдено: 77.

\- Не пройдено: 0.

\- Общее покрытие кода: 83%.

\- Минимальное требуемое покрытие: 70%.



Подробный отчёт представлен в файле REPORT\_LAB12.md.



Версия лабораторной работы №11 сохранена под меткой lab11-complete.

