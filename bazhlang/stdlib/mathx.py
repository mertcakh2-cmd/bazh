"""Basic mathematical helpers."""

import math

def square(value):
    return value * value

def cube(value):
    return value ** 3

def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))

def average(values):
    values = list(values)
    return sum(values) / len(values) if values else 0

def radians(degrees):
    return math.radians(degrees)

def degrees(radians_value):
    return math.degrees(radians_value)
