# Рубежный контроль № 2

## Тестирование запросов РК-1

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Провести рефакторинг РК-1 для модульного тестирования и написать три теста с TDD-фреймворком.

## Решение

Запросы РК-1 выделены в чистые функции, принимающие коллекции и возвращающие результаты без вывода. Три метода unittest проверяют А1, А2, А3: эталонный вывод, сортировку, пустые данные, повторяющиеся названия при разных ID, регистр и поиск отдельного слова. Используется тот же вариант 17 и тот же набор А, что и при стандартном запуске РК-1.

## Запуск

```bash
python -m rk_02.main
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m rk_02.main
test_a1_related_sorted (rk_02.test_queries.QueryTests.test_a1_related_sorted) ... ok
test_a2_sum_by_id (rk_02.test_queries.QueryTests.test_a2_sum_by_id) ... ok
test_a3_many_to_many (rk_02.test_queries.QueryTests.test_a3_many_to_many) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

```

## Проверка

```text
$ python -m unittest rk_02.test_queries -v
test_a1_related_sorted (rk_02.test_queries.QueryTests.test_a1_related_sorted) ... ok
test_a2_sum_by_id (rk_02.test_queries.QueryTests.test_a2_sum_by_id) ... ok
test_a3_many_to_many (rk_02.test_queries.QueryTests.test_a3_many_to_many) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

```

## Текст программы

### rk_02/main.py

```python
import unittest
from .test_queries import QueryTests

if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(QueryTests))
    raise SystemExit(0 if result.wasSuccessful() else 1)
```

### rk_02/test_queries.py

```python
"""Ровно три теста РК-1: А1, А2, А3, включая граничные случаи."""
import unittest
from rk_01.data import sample_data
from rk_01.models import Conductor, Orchestra
from rk_01.queries import run_queries


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.c, self.o, self.links = sample_data()

    def test_a1_related_sorted(self):
        rows = run_queries('А', self.c, self.o, self.links)[0]
        self.assertEqual(rows, [('Андреев', 80000, 'Академический оркестр'),
                               ('Сидоренко', 90000, 'Академический оркестр'),
                               ('Петров', 100000, 'Камерный оркестр'),
                               ('Иванов', 120000, 'Симфонический оркестр'),
                               ('Алексеев', 110000, 'Симфонический оркестр')])
        self.assertEqual(run_queries('А', [], self.o, [])[0], [])

    def test_a2_sum_by_id(self):
        self.assertEqual(run_queries('А', self.c, self.o, self.links)[1],
                         [('Симфонический оркестр', 230000), ('Академический оркестр', 170000), ('Камерный оркестр', 100000)])
        duplicate_names = [Orchestra(1, 'оркестр'), Orchestra(2, 'оркестр'), Orchestra(3, 'Пустой')]
        rows = [Conductor(1, 'А', 10, 1), Conductor(2, 'Б', 20, 2)]
        self.assertEqual(run_queries('А', rows, duplicate_names, [])[1], [('оркестр', 20), ('оркестр', 10)])

    def test_a3_many_to_many(self):
        groups = run_queries('А', self.c, self.o, self.links)[2]
        self.assertEqual(groups, [('Академический оркестр', ['Андреев', 'Сидоренко']),
                                 ('Камерный оркестр', ['Андреев', 'Петров']),
                                 ('Симфонический оркестр', ['Иванов'])])
        self.assertEqual(run_queries('А', [], [Orchestra(4, 'ОРКЕСТР!'), Orchestra(5, 'оркестровый зал')], [])[2], [('ОРКЕСТР!', [])])
```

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

## Вывод

Реализован и локально проверен тестирование запросов рк-1.
