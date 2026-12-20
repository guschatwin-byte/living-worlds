"""1927 Gus's own birthday and age (ledger job 36; Gus, 13 and 20 December 2026), read at run time from `person.md` in
his private store, beside this repo. They are never written into this repo, which is public (trap 55), and never
given to his mind (`person.md` says so): his request carries neither. The engine keeps them as it keeps anyone's: he
is a year older on his birthday. His sign follows from the date, as anyone's does, and shapes nothing: his character
is his own mind's (docs/star_signs_built.md).
"""
from __future__ import annotations

import os
import re
from datetime import date

from .clock import to_datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILE = os.path.join(os.path.dirname(REPO), "living-worlds-gus", "person.md")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def born(path: str = DEFAULT_FILE) -> date | None:
    """His date of birth as person.md gives it ("born 2 March 1890"), or None where the file or the line is missing."""
    if not os.path.exists(path):
        return None
    m = re.search(r"\bborn (\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})\b", open(path, encoding="utf-8").read())
    if not m:
        return None
    try:
        return date(int(m.group(3)), MONTHS.index(m.group(2)) + 1, int(m.group(1)))
    except ValueError:
        return None


def give(world, gus, t: int, path: str = DEFAULT_FILE) -> bool:
    """Give 1927 Gus his birthday, its sign and his age at minute t, once. Returns whether they were given."""
    b = born(path)
    if b is None or gus.birthday is not None:
        return False
    today = to_datetime(t).date()
    gus.birthday = [b.month, b.day]
    gus.born_from = "gus-decisions"
    if "sign.dates" in world.c:
        from .character import sign_of
        gus.sign = sign_of(b.month, b.day, world.c["sign.dates"])
    if gus.age is None:
        gus.age = today.year - b.year - ((today.month, today.day) < (b.month, b.day))
    return True
