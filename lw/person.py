"""1927 Gus's own birthday and age (ledger jobs 36 and 63): his answer of 13 December 2026, "His birthday is 23rd
January and he goes into the simulation aged 33", kept in the pack (`arrival.birthday`, `arrival.age`). Gus, 20
December: "it literally doesnt matter if its public". His mind knows them as anyone knows their own (`words`), but not
the year he was born, which is in the future (standing rule 4). The engine keeps them as it keeps anyone's: he is a
year older on his birthday. His sign follows from the date, as anyone's does, and shapes nothing: his character is his
own mind's (docs/star_signs_built.md).
"""
from __future__ import annotations

from datetime import date

from .clock import to_datetime

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def birthday(world) -> tuple[int, int] | None:
    """(month, day) from the pack, or None where the pack has no birthday for him."""
    if "arrival.birthday" not in world.c:
        return None
    day, month = str(world.c["arrival.birthday"]).split()
    return MONTHS.index(month) + 1, int(day)


def give(world, gus, t: int) -> bool:
    """Give 1927 Gus his birthday, its sign and his age at minute t, once: on his arrival, or when a day saved
    before he had them is picked up. Returns whether they were given."""
    b = birthday(world)
    if b is None or gus.birthday is not None:
        return False
    gus.birthday = [b[0], b[1]]
    gus.born_from = "gus-decisions"
    if "sign.dates" in world.c:
        from .character import sign_of
        gus.sign = sign_of(b[0], b[1], world.c["sign.dates"])
    if gus.age is None and "arrival.age" in world.c:
        came, now = to_datetime(int(world.number("arrival.t"))).date(), to_datetime(t).date()
        passed = sum(1 for y in range(came.year, now.year + 1) if came < date(y, b[0], b[1]) <= now)
        gus.age = int(world.number("arrival.age")) + passed
    return True


def words(a) -> str | None:
    """His birthday as he would say it ("23 January"), never the year."""
    return f"{a.birthday[1]} {MONTHS[a.birthday[0] - 1]}" if a.birthday else None
