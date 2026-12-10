"""Run 1927 Gus's first evening and day with a real mind (ledger job 14, "Is it you?"). Run only in Gus's
`Living Worlds` cloud environment, which holds the key, with `living-worlds-gus` cloned beside this repo:

    python tools/gus_day.py claude-sonnet-5-5 runs/a
    python tools/gus_day.py claude-opus-5-5 runs/b
    python tools/gus_day.py stand-in runs/dry      (a dry run anywhere: no key, no cost)

Each writes, into its folder: the saved world at the end of 1 January (lw/checkpoint.py), and `account.txt`, a plain
account of his evening and day from the log: what he was thinking and what happened, minute by minute, and what the
mind cost. Which folder is which model must not be shown to Gus before he has picked (his blind read). The account is
not yet his diary (ledger job 11). Nothing here is committed: runs/ is kept out of the repo.
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

import json  # noqa: E402

from lw import checkpoint, mind  # noqa: E402
from lw.arrival import arrive  # noqa: E402
from lw.build import build  # noqa: E402
from lw.clock import DAY, fmt  # noqa: E402
from lw import money  # noqa: E402
from lw.record import in_words  # noqa: E402


def main() -> int:
    model, folder = sys.argv[1], sys.argv[2]
    store, world, eng = build()
    gus = arrive(eng)
    if model == "stand-in":                          # a dry run: no key, no cost, no mind.md
        from lw.talk import StandInAuthor
        out = mind.run_with_mind(eng, DAY, mind.StandInMind(), "STAND-IN", author=StandInAuthor())
    else:
        from lw.talk import ClaudeAuthor
        prices = mind.prices_for(world, model)
        m = mind.ClaudeMind(model, prices, max_tokens=mind.reply_room(world))
        author = ClaudeAuthor(model, prices, max_tokens=mind.reply_room(world))      # the same model writes others' words
        out = mind.run_with_mind(eng, DAY, m, mind.standing_part(), author=author)
    os.makedirs(folder, exist_ok=True)
    lines = []
    for t, kind, place, data in store.db.execute(
            "SELECT t, kind, place, data FROM event WHERE actor=? OR (kind IN ('replied','no_reply') AND data LIKE ?) ORDER BY seq",
            (gus.id, f'%"to": "{gus.id}"%')):
        d = json.loads(data)
        if kind == "said":
            lines.append(f"{fmt(t)}  he says to {eng.agents[d['to']].name}: \"{d['words']}\"")
            continue
        if kind == "replied":
            lines.append(f"{fmt(t)}  they answer (their words invented): \"{d['words']}\"")
            continue
        where = world.premises[place].name if place in world.premises else ""
        if kind == "mind_choice":
            lines.append(f"{fmt(t)}  (thinking) {d['thought']}")
        elif kind in ("arrive", "depart"):
            if kind == "arrive":
                lines.append(f"{fmt(t)}  at {where}")
        else:
            lines.append(f"{fmt(t)}  {in_words({'kind': kind, 'data': d}) if kind in ('arrived','took_bed','no_room','could_not_pay','no_beds_here') else kind.replace('_', ' ')}"
                         + (f", {where}" if where else ""))
    lines.append(f"\nEnds with {money.fmt(eng.balance(gus.id))} in his purse. Mind calls: {out['calls']}; "
                 f"cost ${out['cost_usd']:.4f}; tokens {out['usage']}."
                 + (f"\nSTOPPED: {out['stopped']}" if out["stopped"] else ""))
    with open(os.path.join(folder, "account.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    if eng.t % DAY == 0:
        checkpoint.save(world, eng, folder)
    print(f"wrote {folder}/account.txt; {out['calls']} calls, ${out['cost_usd']:.4f}" + (f"; stopped: {out['stopped']}" if out["stopped"] else ""))
    return 0 if not out["stopped"] else 1


if __name__ == "__main__":
    sys.exit(main())
