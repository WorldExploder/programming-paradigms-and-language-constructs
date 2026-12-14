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
