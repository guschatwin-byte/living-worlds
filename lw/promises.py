"""Plans and promises: what a person has said they will do, and whether they do it.

Stage four of the character engine (docs/character_engine.md). Three kinds of promise:

  * a STANDING ARRANGEMENT: the same evening each week with a friend at a pub, drawn once by seeded dice for the
    sociable (a person's week has a shape);
  * an ARRANGEMENT made between two friends at the bottom of a glass, or asked for by an outside mind: a drink
    together on a named evening;
  * a DEBT to someone who stood them a meal, to be paid when money next comes in.

A person TRIES to keep a promise: when the time comes the pull of keeping it (their steadiness, their regard for
the friend) is weighed against what is in the way (tiredness, an early start, a thin purse), and the dice choose,
favouring the stronger. Someone at work at the hour cannot come at all. Keeping one's word raises the friend's
regard; breaking it, or leaving a friend waiting, lowers it; and regard tells on who is asked along, who is lent
to, and who will make another arrangement. Every figure is the pack's (`promise.`) and every one is a guess.
"""
from __future__ import annotations

import random

from .character import lean
from .clock import DAY, fmt, weekday

OPEN = ("made", "going")
EVENING = 19 * 60 + 30          # half past seven: when friends meet (the pack may say otherwise)


def draw_standing(agents: list, knows: dict, world, seed: int) -> None:
    """Give some sociable people a weekly evening with a friend. Dice of their own; pairs only; an evening on
    which neither is at work."""
    if "promise.standing_share" not in world.c:
        return
    r = random.Random(seed * 97 + 29)
    share = world.number("promise.standing_share")
    by_id = {a.id: a for a in agents}
    minute = int(world.number("promise.evening_minute", EVENING))
    for a in agents:
        x, d = r.random(), r.randrange(7)
        if a.visit is not None or a.standing or not a.local_pub or not a.wage or x >= share * lean(a, "sociable"):
            continue
        for b_id in sorted(knows.get(a.id, ())):
            b = by_id[b_id]
            if b.visit is not None or b.standing or not b.wage:      # both in work: nobody promises a pint they cannot buy
                continue
            days = [wd for wd in [(d + k) % 7 for k in range(7)]
                    if all(not (p.shift and world.shifts.is_open(p.shift, ((wd - 5) % 7) * DAY + minute + m)) for p in (a, b) for m in (0, 60))
                    and world.is_open(a.local_pub, ((wd - 5) % 7) * DAY + minute + 30)]
            if days:
                for p, q in ((a, b), (b, a)):
                    p.standing.append({"with": q.id, "at": a.local_pub, "weekday": days[0], "minute": minute})
                break


def standing_words(a, eng) -> list[str]:
    days = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    return [f"{days[s['weekday']]} evenings with {eng.agents[s['with']].name} at {eng.world.premises[s['at']].name}" for s in a.standing]


def open_words(a, eng) -> list[str]:
    """What a person has promised and not yet done, for their own mind."""
    out = [f"to meet {eng.agents[p['with']].name} at {eng.world.premises[p['at']].name}, {fmt(p['when'])}"
           for p in a.promises if p["state"] in OPEN]
    out += [f"to pay back {eng.agents[d['to']].name}" for d in a.owes]
    return out


def todays(a, eng, t: int) -> None:
    """Turn today's standing arrangement into a promise for this evening, once."""
    for s in a.standing:
        if weekday(t) != s["weekday"]:
            continue
        when = t - t % DAY + s["minute"]
        pid = "s:" + ":".join(sorted((a.id, s["with"]))) + f":{when // DAY}"
        if t <= when and not any(p["id"] == pid for p in a.promises):
            a.promises.append({"id": pid, "with": s["with"], "at": s["at"], "when": when,
                               "until": when + int(eng.world.number("promise.stay_minutes", 90)), "state": "made", "standing": True})
