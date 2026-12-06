"""Saturday 1 January measured: the checks of 5 December (docs/gus_feedback.md, section 5), households by kind,
and who is in any house licensed for men only or women only. The status page's figures come from here.

    python tools/helpers/measure_day_one.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))   # the repo root, so that `lw` is found

import json
from collections import Counter
from lw.cli import _run
store, world, eng, status, secs = _run(1, 1927, timeline=True)
P = world.premises; A = eng.agents; tl = eng.timeline
def at(t):
    out = {}
    for aid, rows in tl.items():
        for r in rows:
            if r[0] <= t < r[1]:
                out[aid] = (r[2], r[4]); break
    return out
def hm(t): return f"{t//60:02d}:{t%60:02d}"
peak = Counter(); when = {}
for t in range(0, 1440, 15):
    for pl, n in Counter(pl for (k, pl) in at(t).values() if k == "eat").items():
        if n > peak[pl]: peak[pl] = n; when[pl] = t
for pl, n in peak.most_common(2):
    print(f"most eating at once: {n} at {hm(when[pl])} at {P[pl].name}")
eat_types = ("dining_rooms", "cafe", "restaurant", "corner_house", "coffee_stall")
eat_places = [pid for pid, p in P.items() if p.type in eat_types]
served = {r[4] for aid, rows in tl.items() for r in rows
          if r[2] == "eat" and 0 <= r[0] < 1440 and r[4] in eat_places and r[4] != A[aid].employer}
print(f"eating places with an outside customer: {len(served)} of {len(eat_places)}")
def staff(types, t):
    st = at(t); c = Counter()
    for a in A.values():
        if a.employer and P[a.employer].type in types and a.id in st:
            c[st[a.id][0]] += 1
    return c
def unattended(types, t):
    st = at(t); staffed = {pl for (k, pl) in st.values() if k == "work"}
    openp = [pid for pid, p in P.items() if p.type in types and world.is_open(pid, t)]
    return sum(1 for pid in openp if pid not in staffed), len(openp)
for label, types, t in (("shop", ("shop", "small_shop"), 16*60+45), ("pub", ("pub",), 21*60+30)):
    c = staff(types, t); u, n = unattended(types, t)
    print(f"{label} staff at {hm(t)}: {c.get('eat',0)} of {sum(c.values())} eating; open {label}s with nobody at work: {u} of {n}")
for pid, p in P.items():
    if p.type == "corner_house":
        print("corner house", p.name, {hm(t): sum(1 for aid, rows in tl.items() for r in rows if r[0] <= t < r[1] and r[2] == "work" and r[4] == pid) for t in (540, 780, 960, 1140, 1260, 1380)}, "open at 19:00:", world.is_open(pid, 1140))
th = [pid for pid, p in P.items() if p.type == "theatre"]
for t in (900, 1230):
    aud = Counter(pl for aid, (k, pl) in at(t).items() if k == "attend" and pl in th)
    print(f"at a show at {hm(t)}: {sum(aud.values())} people in {len(aud)} of {len(th)} theatres")
crowd = [aid for aid, (k, pl) in at(0).items() if k == "attend"]
print(f"at an occasion at midnight on New Year's Eve: {len(crowd)}, of whom the district's own people: {sum(1 for aid in crowd if A[aid].visit is None)}")
print(f"asleep at 00:30: {sum(1 for aid, (k, pl) in at(30).items() if k == 'sleep' and A[aid].visit is None)} of {len(eng.residents)}")
for t in (600, 720):
    print(f"walking at {hm(t)}: {sum(1 for (k, pl) in at(t).values() if k in ('walk', 'move'))}")
rows = store.db.execute("SELECT actor FROM event WHERE kind='late_for_work' AND t>=0 AND t<1440").fetchall()
who = Counter(P[A[r[0]].employer].type for r in rows if A[r[0]].employer in P)
print("late on 1 January:", len(rows), dict(who.most_common()))
for kind in ("overslept", "laid_up", "stayed_away"):
    print(kind, "on 1 January:", store.db.execute("SELECT COUNT(*) FROM event WHERE kind=? AND t>=0 AND t<1440", (kind,)).fetchone()[0])
res = eng.residents
one_sex = {pid: p.attrs.get("lodgers") for pid, p in P.items() if p.attrs.get("lodgers")}
bruce = [pid for pid, p in P.items() if "Bruce House" in p.name]
for pid in bruce:
    inside = [a for a in res if a.home == pid]
    print("Bruce House:", len(inside), "housed;", sum(a.sex == "f" for a in inside), "women;",
          "without regular work:", sum(a.employer is None for a in inside),
          "; staff living in:", sum(a.home == a.employer for a in inside), [(a.sex, a.job) for a in inside if a.home == a.employer],
          "; households:", dict(Counter((a.household["status"], a.household["kind"], a.household["someone_at_home"]) for a in inside)))
    print("  women there:", [(a.name, a.job, P[a.employer].type if a.employer else None, bool(a.named_in)) for a in inside if a.sex == "f"])
h = Counter()
for a in res:
    hh = a.household
    h[(a.sex, hh["status"])] += 1
    if hh["children"]: h["with children at home"] += 1
    if hh["status"] == "single": h[("single", hh["kind"])] += 1
    if hh["someone_at_home"]: h["someone at home"] += 1
print("households:", {str(k): v for k, v in sorted(h.items(), key=str)})
print("kinds:", dict(Counter(a.household["kind"] for a in res)), "| single by kind:", dict(Counter(a.household["kind"] for a in res if a.household["status"] == "single")))
print("living in the district:", sum(1 for a in res if P[a.home].type != "gateway"), "of", len(res))
