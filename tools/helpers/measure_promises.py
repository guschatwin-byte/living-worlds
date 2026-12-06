"""Thirty days measured for plans and promises: standing evenings, arrangements made, kept and broken (and why),
by steadiness, and how regard moved. The status page's figures come from here.

    python tools/helpers/measure_promises.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))   # the repo root, so that `lw` is found

import json, statistics
from collections import Counter
from lw.build import build
from lw.clock import DAY
store, world, eng = build()
res = eng.residents
print("standing arrangements: people with one:", sum(1 for a in res if a.standing), "| by evening:", sorted(Counter(a.standing[0]["weekday"] for a in res if a.standing).items()))
eng.run_until(30 * DAY); eng.flush()
q = lambda k: store.db.execute("SELECT COUNT(*) FROM event WHERE kind=?", (k,)).fetchone()[0]
print("violations", len(eng.violations), "| stuck", q("stuck"), "| arranged", q("arranged"), "| kept", q("kept_word"), "| broke", q("broke_word"), "| let down", q("let_down"), "| put off", q("put_off"), "| repaid", q("repaid"), "| helped", q("helped"))
print("why broken:", Counter(json.loads(r[0])["why"] for r in store.db.execute("SELECT data FROM event WHERE kind='broke_word'")).most_common())
kept = Counter(r[0] for r in store.db.execute("SELECT actor FROM event WHERE kind IN ('kept_word','let_down')")); broke = Counter(r[0] for r in store.db.execute("SELECT actor FROM event WHERE kind='broke_word'"))
for lv in (0, .5, 1):
    grp = [a for a in res if a.leanings["steady"] == lv]
    k, b = sum(kept[a.id] for a in grp), sum(broke[a.id] for a in grp)
    print(f"  steady {lv}: kept {k}, broke {b}: keeps {round(100 * k / max(1, k + b))} in 100")
state = Counter(p["state"] for a in res for p in a.promises); print("promises as they stand:", dict(state))
vals = list(eng._regard.values()); print("regard moved for", len(vals), "pairs | lowest", min(vals), "highest", max(vals), "| below 50:", sum(v < 50 for v in vals), "above:", sum(v > 50 for v in vals))
D = eng.daily
print("late", sum(d["late_for_work"] for d in D), "| slept through", sum(d["slept_through"] for d in D), "| pub visits a day", round(statistics.mean(d["events"].get("pub_visit", 0) for d in D)), "| went without", round(statistics.mean(d["events"].get("went_without", 0) for d in D), 1), "| sleep", round(statistics.mean(d["sleep_hours_per_person"] for d in D), 2), "| books", sum(eng.bal.values()) == 0)
a = next(a for a in res if sum(1 for m in a.memory if m["kind"] in ("kept_word", "broke_word", "let_down")) >= 3)
from lw.record import lately
print(a.name, a.job, "|", lately(a.memory, 6))
