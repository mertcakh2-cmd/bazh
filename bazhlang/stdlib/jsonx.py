"""JSON helpers."""

import json

def parse(value):
    return json.loads(value)

def stringify(value):
    return json.dumps(value, indent=2, ensure_ascii=False)

def load(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)

def save(path, value):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(value, file, indent=2, ensure_ascii=False)
