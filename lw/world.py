"""The standing world: streets, premises, prices, hours.

This is the part that does not move. It is read out of the world
database once, and the engine then runs people through it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .clock import parse as parse_time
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

        # When the run begins, and the occasions that make a day different (the pack's `occasion.` figures).
        self.start_minute = parse_time(self.c["sim.start"]) if "sim.start" in self.c else 0
        by_name = {p.name: p.id for p in self.premises.values()}
        self.special_open: dict[str, list[tuple[int, int]]] = {}
        self.kept_on: dict[str, list[tuple[int, int, frozenset]]] = {}
        self.occasions: dict[str, list[dict]] = {}
        specs = sorted(((k, self.c[k]) for k in self.c if k.startswith("occasion.")), key=lambda kv: (kv[1].get("order", 99), kv[0]))
        for key, spec in specs:
            _, occasion, part = key.split(".", 2)
            ids = sorted([by_name[n] for n in spec.get("places", [])] + self._by_type.get(spec.get("at_type", ""), []))
            p = {"key": part, "what": spec["what"], "places": ids,
                 "from": parse_time(spec["from"]), "until": parse_time(spec["until"]),
                 "who": spec.get("who"), "living_here": bool(spec.get("living_here")), "resident_chance": float(spec.get("resident_chance", 0)),
                 "visitors": int(spec.get("visitors", 0)), "arrive_over": int(spec.get("arrive_over", 30)),
                 "leave_over": int(spec.get("leave_over", 20)),
                 "come_by": sorted(by_name[n] for n in spec.get("visitors_come_by", []))}
            if spec.get("opens"):              # a place that is usually shut at that hour opens for it
                for pid in ids:
                    self.special_open.setdefault(pid, []).append((parse_time(spec["opens"]), p["until"] + 15))
            stay = spec.get("staff_stay")      # the people who serve it stay on past the end of their shift
            if stay:
                for pid in ids:
                    self.kept_on.setdefault(pid, []).append((p["from"], parse_time(stay["until"]), frozenset(stay["shifts"])))
            self.occasions.setdefault(occasion, []).append(p)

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

    def _special(self, pid: str, t: int) -> int | None:
        """If the place is open at t for an occasion, the minute that opening ends."""
        for a, b in self.special_open.get(pid, ()):
            if a <= t < b:
                return b
        return None

    def kept_on_until(self, employer: str | None, shift: str | None, t: int) -> int | None:
        """If the staff on this shift at this place are kept on at t for an occasion, the minute they are let go."""
        for a, b, shifts in self.kept_on.get(employer or "", ()):
            # Someone on a rota of their own is kept on if their turn is on when the occasion begins.
            if a <= t < b and (shift in shifts or (shift and shift.startswith("rota:") and self.shifts.is_open(shift, a))):
                return b
        return None

    def occasion_near(self, t: int) -> bool:
        """Is this the day or night of an occasion: one under way, or due within eight hours?"""
        return any(p["from"] - 8 * 60 <= t < p["until"] for parts in self.occasions.values() for p in parts)

    def going_on(self, pid: str, t: int) -> str | None:
        """What is happening at this place at t, if an occasion is under way there: something anyone
        standing there can see for themselves. Nothing is said before it begins or after it ends."""
        for parts in self.occasions.values():
            for p in parts:
                if pid in p["places"] and p["from"] <= t < p["until"]:
                    return p["what"]
        return None

    def is_open(self, pid: str, t: int) -> bool:
        return self._special(pid, t) is not None or self.hours.is_open(self.hours_rule(pid), t)

    def closes_at(self, pid: str, t: int) -> int | None:
        usual, special = self.hours.closes_at(self.hours_rule(pid), t), self._special(pid, t)
        if usual is not None and special is not None:
            return max(usual, special)
        return usual if usual is not None else special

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
