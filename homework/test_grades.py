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
