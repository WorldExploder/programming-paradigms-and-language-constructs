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
