"""Единая проверка работ. --core пропускает только BDD, требующие behave."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).parent
GROUPS = {
    'lab_01': ['-m', 'unittest', 'lab_01.test_equations', '-v'],
    'lab_02': ['-m', 'unittest', 'lab_02.lab_python_oop.test_shapes', '-v'],
    'lab_03': ['-m', 'unittest', 'lab_03.test_generators', '-v'],
    'lab_04': ['-m', 'unittest', 'lab_04.test_pipeline', '-v'],
    'lab_05': ['-m', 'unittest', 'lab_05.test_diary', '-v'],
    'lab_06': ['-m', 'unittest', 'lab_06.test_conversation', '-v'],
    'rk_01': ['-m', 'unittest', 'rk_01.test_variants', '-v'],
    'rk_02': ['-m', 'rk_02.main'],
    'homework': ['-m', 'unittest', 'homework.test_grades', '-v'],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', action='store_true')
    args = parser.parse_args()
    failed = []
    for folder, arguments in GROUPS.items():
        print(f'\n{folder}', flush=True)
        result = subprocess.run([sys.executable, *arguments], cwd=ROOT)
        if result.returncode:
            failed.append(folder)
    for folder in ('extras/testing', 'extras/patterns', 'extras/task_manager'):
        print(f'\n{folder}', flush=True)
        result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-v'], cwd=ROOT/folder)
        if result.returncode:
            failed.append(folder)
        if not args.core and folder != 'extras/task_manager':
            result = subprocess.run([sys.executable, '-m', 'behave'], cwd=ROOT/folder)
            if result.returncode:
                failed.append(folder+' BDD')
    if failed:
        print('Не пройдены:', ', '.join(failed))
        return 1
    print('Проверки Python пройдены.' + (' BDD пропущены (--core).' if args.core else ' BDD пройдены.'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
