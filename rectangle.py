"""
rectangle.py
============
Custom Rectangle class — Accuknox Trainee (Topic: Custom Classes in Python)

Requirements
------------
1. Requires `length: int` and `width: int` at initialisation.
2. Iterable: yields {'length': <value>} then {'width': <value>}.

Usage
-----
    rect = Rectangle(10, 5)
    for dimension in rect:
        print(dimension)
    # {'length': 10}
    # {'width': 5}
"""


class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}


# ---------------------------------------------------------------------------
# Quick demo (run this file directly to verify)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    rect = Rectangle(10, 5)
    print("Iterating over Rectangle(10, 5):")
    for dimension in rect:
        print(" ", dimension)
