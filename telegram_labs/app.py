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
