"""Run 1927 Gus's first evening and day with a real mind (ledger job 14, "Is it you?"). Run only in Gus's
`Living Worlds` cloud environment, which holds the key, with `living-worlds-gus` cloned beside this repo:

    python tools/gus_day.py claude-sonnet-5-5 runs/a
    python tools/gus_day.py claude-opus-5-5 runs/b
    python tools/gus_day.py stand-in runs/dry      (a dry run anywhere: no key, no cost)

Each writes, into its folder: the saved world at the end of 1 January (lw/checkpoint.py); `diary.md`, his diary
by his own mind (lw/diary.py, job 11), which names no model; and `account.txt`, a plain account of his evening and day
from the log, minute by minute, with what the minds cost. Gus is given the two diaries only, without saying which
folder is which model, until he has picked (his blind read): the account's cost would tell him. Nothing here is committed: runs/ is kept out of the repo.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

from lw import checkpoint, mind  # noqa: E402
from lw.account import write_account  # noqa: E402
from lw.arrival import arrive  # noqa: E402
from lw.build import build  # noqa: E402
from lw.clock import DAY  # noqa: E402
from lw.diary import diarist_for, write_diary  # noqa: E402


def main() -> int:
    model, folder = sys.argv[1], sys.argv[2]
    store, world, eng = build()
    gus = arrive(eng)
    his_mind, author, standing = mind.for_run(world, model)          # the same model writes others' words (job 9)
    out = mind.run_with_mind(eng, DAY, his_mind, standing, author=author)
    os.makedirs(folder, exist_ok=True)
    if not out["stopped"]:                       # his diary, which names no model: the one Gus reads blind
        wrote = write_diary(store, world, eng, gus, eng.t0, DAY, os.path.join(folder, "diary.md"), diarist_for(world, model), standing)
        out = {**out, "calls": out["calls"] + 1, "cost_usd": round(out["cost_usd"] + wrote["cost_usd"], 4)}
    write_account(store, world, eng, gus, eng.t0, DAY, os.path.join(folder, "account.txt"), out)
    if eng.t % DAY == 0 and not out["stopped"]:
        checkpoint.save(world, eng, folder)
    print(f"wrote {folder}/account.txt; {out['calls']} calls, ${out['cost_usd']:.4f}" + (f"; stopped: {out['stopped']}" if out["stopped"] else ""))
    return 0 if not out["stopped"] else 1


if __name__ == "__main__":
    sys.exit(main())
