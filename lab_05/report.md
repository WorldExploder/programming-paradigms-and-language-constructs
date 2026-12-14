# Лабораторная работа № 5

## Учебный ежедневник с кнопками Telegram

Леонтьев Д.А.

Группа ИУ5-32Б

Преподаватель: Гапанюк Ю.Е.

Москва, 2026

## Задание

Разработать Telegram-бота с кнопками. Реализовать ежедневник: расписание на сегодня, завтра и неделю, импорт текста или TXT, ежедневная отправка и сохранение в SQLite.

## Решение

Клавиатура отправляется в поле reply_markup Bot API. После /upload корректное расписание сохраняется сразу. Чередование ЧС/ЗН считается от известного понедельника. Входящие запросы, вычисления и транспорт разделены. Токен читается из .env или окружения. Полный код общих модулей приведён ниже.

## Область проверки

Сетевая доставка не проверена: токен Telegram отсутствует и вставляется пользователем. Экранная форма показывает локальный прогон, а не переписку Telegram. После вставки токена необходимо проверить меню, импорт и ежедневную отправку и добавить свои скриншоты. Для рассылки нужен работающий процесс. Сбой после отправки до фиксации даты может дать повтор.

## Запуск

```bash
python -m lab_05.main --demo
```

## Экранная форма локального выполнения

![Локальный запуск Python](results/output.png)

## Результаты

```text
$ python -m lab_05.main --demo
Пользователь: /start
Бот: Учебный ежедневник. Загружен демонстрационный пример.
/today, /tomorrow, /week — расписание. /upload — загрузить TXT или текст. /template — образец. /notify ЧЧ:ММ — ежедневная отправка по Москве. /off — отключить. /cancel — отменить ввод. /delete confirm — удалить свои данные. Формат: Пн | 08:30-10:00 | Предмет | Аудитория | каждую. Образец учебный: замените его своим расписанием.
Состояние: меню
Клавиатура: {'keyboard': [['Сегодня', 'Завтра', 'Неделя'], ['Загрузить расписание', 'Шаблон'], ['Помощь']], 'resize_keyboard': True}
Пользователь: Сегодня
Бот: Пн 14.12.2026 (ЧС)
08:30–10:00: Парадигмы программирования, ауд. 501
10:10–11:40: Математика, ауд. 305
Состояние: меню
Клавиатура: {'keyboard': [['Сегодня', 'Завтра', 'Неделя'], ['Загрузить расписание', 'Шаблон'], ['Помощь']], 'resize_keyboard': True}
Пользователь: /upload
Бот: Пришлите расписание текстом или файлом TXT UTF-8 до 100 КБ. /cancel — отмена.
Состояние: SCHEDULE
Клавиатура: {'remove_keyboard': True}
Пользователь: # Демонстрационное расписание. Замените своими занятиями.
Неделя ЧС: 2026-12-14
Пн | 08:30-10:00 | Парадигмы программирования | 501 | каждую
Пн | 10:10-11:40 | Математика | 305 | ЧС
Вт | 10:10-11:40 | Английский язык | 211 | каждую
Ср | 12:00-13:30 | Физика | 527 | ЗН
Чт | 08:30-10:00 | Программирование, практика | 501 | каждую
Пт | 10:10-11:40 | Математика | 305 | каждую
Бот: Расписание сохранено. Для рассылки: /notify 08:00
Состояние: меню
Клавиатура: {'keyboard': [['Сегодня', 'Завтра', 'Неделя'], ['Загрузить расписание', 'Шаблон'], ['Помощь']], 'resize_keyboard': True}
Пользователь: /notify 08:00
Бот: Ежедневная отправка в 08:00 по Москве включена.
Состояние: меню
Клавиатура: {'keyboard': [['Сегодня', 'Завтра', 'Неделя'], ['Загрузить расписание', 'Шаблон'], ['Помощь']], 'resize_keyboard': True}
Пользователь: Неделя
Бот: Пн 14.12.2026 (ЧС)
08:30–10:00: Парадигмы программирования, ауд. 501
10:10–11:40: Математика, ауд. 305

Вт 15.12.2026 (ЧС)
10:10–11:40: Английский язык, ауд. 211

Ср 16.12.2026 (ЧС)
Занятий нет.

Чт 17.12.2026 (ЧС)
08:30–10:00: Программирование, практика, ауд. 501

Пт 18.12.2026 (ЧС)
10:10–11:40: Математика, ауд. 305

Сб 19.12.2026 (ЧС)
Занятий нет.

Вс 20.12.2026 (ЧС)
Занятий нет.
Состояние: меню
Клавиатура: {'keyboard': [['Сегодня', 'Завтра', 'Неделя'], ['Загрузить расписание', 'Шаблон'], ['Помощь']], 'resize_keyboard': True}
Ежедневная отправка: [(17, 'Пн 14.12.2026 (ЧС)\n08:30–10:00: Парадигмы программирования, ауд. 501\n10:10–11:40: Математика, ауд. 305', '2026-12-14')]

```

