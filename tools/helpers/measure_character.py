"""Thirty days measured for the character engine: pub evenings by leaning and by day, lateness and its causes,
rises, savings, loans, households kept or short, and who sleeps through. The status page's figures come from here.

    python tools/helpers/measure_character.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))   # the repo root, so that `lw` is found

import json, statistics, sys
from collections import Counter, defaultdict
from lw.build import build
from lw.clock import DAY, weekday
store, world, eng = build()
eng.run_until(30 * DAY); eng.flush()
D = eng.daily
night = defaultdict(int)
for t, actor, data in store.db.execute("SELECT t, actor, data FROM event WHERE kind='pub_visit'").fetchall():
    night[(actor, (t - 6 * 60) // DAY)] += json.loads(data)["pints"]
per_day = Counter(d for (a, d) in night)
names = "Mon Tue Wed Thu Fri Sat Sun".split()
bywd = defaultdict(list)
for d in range(1, 29): bywd[weekday(d * DAY)].append(per_day[d])
print("violations", len(eng.violations), "| people in a pub of an evening, by day of week:", {names[k]: round(statistics.mean(v)) for k, v in sorted(bywd.items())}, "| mean", round(statistics.mean(per_day[d] for d in range(1, 29))), "(before character: about 635) | 31 Dec:", per_day[-1])
c = Counter(min(v, 9) for v in night.values()); print("pints in a night:", dict(sorted(c.items())), "| 31 Dec:", dict(sorted(Counter(min(v, 9) for (a, d), v in night.items() if d == -1).items())))
res = eng.residents; visits = Counter(a for (a, d) in night)
def rate(grp): return round(sum(visits[a.id] for a in grp) / max(1, len(grp)) / 31 * 7, 2)
def late(grp): return round(100 * sum(1 for a in grp for m in a.memory if m["kind"] == "late_for_work") / max(1, len(grp)), 1)
men = [a for a in res if a.sex == "m"]
for name in ("sociable", "drink", "steady", "thrift", "home", "devout"):
    print(f"  men by {name}: nights a week {[rate([a for a in men if a.leanings[name] == lv]) for lv in (0, .5, 1)]} | late per 100 in 30 days {[late([a for a in men if a.leanings[name] == lv]) for lv in (0, .5, 1)]}")
both = lambda s, d: [a for a in men if a.leanings["sociable"] == s and a.leanings["drink"] == d]
print("  men low/low:", rate(both(0, 0)), "| high/high:", rate(both(1, 1)), "| all men:", rate(men), "| women:", rate([a for a in res if a.sex == "f"]))
q = lambda k: store.db.execute("SELECT COUNT(*) FROM event WHERE kind=?", (k,)).fetchone()[0]
print("slept through", q("overslept"), "| late", q("late_for_work"), "| laid up", q("laid_up"), "| stayed away", q("stayed_away"), "| docked", q("docked"), "| 1 Jan: slept through", D[0]["slept_through"], "late", D[0]["late_for_work"], "away", D[0]["stayed_away"])
print("late by day:", [d["late_for_work"] for d in D])
print("went without a day:", round(statistics.mean(d["events"].get("went_without", 0) for d in D), 1), "(before: 55.4) | broke, mean:", round(statistics.mean(d["broke"] for d in D)), "| meals a head:", round(statistics.mean(d["events"].get("meal", 0) for d in D) / len(res), 2), "| sleep:", round(statistics.mean(d["sleep_hours_per_person"] for d in D), 2), "| church on Sundays:", [d["events"].get("attend", 0) for d in D if weekday(d["day"] * DAY) == 6])
asked = store.db.execute("SELECT COUNT(*) FROM event WHERE kind='pub_visit' AND data LIKE '%asked along%'").fetchone()[0]
print("went because asked along:", asked, "| rounds:", store.db.execute("SELECT COUNT(*) FROM event WHERE kind='pub_visit' AND data LIKE '%\"round\"%'").fetchone()[0], "| median purse last day:", D[-1]["median_cash"], "day 8:", D[8]["median_cash"])
over = [json.loads(r[0]) for r in store.db.execute("SELECT data FROM event WHERE kind IN ('overslept','laid_up') AND t>=0 AND t<?", (DAY,)).fetchall()]
print("1 January causes: drink still telling:", sum(1 for d in over if d["pints"] >= 0.5), "| short of sleep:", sum(1 for d in over if d["tiredness"] >= 16), "| both:", sum(1 for d in over if d["pints"] >= 0.5 and d["tiredness"] >= 16), "| chance alone:", sum(1 for d in over if d["pints"] < 0.5 and d["tiredness"] < 16), "| laid up:", sum(1 for d in over if d["why"] == "laid up"))
alln = [json.loads(r[0]) for r in store.db.execute("SELECT data FROM event WHERE kind IN ('overslept','laid_up')").fetchall()]
print("all 30 days: drink:", sum(1 for d in alln if d["pints"] >= 0.5), "| short of sleep:", sum(1 for d in alln if d["tiredness"] >= 16), "| chance alone:", sum(1 for d in alln if d["pints"] < 0.5 and d["tiredness"] < 16), "of", len(alln))
print("--- the good that character does")
print("rises:", q("rise"), "| put by:", q("put_by"), "| drew on savings:", q("drew_savings"), "| stood a meal:", q("helped"), "| paid back:", q("repaid"), "| stuck:", q("stuck"))
saved = lambda a: eng.saved(a)
for lv in (0, .5, 1):
    grp = [a for a in res if a.leanings["thrift"] == lv]
    ww = sum(1 for a in grp for m in a.memory if m["kind"] == "went_without")
    print(f"  careful with money {lv}: {len(grp)} people | median saved {statistics.median(saved(a) for a in grp)} farthings | in arrears now {sum(1 for a in grp if a.arrears)}")
for lv in (0, .5, 1):
    grp = [a for a in res if a.leanings["neighbourly"] == lv]
    print(f"  neighbourly {lv}: lent a meal {sum(1 for a in grp for m in a.memory if m['kind'] == 'helped')} times")
for lv in (0, .5, 1):
    grp = [a for a in res if a.leanings["steady"] == lv and a.employed]
    print(f"  steady {lv}: {len(grp)} in work | rises {sum(1 for a in grp for m in a.memory if m['kind'] == 'rise')} | four good weeks running at the end: {sum(1 for a in grp if a.good_weeks >= 4)}")
print("owing now:", sum(1 for a in res if a.owes), "| books balance:", sum(eng.bal.values()) == 0)
print("--- households")
from lw.household import keeps_others
fam = [a for a in res if keeps_others(a)]
print("families kept in full / short, by payday:", [(d["events"].get("families_kept_in_full", 0), d["events"].get("families_short", 0)) for d in D if d["events"].get("families_kept_in_full")], "| made up:", q("made_up"), "| short:", q("family_short"))
for lv in (0, .5, 1):
    grp = [a for a in fam if a.leanings["home"] == lv and a.sex == "m"]
    print(f"  family men, home-loving {lv}: {len(grp)} | pub evenings a week {rate(grp)} | short weeks {sum(1 for a in grp for m in a.memory if m['kind'] == 'family_short')} | made up {sum(1 for a in grp for m in a.memory if m['kind'] == 'made_up')}")
over = Counter(r[0] for r in store.db.execute("SELECT actor FROM event WHERE kind='overslept'").fetchall())
for label, grp in (("someone at home", [a for a in res if a.household["someone_at_home"]]), ("on their own", [a for a in res if not a.household["someone_at_home"]])):
    print(f"  {label}: {len(grp)} | slept through per 100 in 30 days: {round(100 * sum(over[a.id] for a in grp) / len(grp), 1)} | pub evenings a week (men): {rate([a for a in grp if a.sex == 'm'])}")
for kind in ("family", "couple", "with_parents", "lives_in", "lodger"):
    grp = [a for a in res if a.household["kind"] == kind and a.sex == "m"]
    print(f"  men, {kind}: {len(grp)} | pub evenings a week {rate(grp)} | median purse {statistics.median(eng.balance(a.id) for a in grp)} | median saved {statistics.median(eng.saved(a) for a in grp)}")
