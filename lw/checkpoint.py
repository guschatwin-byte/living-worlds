"""One day at a time (ledger job 10; Gus, 6 December 2026: "each day carries on from the saved end of the last,
and a fix never rewrites a day I've read").

A day's run ends with the whole world written to a folder: the database (every event and payment so far) and
everything the engine holds in memory (people, purses, plans, the clock, what is queued). The next day's run
starts from those files, so it carries on exactly where the last stopped. A test holds that a run saved and picked
up at midnight has the same history, to the last event, as one that ran straight through (standing rule 6).

Each save also writes `day-NN.json`: the day, the seed, the history's fingerprint so far, and the fingerprints of
the code and of the pack it was made with. A day already saved is never run again over the top of itself: `save`
refuses to replace one. So a fix to the code or the pack changes only the days after it.

A fix reaches the days after it this way (`load`):
- The code is always today's: Python reads it afresh each night. Anything today's engine or people keep that the
  saved day did not have yet (a new kind of record, say) starts empty, as it would for a person new to the world,
  and `load` says what it filled in.
- The pack's figures, hours, sources and the names and grades of places are read from the pack as it is now, so a
  corrected price or opening hour holds from the next day on. People already made keep what they were made with
  (their wage, their home, their character, the turns on their rota): the people-maker is not run again.
- One carry-over is written: a world made before star signs (job 16) is given them when it is next picked up
  (job 53, Gus: "Star sign stuff should be running now"): everyone's birthday and sign as a world made today would
  have them, and their character read again from their own dice with the sign's shift.
- The map is the one thing a running world cannot take a fix to: if the pack's places, or what kind of place each
  is, differ from the saved day's, `load` refuses and says which, because people live and work in them. Carrying a
  world over to a changed map needs a carry-over written for it, or a fresh start; that is Gus's call.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import pickle
import re
import sqlite3

from .clock import DAY
from .store import Store

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PACK = os.path.join(REPO, "packs", "wc2_1927")
DAY_FILE = re.compile(r"^day-(-?\d+)\.json$")


def _fingerprint(folder: str) -> str:
    h = hashlib.sha256()
    for root, _dirs, files in sorted(os.walk(folder)):
        for f in sorted(files):
            if f.endswith((".py", ".yaml", ".csv")):
                h.update(f.encode())
                with open(os.path.join(root, f), "rb") as fh:
                    h.update(fh.read())
    return h.hexdigest()[:16]


def _code_and_pack() -> str:
    """A fingerprint of the engine's code and the pack together: what a day was made with."""
    h = hashlib.sha256((_fingerprint(HERE) + _fingerprint(os.path.join(REPO, "packs"))).encode())
    return h.hexdigest()[:16]


def saved_days(folder: str) -> list[int]:
    """The days saved in a folder, in order (day 1 is the end of 1 January 1927)."""
    if not os.path.isdir(folder):
        return []
    return sorted(int(m.group(1)) for f in os.listdir(folder) if (m := DAY_FILE.match(f)))


def save(world, eng, folder: str) -> str:
    """Write the world as it stands at the end of a day. Refuses to replace a day already saved."""
    if eng.t % DAY:
        raise ValueError(f"a day is saved at midnight, not at minute {eng.t}")
    day = eng.t // DAY
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, f"day-{day:02d}")
    if os.path.exists(base + ".json"):
        raise FileExistsError(f"{base} is already saved; a day is never run again over itself")
    eng.flush()
    store = world.store
    out = sqlite3.connect(base + ".db")
    store.db.backup(out)
    out.close()
    world.store = None
    try:
        with open(base + ".pkl", "wb") as f:
            pickle.dump((world, eng), f, protocol=pickle.HIGHEST_PROTOCOL)
    finally:
        world.store = store
    with open(base + ".json", "w") as f:
        json.dump({"day": day, "seed": eng.seed, "log_fingerprint": store.log_hash()[:16],
                   "made_with": _code_and_pack(), "code": _fingerprint(HERE),
                   "pack": _fingerprint(os.path.join(REPO, "packs"))}, f, indent=1)
    return base


class MapChanged(Exception):
    """The pack's places differ from the saved day's: a running world cannot carry on over a changed map."""


