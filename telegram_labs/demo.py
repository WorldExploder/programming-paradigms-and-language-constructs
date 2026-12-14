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