## Проверка

```text
$ python -m unittest lab_05.test_diary -v
test_api_payload_and_token_not_in_errors (lab_05.test_diary.DiaryTests.test_api_payload_and_token_not_in_errors) ... ok
test_buttons_and_direct_upload (lab_05.test_diary.DiaryTests.test_buttons_and_direct_upload) ... ok
test_dates_and_week_parity (lab_05.test_diary.DiaryTests.test_dates_and_week_parity) ... ok
test_document_and_private_chat_adapter (lab_05.test_diary.DiaryTests.test_document_and_private_chat_adapter) ... ok
test_document_validation (lab_05.test_diary.DiaryTests.test_document_validation) ... ok
test_failed_delivery_and_blocked_user (lab_05.test_diary.DiaryTests.test_failed_delivery_and_blocked_user) ... ok
test_invalid_schedule (lab_05.test_diary.DiaryTests.test_invalid_schedule) ... ok
test_invalid_upload_keeps_saved_schedule (lab_05.test_diary.DiaryTests.test_invalid_upload_keeps_saved_schedule) ... ok
test_notifications_and_off (lab_05.test_diary.DiaryTests.test_notifications_and_off) ... ok
test_request_date_uses_moscow (lab_05.test_diary.DiaryTests.test_request_date_uses_moscow) ... ok
test_storage_restart_and_user_isolation (lab_05.test_diary.DiaryTests.test_storage_restart_and_user_isolation) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.006s

OK

```

## Текст программы

### lab_05/__init__.py

```python
"""Самостоятельная лабораторная работа по Telegram."""
```

### lab_05/main.py

```python
import argparse
from telegram_labs.launch import run
from telegram_labs.demo import demo

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--demo', action='store_true')
    args = parser.parse_args()
    demo(5) if args.demo else run(5)
```

### lab_05/test_diary.py

