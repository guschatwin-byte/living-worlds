"""Opening hours.

Each kind of premises follows a named rule, such as 'pub' or 'shop'.
A rule lists, for each day of the week, the spans of the day it is
open, in minutes after midnight. A span may run past midnight.
"""
from __future__ import annotations

from .clock import DAY, minute_of_day, weekday

DAY_KEYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


class Hours:
    def __init__(self, rules: dict[str, dict]):
        """rules: name -> {'always': true} or {'mon': [[start, end], ...], ...}.
        The keys 'weekdays' (Mon-Fri) and 'mon-sat' are accepted as shorthand."""
        self.rules: dict[str, list[list[tuple[int, int]]] | None] = {}
        for name, rule in rules.items():
            if rule.get("always"):
                self.rules[name] = None
                continue
            week: list[list[tuple[int, int]]] = [[] for _ in range(7)]
            general = ("daily", "mon-sat", "weekdays")       # broad keys first, named days override
            for key, spans in sorted(rule.items(), key=lambda kv: (kv[0] not in general, kv[0])):
                if key == "weekdays":
                    days = range(0, 5)
                elif key == "mon-sat":
                    days = range(0, 6)
                elif key == "daily":
                    days = range(0, 7)
                else:
                    days = [DAY_KEYS.index(key)]
                for d in days:
                    week[d] = [(int(a), int(b)) for a, b in spans]
            self.rules[name] = week

    def spans_on(self, rule: str, wd: int) -> list[tuple[int, int]]:
        week = self.rules[rule]
        return [(0, DAY)] if week is None else week[wd]

    def is_open(self, rule: str, t: int) -> bool:
        return self.closes_at(rule, t) is not None

    def closes_at(self, rule: str, t: int) -> int | None:
        """If open at time t, the absolute minute it next closes; else None."""
        week = self.rules[rule]
        if week is None:
            return t + 10 * 365 * DAY
        wd, mod, day0 = weekday(t), minute_of_day(t), t - minute_of_day(t)
        for a, b in week[wd]:
            if a <= mod < b:
                return day0 + b
        for a, b in week[(wd - 1) % 7]:                      # a span that began yesterday
            if b > DAY and mod < b - DAY:
                return day0 + (b - DAY)
        return None

    def opened_at(self, rule: str, t: int) -> int | None:
        """If open at time t, the absolute minute the current span began; else None."""
        week = self.rules[rule]
        if week is None:
            return 0
        wd, mod, day0 = weekday(t), minute_of_day(t), t - minute_of_day(t)
        for a, b in week[wd]:
            if a <= mod < b:
                return day0 + a
        for a, b in week[(wd - 1) % 7]:
            if b > DAY and mod < b - DAY:
                return day0 - DAY + a
        return None

    def next_opening(self, rule: str, t: int) -> int | None:
        """The next absolute minute at or after t when it is open."""
        if self.is_open(rule, t):
            return t
        week = self.rules[rule]
        day0 = t - minute_of_day(t)
        for ahead in range(0, 8):
            wd = (weekday(t) + ahead) % 7
            for a, _b in sorted(week[wd]):
                start = day0 + ahead * DAY + a
                if start >= t:
                    return start
        return None
