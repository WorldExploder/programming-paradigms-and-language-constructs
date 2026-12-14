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
