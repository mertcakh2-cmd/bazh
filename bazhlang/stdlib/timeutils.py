"""Date and time helpers."""

from datetime import datetime, date

def now():
    return datetime.now()

def today():
    return date.today()

def format_time(fmt="%H:%M:%S"):
    return datetime.now().strftime(fmt)

def format_date(fmt="%Y-%m-%d"):
    return date.today().strftime(fmt)
