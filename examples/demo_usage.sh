#!/bin/bash

# Вывод справки по аргументам программы
python main.py --help

# Применение скидки 10 процентов
python main.py -i data/input.json --percent 10

# Фильтрация товаров по категории
python main.py -i data/input.json --category "Одежда"

# Начисление налога 20 процентов
python main.py -i data/input.json --rate 0.2

# Обработка корзины с подробным выводом
python main.py -i data/input.json -m process --percent 10 --category "Одежда" --rate 0.2 -v

# Анализ корзины покупок
python main.py -i data/input.json -m analyze --percent 15 -v

# Проверка обработки отсутствующего файла
python main.py -i data/unknown.json