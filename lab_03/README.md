# Лабораторная работа № 3: Генераторы и итераторы

Выполнить задачи 1–4 функциональной работы: field, gen_random, Unique, сортировка по убыванию модуля с lambda и без неё.

field пропускает отсутствующие поля и None, сохраняя нулевые значения. Unique поддерживает генераторы, **kwargs и сравнение строк без учёта регистра с сохранением исходного значения. gen_random выдаёт включительные границы. Сортировка стабильная.

## Запуск

Команды из корня репозитория, Python 3.10+:

```bash
python -m lab_03.main
python -m unittest lab_03.test_generators -v
```

[Отчёт DOCX](report.docx) · [PDF](report.pdf) · [Markdown](report.md) · [Вывод](results/demo.txt) · [Тесты](results/tests.txt)
