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
