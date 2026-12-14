# Лабораторная работа № 3

## Генераторы и итераторы

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Выполнить задачи 1–4 функциональной работы: field, gen_random, Unique, сортировка по убыванию модуля с lambda и без неё.

## Решение

field пропускает отсутствующие поля и None, сохраняя нулевые значения. Unique поддерживает генераторы, **kwargs и сравнение строк без учёта регистра с сохранением исходного значения. gen_random выдаёт включительные границы. Сортировка стабильная.

## Запуск

```bash
python -m lab_03.main
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m lab_03.main
Поля: [{'title': 'Ковер', 'price': 2000}, {'title': 'Диван'}]
Случайные числа: [2, 1, 3, 1, 2]
Уникальные: ['a', 'b']
Сортировка: [123, 100, -100, -30, 30, 4, -4, 1, -1, 0]
С lambda: [123, 100, -100, -30, 30, 4, -4, 1, -1, 0]

```

## Проверка

```text
$ python -m unittest lab_03.test_generators -v
test_field_keeps_false_and_skips_none (lab_03.test_generators.GeneratorTests.test_field_keeps_false_and_skips_none) ... ok
test_random_bounds_and_count (lab_03.test_generators.GeneratorTests.test_random_bounds_and_count) ... ok
test_unique_with_generator_and_case (lab_03.test_generators.GeneratorTests.test_unique_with_generator_and_case) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

```

## Текст программы

### lab_03/lab_python_fp/field.py

```python
def field(items, *args):
    assert len(args) > 0
    for item in items:
        if len(args) == 1:
            value = item.get(args[0])
            if value is not None:
                yield value
        else:
            values = {key: item[key] for key in args
                      if item.get(key) is not None}
            if values:
                yield values


if __name__ == '__main__':
    goods = [{'title': 'Ковер', 'price': 2000},
             {'title': 'Диван для отдыха', 'color': 'black'},
             {'title': None, 'price': None}]
    print(list(field(goods, 'title')))
    print(list(field(goods, 'title', 'price')))
```

### lab_03/lab_python_fp/gen_random.py

```python
from random import randint


def gen_random(num_count, begin, end):
    if num_count < 0 or begin > end:
        raise ValueError('Количество должно быть неотрицательным, минимум не больше максимума')
    for _ in range(num_count):
        yield randint(begin, end)


if __name__ == '__main__':
    print(list(gen_random(5, 1, 3)))
```

### lab_03/lab_python_fp/sort.py

```python
data = [4, -30, 30, 100, -100, 123, 1, 0, -1, -4]


if __name__ == '__main__':
    print(sorted(data, key=lambda x: abs(x), reverse=True))
    print(sorted(data, key=abs, reverse=True))
```

### lab_03/lab_python_fp/unique.py

```python
class Unique:
    def __init__(self, items, **kwargs):
        self.items = iter(items)
        self.ignore_case = kwargs.get('ignore_case', False)
        self.seen = []

    def __iter__(self):
        return self

    def __next__(self):
        for item in self.items:
            key = item.casefold() if self.ignore_case and isinstance(item, str) else item
            if key not in self.seen:
                self.seen.append(key)
                return item
        raise StopIteration


if __name__ == '__main__':
    print(list(Unique([1, 1, 2, 3, 2])))
    print(list(Unique(x for x in ['a', 'A', 'b', 'B'])))
    print(list(Unique(['a', 'A', 'b', 'B'], ignore_case=True)))
```

### lab_03/main.py

```python
from .lab_python_fp.field import field
from .lab_python_fp.gen_random import gen_random
from .lab_python_fp.unique import Unique
from .lab_python_fp.sort import data


def main():
    print('Поля:', list(field([{'title': 'Ковер', 'price': 2000}, {'title': 'Диван'}], 'title', 'price')))
    print('Случайные числа:', list(gen_random(5, 1, 3)))
    print('Уникальные:', list(Unique(['a', 'A', 'b', 'B'], ignore_case=True)))
    print('Сортировка:', sorted(data, key=abs, reverse=True))
    print('С lambda:', sorted(data, key=lambda x: abs(x), reverse=True))


if __name__ == '__main__':
    main()
```

### lab_03/test_generators.py

```python
import unittest
from .lab_python_fp.field import field
from .lab_python_fp.gen_random import gen_random
from .lab_python_fp.unique import Unique


class GeneratorTests(unittest.TestCase):
    def test_field_keeps_false_and_skips_none(self):
        rows = [{'x': None}, {'x': 0, 'y': False}, {'y': 3}, {}]
        self.assertEqual(list(field(rows, 'x')), [0])
        self.assertEqual(list(field(rows, 'x', 'y')), [{'x': 0, 'y': False}, {'y': 3}])

    def test_unique_with_generator_and_case(self):
        self.assertEqual(list(Unique(iter(['a', 'A', 'b', 'B']), ignore_case=True)), ['a', 'b'])
        self.assertEqual(list(Unique(['a', 'A', 'a'])), ['a', 'A'])

    def test_random_bounds_and_count(self):
        self.assertEqual(list(gen_random(3, 5, 5)), [5, 5, 5])
        self.assertEqual(len(list(gen_random(17, 1, 3))), 17)
        with self.assertRaises(ValueError):
            list(gen_random(-1, 1, 3))
```

## Вывод

Реализован и локально проверен генераторы и итераторы.
