"""London after dark (ledger job 58; Gus, 20 December 2026: "build 1, 2 & 3"; part (2) of "How people behave" in docs/STATUS.md).

Until now the streets were empty from closing time until the market porters walked in after three, and nobody who
did not live or work here ever came in except on New Year's Eve. Two things change that, and both work in a world
already running, because neither needs a new person or a new place (lw/checkpoint.py):

1. **The evening's crowd.** The people who came in for New Year's Eve are the district's visitors: people who neither
   live nor work here. Each evening the theatres are open, a share of them (the pack's `night.audience`) come in
   again by the way they live, sit through a show, and afterwards some go on to supper, a coffee stall, one of the
   squares or a station before they go home. Dice of the evening's own decide who, where and when, so the same seed
   gives the same night (standing rule 6). They carry no money and buy nothing, as before: they are there to be
   seen, and the day's figures leave them out.
2. **Constables walk their beats.** The constables of the police station were always at work, but indoors. Now a
   constable parades at the station, walks a round of fixed points (the squares, the stations, the stalls, the
   theatres and hotels: the pack's `beat`), stands a few minutes at each, comes in for his meal, and reports off.
   The last one at the station stays there (the serving rule). A constable on his beat is someone to ask the way of,
   and knows the district better than most (`beat.knows`).

Every figure is the builder's guess, in the pack and graded so. Not built: cabs and their ranks, stall keepers,
night buses, the clubs, anyone moved on or taken in charge. docs/after_dark.md says what each rests on.
"""
from __future__ import annotations

import random

from .clock import DAY, minute_of_day, weekday

FOREVER = 10 ** 9


# ------------------------------------------------------------------ the evening's crowd

