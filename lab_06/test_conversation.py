from unittest import TestCase
from telegram_labs.app import DiaryBot, DEFAULT
from telegram_labs.storage import Storage


class ConversationTests(TestCase):
    def setUp(self):
        self.db = Storage(':memory:')
        self.addCleanup(self.db.close)
        self.bot = DiaryBot(self.db, 6)
        self.bot.reply(1, '/upload')

    def test_exactly_three_states_and_confirm(self):
        self.assertEqual(self.bot.sessions[1]['state'], 'SCHEDULE')
        self.bot.reply(1, DEFAULT)
        self.assertEqual(self.bot.sessions[1]['state'], 'TIME')
        self.bot.reply(1, '07:30')
        self.assertEqual(self.bot.sessions[1]['state'], 'CONFIRM')
        self.bot.reply(1, 'Да')
        self.assertNotIn(1, self.bot.sessions)
        self.assertEqual(self.db.get(1)['notify'], '07:30')

    def test_invalid_time_and_confirmation(self):
        self.bot.reply(1, DEFAULT)
        for value in ('25:00', '7:30', '12:60', ''):
            self.assertIn('Ошибка', self.bot.reply(1, value)[0])
            self.assertEqual(self.bot.sessions[1]['state'], 'TIME')
        self.bot.reply(1, '08:00')
        self.bot.reply(1, 'Может быть')
        self.assertEqual(self.bot.sessions[1]['state'], 'CONFIRM')
        self.assertFalse(self.db.get(1)['enabled'])

    def test_cancel_does_not_change_saved_data(self):
        original = self.db.get(1)
        self.bot.reply(1, DEFAULT.replace('Физика', 'Химия'))
        self.bot.reply(1, '08:00')
        self.bot.reply(1, '/cancel')
        self.assertEqual(self.db.get(1), original)
        self.assertNotIn(1, self.bot.sessions)

    def test_no_returns_to_import(self):
        self.bot.reply(1, DEFAULT)
        self.bot.reply(1, '08:00')
        self.bot.reply(1, 'Нет')
        self.assertEqual(self.bot.sessions[1], {'state': 'SCHEDULE'})

    def test_sessions_independent(self):
        self.bot.reply(1, DEFAULT)
        self.bot.reply(2, '/upload')
        self.assertEqual(self.bot.sessions[1]['state'], 'TIME')
        self.assertEqual(self.bot.sessions[2]['state'], 'SCHEDULE')

    def test_start_keeps_saved_preferences(self):
        self.db.save(1, DEFAULT, '09:00')
        self.db.disable(1)
        self.bot.reply(1, '/start')
        self.assertEqual(self.db.get(1)['notify'], '09:00')
        self.assertFalse(self.db.get(1)['enabled'])
        self.assertNotIn(1, self.bot.sessions)
