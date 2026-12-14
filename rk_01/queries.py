"""Чистые запросы. Все связи и агрегаты вычисляются по ID."""
import re


def one_to_many(conductors, orchestras):
    return [(c.surname, c.salary, o.name) for o in orchestras
            for c in conductors if c.orchestra_id == o.id]


def many_to_many(conductors, orchestras, links):
    return [(c.surname, c.salary, o.name) for link in links
            for o in orchestras for c in conductors
            if link.orchestra_id == o.id and link.conductor_id == c.id]


def salary_statistics(conductors, orchestras, operation):
    operations = {'sum': sum, 'min': min, 'max': max, 'count': len,
                  'average': lambda xs: sum(xs) / len(xs),
                  'rounded_average': lambda xs: round(sum(xs) / len(xs), 2)}
    if operation not in operations:
        raise ValueError('Неизвестный агрегат')
    result = []
    for o in orchestras:
        salaries = [c.salary for c in conductors if c.orchestra_id == o.id]
        if salaries or operation == 'count':
            result.append((o.name, operations[operation](salaries)))
    return sorted(result, key=lambda row: row[1], reverse=operation == 'sum')


def grouped(conductors, orchestras, predicate, links=None):
    # Список пар сохраняет разные оркестры с одинаковыми названиями.
    return [(o.name, [c.surname for c in conductors
                     if (c.orchestra_id == o.id if links is None else
                         any(l.orchestra_id == o.id and l.conductor_id == c.id for l in links))])
            for o in orchestras if predicate(o.name.casefold())]


def run_queries(letter, conductors, orchestras, links):
    one = one_to_many(conductors, orchestras)
    many = many_to_many(conductors, orchestras, links)
    has_word = lambda name: 'оркестр' in re.findall(r'\w+', name)
    starts_a = lambda name: name.startswith('а')
    stats = lambda op: salary_statistics(conductors, orchestras, op)
    if letter == 'А':
        return (sorted(one, key=lambda row: row[2]), stats('sum'),
                grouped(conductors, orchestras, has_word, links))
    if letter == 'Б':
        return (sorted(one, key=lambda row: row[0]), stats('count'),
                [row for row in many if row[0].casefold().endswith('ов')])
    if letter == 'В':
        return ([row for row in one if row[0].casefold().startswith('а')], stats('min'),
                sorted(many, key=lambda row: row[0]))
    if letter == 'Г':
        return (grouped(conductors, orchestras, starts_a), stats('max'),
                sorted(many, key=lambda row: row[2]))
    if letter == 'Д':
        return ([row for row in one if row[0].casefold().endswith('ов')], stats('average'),
                grouped(conductors, orchestras, starts_a, links))
    if letter == 'Е':
        return (grouped(conductors, orchestras, has_word), stats('rounded_average'),
                [row for row in many if row[0].casefold().startswith('а')])
    raise ValueError('Допустимы наборы А, Б, В, Г, Д, Е')
