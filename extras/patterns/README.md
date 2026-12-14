# Дополнительная лабораторная работа: Три шаблона проектирования

Реализовать порождающий, структурный и поведенческий шаблоны, применить TDD, BDD и Mock-объекты.

Factory Method создаёт документ, Adapter связывает новый интерфейс с прежним принтером, Strategy выбирает стоимость печати. unittest и behave проверяют сценарии, Mock контролирует вызов старого принтера.

## Запуск

Сначала перейдите в эту папку из корня репозитория:

```bash
cd extras/patterns
```

```bash
python main.py
python -m unittest discover -v
```

BDD: `python -m behave` (нужен пакет behave).

[Отчёт DOCX](report.docx) · [PDF](report.pdf) · [Markdown](report.md) · [Вывод](results/demo.txt) · [Тесты](results/tests.txt)
