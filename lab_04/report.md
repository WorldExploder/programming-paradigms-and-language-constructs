# Лабораторная работа № 4

## Декораторы и обработка вакансий

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Выполнить задачи 5–7 функциональной работы: декоратор print_result, два контекстных менеджера времени, цепочка f1–f4 для вакансий.

## Решение

Декоратор печатает имя и результат функции, сохраняя возвращаемое значение. Таймеры на классе и contextlib не подавляют исключения. Цепочка использует field и Unique из ЛР-3, sorted, filter, map и zip. Зарплата генерируется от 100000 до 200000 рублей. Поддерживаются JSON и JSON.GZ.

## Область проверки

Проверены демонстрационный JSON и полный исходный gzip-набор вакансий. SHA256 распакованного набора совпал с прежним паспортом. Полный протокол находится в results/full_data.txt; источник и команда приведены в DATA_SOURCE.md.

## Запуск

```bash
python -m lab_04.main lab_04/data_demo.json
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m lab_04.main lab_04/data_demo.json
f1
Аналитик
Бухгалтер
Программист C#
Программист Python
f2
Программист C#
Программист Python
f3
Программист C# с опытом Python
Программист Python с опытом Python
f4
Программист C# с опытом Python, зарплата 140079 руб.
Программист Python с опытом Python, зарплата 154280 руб.
time: 0.000034

```

## Проверка

```text
$ python -m unittest lab_04.test_pipeline -v
test_chain (lab_04.test_pipeline.PipelineTests.test_chain) ... ok
test_decorator (lab_04.test_pipeline.PipelineTests.test_decorator) ... ok
test_timers_propagate_exceptions (lab_04.test_pipeline.PipelineTests.test_timers_propagate_exceptions) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

```

## Текст программы

### lab_04/lab_python_fp/cm_timer.py

```python
from contextlib import contextmanager
from time import perf_counter, sleep


class cm_timer_1:
    def __enter__(self):
        self.started = perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print(f'time: {perf_counter() - self.started:.6f}')
        return False


@contextmanager
def cm_timer_2():
    started = perf_counter()
    try:
        yield
    finally:
        print(f'time: {perf_counter() - started:.6f}')


if __name__ == '__main__':
    with cm_timer_1():
        sleep(0.01)
    with cm_timer_2():
        sleep(0.01)
```

### lab_04/lab_python_fp/print_result.py

```python
from functools import wraps


def print_result(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        result = function(*args, **kwargs)
        print(function.__name__)
        if isinstance(result, dict):
            for key, value in result.items():
                print(f'{key} = {value}')
        elif isinstance(result, list):
            for value in result:
                print(value)
        else:
            print(result)
        return result
    return wrapper


@print_result
def test_1():
    return 1


@print_result
def test_2():
    return 'iu5'


@print_result
def test_3():
    return {'a': 1, 'b': 2}


@print_result
def test_4():
    return [1, 2]


if __name__ == '__main__':
    test_1()
    test_2()
    test_3()
    test_4()
```

### lab_04/lab_python_fp/process_data.py

```python
"""Цепочка обработки вакансий; входной файл передаётся в командной строке."""
import argparse
import gzip
import json
import sys
from pathlib import Path
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab_03.lab_python_fp.field import field
from lab_03.lab_python_fp.unique import Unique
from lab_03.lab_python_fp.gen_random import gen_random
from lab_04.lab_python_fp.print_result import print_result
from lab_04.lab_python_fp.cm_timer import cm_timer_1


@print_result
def f1(arg):
    return sorted(Unique(field(arg, 'job-name'), ignore_case=True), key=str.casefold)


@print_result
def f2(arg):
    return list(filter(lambda name: name.casefold().startswith('программист'), arg))


@print_result
def f3(arg):
    return list(map(lambda name: name + ' с опытом Python', arg))


@print_result
def f4(arg):
    return [f'{name}, зарплата {salary} руб.' for name, salary in zip(arg, gen_random(len(arg), 100000, 200000))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', help='JSON или JSON.GZ с вакансиями')
    args = parser.parse_args()
    opener = gzip.open if args.path.endswith('.gz') else open
    try:
        with opener(args.path, 'rt', encoding='utf-8') as file:
            data = json.load(file)
        if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
            raise ValueError('Ожидается список словарей вакансий')
        if any(row.get('job-name') is not None and not isinstance(row['job-name'], str) for row in data):
            raise ValueError('Название профессии должно быть строкой')
        with cm_timer_1():
            f4(f3(f2(f1(data))))
    except (OSError, ValueError) as error:
        parser.exit(1, f'Ошибка: {error}\n')


if __name__ == '__main__':
    main()
```

### lab_04/main.py

```python
from .lab_python_fp.process_data import main

if __name__ == '__main__':
    main()
```

### lab_04/test_pipeline.py

```python
import contextlib
import io
import unittest
from unittest.mock import patch
from .lab_python_fp.process_data import f1, f2, f3, f4
from .lab_python_fp.cm_timer import cm_timer_1, cm_timer_2
from .lab_python_fp.print_result import print_result


class PipelineTests(unittest.TestCase):
    def test_chain(self):
        with contextlib.redirect_stdout(io.StringIO()), patch('lab_03.lab_python_fp.gen_random.randint', return_value=150000):
            result = f4(f3(f2(f1([{'job-name': 'Программист'}, {'job-name': 'программист'}, {'job-name': 'Бухгалтер'}]))))
        self.assertEqual(result, ['Программист с опытом Python, зарплата 150000 руб.'])

    def test_decorator(self):
        out = io.StringIO()
        @print_result
        def example():
            return {'a': 1}
        with contextlib.redirect_stdout(out):
            self.assertEqual(example(), {'a': 1})
        self.assertEqual(out.getvalue().splitlines(), ['example', 'a = 1'])

    def test_timers_propagate_exceptions(self):
        for timer in (cm_timer_1, cm_timer_2):
            with self.subTest(timer=timer), contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(ValueError), timer():
                    raise ValueError('test')
```

## Вывод

Реализован и локально проверен декораторы и обработка вакансий. Проверены демонстрационный JSON и полный исходный gzip-набор вакансий. SHA256 распакованного набора совпал с прежним паспортом. Полный протокол находится в results/full_data.txt; источник и команда приведены в DATA_SOURCE.md.
