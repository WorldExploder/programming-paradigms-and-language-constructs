# Данные вакансий

`data_light.json.gz` — исходный учебный набор из прежнего состояния репозитория, сохранённый без изменения с переносом из `labs/03_functional`.

[Источник преподавателя](https://github.com/ugapanyuk/BKIT_2021/blob/main/notebooks/fp/files/data_light.json).
SHA256 распакованного JSON (проверен при восстановлении): `a24255855ed619f8e5b8daee0eb614a8c5d8df7e417cf84fa9227ede334b9054`.

Из корня репозитория:

```bash
python -m lab_04.main lab_04/data_light.json.gz
```

Распаковка не требуется: программа открывает gzip напрямую. Для короткого воспроизводимого вывода используется `data_demo.json`. Проверены демонстрационный JSON и полный набор. Текущий полный протокол: [results/full_data.txt](results/full_data.txt).
