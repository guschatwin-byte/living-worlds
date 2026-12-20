"""Things that must always be true.

These are the bars the world has to clear. The engine checks them
several times every simulated day; a single failure is a bug in the
world, not a quirk to live with.
"""
from __future__ import annotations

from .engine import CUSTOMER_ACTS, EXTERNAL


def money_is_conserved(eng) -> list[str]:
    """Every penny that leaves one pocket arrives in another."""
    total = sum(eng.bal.values())
    return [] if total == 0 else [f"money not conserved: the books are out by {total} farthings"]


def nobody_is_overdrawn(eng) -> list[str]:
    """People cannot spend money they do not have. (Businesses can run a
    week's deficit; it is settled against outside trade on Sunday night.)"""
    return [f"{a.id} has a negative purse ({eng.bal[a.id]} farthings)"
            for a in eng.agents.values() if eng.bal[a.id] < 0]


def one_place_at_a_time(eng, t: int) -> list[str]:
    """Everyone is doing exactly one thing, in exactly one real place."""
    out = []
    w = eng.world
    for a in eng.agents.values():
        if a.id in eng.pending:
            continue
        act = a.act
        if not act:
            out.append(f"{a.id} is doing nothing at all")
            continue
        if not (act["t0"] <= t <= act["t1"]):
            out.append(f"{a.id}'s activity {act['kind']} does not cover the present moment")
        if a.loc not in w.premises:
            out.append(f"{a.id} is in a place that does not exist: {a.loc!r}")
        if act["kind"] == "walk":
            if act["from"] != a.loc or act["place"] not in w.premises:
                out.append(f"{a.id} is walking between places that do not line up")
        elif act["place"] != a.loc:
            out.append(f"{a.id} is recorded in two places: {a.loc} and {act['place']}")
    return out


def customers_only_when_open(eng, t: int) -> list[str]:
    """Nobody is drinking in a shut pub or sitting in a dark theatre."""
    out = []
    w = eng.world
    for a in eng.agents.values():
        act = a.act
        if act.get("kind") in CUSTOMER_ACTS and t < act["t1"]:
            place = act["place"]
            if place == a.home or (place == a.employer and act["kind"] == "eat"):
                continue
            if not w.is_open(place, t):
                out.append(f"{a.id} is a customer in {place} while it is shut")
    return out


def work_happens_at_work(eng, t: int) -> list[str]:
    out = []
    for a in eng.agents.values():
        act = a.act
        if (act.get("kind") == "work" and not act.get("casual") and not act.get("beat") and act["place"] != a.employer
                and act.get("hire") not in a.taken_on):
            out.append(f"{a.id} is working somewhere other than their employer")
    return out


def needs_in_range(eng) -> list[str]:
    return [f"{a.id} has needs out of range"
            for a in eng.agents.values()
            if not (0 <= a.hunger <= 100 and 0 <= a.fatigue <= 100)]


def check_all(eng, t: int) -> list[str]:
    found = []
    found += money_is_conserved(eng)
    found += nobody_is_overdrawn(eng)
    found += one_place_at_a_time(eng, t)
    found += customers_only_when_open(eng, t)
    found += work_happens_at_work(eng, t)
    found += needs_in_range(eng)
    return [f"[minute {t}] {msg}" for msg in found]


__all__ = ["check_all", "EXTERNAL"]
