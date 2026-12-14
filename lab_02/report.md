# Лабораторная работа № 2

## Объектно-ориентированные возможности Python

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Реализовать абстрактную геометрическую фигуру, цвет как свойство, прямоугольник, круг и квадрат в отдельных файлах пакета lab_python_oop. Переопределить площадь и repr, использовать format и метод класса. Вызвать внешний пакет.

## Решение

Rectangle и Circle наследуют Shape, Square наследует Rectangle. Цвет хранится композицией с Color. Размеры варианта 17: прямоугольник 17×17, круг радиуса 17 и квадрат со стороной 17. Вывод вызывает внешний пакет colorama. Неконечные и неположительные размеры отвергаются.

## Запуск

```bash
python -m lab_02.main
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m lab_02.main
Прямоугольник: ширина=17, высота=17, цвет=синий, площадь=289.00
Круг: радиус=17, цвет=зелёный, площадь=907.92
Квадрат: сторона=17, цвет=красный, площадь=289.00
Внешний пакет colorama вызван.

```

## Проверка

```text
$ python -m unittest lab_02.lab_python_oop.test_shapes -v
test_areas_for_variant_17 (lab_02.lab_python_oop.test_shapes.ShapeTests.test_areas_for_variant_17) ... ok
test_color_and_invalid_size (lab_02.lab_python_oop.test_shapes.ShapeTests.test_color_and_invalid_size) ... ok
test_inheritance_and_abstract_class (lab_02.lab_python_oop.test_shapes.ShapeTests.test_inheritance_and_abstract_class) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK

```

## Текст программы

### lab_02/lab_python_oop/circle.py

```python
from math import isfinite
from math import pi
from .shape import Shape
from .color import Color


class Circle(Shape):
    name = 'Круг'

    def __init__(self, radius, color):
        if not isfinite(radius) or radius <= 0:
            raise ValueError('Радиус должен быть положительным')
        self.radius = radius
        self.color = Color(color)

    def area(self):
        return pi * self.radius ** 2

    def __repr__(self):
        return '{}: радиус={}, цвет={}, площадь={:.2f}'.format(
            self.get_name(), self.radius, self.color.value, self.area())
```

### lab_02/lab_python_oop/color.py

```python
class Color:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Цвет должен быть непустой строкой')
        self._value = value.strip()
```

### lab_02/lab_python_oop/rectangle.py

```python
from math import isfinite
from .shape import Shape
from .color import Color


class Rectangle(Shape):
    name = 'Прямоугольник'

    def __init__(self, width, height, color):
        if not all(isfinite(x) and x > 0 for x in (width, height)):
            raise ValueError('Размеры должны быть положительными')
        self.width, self.height = width, height
        self.color = Color(color)

    def area(self):
        return self.width * self.height

    def __repr__(self):
        return '{}: ширина={}, высота={}, цвет={}, площадь={:.2f}'.format(
            self.get_name(), self.width, self.height,
            self.color.value, self.area())
```

### lab_02/lab_python_oop/shape.py

```python
from abc import ABC, abstractmethod


class Shape(ABC):
    name = 'Геометрическая фигура'

    @classmethod
    def get_name(cls):
        return cls.name

    @abstractmethod
    def area(self):
        pass
```

### lab_02/lab_python_oop/square.py

```python
from .rectangle import Rectangle


class Square(Rectangle):
    name = 'Квадрат'

    def __init__(self, side, color):
        super().__init__(side, side, color)

    def __repr__(self):
        return '{}: сторона={}, цвет={}, площадь={:.2f}'.format(
            self.get_name(), self.width, self.color.value, self.area())
```

### lab_02/lab_python_oop/test_shapes.py

```python
import unittest
from math import pi
from .shape import Shape
from .rectangle import Rectangle
from .square import Square
from .circle import Circle
from .color import Color


class ShapeTests(unittest.TestCase):
    def test_areas_for_variant_17(self):
        self.assertEqual(Rectangle(17, 17, 'синий').area(), 289)
        self.assertEqual(Square(17, 'красный').area(), 289)
        self.assertAlmostEqual(Circle(17, 'зелёный').area(), 289 * pi)

    def test_inheritance_and_abstract_class(self):
        self.assertIsInstance(Square(17, 'красный'), Rectangle)
        with self.assertRaises(TypeError):
            Shape()

    def test_color_and_invalid_size(self):
        color = Color('синий')
        color.value = 'красный'
        self.assertEqual(color.value, 'красный')
        with self.assertRaises(ValueError):
            Circle(-1, 'синий')
```

### lab_02/main.py

```python
from colorama import just_fix_windows_console, Fore, Style
if __package__:
    from .lab_python_oop.rectangle import Rectangle
else:
    from lab_python_oop.rectangle import Rectangle
if __package__:
    from .lab_python_oop.circle import Circle
else:
    from lab_python_oop.circle import Circle
if __package__:
    from .lab_python_oop.square import Square
else:
    from lab_python_oop.square import Square


if __name__ == '__main__':
    just_fix_windows_console()
    figures = [Rectangle(17, 17, 'синий'), Circle(17, 'зелёный'),
               Square(17, 'красный')]
    for figure in figures:
        print(figure)
    print(Fore.GREEN + 'Внешний пакет colorama вызван.' + Style.RESET_ALL)
```

## Вывод

Реализован и локально проверен объектно-ориентированные возможности python.
