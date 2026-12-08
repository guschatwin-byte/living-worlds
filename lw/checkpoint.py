"""One day at a time (ledger job 10; Gus, 6 December 2026: "each day carries on from the saved end of the last,
and a fix never rewrites a day I've read").

A day's run ends with the whole world written to a folder: the database (every event and payment so far) and
everything the engine holds in memory (people, purses, plans, the clock, what is queued). The next day's run
starts from those files and nothing else, so it carries on exactly where the last stopped. A test holds that a
run saved and picked up at midnight has the same history, to the last event, as one that ran straight through
(standing rule 6).

Each save also writes `day-NN.json`: the day, the seed, the history's fingerprint so far, and the fingerprint of
the code and the pack it was made with. A day already saved is never run again over the top of itself: `save`
refuses to replace one. So a fix to the code or the pack changes only the days after it.
"""
from __future__ import annotations

import hashlib
import json
import os
import pickle
import sqlite3

from .clock import DAY
from .store import Store

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _code_and_pack() -> str:
    """A fingerprint of the engine's code and the pack: what a day was made with."""
    h = hashlib.sha256()
    for folder in (HERE, os.path.join(REPO, "packs")):
        for root, _dirs, files in sorted(os.walk(folder)):
            for f in sorted(files):
                if f.endswith((".py", ".yaml", ".csv")):
                    h.update(f.encode())
                    with open(os.path.join(root, f), "rb") as fh:
                        h.update(fh.read())
    return h.hexdigest()[:16]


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
                   "made_with": _code_and_pack()}, f, indent=1)
    return base


def load(folder: str, day: int | None = None):
    """Pick up the world from the end of a saved day (the latest, if none is named). Returns (store, world, eng)."""
    if day is None:
        days = [int(f[4:6]) for f in os.listdir(folder) if f.startswith("day-") and f.endswith(".json")]
        if not days:
            raise FileNotFoundError(f"no saved day in {folder}")
        day = max(days)
    base = os.path.join(folder, f"day-{day:02d}")
    store = Store(":memory:")
    src = sqlite3.connect(base + ".db")
    src.backup(store.db)
    src.close()
    with open(base + ".pkl", "rb") as f:
        world, eng = pickle.load(f)
    world.store = store
    return store, world, eng


def next_day(folder: str):
    """Run the day after the latest saved one, and save it."""
    store, world, eng = load(folder)
    status = eng.run_until(eng.t + DAY)
    eng.flush()
    return save(world, eng, folder), status
