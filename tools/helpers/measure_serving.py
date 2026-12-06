"""Who is serving, and where people eat: the figures the status page quotes about the two faults of
5 December (everyone at a workplace eating at once, mostly at invented stalls; open shops and pubs with
nobody serving). Run it before and after any change to meals, breaks or shifts (trap 35).

    python tools/helpers/measure_serving.py [days]      # default 7: 1 to 7 January 1927

It looks at every five minutes of each day. "Serving" is one of a place's own people, there and at work, or
eating at their post. It changes nothing.
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from lw.cli import _run  # noqa: E402

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 7
STEP = 5
KINDS = {"shops": ("shop", "small_shop"), "pubs": ("pub",),
         "eating places": ("dining_rooms", "cafe", "restaurant", "corner_house", "coffee_stall")}
AT_POST = "at their post"

store, world, eng, status, secs = _run(DAYS, 1927, timeline=True)
P, A, tl = world.premises, eng.agents, eng.timeline
staff_of = defaultdict(list)
for a in A.values():
    if a.employer:
        staff_of[a.employer].append(a.id)


def hm(t):
    return f"{(t % 1440) // 60:02d}:{t % 60:02d}"


def day_name(t):
    return ["Sat 1", "Sun 2", "Mon 3", "Tue 4", "Wed 5", "Thu 6", "Fri 7"][t // 1440] if t < 7 * 1440 else f"day {t // 1440}"


# what everyone is doing at each sample: {t: {person: (kind, place, what)}}
samples = list(range(0, DAYS * 1440, STEP))
doing = {t: {} for t in samples}
for aid, rows in tl.items():
    for (t0, t1, kind, _from, place, what) in rows:
        first = max(0, -(-t0 // STEP) * STEP)
        for t in range(first, min(t1, DAYS * 1440), STEP):
            doing[t][aid] = (kind, place, what)

print(f"{DAYS} days from 1 January 1927, looked at every {STEP} minutes; {len(eng.residents)} people, {len(P)} places")

# ---- 1. open places with nobody serving
print("\n1. Open places with nobody serving")
for label, types in KINDS.items():
    places = [pid for pid, p in P.items() if p.type in types and world.type_of(pid).get("staff")]
    open_n = empty_n = 0
    worst = Counter()
    by_day = Counter()
    for t in samples:
        d = doing[t]
        for pid in places:
            if not world.is_open(pid, t):
                continue
            open_n += 1
            serving = any(d.get(s, ("",))[0] == "work" and d[s][1] == pid
                          or (d.get(s, ("",))[0] == "eat" and d[s][1] == pid and d[s][2] == AT_POST) for s in staff_of[pid])
            if not serving:
                empty_n += 1
                worst[t] += 1
                by_day[t // 1440] += 1
    line = f"   {label}: {len(places)} places; open and looked at {open_n:,} times; nobody serving {empty_n:,} times"
    if open_n:
        line += f" ({100 * empty_n / open_n:.1f} in 100)"
    print(line)
    if worst:
        t, n = worst.most_common(1)[0]
        print(f"      worst moment: {n} of them at {hm(t)} on {day_name(t)}; by day: " + ", ".join(f"{day_name(d * 1440)}: {n:,}" for d, n in sorted(by_day.items())))

# ---- 2. a workplace's people eating at the same moment
print("\n2. People of one workplace eating at the same moment, while their shift is on")
for label, types in list(KINDS.items())[:2] + [("offices", ("office",))]:
    places = [pid for pid, p in P.items() if p.type in types and len(staff_of[pid]) >= 2]
    all_at_once = 0
    peak_t = Counter()
    for t in samples:
        d = doing[t]
        on = lambda s: world.shifts.is_open(A[s].shift, t) and d.get(s, ("",))[0] == "eat" and d[s][2] != AT_POST
        eating_now = sum(1 for pid in places for s in staff_of[pid] if on(s))
        peak_t[t] = eating_now
        for pid in places:
            if all(on(s) for s in staff_of[pid]):
                all_at_once += 1
    t, n = peak_t.most_common(1)[0]
    total = sum(len(staff_of[pid]) for pid in places)
    print(f"   {label}: most of their {total:,} people eating at one moment: {n:,} at {hm(t)} on {day_name(t)}; "
          f"times a whole staff was eating at once: {all_at_once:,}")

# ---- 3. where meals are eaten
print("\n3. Where meals are eaten (from the log)")
meals = Counter()
at_place = Counter()
outside_custom = defaultdict(set)
for t, actor, place, data in store.db.execute("SELECT t, actor, place, data FROM event WHERE kind='meal' AND t>=0"):
    a = A[actor]
    if a.visit is not None:
        continue
    p = P[place]
    if place == a.home:
        where = "at home"
    elif place == a.employer:
        where = "at their own place of work"
    else:
        where = f"out: {p.type.replace('_', ' ')}"
        outside_custom[t // 1440].add(place)
    meals[where] += 1
    if place != a.home:
        at_place[place] += 1
total = sum(meals.values())
for where, n in meals.most_common():
    print(f"   {where}: {n:,} ({100 * n / total:.0f} in 100)")
print("   the five places with most meals: " + "; ".join(f"{P[pid].name} {n:,}" for pid, n in at_place.most_common(5)))
eat_places = [pid for pid, p in P.items() if p.type in KINDS["eating places"]]
print(f"   eating places with a customer who does not work there, by day: "
      + ", ".join(f"{day_name(d * 1440)}: {len(outside_custom[d] & set(eat_places))}" for d in range(DAYS)) + f" (of {len(eat_places)})")
most = Counter()
when = {}
for t in samples:
    c = Counter(pl for (k, pl, _w) in doing[t].values() if k == "eat" and P[pl].type in KINDS["eating places"])
    for pl, n in c.items():
        if n > most[pl]:
            most[pl], when[pl] = n, t
for pl, n in most.most_common(3):
    print(f"   most eating in one place at one moment: {n:,} at {P[pl].name}, {hm(when[pl])} on {day_name(when[pl])}")

# ---- 4. when people at work stop to eat
print("\n4. When people on a shift stop to eat (meals begun while their shift is on), by the hour, all days")
by_hour = Counter()
for aid, rows in tl.items():
    a = A[aid]
    if not (a.employer and a.shift):
        continue
    for (t0, t1, kind, _from, place, what) in rows:
        if kind == "eat" and t0 >= 0 and world.shifts.is_open(a.shift, t0):
            by_hour[(t0 % 1440) // 60] += 1
print("   " + " ".join(f"{h:02d}h:{n}" for h, n in sorted(by_hour.items())))

# ---- 5. what the log says about cover, carried dinners and company
print("\n5. From the log, whole run")
for kind in ("ate_at_post", "waited_for_cover", "kept_at_post", "carried_dinner", "found_full", "nobody_serving",
             "ate_with", "unattended", "went_without", "refused", "stuck"):
    n = store.db.execute("SELECT COUNT(*) FROM event WHERE kind=? AND t>=0", (kind,)).fetchone()[0]
    print(f"   {kind}: {n:,}")
