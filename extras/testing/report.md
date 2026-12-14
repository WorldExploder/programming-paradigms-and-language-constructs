# Дополнительная лабораторная работа

## Модульное и BDD-тестирование

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Выбрать фрагмент кода ранее выполненных работ и проверить его не менее чем тремя модульными тестами и тремя сценариями BDD.

## Решение

Изолирован решатель биквадратного уравнения. unittest проверяет четыре корня, отсутствие действительных корней и кратные корни; те же случаи описаны на Gherkin и выполняются behave. Выполнены оба фреймворка.

## Запуск

```bash
python main.py
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python main.py
(1, -5, 4) -> [-2.0, -1.0, 1.0, 2.0]
(1, 0, 1) -> []
(1, -2, 1) -> [-1.0, 1.0]

```

## Проверка

```text
$ python -m unittest discover -v
test_four_real_roots (test_equation.EquationTests.test_four_real_roots) ... ok
test_no_real_roots (test_equation.EquationTests.test_no_real_roots) ... ok
test_repeated_roots (test_equation.EquationTests.test_repeated_roots) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

$ python -m behave
USING RUNNER: behave.runner:Runner
Feature: Biquadratic equation # features/equation.feature:1

  Scenario: Four real roots         # features/equation.feature:2
    Given coefficients 1, -5, 4     # features/steps/equation_steps.py:5
    When I solve the equation       # features/steps/equation_steps.py:10
    Then the roots are -2, -1, 1, 2 # features/steps/equation_steps.py:15

  Scenario: No real roots        # features/equation.feature:7
    Given coefficients 1, 0, 1   # features/steps/equation_steps.py:5
    When I solve the equation    # features/steps/equation_steps.py:10
    Then there are no real roots # features/steps/equation_steps.py:20

  Scenario: Repeated roots      # features/equation.feature:12
    Given coefficients 1, -2, 1 # features/steps/equation_steps.py:5
    When I solve the equation   # features/steps/equation_steps.py:10
    Then the roots are -1, 1    # features/steps/equation_steps.py:15

1 feature passed, 0 failed, 0 skipped
3 scenarios passed, 0 failed, 0 skipped
9 steps passed, 0 failed, 0 skipped
Took 0min 0.000s

```

## Текст программы

### extras/testing/equation.py

```python
from math import sqrt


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
```

### extras/testing/features/equation.feature

```gherkin
Feature: Biquadratic equation
  Scenario: Four real roots
    Given coefficients 1, -5, 4
    When I solve the equation
    Then the roots are -2, -1, 1, 2

  Scenario: No real roots
    Given coefficients 1, 0, 1
    When I solve the equation
    Then there are no real roots

  Scenario: Repeated roots
    Given coefficients 1, -2, 1
    When I solve the equation
    Then the roots are -1, 1
```

### extras/testing/features/steps/equation_steps.py

```python
from behave import given, when, then
from equation import solve


@given('coefficients {a}, {b}, {c}')
def coefficients(context, a, b, c):
    context.coefficients = tuple(map(float, (a, b, c)))


@when('I solve the equation')
def calculate(context):
    context.roots = solve(*context.coefficients)


@then('the roots are {values}')
def roots(context, values):
    assert context.roots == [float(value) for value in values.split(',')]


@then('there are no real roots')
def no_roots(context):
    assert context.roots == []
```

### extras/testing/main.py

```python
from equation import solve


if __name__ == '__main__':
    for coefficients in [(1, -5, 4), (1, 0, 1), (1, -2, 1)]:
        print(coefficients, '->', solve(*coefficients))
```

### extras/testing/test_equation.py

```python
import unittest
from equation import solve


class EquationTests(unittest.TestCase):
    def test_four_real_roots(self):
        self.assertEqual(solve(1, -5, 4), [-2, -1, 1, 2])

    def test_no_real_roots(self):
        self.assertEqual(solve(1, 0, 1), [])

    def test_repeated_roots(self):
        self.assertEqual(solve(1, -2, 1), [-1, 1])


if __name__ == '__main__':
    unittest.main()
```

## Вывод

Реализован и локально проверен модульное и bdd-тестирование.