```python
import json
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo
from telegram_labs.app import DiaryBot, DEFAULT
from telegram_labs.schedule import parse_schedule, day_text
from telegram_labs.storage import Storage
from telegram_labs.telegram_api import TelegramAPI, TelegramError
from telegram_labs.launch import process_message, send_due

NOW = datetime(2026, 12, 14, 9, tzinfo=ZoneInfo('Europe/Moscow'))


class DiaryTests(TestCase):
    def setUp(self):
        self.storage = Storage(':memory:')
        self.addCleanup(self.storage.close)
        self.bot = DiaryBot(self.storage, 5)

    def test_buttons_and_direct_upload(self):
        text, keyboard = self.bot.reply(1, '/start', NOW)
        self.assertIn('keyboard', keyboard)
        self.bot.reply(1, '/upload', NOW)
        self.bot.reply(1, DEFAULT, NOW)
        self.assertEqual(self.storage.get(1)['schedule'], DEFAULT)
        self.assertNotIn(1, self.bot.sessions)

    def test_invalid_upload_keeps_saved_schedule(self):
        self.bot.reply(1, '/start', NOW)
        self.bot.reply(1, '/upload', NOW)
        self.assertIn('Ошибка', self.bot.reply(1, 'bad', NOW)[0])
        self.assertEqual(self.storage.get(1)['schedule'], DEFAULT)
        self.assertEqual(self.bot.sessions[1]['state'], 'SCHEDULE')

    def test_dates_and_week_parity(self):
        self.assertIn('Математика', day_text(DEFAULT, NOW.date()))
        next_monday = NOW.replace(day=21)
        self.assertNotIn('Математика', day_text(DEFAULT, next_monday.date()))
        self.assertIn('Занятий нет', day_text(DEFAULT, NOW.replace(day=20).date()))
        # 04.01.2027 — три недели после опоры ЧС, значит ЗН.
        self.assertIn('(ЗН)', day_text(DEFAULT, NOW.replace(year=2027, month=1, day=4).date()))

    def test_invalid_schedule(self):
        for text in ['', 'Пн | 25:00-26:00 | А | 1 | каждую',
                     'Пн | 10:00-09:00 | А | 1 | каждую',
                     'Пн | 08:00-09:00 | А | 1 | ЧС',
                     'Неделя ЧС: 2026-12-15\n' + DEFAULT.split('\n')[2],
                     'Пн | 08:00-09:00 | А | 1 | каждую\nПн | 08:30-09:30 | Б | 2 | ЗН']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_schedule(text)

    def test_notifications_and_off(self):
        self.bot.reply(1, '/notify 08:00', NOW)
        self.assertEqual(len(self.bot.due(NOW)), 1)
        self.assertEqual(self.bot.due(NOW.replace(hour=7)), [])
        api = Mock()
        send_due(self.bot, api, NOW)
        self.assertEqual(self.bot.due(NOW), [])
        self.bot.reply(1, '/off', NOW)
        self.assertEqual(self.bot.due(NOW.replace(day=15)), [])

    def test_failed_delivery_and_blocked_user(self):
        self.bot.reply(1, '/notify 08:00', NOW)
        api = Mock()
        api.send.side_effect = TelegramError()
        send_due(self.bot, api, NOW)
        self.assertEqual(len(self.bot.due(NOW)), 1)
        api.send.side_effect = TelegramError(403)
        send_due(self.bot, api, NOW)
        self.assertFalse(self.storage.get(1)['enabled'])

    def test_storage_restart_and_user_isolation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'db.sqlite3'
            db = Storage(path)
            db.save(1, DEFAULT, '09:00')
            db.save(2, DEFAULT, '10:00')
            db.mark_sent(1, '2026-12-14')
            db.close()
            db = Storage(path)
            self.assertEqual(db.get(1)['last_sent'], '2026-12-14')
            self.assertEqual(db.get(2)['notify'], '10:00')
            db.delete(1)
            self.assertIsNotNone(db.get(2))
            db.close()

    def test_document_and_private_chat_adapter(self):
        api = Mock()
        self.bot.reply(1, '/upload', NOW)
        api.document.return_value = DEFAULT
        process_message(self.bot, api, {'chat': {'id': 1, 'type': 'private'}, 'document': {'file_id': 'test'}})
        self.assertEqual(self.storage.get(1)['schedule'], DEFAULT)
        calls = api.send.call_count
        process_message(self.bot, api, {'chat': {'id': 2, 'type': 'group'}, 'text': '/start'})
        self.assertEqual(api.send.call_count, calls)

    def test_request_date_uses_moscow(self):
        # UTC 21:30 воскресенья — понедельник в Москве.
        timestamp = datetime(2026, 12, 13, 21, 30, tzinfo=ZoneInfo('UTC')).timestamp()
        api = Mock()
        process_message(self.bot, api, {'chat': {'id': 1, 'type': 'private'}, 'text': '/today', 'date': timestamp})
        self.assertIn('14.12.2026', api.send.call_args.args[1])

    def test_api_payload_and_token_not_in_errors(self):
        api = TelegramAPI('SECRET')
        with patch('telegram_labs.telegram_api.urlopen') as transport:
            transport.return_value.__enter__.return_value.read.return_value = b'{"ok": true, "result": {}}'
            api.send(1, 'Текст', {'keyboard': [['Сегодня']]})
            payload = json.loads(transport.call_args.args[0].data)
            self.assertEqual(payload['reply_markup']['keyboard'], [['Сегодня']])
        with patch('telegram_labs.telegram_api.urlopen', side_effect=TimeoutError):
            with self.assertRaises(TelegramError) as error:
                api.call('getMe', {})
            self.assertNotIn('SECRET', str(error.exception))

    def test_document_validation(self):
        api = TelegramAPI('test')
        for document in [{'file_size': 100001}, {'file_size': 1, 'file_name': 'a.exe'}]:
            with self.assertRaises(ValueError):
                api.document(document)
```

### telegram_labs/app.py

