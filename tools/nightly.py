"""The nightly run with its store (ledger job 13, the dress rehearsal; Gus, 11 December 2026: "03:17 is fine"; "Keep
every day's history and only the last few whole saves").

A scheduled run starts in a fresh session each night, with nothing on its disk from the night before. So the days
live in a private git repository of their own (the store), and each night this tool:

1. reads the latest whole save from the store's `saves` branch and unpacks it;
2. runs the next day with `tools/night.py` (his mind, the author, his diary);
3. adds the day's history to the store's `main` branch, in `days/day-NN/`: every event and payment of that day
   (`history.jsonl.gz`), his diary (`diary.md`) and what it rests on (`diary-basis.md`), the plain account with what the minds cost (`account.txt`), and the
   day's fingerprints (`day.json`). History is only ever added to: a day already there is never written again;
4. replaces the `saves` branch with the last few whole saves (three unless told otherwise), packed, in a single commit
   with no history, so the store does not grow by a whole world every night;
5. pushes both, if told to (`--push`).

    python tools/nightly.py MODEL STORE [--keep 3] [--push]     run the next day into the store
    python tools/nightly.py --seed FOLDER STORE [--push]         put a day already run (the blind test's pick) in as day 1

STORE is a clone of the private store repository. If the mind or the author cannot be reached or read, nothing is
added or pushed: the next night tries the same day again. The store must be private: his thoughts and diary can
name his family (private notes, 10 December).

Sizes, measured with the stand-in on 11 December: a whole save packed is about 19 MB; a day's history about 0.3 MB,
with the diary and account about 50 KB more.
"""
import argparse
import gzip
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

from lw import checkpoint  # noqa: E402
from lw.clock import DAY, fmt  # noqa: E402

PARTS = (".db", ".pkl", ".json")


