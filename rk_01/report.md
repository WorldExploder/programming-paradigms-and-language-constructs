# Рубежный контроль № 1

## Вариант 17: Дирижёр и Оркестр

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Создать два класса предметной области и класс связи, списки из 3–5 объектов, связи 1:N и M:N и запросы с использованием функциональных возможностей Python.

## Решение

Conductor содержит ID, фамилию, зарплату и ID основного оркестра. Orchestra содержит ID и название. ConductorOrchestra связывает записи M:N. Основной набор А: связанные записи по оркестрам; суммы зарплат по убыванию; оркестры со словом «оркестр» и дирижёры по M:N. Номер 17 определяет предметную область, буква не указана в прежних данных, поэтому по умолчанию выбран А, а все А–Е доступны через --queries. Агрегаты используют ID; одинаковые названия не смешивают группы.

## Запуск

```bash
python -m rk_01.main
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m rk_01.main
Задание А1
[('Андреев', 80000, 'Академический оркестр'),
 ('Сидоренко', 90000, 'Академический оркестр'),
 ('Петров', 100000, 'Камерный оркестр'),
 ('Иванов', 120000, 'Симфонический оркестр'),
 ('Алексеев', 110000, 'Симфонический оркестр')]
Задание А2
[('Симфонический оркестр', 230000),
 ('Академический оркестр', 170000),
 ('Камерный оркестр', 100000)]
Задание А3
[('Академический оркестр', ['Андреев', 'Сидоренко']),
 ('Камерный оркестр', ['Андреев', 'Петров']),
 ('Симфонический оркестр', ['Иванов'])]

```

## Проверка

```text
$ python -m unittest rk_01.test_variants -v
test_all_aggregates (rk_01.test_variants.VariantTests.test_all_aggregates) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK

```

## Текст программы

### rk_01/data.py

```python
if __package__:
    from .models import Conductor, Orchestra, ConductorOrchestra
else:
    from models import Conductor, Orchestra, ConductorOrchestra


def sample_data():
    orchestras = [Orchestra(1, 'Академический оркестр'),
                  Orchestra(2, 'Камерный оркестр'),
                  Orchestra(3, 'Симфонический оркестр')]
    conductors = [Conductor(1, 'Андреев', 80000, 1),
                  Conductor(2, 'Петров', 100000, 2),
                  Conductor(3, 'Иванов', 120000, 3),
                  Conductor(4, 'Сидоренко', 90000, 1),
                  Conductor(5, 'Алексеев', 110000, 3)]
    links = [ConductorOrchestra(1, 1), ConductorOrchestra(1, 4),
             ConductorOrchestra(2, 2), ConductorOrchestra(2, 1),
             ConductorOrchestra(3, 3)]
    return conductors, orchestras, links
```

### rk_01/main.py

```python
import argparse
from pprint import pprint
if __package__:
    from .data import sample_data
else:
    from data import sample_data
if __package__:
    from .queries import run_queries
else:
    from queries import run_queries


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='РК-1, вариант предметной области 17')
    parser.add_argument('--queries', choices=list('АБВГДЕ') + ['all'], default='А')
    args = parser.parse_args()
    letters = 'АБВГДЕ' if args.queries == 'all' else args.queries
    for letter in letters:
        for index, result in enumerate(run_queries(letter, *sample_data()), 1):
            print(f'Задание {letter}{index}')
            pprint(result, width=88, sort_dicts=False)
```

### rk_01/models.py

```python
from dataclasses import dataclass


@dataclass
class Conductor:
    id: int
    surname: str
    salary: int
    orchestra_id: int


@dataclass
class Orchestra:
    id: int
    name: str


@dataclass
class ConductorOrchestra:
    orchestra_id: int
    conductor_id: int
```

### rk_01/queries.py

```python
"""Чистые запросы. Все связи и агрегаты вычисляются по ID."""
import re


def one_to_many(conductors, orchestras):
    return [(c.surname, c.salary, o.name) for o in orchestras
            for c in conductors if c.orchestra_id == o.id]


def many_to_many(conductors, orchestras, links):
    return [(c.surname, c.salary, o.name) for link in links
            for o in orchestras for c in conductors
            if link.orchestra_id == o.id and link.conductor_id == c.id]


def salary_statistics(conductors, orchestras, operation):
    operations = {'sum': sum, 'min': min, 'max': max, 'count': len,
                  'average': lambda xs: sum(xs) / len(xs),
                  'rounded_average': lambda xs: round(sum(xs) / len(xs), 2)}
    if operation not in operations:
        raise ValueError('Неизвестный агрегат')
    result = []
    for o in orchestras:
        salaries = [c.salary for c in conductors if c.orchestra_id == o.id]
        if salaries or operation == 'count':
            result.append((o.name, operations[operation](salaries)))
    return sorted(result, key=lambda row: row[1], reverse=operation == 'sum')


def grouped(conductors, orchestras, predicate, links=None):
    # Список пар сохраняет разные оркестры с одинаковыми названиями.
    return [(o.name, [c.surname for c in conductors
                     if (c.orchestra_id == o.id if links is None else
                         any(l.orchestra_id == o.id and l.conductor_id == c.id for l in links))])
            for o in orchestras if predicate(o.name.casefold())]


def run_queries(letter, conductors, orchestras, links):
    one = one_to_many(conductors, orchestras)
    many = many_to_many(conductors, orchestras, links)
    has_word = lambda name: 'оркестр' in re.findall(r'\w+', name)
    starts_a = lambda name: name.startswith('а')
    stats = lambda op: salary_statistics(conductors, orchestras, op)
    if letter == 'А':
        return (sorted(one, key=lambda row: row[2]), stats('sum'),
                grouped(conductors, orchestras, has_word, links))
    if letter == 'Б':
        return (sorted(one, key=lambda row: row[0]), stats('count'),
                [row for row in many if row[0].casefold().endswith('ов')])
    if letter == 'В':
        return ([row for row in one if row[0].casefold().startswith('а')], stats('min'),
                sorted(many, key=lambda row: row[0]))
    if letter == 'Г':
        return (grouped(conductors, orchestras, starts_a), stats('max'),
                sorted(many, key=lambda row: row[2]))
    if letter == 'Д':
        return ([row for row in one if row[0].casefold().endswith('ов')], stats('average'),
                grouped(conductors, orchestras, starts_a, links))
    if letter == 'Е':
        return (grouped(conductors, orchestras, has_word), stats('rounded_average'),
                [row for row in many if row[0].casefold().startswith('а')])
    raise ValueError('Допустимы наборы А, Б, В, Г, Д, Е')
```

### rk_01/test_variants.py

```python
import unittest
from .data import sample_data
from .queries import run_queries

class VariantTests(unittest.TestCase):
    def test_all_aggregates(self):
        expected = {'А': [230000, 170000, 100000], 'Б': [1, 2, 2], 'В': [80000, 100000, 110000],
                    'Г': [90000, 100000, 120000], 'Д': [85000, 100000, 115000], 'Е': [85000, 100000, 115000]}
        for letter, values in expected.items():
            with self.subTest(letter=letter):
                self.assertEqual([x[1] for x in run_queries(letter, *sample_data())[1]], values)
        with self.assertRaises(ValueError):
            run_queries('Ж', *sample_data())
```

## Вывод

Реализован и локально проверен вариант 17: дирижёр и оркестр.
