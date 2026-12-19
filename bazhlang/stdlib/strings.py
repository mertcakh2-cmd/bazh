"""String helpers."""

def reverse(value):
    return str(value)[::-1]

def capitalize_words(value):
    return str(value).title()

def contains(value, search):
    return str(search) in str(value)

def repeat(value, amount):
    return str(value) * max(0, int(amount))

def trim(value):
    return str(value).strip()

def words(value):
    return str(value).split()