```python
"""ЛР-5: меню и импорт. ЛР-6: автомат SCHEDULE → TIME → CONFIRM."""
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from .schedule import parse_schedule, parse_time, day_text, week_text

MENU = {'keyboard': [['Сегодня', 'Завтра', 'Неделя'], ['Загрузить расписание', 'Шаблон'], ['Помощь']], 'resize_keyboard': True}
CONFIRM = {'keyboard': [['Да', 'Нет'], ['/cancel']], 'resize_keyboard': True}
HIDE = {'remove_keyboard': True}
DEFAULT = (Path(__file__).parent / 'data/example.txt').read_text(encoding='utf-8').strip()
HELP = ('/today, /tomorrow, /week — расписание. /upload — загрузить TXT или текст. '
        '/template — образец. /notify ЧЧ:ММ — ежедневная отправка по Москве. '
        '/off — отключить. /cancel — отменить ввод. /delete confirm — удалить свои данные. '
        'Формат: Пн | 08:30-10:00 | Предмет | Аудитория | каждую. '
        'Образец учебный: замените его своим расписанием.')


class DiaryBot:
    def __init__(self, storage, lab=6, timezone='Europe/Moscow'):
        if lab not in (5, 6):
            raise ValueError('Выберите ЛР 5 или 6')
        self.storage, self.lab = storage, lab
        self.zone = ZoneInfo(timezone)
        self.sessions = {}

    def reply(self, chat_id, text, now=None):
        """Возвращает пару (текст, клавиатура); токен и сеть не нужны."""
        now = now or datetime.now(self.zone)
        today = now.astimezone(self.zone).date()
        text = text.strip()
        command = text.split(maxsplit=1)[0].split('@')[0].lower() if text else ''
        if command == '/start':
            self.sessions.pop(chat_id, None)
            self.storage.ensure(chat_id, DEFAULT)
            return 'Учебный ежедневник. Загружен демонстрационный пример.\n' + HELP, MENU
        if command == '/delete':
            if text.lower() != '/delete confirm':
                return 'Для удаления своих данных: /delete confirm', MENU
            self.sessions.pop(chat_id, None)
            self.storage.delete(chat_id)
            return 'Расписание и настройки удалены.', HIDE
        if command == '/cancel':
            self.sessions.pop(chat_id, None)
            return 'Ввод отменён. Сохранённое расписание не изменено.', MENU
        self.storage.ensure(chat_id, DEFAULT)
        if command in ('/help', 'помощь'):
            return HELP, MENU
        if command in ('/template', 'шаблон'):
            return DEFAULT, MENU
        if command == '/off':
            self.storage.disable(chat_id)
            return 'Ежедневная отправка отключена.', MENU
        if command == '/notify':
            try:
                value = text.split(maxsplit=1)[1]
                parse_time(value)
            except (ValueError, IndexError):
                return 'Введите /notify ЧЧ:ММ, например /notify 08:00', MENU
            self.storage.notify(chat_id, value)
            return f'Ежедневная отправка в {value} по Москве включена.', MENU
        if command in ('/upload',) or text == 'Загрузить расписание':
            self.sessions[chat_id] = {'state': 'SCHEDULE'}
            return 'Пришлите расписание текстом или файлом TXT UTF-8 до 100 КБ. /cancel — отмена.', HIDE
        state = self.sessions.get(chat_id)
        if state:
            try:
                if state['state'] == 'SCHEDULE':
                    parse_schedule(text)
                    if self.lab == 5:
                        self.storage.save(chat_id, text)
                        self.sessions.pop(chat_id)
                        return 'Расписание сохранено. Для рассылки: /notify 08:00', MENU
                    state.update(state='TIME', schedule=text)
                    return 'Введите время ежедневной отправки ЧЧ:ММ по Москве.', HIDE
                if state['state'] == 'TIME':
                    parse_time(text)
                    state.update(state='CONFIRM', notify=text)
                    return f"Сохранить расписание и отправлять в {text}?\n" + day_text(state['schedule'], today), CONFIRM
                if text.casefold() == 'да':
                    self.storage.save(chat_id, state['schedule'], state['notify'])
                    self.sessions.pop(chat_id)
                    return 'Расписание и время сохранены.', MENU
                if text.casefold() == 'нет':
                    self.sessions[chat_id] = {'state': 'SCHEDULE'}
                    return 'Пришлите исправленное расписание.', HIDE
                return 'Выберите Да или Нет, либо /cancel.', CONFIRM
            except ValueError as error:
                return f'Ошибка: {error}. Повторите ввод или /cancel.', HIDE
        schedule = self.storage.get(chat_id)['schedule']
        if command in ('/today', 'сегодня', 'расписание'):
            return day_text(schedule, today), MENU
        if command in ('/tomorrow', 'завтра'):
            return day_text(schedule, today + timedelta(days=1)), MENU
        if command in ('/week', 'неделя'):
            return week_text(schedule, today), MENU
        return 'Выберите кнопку меню. /upload — загрузить расписание.', MENU

    def due(self, now=None):
        """Список готовых сообщений. Отметка ставится транспортом после отправки."""
        now = (now or datetime.now(self.zone)).astimezone(self.zone)
        day = now.date().isoformat()
        return [(p['chat_id'], day_text(p['schedule'], now.date()), day)
                for p in self.storage.subscriptions()
                if p['notify'] <= now.strftime('%H:%M') and p['last_sent'] != day]
```

