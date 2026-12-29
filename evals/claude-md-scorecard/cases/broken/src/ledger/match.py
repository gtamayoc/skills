from datetime import timedelta

WINDOW = timedelta(days=2)


def matches(entry, line):
    return entry.amount == line.amount and abs(entry.date - line.date) <= WINDOW
