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
