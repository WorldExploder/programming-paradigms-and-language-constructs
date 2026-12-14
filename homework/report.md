# Домашнее задание

## Анализатор оценок на Python

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Реализовать небольшой проект с чтением файла, рейтингом студентов по среднему баллу, частотами оценок и диагностикой ошибок. Язык Python выбран пользователем. Официальное условие требует ранее неизвестный язык; соответствие этому пункту не подтверждено и требует согласования.

## Решение

Неизменяемая dataclass Student хранит фамилию и кортеж оценок. Парсер принимает UTF-8, строки «Фамилия;оценки», комментарии и пробелы. Допустимы оценки 2–5; повтор фамилии и неверная строка отклоняют файл целиком. Среднее вычисляется через Fraction, округление выполняется только при выводе. sorted строит рейтинг, Counter — частоты. Ошибки пишутся в stderr, код завершения 1. Код содержит комментарии к структурам и вычислениям.

## Область проверки

Официальное ДЗ требует ранее неизвестный язык. Python выбран по просьбе пользователя; согласование этого отступления с преподавателем не подтверждено.

## Запуск

```bash
python -m homework.main homework/data/students.csv
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m homework.main homework/data/students.csv
Рейтинг по среднему баллу:
1. Сидорова: 5.00
2. Иванов: 4.67
3. Алексеева: 4.00
4. Петров: 3.33
Частоты оценок:
2: 0
3: 2
4: 5
5: 5

```

## Проверка

```text
$ python -m unittest homework.test_grades -v
test_cli_valid_and_invalid (homework.test_grades.GradeTests.test_cli_valid_and_invalid) ... ok
test_comments_and_whitespace (homework.test_grades.GradeTests.test_comments_and_whitespace) ... ok
test_exact_average_and_tie (homework.test_grades.GradeTests.test_exact_average_and_tie) ... ok
test_histogram (homework.test_grades.GradeTests.test_histogram) ... ok
test_invalid_input (homework.test_grades.GradeTests.test_invalid_input) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.087s

OK

```

## Текст программы

### homework/__init__.py

```python
"""Домашний проект на Python."""
```

### homework/main.py

```python
"""Анализатор оценок: UTF-8-файл → рейтинг и частоты оценок."""
import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


@dataclass(frozen=True)
class Student:
    """Неизменяемая запись: фамилия и кортеж оценок."""
    surname: str
    grades: tuple[int, ...]

    @property
    def average(self):
        # Fraction сохраняет точное значение до форматирования при выводе.
        return Fraction(sum(self.grades), len(self.grades))


def parse_students(text):
    """Формат без CSV-кавычек: фамилия;оценка;оценка. Ошибка отклоняет весь файл."""
    students, seen = [], set()
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = [part.strip() for part in line.split(';')]
        if len(parts) < 2 or not parts[0]:
            raise ValueError(f'Строка {number}: нужны фамилия и хотя бы одна оценка')
        surname = parts[0]
        if surname in seen:
            raise ValueError(f'Строка {number}: повтор фамилии {surname}')
        try:
            grades = tuple(int(value) for value in parts[1:])
        except ValueError:
            raise ValueError(f'Строка {number}: оценка должна быть целым числом') from None
        if any(grade not in range(2, 6) for grade in grades):
            raise ValueError(f'Строка {number}: допустимы оценки 2–5')
        students.append(Student(surname, grades))
        seen.add(surname)
    if not students:
        raise ValueError('Файл не содержит студентов')
    return students


def ranking(students):
    # При равном среднем сортируем по фамилии, исходный список не меняется.
    return sorted(students, key=lambda item: (-item.average, item.surname))


def frequencies(students):
    counts = Counter(grade for item in students for grade in item.grades)
    return {grade: counts[grade] for grade in range(2, 6)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    args = parser.parse_args()
    try:
        students = parse_students(args.path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as error:
        parser.exit(1, f'Ошибка: {error}\n')
    print('Рейтинг по среднему баллу:')
    for index, student in enumerate(ranking(students), 1):
        print(f'{index}. {student.surname}: {float(student.average):.2f}')
    print('Частоты оценок:')
    for grade, count in frequencies(students).items():
        print(f'{grade}: {count}')


if __name__ == '__main__':
    main()
```

### homework/test_grades.py

```python
import subprocess
import sys
import unittest
from pathlib import Path
from .main import parse_students, ranking, frequencies


class GradeTests(unittest.TestCase):
    def test_exact_average_and_tie(self):
        rows = parse_students('Б;4;5\nА;5;4\nВ;2;3')
        self.assertEqual([x.surname for x in ranking(rows)], ['А', 'Б', 'В'])
        self.assertEqual(str(rows[0].average), '9/2')
        self.assertEqual(rows[0].surname, 'Б')

    def test_histogram(self):
        self.assertEqual(frequencies(parse_students('А;5;4;5')), {2: 0, 3: 0, 4: 1, 5: 2})

    def test_comments_and_whitespace(self):
        self.assertEqual(parse_students('# test\n\n А ; 5 ; 4 ')[0].grades, (5, 4))

    def test_invalid_input(self):
        for text in ('', 'А', ';4', 'А;4\nА;5', 'А;1', 'А;6', 'А;4.5', 'А;'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_students(text)

    def test_cli_valid_and_invalid(self):
        root = Path(__file__).parent
        for name, code in [('students.csv', 0), ('invalid.csv', 1), ('missing.csv', 1)]:
            with self.subTest(name=name):
                result = subprocess.run([sys.executable, '-m', 'homework.main', str(root/'data'/name)], capture_output=True, text=True)
                self.assertEqual(result.returncode, code)
                self.assertIn('Рейтинг' if code == 0 else 'Ошибка:', result.stdout if code == 0 else result.stderr)
```

## Вывод

Реализован и локально проверен анализатор оценок на python. Официальное ДЗ требует ранее неизвестный язык. Python выбран по просьбе пользователя; согласование этого отступления с преподавателем не подтверждено.