### telegram_labs/demo.py

```python
from datetime import datetime
from zoneinfo import ZoneInfo
from .app import DiaryBot, DEFAULT
from .storage import Storage


def demo(lab):
    storage = Storage(':memory:')
    bot = DiaryBot(storage, lab)
    now = datetime(2026, 12, 14, 9, tzinfo=ZoneInfo('Europe/Moscow'))
    messages = ['/start', 'Сегодня', '/upload', DEFAULT]
    messages += ['08:00', 'Да'] if lab == 6 else ['/notify 08:00']
    messages += ['Неделя']
    for text in messages:
        print('Пользователь:', text)
        answer, keyboard = bot.reply(17, text, now)
        print('Бот:', answer)
        print('Состояние:', bot.sessions.get(17, {}).get('state', 'меню'))
        print('Клавиатура:', keyboard)
    print('Ежедневная отправка:', bot.due(now))
    storage.close()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('lab', type=int, choices=(5, 6))
    demo(parser.parse_args().lab)
```

### telegram_labs/launch.py

```python
"""Запуск: python -m telegram_labs.launch --lab 6."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import time
from .app import DiaryBot
from .storage import Storage
from .telegram_api import TelegramAPI, TelegramError


def load_config(path):
    """Простой .env: без выполнения shell-кода, окружение имеет приоритет."""
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            key, separator, value = line.partition('=')
            if separator and key.strip() in ('TELEGRAM_BOT_TOKEN', 'BOT_TIMEZONE'):
                os.environ.setdefault(key.strip(), value.strip().strip('\"\''))


def process_message(bot, api, message):
    """Обработка входящего Update отдельно от бесконечного polling для тестов."""
    if message.get('chat', {}).get('type') != 'private':
        return
    chat_id = message['chat']['id']
    if 'document' in message:
        if bot.sessions.get(chat_id, {}).get('state') != 'SCHEDULE':
            api.send(chat_id, 'Сначала нажмите /upload.')
            return
        try:
            text = api.document(message['document'])
        except ValueError as error:
            api.send(chat_id, str(error))
            return
    else:
        text = message.get('text')
        if text is None:
            api.send(chat_id, 'Используйте текст или файл TXT после /upload.')
            return
        if len(text.encode('utf-8')) > 100000:
            api.send(chat_id, 'Расписание должно быть не больше 100 КБ.')
            return
    now = datetime.fromtimestamp(message['date'], bot.zone) if 'date' in message else None
    answer, keyboard = bot.reply(chat_id, text, now)
    api.send(chat_id, answer, keyboard)


def send_due(bot, api, now=None):
    for chat_id, text, day in bot.due(now):
        try:
            api.send(chat_id, text)
        except TelegramError as error:
            if error.code == 403:
                bot.storage.disable(chat_id)
            elif error.code == 401:
                raise
            continue
        bot.storage.mark_sent(chat_id, day)


def run(lab, db_path=None):
    load_config(Path(__file__).parent / '.env')
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    if not token or token == 'PASTE_YOUR_TOKEN_HERE':
        raise SystemExit('Заполните TELEGRAM_BOT_TOKEN в telegram_labs/.env или переменной окружения.')
    storage = Storage(db_path or Path(__file__).resolve().parents[1] / f'lab_{lab:02d}/data/diary.sqlite3')
    bot = DiaryBot(storage, lab, os.environ.get('BOT_TIMEZONE', 'Europe/Moscow'))
    api, offset = TelegramAPI(token), 0
    try:
        api.call('getMe', {})
        print(f'ЛР-{lab}: бот запущен. Ctrl+C — остановка.')
        while True:
            try:
                send_due(bot, api)
                updates = api.call('getUpdates', {'offset': offset, 'timeout': 20, 'allowed_updates': ['message']})
                for update in updates:
                    if 'message' in update:
                        process_message(bot, api, update['message'])
                    offset = update['update_id'] + 1
            except TelegramError as error:
                if error.code in (401, 409):
                    raise SystemExit('Проверьте токен и отсутствие другого процесса с тем же ботом.') from None
                print('Сбой соединения, повтор через 5 секунд.')
                time.sleep(5)
    except KeyboardInterrupt:
        print('Бот остановлен.')
    finally:
        storage.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab', type=int, choices=(5, 6), default=6)
    parser.add_argument('--db', type=Path)
    args = parser.parse_args()
    run(args.lab, args.db)


if __name__ == '__main__':
    main()
```

