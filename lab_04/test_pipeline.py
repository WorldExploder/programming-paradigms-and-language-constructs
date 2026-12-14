import contextlib
import io
import unittest
from unittest.mock import patch
from .lab_python_fp.process_data import f1, f2, f3, f4
from .lab_python_fp.cm_timer import cm_timer_1, cm_timer_2
from .lab_python_fp.print_result import print_result


class PipelineTests(unittest.TestCase):
    def test_chain(self):
        with contextlib.redirect_stdout(io.StringIO()), patch('lab_03.lab_python_fp.gen_random.randint', return_value=150000):
            result = f4(f3(f2(f1([{'job-name': 'Программист'}, {'job-name': 'программист'}, {'job-name': 'Бухгалтер'}]))))
        self.assertEqual(result, ['Программист с опытом Python, зарплата 150000 руб.'])

    def test_decorator(self):
        out = io.StringIO()
        @print_result
        def example():
            return {'a': 1}
        with contextlib.redirect_stdout(out):
            self.assertEqual(example(), {'a': 1})
        self.assertEqual(out.getvalue().splitlines(), ['example', 'a = 1'])

    def test_timers_propagate_exceptions(self):
        for timer in (cm_timer_1, cm_timer_2):
            with self.subTest(timer=timer), contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(ValueError), timer():
                    raise ValueError('test')
