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
