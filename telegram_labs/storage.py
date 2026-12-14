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
