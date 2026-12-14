# Лабораторная работа № 1

## Основные конструкции Python

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Решить биквадратное уравнение ax⁴ + bx² + c = 0 в процедурной, объектно-ориентированной и функциональной парадигмах. Вводить коэффициенты из аргументов или с клавиатуры, повторять ошибочный ввод, выводить дискриминант и действительные корни.

## Решение

Замена t=x² сводит задачу к квадратному уравнению. Из неотрицательных t получаются пары корней ±√t; повторы удаляются. Случаи a=0, b=0 и тождество 0=0 обрабатываются отдельно. В функциональной версии используется match/case.

## Запуск

```bash
python -m lab_01.procedural 1 -5 4
python -m lab_01.object_oriented 1 -2 1
python -m lab_01.functional 1 0 1
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m lab_01.procedural 1 -5 4
Уравнение: 1*x^4 + -5*x^2 + 4 = 0
Дискриминант: 9
Действительные корни: -2, -1, 1, 2

$ python -m lab_01.object_oriented 1 -2 1
Уравнение: 1*x^4 + -2*x^2 + 1 = 0
Дискриминант: 0
Действительные корни: -1, 1

$ python -m lab_01.functional 1 0 1
Уравнение: 1*x^4 + 0*x^2 + 1 = 0
Дискриминант: -4
Действительных корней нет.

```

## Проверка

```text
$ python -m unittest lab_01.test_equations -v
Ошибка: введите конечное действительное число.
Ошибка: введите конечное действительное число.
Ошибка: введите конечное действительное число.
Ошибка: введите конечное действительное число.
test_all_paradigms (lab_01.test_equations.EquationTests.test_all_paradigms) ... ok
test_invalid_argument_is_retried (lab_01.test_equations.EquationTests.test_invalid_argument_is_retried) ... ok
test_keyboard_and_finite_values (lab_01.test_equations.EquationTests.test_keyboard_and_finite_values) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

```

## Текст программы

### lab_01/functional.py

```python
from math import sqrt
if __package__:
    from .input_output import read_coefficients, show_result
else:
    from input_output import read_coefficients, show_result


def solve(a, b, c):
    """Чистая функция с сопоставлением с образцом Python 3.10+."""
    match (a, b, c):
        case (0, 0, 0):
            return None
        case (0, 0, _):
            return []
        case (0, _, _):
            values = [-c / b]
        case _:
            d = b * b - 4 * a * c
            match d:
                case _ if d < 0:
                    return []
                case _:
                    values = [(-b + sqrt(d)) / (2 * a),
                              (-b - sqrt(d)) / (2 * a)]
    return sorted({x for t in filter(lambda t: t >= 0, values)
                   for x in (-sqrt(t), sqrt(t))})


if __name__ == '__main__':
    a, b, c = read_coefficients()
    show_result(a, b, c, solve(a, b, c))
```

### lab_01/input_output.py

```python
import math
import sys


def read_coefficients(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    values = []
    for index, name in enumerate(('A', 'B', 'C')):
        raw = arguments[index] if index < len(arguments) else None
        while True:
            if raw is None:
                raw = input(f'{name} = ')
            try:
                value = float(raw)
                if not math.isfinite(value):
                    raise ValueError
                values.append(value)
                break
            except ValueError:
                print('Ошибка: введите конечное действительное число.')
                raw = None
    return values


def show_result(a, b, c, roots):
    print(f'Уравнение: {a:g}*x^4 + {b:g}*x^2 + {c:g} = 0')
    print(f'Дискриминант: {b * b - 4 * a * c:g}')
    if roots is None:
        print('Подходит любое действительное число.')
    elif roots:
        print('Действительные корни:', ', '.join(f'{x:g}' for x in roots))
    else:
        print('Действительных корней нет.')
```

### lab_01/object_oriented.py

```python
from math import sqrt
if __package__:
    from .input_output import read_coefficients, show_result
else:
    from input_output import read_coefficients, show_result


class BiquadraticEquation:
    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c

    def discriminant(self):
        return self.b ** 2 - 4 * self.a * self.c

    def solve(self):
        a, b, c = self.a, self.b, self.c
        if a == 0 and b == 0:
            return None if c == 0 else []
        if a == 0:
            values = [-c / b]
        else:
            d = self.discriminant()
            if d < 0:
                return []
            values = [(-b + sqrt(d)) / (2 * a), (-b - sqrt(d)) / (2 * a)]
        return sorted({root for t in values if t >= 0
                       for root in (-sqrt(t), sqrt(t))})


if __name__ == '__main__':
    a, b, c = read_coefficients()
    equation = BiquadraticEquation(a, b, c)
    show_result(a, b, c, equation.solve())
```

### lab_01/procedural.py

```python
from math import sqrt
if __package__:
    from .input_output import read_coefficients, show_result
else:
    from input_output import read_coefficients, show_result


def solve(a, b, c):
    """Замена t = x^2; None означает бесконечно много корней."""
    if a == 0:
        if b == 0:
            return None if c == 0 else []
        values = [-c / b]
    else:
        d = b * b - 4 * a * c
        if d < 0:
            return []
        values = [(-b + sqrt(d)) / (2 * a), (-b - sqrt(d)) / (2 * a)]
    roots = set()
    for value in values:
        if value >= 0:
            roots.update((-sqrt(value), sqrt(value)))
    return sorted(roots)


if __name__ == '__main__':
    a, b, c = read_coefficients()
    show_result(a, b, c, solve(a, b, c))
```

### lab_01/test_equations.py

```python
import unittest
from unittest.mock import patch
from .procedural import solve
from .functional import solve as functional_solve
from .object_oriented import BiquadraticEquation
from .input_output import read_coefficients


class EquationTests(unittest.TestCase):
    def test_all_paradigms(self):
        examples = [(1, -5, 4, [-2, -1, 1, 2]), (1, 0, 1, []),
                    (1, -2, 1, [-1, 1]), (1, 1, 0, [0]),
                    (0, 2, -8, [-2, 2]), (0, 0, 0, None),
                    (0, 0, 2, []), (1, 5, 4, [])]
        for a, b, c, expected in examples:
            with self.subTest(coefficients=(a, b, c)):
                self.assertEqual(solve(a, b, c), expected)
                self.assertEqual(functional_solve(a, b, c), expected)
                self.assertEqual(BiquadraticEquation(a, b, c).solve(), expected)

    @patch('builtins.input', side_effect=['bad', '2'])
    def test_invalid_argument_is_retried(self, mocked_input):
        self.assertEqual(read_coefficients(['1', 'wrong', '4']), [1, 2, 4])

    @patch('builtins.input', side_effect=['nan', 'inf', '1', '-5', '4'])
    def test_keyboard_and_finite_values(self, mocked_input):
        self.assertEqual(read_coefficients([]), [1, -5, 4])


if __name__ == '__main__':
    unittest.main()
```

## Вывод

Реализован и локально проверен основные конструкции python.
