"""The standing world: streets, premises, prices, hours.

This is the part that does not move. It is read out of the world
database once, and the engine then runs people through it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import money
from .geo import StreetMap
from .hours import Hours
from .store import Store

WALK_M_PER_MIN = 80.0          # an ordinary walking pace, about 3 mph


@dataclass
class Premises:
    id: str
    name: str
    type: str
    junction: str
    lat: float
    lon: float
    address: str
    grade: str
    source: str
    attrs: dict = field(default_factory=dict)


class World:
    def __init__(self, store: Store):
        self.store = store
        self.c = store.consts()
        junctions = {n["id"]: (n["attrs"]["lat"], n["attrs"]["lon"]) for n in store.nodes("junction")}
        self.junction_names = {n["id"]: n["name"] for n in store.nodes("junction")}
        segments = [(e["src"], e["dst"], e["attrs"].get("street", "")) for e in store.edges("street")]
        self.street = StreetMap(junctions, segments)
        self.premises: dict[str, Premises] = {}
        for n in store.nodes("premises"):
            a = n["attrs"]
            self.premises[n["id"]] = Premises(
                id=n["id"], name=n["name"], type=a["type"], junction=a["junction"],
                lat=a["lat"], lon=a["lon"], address=a.get("address", ""),
                grade=n["grade"], source=n["source_id"], attrs=a)
        self.types: dict[str, dict] = {k[len("type."):]: v for k, v in self.c.items() if k.startswith("type.")}
        self.jobs: dict[str, dict] = {k[len("job."):]: v for k, v in self.c.items() if k.startswith("job.")}
        self.hours = Hours({k[len("hours."):]: v for k, v in self.c.items() if k.startswith("hours.")})
        self.shifts = Hours({k[len("shift."):]: v for k, v in self.c.items() if k.startswith("shift.")})
        self._money: dict[str, int] = {}
        self._by_type: dict[str, list[str]] = {}
        for p in self.premises.values():
            self._by_type.setdefault(p.type, []).append(p.id)
        self._walk: dict[tuple[str, str], int] = {}

    # ---- money -------------------------------------------------------------
    def amount(self, key: str) -> int:
        """A price or wage from the database, in farthings."""
        if key not in self._money:
            self._money[key] = money.parse(str(self.c[key]))
        return self._money[key]

    def number(self, key: str, default: float | None = None) -> float:
        if key not in self.c:
            if default is None:
                raise KeyError(key)
            return default
        return float(self.c[key])

    # ---- places ------------------------------------------------------------
    def type_of(self, pid: str) -> dict:
        return self.types.get(self.premises[pid].type, {})

    def hours_rule(self, pid: str) -> str:
        p = self.premises[pid]
        return p.attrs.get("hours") or self.type_of(pid).get("hours", "always")

    def is_open(self, pid: str, t: int) -> bool:
        return self.hours.is_open(self.hours_rule(pid), t)

    def closes_at(self, pid: str, t: int) -> int | None:
        return self.hours.closes_at(self.hours_rule(pid), t)

    def of_type(self, *types: str) -> list[str]:
        out: list[str] = []
        for ty in types:
            out.extend(self._by_type.get(ty, []))
        return out

    def walk_minutes(self, a: str, b: str) -> int:
        """Whole minutes to walk from premises a to premises b."""
        if a == b:
            return 0
        key = (a, b)
        if key not in self._walk:
            d = self.street.distance_m(self.premises[a].junction, self.premises[b].junction)
            if math.isinf(d):
                raise ValueError(f"no route between {a} and {b}")
            self._walk[key] = max(2, int(round(d / WALK_M_PER_MIN)) + 1)   # +1 for doors and kerbs
        return self._walk[key]

    def nearest(self, from_pid: str, candidates: list[str]) -> list[str]:
        return sorted(candidates, key=lambda c: (self.walk_minutes(from_pid, c), c))
