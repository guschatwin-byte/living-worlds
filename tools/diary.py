"""Write his diary for a saved day that has none (ledger job 11).

    python tools/diary.py claude-sonnet-5-5 runs/live 3     the diary for the day saved as day-03, if it has none
    python tools/diary.py stand-in runs/dry 3               a dry run: no key, no cost

The night's run (tools/night.py) writes the diary as soon as the day is saved. If the call could not be made then
(no credit left, the service down), the day is still saved, and this writes the diary later from the saved day, with
the same mind and from the same log. A diary already written is never written again (lw/diary.py).
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

from lw import checkpoint, mind  # noqa: E402
from lw.clock import DAY  # noqa: E402
from lw.diary import diarist_for, write_diary  # noqa: E402

GUS = "gus-1927"


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    model, folder, day = sys.argv[1], sys.argv[2], int(sys.argv[3])
    path = os.path.join(folder, f"day-{day:02d}-diary.md")
    if os.path.exists(path):
        print(f"{path} is already written; a diary is never written again")
        return 1
    store, world, eng = checkpoint.load(folder, day)
    gus = eng.agents[GUS]
    start = eng.t0 if day == 1 else (day - 1) * DAY
    standing = "STAND-IN" if model == "stand-in" else mind.standing_part()
    try:
        wrote = write_diary(store, world, eng, gus, start, day * DAY, path, diarist_for(world, model), standing)
    except mind.MindUnavailable as e:
        print(f"NO DIARY: {e}")
        return 1
    print(f"wrote {path}; ${wrote['cost_usd']:.4f}" + (f"; names not in his days: {', '.join(wrote['stray'])}" if wrote["stray"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
