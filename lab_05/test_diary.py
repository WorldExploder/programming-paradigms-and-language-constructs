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
