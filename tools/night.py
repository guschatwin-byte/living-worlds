"""One night's run (ledger job 10; Gus, 6 December 2026: "each day carries on from the saved end of the last, and a fix
never rewrites a day I've read. Keep his choices in the log").

Run in Gus's `Living Worlds` cloud environment, which holds the key, with `living-worlds-gus` cloned beside this repo:

    python tools/night.py claude-sonnet-5-5 runs/live      the next day after the last one saved in runs/live
    python tools/night.py stand-in runs/dry                a dry run anywhere: no key, no cost

The first night, the folder is empty: 1927 Gus arrives at six on New Year's Eve and the run goes to the end of
1 January. Every night after, the latest saved day is picked up and the next day is run, with his mind deciding
and the author writing the words of those he talks to, and saved. Every choice his mind makes is in the log with
what it cost (`mind_choice`).

A day already saved is never run again over itself (lw/checkpoint.py), so a fix to the code or the pack changes only
the days after it: the code and the pack's figures are always today's, and anything new the code keeps starts
empty. The one thing a running world cannot take is a change to its map; then this stops, runs nothing and says why.
If the mind or the author cannot be reached or read, the day is not saved, and the next night tries it again from
the same saved end.

Each night writes, beside the saved day, `day-NN-diary.md`, his diary, written by his own mind from the log
(lw/diary.py, job 11), and `day-NN.txt`, a plain account of his day with what the minds cost (lw/account.py).

When it runs, and where the saved days are kept, are Gus's to decide (docs/FOR_GUS.md): nothing schedules it yet.
Nothing it writes is committed: runs/ is kept out of the repo.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

from lw import aims, checkpoint, mind, person  # noqa: E402
from lw.account import write_account  # noqa: E402
from lw.arrival import arrive  # noqa: E402
from lw.build import build  # noqa: E402
from lw.clock import DAY  # noqa: E402
from lw.diary import diarist_for, write_diary  # noqa: E402

GUS = "gus-1927"


def one_night(model: str, folder: str) -> tuple[int, str]:
    """Run the next day into `folder`. Returns (0, what was saved) or (1, why nothing was)."""
    if checkpoint.saved_days(folder):
        try:
            store, world, eng = checkpoint.load(folder)
        except checkpoint.MapChanged as e:
            return 1, f"NOTHING RUN: {e}"
        gus, start = eng.agents[GUS], eng.t
        carried = eng.carried_over["filled_in"]
        if carried:
            print("today's code keeps things the saved day did not; they start empty: " + ", ".join(carried))
    else:
        store, world, eng = build()
        gus, start = arrive(eng), eng.t0
    person.give(world, gus, start)                     # his birthday and age, from the pack, to a day saved before he had them (job 63)
    end = (start // DAY + 1) * DAY if start >= 0 else DAY
    his_mind, author, standing = mind.for_run(world, model)
    run = mind.run_with_mind(eng, end, his_mind, standing, author=author)
    if run["stopped"]:
        return 1, f"STOPPED, nothing saved (${run['cost_usd']:.4f} spent): {run['stopped']}"
    return 0, close_day(model, store, world, eng, gus, start, end, folder, run, standing)


def close_day(model: str, store, world, eng, gus, start: int, end: int, folder: str, run: dict, standing: str,
              cost: dict | None = None) -> str:
    """The end of a day that has been run: his note of his plan, the whole save, his diary and the plain account.
    Shared by the nightly run and the live run (tools/live.py, job 60). Returns what was saved, in words; if `cost` is
    given, the day's whole cost in dollars, its closing included, is left in it under "usd" (his budget: job 81)."""
    writer = diarist_for(world, model)
    try:                                         # the note he keeps of his plan (lw/aims.py), before the day is saved,
        noted = aims.bring_up_to_date(eng, world, store, gus, start, end, writer, standing)   # so the save carries it
        if noted:
            run = {**run, "calls": run["calls"] + 1, "cost_usd": round(run["cost_usd"] + noted["cost_usd"], 4)}
        plan = "" if noted else "; his plan could not be read, he keeps the one he had"
    except mind.MindUnavailable as e:            # the day is still saved: he keeps the note he had
        plan = f"; his plan not brought up to date ({e})"
    base = checkpoint.save(world, eng, folder)
    try:                                         # his diary, by his own mind; if it cannot be written now,
        wrote = write_diary(store, world, eng, gus, start, end, base + "-diary.md", writer, standing)
        run = {**run, "calls": run["calls"] + 1, "cost_usd": round(run["cost_usd"] + wrote["cost_usd"], 4)}
        diary = f"; diary written" + (f" (names not in his days: {', '.join(wrote['stray'])})" if wrote["stray"] else "")
    except mind.MindUnavailable as e:            # tools/diary.py writes it later from the saved day
        diary = f"; NO DIARY ({e}): run tools/diary.py {model} {folder} {end // DAY}"
    write_account(store, world, eng, gus, start, end, base + ".txt", run)
    if cost is not None:
        cost["usd"] = run["cost_usd"]
    return f"saved {base}: {run['calls']} calls, ${run['cost_usd']:.4f}{diary}{plan}"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    code, said = one_night(sys.argv[1], sys.argv[2])
    print(said)
    return code


if __name__ == "__main__":
    sys.exit(main())
