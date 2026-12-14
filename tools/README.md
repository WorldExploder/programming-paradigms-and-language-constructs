# Повторная сборка отчётов

Из корня репозитория в виртуальном окружении:

```bash
python -m pip install -r requirements.txt -r tools/requirements.txt
python tools/build_reports.py
```

Скрипт заново выполняет демонстрации и тесты, создаёт протоколы, экранные формы, Markdown, DOCX и README для каждой работы. Для экранных форм нужен шрифт Menlo, DejaVu Sans Mono или Consolas с кириллицей. Сборка не использует токен и не обращается к Telegram.

PDF экспортируется из DOCX через LibreOffice. Например, для одной работы:

```bash
soffice --headless --convert-to pdf --outdir lab_01 lab_01/report.docx
```

После изменения кода пересоберите отчёты и экспортируйте все изменённые PDF; затем проверьте страницы. `report_specs.py` содержит описания работ. При изменении варианта, титульных данных или условий отредактируйте их перед сборкой.
