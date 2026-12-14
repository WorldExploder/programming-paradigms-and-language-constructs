import unittest
from .data import sample_data
from .queries import run_queries

class VariantTests(unittest.TestCase):
    def test_all_aggregates(self):
        expected = {'А': [230000, 170000, 100000], 'Б': [1, 2, 2], 'В': [80000, 100000, 110000],
                    'Г': [90000, 100000, 120000], 'Д': [85000, 100000, 115000], 'Е': [85000, 100000, 115000]}
        for letter, values in expected.items():
            with self.subTest(letter=letter):
                self.assertEqual([x[1] for x in run_queries(letter, *sample_data())[1]], values)
        with self.assertRaises(ValueError):
            run_queries('Ж', *sample_data())