### telegram_labs/schedule.py

```python
"""Разбор недельного расписания без зависимости от Telegram."""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
import re

DAYS = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']


@dataclass(frozen=True)
class Lesson:
    day: int
    start: str
    end: str
    subject: str
    room: str
    week: str = 'каждую'


def parse_time(value):
    if not re.fullmatch(r'\d{2}:\d{2}', value):
        raise ValueError('Время должно быть в формате ЧЧ:ММ')
    try:
        return time.fromisoformat(value)
    except ValueError:
        raise ValueError('Часы 00–23, минуты 00–59') from None


def parse_schedule(text):
    """Строки: Пн | 08:30-10:00 | Предмет | Аудитория | ЧС/ЗН/каждую."""
    lessons, anchor = [], None
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        try:
            if line.startswith('Неделя ЧС:'):
                if anchor is not None:
                    raise ValueError('Дата ЧС уже задана')
                anchor = date.fromisoformat(line.split(':', 1)[1].strip())
                if anchor.weekday() != 0:
                    raise ValueError('Дата ЧС должна быть понедельником')
                continue
            parts = [part.strip() for part in line.split('|')]
            if len(parts) != 5:
                raise ValueError('Нужно пять полей через |')
            day, interval, subject, room, week = parts
            if day not in DAYS or week not in ('ЧС', 'ЗН', 'каждую'):
                raise ValueError('Неизвестный день или тип недели')
            bounds = re.split('[-–—]', interval)
            if len(bounds) != 2:
                raise ValueError('Нужны начало и конец занятия')
            start, end = [part.strip() for part in bounds]
            if parse_time(start) >= parse_time(end):
                raise ValueError('Занятие должно закончиться после начала')
            if not subject or not room:
                raise ValueError('Предмет и аудитория не должны быть пустыми')
            lesson = Lesson(DAYS.index(day), start, end, subject, room, week)
            for previous in lessons:
                same_week = previous.week == week or 'каждую' in (previous.week, week)
                if previous.day == lesson.day and same_week and start < previous.end and previous.start < end:
                    raise ValueError('Занятия пересекаются')
            lessons.append(lesson)
        except ValueError as error:
            raise ValueError(f'Строка {number}: {error}') from None
    if not lessons:
        raise ValueError('Расписание пусто')
    if anchor is None and any(item.week != 'каждую' for item in lessons):
        raise ValueError('Для ЧС/ЗН укажите строку Неделя ЧС: ГГГГ-ММ-ДД')
    return sorted(lessons, key=lambda x: (x.day, x.start)), anchor


def day_text(text, day):
    lessons, anchor = parse_schedule(text)
    monday = day - timedelta(days=day.weekday())
    week = 'ЧС' if anchor is None or ((monday - anchor).days // 7) % 2 == 0 else 'ЗН'
    selected = [x for x in lessons if x.day == day.weekday() and x.week in ('каждую', week)]
    header = f'{DAYS[day.weekday()]} {day:%d.%m.%Y} ({week})'
    rows = [f'{x.start}–{x.end}: {x.subject}, ауд. {x.room}' for x in selected]
    return header + '\n' + ('\n'.join(rows) if rows else 'Занятий нет.')


def week_text(text, day):
    monday = day - timedelta(days=day.weekday())
    return '\n\n'.join(day_text(text, monday + timedelta(days=n)) for n in range(7))
```

### telegram_labs/storage.py