def _today_pack_into(saved: Store, pack: str) -> Store:
    """A store holding today's pack, with the saved day's people, their ties, the log and the payments carried in."""
    from .pack import load_pack
    fresh = Store(":memory:")
    load_pack(pack, fresh)
    places = lambda s: {r["id"]: r["attrs"]["type"] for r in s.nodes("premises")}       # noqa: E731
    was, now = places(saved), places(fresh)
    if was != now:
        gone = sorted(set(was) - set(now))
        new = sorted(set(now) - set(was))
        changed = sorted(p for p in set(was) & set(now) if was[p] != now[p])
        raise MapChanged("the pack's places differ from the saved day's"
                         + (f"; gone: {', '.join(gone[:5])}" if gone else "") + (f"; new: {', '.join(new[:5])}" if new else "")
                         + (f"; a different kind of place: {', '.join(changed[:5])}" if changed else "")
                         + ". People live and work in them, so this day cannot be carried on over the new map without "
                         "a carry-over written for it, or a fresh start.")
    db = fresh.db
    for row in saved.db.execute("SELECT * FROM node WHERE kind = 'person' ORDER BY id"):
        db.execute("INSERT INTO node VALUES (?,?,?,?,?,?,?,?)", tuple(row))
    cols = "src,dst,kind,attrs,grade,source_id,valid_from,valid_to"
    for row in saved.db.execute(f"SELECT {cols} FROM edge WHERE source_id = 'popsynth' ORDER BY id"):
        db.execute(f"INSERT INTO edge ({cols}) VALUES (?,?,?,?,?,?,?,?)", tuple(row))
    for table in ("event", "ledger", "meta"):
        rows = saved.db.execute(f"SELECT * FROM {table}").fetchall()
        if rows:
            marks = ",".join("?" * len(rows[0]))
            db.executemany(f"INSERT OR REPLACE INTO {table} VALUES ({marks})", [tuple(r) for r in rows])
    db.commit()
    return fresh


def _fill_in(eng, world) -> list[str]:
    """Give the saved engine and people anything today's code keeps that the saved day did not have yet."""
    from .agents import Agent
    from .engine import Engine
    filled = []
    fresh = Engine(world, list(eng.agents.values()), seed=eng.seed)
    for name, value in vars(fresh).items():
        if not hasattr(eng, name):
            setattr(eng, name, value)
            filled.append(f"engine.{name}")
    for f in dataclasses.fields(Agent):
        missing = [a for a in eng.agents.values() if f.name not in vars(a)]
        if not missing:
            continue
        for a in missing:
            if f.default is not dataclasses.MISSING:
                setattr(a, f.name, f.default)
            elif f.default_factory is not dataclasses.MISSING:
                setattr(a, f.name, f.default_factory())
            else:
                raise ValueError(f"today's people have a field {f.name!r} with no default; the saved day has none")
        filled.append(f"person.{f.name}")
    return filled


def load(folder: str, day: int | None = None, pack: str = PACK, today: bool = True):
    """Pick up the world from the end of a saved day (the latest, if none is named). Returns (store, world, eng).

    With `today` (the default) the world is read again from today's pack, and anything today's code keeps that the
    saved day lacked is filled in (see the top of this file); `eng.carried_over` says what was. `today=False` gives
    the day exactly as it was saved, pack and all, for looking at."""
    if day is None:
        days = saved_days(folder)
        if not days:
            raise FileNotFoundError(f"no saved day in {folder}")
        day = days[-1]
    base = os.path.join(folder, f"day-{day:02d}")
    store = Store(":memory:")
    src = sqlite3.connect(base + ".db")
    src.backup(store.db)
    src.close()
    with open(base + ".pkl", "rb") as f:
        world, eng = pickle.load(f)
    world.store = store
    if not today:
        return store, world, eng
    from .world import World
    store = _today_pack_into(store, pack)
    was, world = world, World(store)
    for name, value in vars(was).items():         # what the people-maker left on the world (the rota report)
        if not hasattr(world, name):
            setattr(world, name, value)
    for name, rule in was.shifts.rules.items():   # and the rotas it made: each person keeps the turns they were given
        if name not in world.shifts.rules:
            world.shifts.rules[name] = rule
    eng.world = world
    filled = _fill_in(eng, world)
    made = [a for a in eng.agents.values() if a.visit is None and a.newcomer is None and a.mind != "external"]
    if "sign.dates" in world.c and made and all(a.birthday is None for a in made):     # made before job 16 (job 53)
        from .character import carry_signs_over
        n = carry_signs_over(made, world, eng.seed)
        filled.append(f"star signs: {len(made)} people given the birthday and sign a world made today gives them, "
                      f"and {n} of their leanings read again with it (ledger job 53)")
    eng.read_pack()
    from .circle import ensure
    if ensure(eng):                               # a day saved before there was a circle (job 70) has no hour for it queued
        filled.append("the hour at which the people around him think of him")
    eng.carried_over = {"day": day, "filled_in": filled}
    return store, world, eng


def next_day(folder: str):
    """Run the day after the latest saved one, and save it."""
    store, world, eng = load(folder)
    status = eng.run_until(eng.t + DAY)
    eng.flush()
    return save(world, eng, folder), status
