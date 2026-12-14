from pathlib import Path
import contextlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import textwrap
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
from report_specs import SPECS

ROOT=Path(__file__).resolve().parents[1]
ROOT=ROOT.resolve()
ENV=os.environ.copy()
# Установите зависимости в своём виртуальном окружении.
TEST_PYTHON=sys.executable
FONT=next((str(p) for p in (Path('/System/Library/Fonts/Menlo.ttc'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'), Path('C:/Windows/Fonts/consola.ttf')) if p.exists()), None)
if FONT is None:
    raise SystemExit('Установите моноширинный шрифт с кириллицей и укажите FONT в tools/build_reports.py')


def run(command, cwd):
    parts=shlex.split(command)
    if parts[0]=='python':parts[0]=TEST_PYTHON
    result=subprocess.run(parts,cwd=cwd,env=ENV,capture_output=True,text=True)
    if result.returncode:
        raise RuntimeError(f'{command}\n{result.stdout}\n{result.stderr}')
    return '$ '+command+'\n'+re.sub(r'\x1b\[[0-9;]*m', '', result.stdout+result.stderr)


def screenshot(log,path):
    lines=[]
    for line in log.splitlines()[:28]:
        lines.extend(textwrap.wrap(re.sub(r'\x1b\[[0-9;]*m','',line),95) or [''])
    lines=lines[:32]
    font=ImageFont.truetype(FONT,17)
    image=Image.new('RGB',(1120,66+len(lines)*25),(25,30,39))
    draw=ImageDraw.Draw(image)
    draw.text((25,15),'Локальный запуск Python · фактический вывод',font=font,fill=(139,204,182))
    for i,line in enumerate(lines):draw.text((25,52+i*25),line,font=font,fill=(235,237,240))
    image.save(path)


def code_block(doc,text):
    # Перенос длинных строк сохраняет текст, не обрезая листинг по правому краю.
    p=doc.add_paragraph(style='Code')
    p.paragraph_format.keep_together=False
    for i,line in enumerate(text.splitlines()):
        if i:p.add_run('\n')
        p.add_run(line.expandtabs(4))


def build(folder,spec):
    category,title,task,explanation,commands,test_args=spec
    work=ROOT/folder
    logs=work/'results';logs.mkdir(exist_ok=True)
    cwd=work if folder.startswith('extras/') else ROOT
    demo='\n'.join(run(command,cwd) for command in commands)
    tests=run('python '+shlex.join(test_args),cwd)
    if folder in ('extras/testing','extras/patterns'):
        tests+='\n'+run('python -m behave',cwd)
    (logs/'demo.txt').write_text(demo)
    (logs/'tests.txt').write_text(tests)
    screenshot(demo,logs/'output.png')
    limitation=''
    if folder in ('lab_05','lab_06'):
        limitation=('Сетевая доставка не проверена: токен Telegram отсутствует и вставляется пользователем. '
                    'Экранная форма показывает локальный прогон, а не переписку Telegram. '
                    'После вставки токена необходимо проверить меню, импорт и ежедневную отправку и добавить свои скриншоты. '
                    'Для рассылки нужен работающий процесс. Сбой после отправки до фиксации даты может дать повтор.')
    elif folder=='homework':
        limitation='Официальное ДЗ требует ранее неизвестный язык. Python выбран по просьбе пользователя; согласование этого отступления с преподавателем не подтверждено.'
    elif folder=='lab_04':
        limitation='Проверены демонстрационный JSON и полный исходный gzip-набор вакансий. SHA256 распакованного набора совпал с прежним паспортом. Полный протокол находится в results/full_data.txt; источник и команда приведены в DATA_SOURCE.md.'
    source=sorted([*work.rglob('*.py'), *work.rglob('*.feature')])
    source=[p for p in source if '__pycache__' not in p.parts]
    if folder in ('lab_05','lab_06'):
        source+=list(sorted((ROOT/'telegram_labs').glob('*.py')))
    if folder=='rk_02':
        source+=sorted(p for p in (ROOT/'rk_01').glob('*.py') if not p.name.startswith('test_'))
    # Исключены пустые __init__, полные рабочие листинги и тесты сохранены.
    source=[p for p in source if p.read_text().strip()]
    readme=f'# {category}: {title}\n\n{task}\n\n{explanation}\n\n## Запуск\n\n'
    if cwd==ROOT:readme+='Команды из корня репозитория, Python 3.10+:\n\n'
    else:readme+='Сначала перейдите в эту папку из корня репозитория:\n\n```bash\ncd '+folder+'\n```\n\n'
    readme+='```bash\n'+'\n'.join(commands)+'\npython '+shlex.join(test_args)+'\n```\n\n'
    if folder in ('extras/testing','extras/patterns'):readme+='BDD: `python -m behave` (нужен пакет behave).\n\n'
    if folder in ('lab_05','lab_06'):readme+='Для сетевого запуска и токена см. [инструкцию ежедневника](../telegram_labs/README.md).\n\n'
    if folder=='lab_04':readme+='[Источник полного набора и запуск gzip](DATA_SOURCE.md).\n\n'
    if limitation:readme+='## Условия проверки\n\n'+limitation+'\n\n'
    readme+='[Отчёт DOCX](report.docx) · [PDF](report.pdf) · [Markdown](report.md) · [Вывод](results/demo.txt) · [Тесты](results/tests.txt)\n'
    (work/'README.md').write_text(readme)
    parts=[f'# {category}\n\n## {title}\n\nЛеонтьев Д.А.\n\nГруппа ИУ5-32Б\n\nПреподаватель: Гапанюк Ю.Е.\n\nМосква, 2026\n\n## Задание\n\n'+task,'## Решение\n\n'+explanation]
    if limitation:parts+=['## Область проверки\n\n'+limitation]
    parts+=['## Запуск\n\n```bash\n'+'\n'.join(commands)+'\n```','## Экранная форма локального выполнения\n\n![Локальный запуск Python](results/output.png)','## Результаты\n\n```text\n'+demo+'\n```','## Проверка\n\n```text\n'+tests+'\n```','## Текст программы']
    for p in source:parts+=['### '+str(p.relative_to(ROOT))+'\n\n```'+('gherkin' if p.suffix=='.feature' else 'python')+'\n'+p.read_text().rstrip()+'\n```']
    parts+=['## Вывод\n\n'+('Реализован и локально проверен '+title.lower()+'. '+limitation).strip()]
    (work/'report.md').write_text('\n\n'.join(parts)+'\n')
    doc=Document()
    section=doc.sections[0]
    section.top_margin=section.bottom_margin=Inches(.85)
    section.left_margin=section.right_margin=Inches(.85)
    for name in ['Normal','Title','Heading 1','Heading 2','Heading 3']:
        style=doc.styles[name];style.font.name='Times New Roman';style.font.color.rgb=None
        style.font.size=Pt(12 if name=='Normal' else 17 if name=='Title' else 15 if name=='Heading 1' else 13)
    normal=doc.styles['Normal'];normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.1
    code=doc.styles.add_style('Code',1)
    code.font.name='Courier New';code.font.size=Pt(8)
    code.paragraph_format.space_after=Pt(4);code.paragraph_format.line_spacing=1.0
    code.paragraph_format.widow_control=False
    title_style=doc.styles['Title']
    for b in title_style.element.xpath('./w:pPr/w:pBdr/w:bottom'):b.set(qn('w:val'),'nil')
    for text in ['МГТУ им. Н.Э. Баумана','Кафедра ИУ5','Парадигмы и конструкции языков программирования']:
        p=doc.add_paragraph(text);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('\n\n')
    p=doc.add_paragraph(category,style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p=doc.add_paragraph(title,style='Heading 1');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('\n\n')
    for text in ['Выполнил: Леонтьев Д.А.','Группа: ИУ5-32Б','Проверяющий: Гапанюк Ю.Е.']:
        p=doc.add_paragraph(text);p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    doc.add_paragraph('\n')
    p=doc.add_paragraph('Москва, 2026');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()
    doc.add_heading('Задание',1);doc.add_paragraph(task)
    doc.add_heading('Решение',1);doc.add_paragraph(explanation)
    if folder=='lab_06':
        table=doc.add_table(rows=1,cols=3);table.style='Table Grid'
        for c,t in zip(table.rows[0].cells,['Состояние','Ввод','Следующее действие']):c.text=t
        for row in [('SCHEDULE','Корректное расписание','Переход в TIME'),('TIME','Корректное ЧЧ:ММ','Переход в CONFIRM'),('CONFIRM','Да / Нет','Сохранение / новый импорт')]:
            for c,t in zip(table.add_row().cells,row):c.text=t
    if limitation:doc.add_heading('Область проверки',1);doc.add_paragraph(limitation)
    doc.add_heading('Запуск',1);doc.add_paragraph('Команды выполняются '+('из корня репозитория.' if cwd==ROOT else 'из папки '+folder+'.'))
    code_block(doc,'\n'.join(commands))
    doc.add_heading('Экранная форма локального выполнения',1)
    doc.add_picture(str(logs/'output.png'),width=Inches(6.7))
    doc.add_paragraph('Рисунок 1. Фактический вывод локального запуска Python. Полный протокол приведён далее.')
    doc.add_heading('Результаты выполнения',1);code_block(doc,demo)
    doc.add_heading('Проверка',1);code_block(doc,tests)
    doc.add_heading('Текст программы',1)
    for p in source:
        doc.add_heading(str(p.relative_to(ROOT)),2)
        code_block(doc,p.read_text())
    doc.add_heading('Вывод',1);doc.add_paragraph(('Реализован и локально проверен '+title.lower()+'. '+limitation).strip())
    doc.add_heading('Источники',1)
    for u in ['https://github.com/ugapanyuk/courses_content/wiki/COURSE_PCPL_MAIN','https://docs.python.org/3/']:
        doc.add_paragraph(u)
    if folder in ('lab_05','lab_06'):doc.add_paragraph('https://core.telegram.org/bots/api')
    footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    doc.save(work/'report.docx')
    print(folder,len(source),'files',flush=True)

for folder,spec in SPECS.items():build(folder,spec)
# Общий текущий протокол без замены источников зависимостей.
result=subprocess.run([TEST_PYTHON,'run_checks.py'],cwd=ROOT,env=ENV,capture_output=True,text=True)
(ROOT/'validation/tests.txt').write_text(result.stdout+result.stderr)
if result.returncode:raise SystemExit(result.returncode)