```python
"""Личные расписания и параметры уведомлений в SQLite."""
from pathlib import Path
import sqlite3


class Storage:
    def __init__(self, path):
        if str(path) != ':memory:':
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute('''CREATE TABLE IF NOT EXISTS profiles (
            chat_id INTEGER PRIMARY KEY, schedule TEXT NOT NULL,
            notify TEXT NOT NULL DEFAULT '08:00', enabled INTEGER NOT NULL DEFAULT 0,
            last_sent TEXT)''')
        self.db.commit()

    def get(self, chat_id):
        row = self.db.execute('SELECT * FROM profiles WHERE chat_id=?', (chat_id,)).fetchone()
        return dict(row) if row else None

    def ensure(self, chat_id, schedule):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO profiles(chat_id,schedule) VALUES(?,?)', (chat_id, schedule))
        return self.get(chat_id)

    def save(self, chat_id, schedule, notify=None):
        self.ensure(chat_id, schedule)
        with self.db:
            if notify is None:
                self.db.execute('UPDATE profiles SET schedule=? WHERE chat_id=?', (schedule, chat_id))
            else:
                self.db.execute('UPDATE profiles SET schedule=?,notify=?,enabled=1 WHERE chat_id=?', (schedule, notify, chat_id))

    def notify(self, chat_id, value):
        with self.db:
            self.db.execute('UPDATE profiles SET notify=?,enabled=1 WHERE chat_id=?', (value, chat_id))

    def disable(self, chat_id):
        with self.db:
            self.db.execute('UPDATE profiles SET enabled=0 WHERE chat_id=?', (chat_id,))

    def subscriptions(self):
        return [dict(row) for row in self.db.execute('SELECT * FROM profiles WHERE enabled=1')]

    def mark_sent(self, chat_id, day):
        with self.db:
            self.db.execute('UPDATE profiles SET last_sent=? WHERE chat_id=?', (day, chat_id))

    def delete(self, chat_id):
        with self.db:
            self.db.execute('DELETE FROM profiles WHERE chat_id=?', (chat_id,))

    def close(self):
        self.db.close()
```

### telegram_labs/telegram_api.py

```python
"""Минимальный клиент официального Bot API на стандартной библиотеке."""
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class TelegramError(RuntimeError):
    def __init__(self, code=0):
        super().__init__('Ошибка Telegram API' + (f' ({code})' if code else ''))
        self.code = code


class TelegramAPI:
    def __init__(self, token):
        self.token = token

    def call(self, method, payload):
        request = Request(f'https://api.telegram.org/bot{self.token}/{method}',
                          data=json.dumps(payload).encode('utf-8'),
                          headers={'Content-Type': 'application/json'})
        try:
            with urlopen(request, timeout=40) as response:
                answer = json.load(response)
        except HTTPError as error:
            raise TelegramError(error.code) from None
        except (URLError, TimeoutError, ValueError):
            raise TelegramError() from None
        if not answer.get('ok'):
            raise TelegramError(answer.get('error_code', 0))
        return answer['result']

    def send(self, chat_id, text, keyboard=None):
        # Запас относительно ограничения Telegram в 4096 символов.
        for start in range(0, len(text), 3000):
            payload = {'chat_id': chat_id, 'text': text[start:start + 3000]}
            if keyboard:
                payload['reply_markup'] = keyboard
            self.call('sendMessage', payload)

    def document(self, document):
        if document.get('file_size', 100001) > 100000:
            raise ValueError('Файл должен быть не больше 100 КБ')
        if not document.get('file_name', '').lower().endswith('.txt'):
            raise ValueError('Нужен файл TXT в UTF-8')
        metadata = self.call('getFile', {'file_id': document['file_id']})
        try:
            with urlopen(f'https://api.telegram.org/file/bot{self.token}/{metadata["file_path"]}', timeout=40) as response:
                data = response.read(100001)
            if len(data) > 100000:
                raise ValueError('Файл должен быть не больше 100 КБ')
            return data.decode('utf-8-sig')
        except UnicodeDecodeError:
            raise ValueError('Сохраните файл в UTF-8') from None
        except (URLError, TimeoutError):
            raise TelegramError() from None
```

## Вывод

Реализован и локально проверен учебный ежедневник с кнопками telegram. Сетевая доставка не проверена: токен Telegram отсутствует и вставляется пользователем. Экранная форма показывает локальный прогон, а не переписку Telegram. После вставки токена необходимо проверить меню, импорт и ежедневную отправку и добавить свои скриншоты. Для рассылки нужен работающий процесс. Сбой после отправки до фиксации даты может дать повтор.
