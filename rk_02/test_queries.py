"""Ровно три теста РК-1: А1, А2, А3, включая граничные случаи."""
import unittest
from rk_01.data import sample_data
from rk_01.models import Conductor, Orchestra
from rk_01.queries import run_queries


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.c, self.o, self.links = sample_data()

    def test_a1_related_sorted(self):
        rows = run_queries('А', self.c, self.o, self.links)[0]
        self.assertEqual(rows, [('Андреев', 80000, 'Академический оркестр'),
                               ('Сидоренко', 90000, 'Академический оркестр'),
                               ('Петров', 100000, 'Камерный оркестр'),
                               ('Иванов', 120000, 'Симфонический оркестр'),
                               ('Алексеев', 110000, 'Симфонический оркестр')])
        self.assertEqual(run_queries('А', [], self.o, [])[0], [])

    def test_a2_sum_by_id(self):
        self.assertEqual(run_queries('А', self.c, self.o, self.links)[1],
                         [('Симфонический оркестр', 230000), ('Академический оркестр', 170000), ('Камерный оркестр', 100000)])
        duplicate_names = [Orchestra(1, 'оркестр'), Orchestra(2, 'оркестр'), Orchestra(3, 'Пустой')]
        rows = [Conductor(1, 'А', 10, 1), Conductor(2, 'Б', 20, 2)]
        self.assertEqual(run_queries('А', rows, duplicate_names, [])[1], [('оркестр', 20), ('оркестр', 10)])

    def test_a3_many_to_many(self):
        groups = run_queries('А', self.c, self.o, self.links)[2]
        self.assertEqual(groups, [('Академический оркестр', ['Андреев', 'Сидоренко']),
                                 ('Камерный оркестр', ['Андреев', 'Петров']),
                                 ('Симфонический оркестр', ['Иванов'])])
        self.assertEqual(run_queries('А', [], [Orchestra(4, 'ОРКЕСТР!'), Orchestra(5, 'оркестровый зал')], [])[2], [('ОРКЕСТР!', [])])