def git(store: str, *args: str, input: bytes | None = None) -> str:
    r = subprocess.run(["git", "-C", store, *args], input=input, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout.decode(errors="replace").strip()


def _has_saves(store: str) -> bool:
    try:
        git(store, "fetch", "-q", "origin", "saves")
    except RuntimeError:
        return False
    return True


def saved_in_store(store: str) -> list[int]:
    """The days whose whole save is on the store's `saves` branch."""
    if not _has_saves(store):
        return []
    names = git(store, "ls-tree", "--name-only", "FETCH_HEAD").split()
    return sorted({int(n[4:n.index(".")]) for n in names if n.startswith("day-") and n.endswith(".json.gz")})


def unpack(store: str, day: int, work: str) -> None:
    """Put a whole save from the store into a folder, as lw/checkpoint.py wrote it."""
    for part in PARTS:
        name = f"day-{day:02d}{part}"
        blob = subprocess.run(["git", "-C", store, "show", f"FETCH_HEAD:{name}.gz"], capture_output=True, check=True).stdout
        with open(os.path.join(work, name), "wb") as f:
            f.write(gzip.decompress(blob))


def write_history(store: str, work: str, day: int) -> str:
    """Add the day's history to the store's main branch. Refuses a day already there."""
    folder = os.path.join(store, "days", f"day-{day:02d}")
    if os.path.exists(folder):
        raise FileExistsError(f"{folder} is already in the store; a day is never written again")
    os.makedirs(folder)
    base = os.path.join(work, f"day-{day:02d}")
    t0, t1 = (day - 1) * DAY, day * DAY
    db = sqlite3.connect(base + ".db")
    if day == 1:
        t0 = db.execute("SELECT MIN(t) FROM event").fetchone()[0]
    lines = [json.dumps({"event": dict(zip(("seq", "t", "kind", "actor", "place", "data"), r))}, ensure_ascii=False)
             for r in db.execute("SELECT seq, t, kind, actor, place, data FROM event WHERE t >= ? AND t < ? ORDER BY seq", (t0, t1))]
    cols = [c[1] for c in db.execute("PRAGMA table_info(ledger)")]
    lines += [json.dumps({"payment": dict(zip(cols, r))}, ensure_ascii=False)
              for r in db.execute("SELECT * FROM ledger WHERE t >= ? AND t < ? ORDER BY rowid", (t0, t1))]
    db.close()
    with gzip.open(os.path.join(folder, "history.jsonl.gz"), "wt", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    for src, dst in ((base + "-diary.md", "diary.md"), (base + "-diary-basis.md", "diary-basis.md"),
                     (base + ".txt", "account.txt"), (base + ".json", "day.json")):
        if os.path.exists(src):
            shutil.copy(src, os.path.join(folder, dst))
    git(store, "add", os.path.join("days", f"day-{day:02d}"))
    git(store, "commit", "-q", "-m", f"Day {day}: {fmt(t1 - 1)[:-6]}")
    return folder


def replace_saves(store: str, work: str, day: int, keep: int) -> list[int]:
    """Make the `saves` branch hold the last `keep` whole saves, in one commit with no parent."""
    kept = [d for d in saved_in_store(store) if d < day][-(keep - 1):] if keep > 1 else []
    entries = []
    for d in kept:                                   # carried over as they are
        for part in PARTS:
            name = f"day-{d:02d}{part}.gz"
            sha = git(store, "rev-parse", f"FETCH_HEAD:{name}")
            entries.append(f"100644 blob {sha}\t{name}")
    for part in PARTS:                               # the new one, packed
        name = f"day-{day:02d}{part}"
        with open(os.path.join(work, name), "rb") as f:
            packed = gzip.compress(f.read(), 6, mtime=0)
        sha = git(store, "hash-object", "-w", "--stdin", input=packed)
        entries.append(f"100644 blob {sha}\t{name}.gz")
    tree = git(store, "mktree", input=("\n".join(sorted(entries, key=lambda e: e.split("\t")[1])) + "\n").encode())
    commit = git(store, "commit-tree", tree, "-m", f"The last {len(kept) + 1} whole saves, to day {day}")
    git(store, "update-ref", "refs/heads/saves", commit)
    return kept + [day]


def push(store: str) -> None:
    git(store, "push", "-q", "origin", "HEAD:main")
    git(store, "push", "-q", "--force", "origin", "saves:saves")   # one commit, no history: the old saves go


def tonight(model: str, store: str, keep: int, do_push: bool) -> tuple[int, str]:
    import importlib.util                            # tools/night.py, loaded by its path (trap 30: tools/ is kept off sys.path)
    spec = importlib.util.spec_from_file_location("night", os.path.join(_HERE, "night.py"))
    night = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(night)
    one_night = night.one_night
    if git(store, "status", "--porcelain"):
        return 1, f"NOTHING RUN: the store {store} has changes not saved"
    work = tempfile.mkdtemp(prefix="night-")
    try:
        days = saved_in_store(store)
        if days:
            unpack(store, days[-1], work)
        code, said = one_night(model, work)
        if code:
            return code, said
        day = checkpoint.saved_days(work)[-1]
        write_history(store, work, day)
        kept = replace_saves(store, work, day, keep)
        if do_push:
            push(store)
        return 0, said + f"; the store has day {day}'s history, and whole saves of days {', '.join(map(str, kept))}" + (
            "; pushed" if do_push else "; not pushed")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def seed(folder: str, store: str, keep: int, do_push: bool) -> tuple[int, str]:
    """Put a day 1 already run (tools/gus_day.py's folder, the blind test's pick) into an empty store."""
    if saved_in_store(store) or os.path.exists(os.path.join(store, "days")):
        return 1, "NOTHING DONE: the store already has days; a seed is only for an empty store"
    work = tempfile.mkdtemp(prefix="seed-")
    try:
        for part in PARTS:
            shutil.copy(os.path.join(folder, f"day-01{part}"), work)
        for src, dst in (("diary.md", "day-01-diary.md"), ("diary-basis.md", "day-01-diary-basis.md"),
                         ("account.txt", "day-01.txt")):
            if os.path.exists(os.path.join(folder, src)):
                shutil.copy(os.path.join(folder, src), os.path.join(work, dst))
        write_history(store, work, 1)
        replace_saves(store, work, 1, keep)
        if do_push:
            push(store)
        return 0, "the store has day 1" + ("; pushed" if do_push else "; not pushed")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("model", nargs="?", help="stand-in, or a Claude model such as claude-sonnet-5-5")
    ap.add_argument("store", help="a clone of the private store repository")
    ap.add_argument("--keep", type=int, default=3, help="how many whole saves to keep (Gus: 'the last few'; three is the builder's figure)")
    ap.add_argument("--push", action="store_true")
    ap.add_argument("--seed", metavar="FOLDER")
    a = ap.parse_args()
    if a.keep < 1:
        ap.error("--keep must be at least 1")
    code, said = seed(a.seed, a.store, a.keep, a.push) if a.seed else tonight(a.model, a.store, a.keep, a.push)
    print(said)
    return code


if __name__ == "__main__":
    sys.exit(main())