def evening(eng, t: int) -> None:
    """Called once a day at the pack's hour: tonight's audience is drawn from the visitors who are at home."""
    w = eng.world
    cfg = w.c.get("night.audience")
    wd = weekday(t)
    if not cfg or wd not in cfg["days"]:
        return
    day0 = t - minute_of_day(t)
    lo, hi = cfg["arrive"]
    out_lo, out_hi = cfg["out"]
    theatres = sorted(pid for pid, p in w.premises.items() if p.type == "theatre"
                      and w.is_open(pid, day0 + hi) and (w.closes_at(pid, day0 + hi) or 0) > day0 + out_lo)
    pool = sorted((a for a in eng.agents.values() if a.visit is not None and a.visit.get("done")
                   and a.loc == a.home and a.act.get("kind") == "idle" and not a.visit.get("after")),
                  key=lambda a: a.id)
    if not theatres or not pool:
        return
    rng = random.Random(eng.seed * 7907 + day0 // DAY * 31 + 5)
    share = cfg["share_by_day"].get(str(wd), cfg["share"])
    chosen = rng.sample(pool, min(len(pool), int(len(pool) * share)))
    near = {}
    for a in sorted(chosen, key=lambda a: a.id):
        th = rng.choice(theatres)
        out = min(day0 + rng.randrange(out_lo, out_hi + 1), w.closes_at(th, day0 + hi) - 1)
        if th not in near:
            near[th] = _after_places(w, th, cfg)
        after, r, acc = [], rng.random(), 0.0
        for kind, chance in cfg["after"].items():
            acc += chance
            if r < acc:
                places = near[th].get(kind)
                if places:
                    after = [{"at": rng.choice(places), "what": cfg["after_what"][kind],
                              "minutes": rng.randrange(cfg["linger"][0], cfg["linger"][1] + 1)}]
                break
        a.visit = {"occasion": "evening", "at": th, "what": cfg["what"],
                   "first_for": a.visit.get("first_for", a.visit["what"]),     # what the store says they first came for
                   "arrive": day0 + rng.randrange(lo, hi + 1), "until": out, "after": after}
        eng._begin(a, t, "idle", a.loc, t + 1, why="setting out")
    eng.note(t, "evening_crowd", None, {"coming": len(chosen), "theatres": len(theatres)}, place="")


def _after_places(w, theatre: str, cfg: dict) -> dict:
    """For one theatre, the few nearest places of each kind people go on to after the show."""
    out = {}
    for kind, types in cfg["after_types"].items():
        found = sorted((w.walk_minutes(theatre, pid), pid) for pid, p in w.premises.items() if p.type in types)
        out[kind] = [pid for _, pid in found[:int(cfg["nearest"])]]
    return out


def after_the_show(a, eng, t: int) -> list[dict] | None:
    """A visitor whose show is over: on to one more place if they meant to and it is still open, else None (home)."""
    w, v = eng.world, a.visit
    while v.get("after"):
        step = v["after"].pop(0)
        trip = eng.trip_minutes(a, a.loc, step["at"])
        shuts = w.closes_at(step["at"], t + trip) if w.is_open(step["at"], t + trip) else t
        shuts = FOREVER if shuts is None else shuts
        until = min(t + trip + step["minutes"], shuts - 1)
        if until >= t + trip + 5:
            return [{"do": "move", "to": step["at"]}, {"do": "attend", "at": step["at"], "until": until, "what": step["what"]}]
    return None


# ------------------------------------------------------------------ the beat

def beat_of(eng, a) -> list[str]:
    """This constable's round: fixed points in his slice of the district, in the order he walks them."""
    w = eng.world
    cfg = w.c["beat"]
    made = getattr(eng, "_beats", None)
    if made is None or made[0] != a.employer:
        import math
        here = w.premises[a.employer]
        stops = sorted((math.atan2(p.lat - here.lat, p.lon - here.lon), pid) for pid, p in w.premises.items()
                       if p.type in cfg["stop_types"] and pid != a.employer
                       and w.walk_minutes(a.employer, pid) <= cfg["reach_minutes"])
        n = max(1, min(int(cfg["rounds"]), len(stops)))
        rounds = [[] for _ in range(n)]
        for i, (_, pid) in enumerate(stops):
            rounds[i * n // len(stops)].append(pid)
        for r in rounds:                         # each round walked nearest-first from the station
            order, at, left = [], a.employer, sorted(r)
            while left and len(order) < int(cfg["stops_most"]):
                nxt = min(left, key=lambda pid: (w.walk_minutes(at, pid), pid))
                order.append(nxt)
                left.remove(nxt)
                at = nxt
            r[:] = order
        eng._beats = made = (a.employer, rounds)
    rounds = made[1]
    return rounds[a.idx % len(rounds)]


def reserve(eng, station: str, t: int):
    """Who minds the station now: of its people who have begun a turn that still has a while to run, the first by
    id. Everyone else of a walking job goes out. Turns overlap, so there is one as long as anyone has come in."""
    w = eng.world
    staff = getattr(eng, "_station_staff", None)
    if staff is None or staff[0] != station:
        eng._station_staff = staff = (station, sorted((b for b in eng.agents.values() if b.employer == station), key=lambda b: b.id))
    least = int(w.c["beat"]["hand_over_minutes"])
    for b in staff[1]:
        if not b.shift:
            continue
        opened = w.shifts.opened_at(b.shift, t)
        if opened is None or b.flags.get("shift_begun") != opened:
            continue
        shuts = w.shifts.closes_at(b.shift, t)
        if shuts is not None and shuts - t > least:
            return b
    return None


def beat_intents(a, eng, t: int, on_until: int, began: int | None, hungry: bool) -> list[dict] | None:
    """What a constable on duty does next, or None to leave it to the ordinary rules (his meal, reporting on)."""
    w = eng.world
    cfg = w.c.get("beat")
    if not cfg or a.job not in cfg["jobs"] or a.visit is not None:
        return None
    station = a.employer
    if a.loc == station and (began is None or a.flags.get("shift_begun") != began):
        return [{"do": "work", "until": min(on_until, t + int(cfg["parade_minutes"]))}]         # reporting on
    kept_in = reserve(eng, station, t)
    if kept_in is a:                             # his turn to mind the station: in, and the ordinary rules there
        return None if a.loc == station else [{"do": "move", "to": station}, {"do": "work", "until": min(on_until, t + 60)}]
    if a.loc == station:
        if kept_in is None or hungry or eng.last_one(a, t) or on_until - t <= int(cfg["in_by_minutes"]):
            return None
    elif hungry:
        return None                              # in for his meal: the ordinary rules take him to the station
    rnd = beat_of(eng, a)
    if not rnd:
        return None
    back = eng.trip_minutes(a, a.loc, station)
    if on_until - t <= back + int(cfg["in_by_minutes"]):
        return [{"do": "move", "to": station}, {"do": "work", "until": on_until}] if a.loc != station else None
    nxt = rnd[(rnd.index(a.loc) + 1) % len(rnd)] if a.loc in rnd else rnd[0]
    trip = eng.trip_minutes(a, a.loc, nxt)
    stand = int(cfg["stand_minutes"][0]) + (a.idx * 7 + t // 13) % (int(cfg["stand_minutes"][1]) - int(cfg["stand_minutes"][0]) + 1)
    return [{"do": "move", "to": nxt}, {"do": "beat", "at": nxt, "until": t + trip + stand}]
