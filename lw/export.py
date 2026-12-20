"""Turn a run into something a person can watch.

Everything in the export comes out of the engine's own records: where
each person was, minute by minute, and every payment they made. Nothing
is written up or embellished here.
"""
from __future__ import annotations

import json
from collections import defaultdict

from . import money
from .clock import DAY, fmt, sun_times, to_datetime
from .character import LEANINGS
from .household import in_words as household_words
from .promises import standing_words
from .record import NOTABLE, in_words, SEEN_IN_A_DAY
from .store import GRADES

CODES = {"sleep": 0, "work": 1, "walk": 2, "eat": 3, "drink": 4, "idle": 5, "attend": 6}


def export_days(store, world, engine, days: list[int]) -> dict:
    """A compact record of the chosen days (0 = 1 January 1927; -1 = the evening of 31 December 1926,
    which holds only the hours from the minute the run begins)."""
    assert engine.timeline is not None, "build the engine with record_timeline=True"
    meta = store.meta("pack")
    lat0, lon0 = meta["centre"]["lat"], meta["centre"]["lon"]

    def xy(lat: float, lon: float) -> list[int]:
        return [round((lon - lon0) * 1e5), round((lat - lat0) * 1e5)]

    j_ids = sorted(world.street.junctions)
    j_index = {j: i for i, j in enumerate(j_ids)}
    p_ids = sorted(world.premises)
    p_index = {p: i for i, p in enumerate(p_ids)}
    sources = {r["id"]: dict(r) for r in store.db.execute("SELECT * FROM source")}

    premises = []
    for pid in p_ids:
        p = world.premises[pid]
        premises.append({"n": p.name.removesuffix(" (placeholder)"), "t": p.type,   # Gus, 13 December: only the genuine is marked
                         "a": p.address, "xy": xy(p.lat, p.lon),
                         "j": j_index[p.junction], "g": p.grade, "s": sources[p.source]["title"],
                         "pm": p.attrs.get("position_method", ""), "tr": p.attrs.get("trade", ""),
                         "h": world.hours_rule(pid),
                         **({"fl": "upstairs"} if p.attrs.get("floor") == "upstairs" else {}),
                         **({"fd": p.attrs["floor_doubt"]} if p.attrs.get("floor_doubt") else {}),
                         **({"st": p.attrs["storeys"], "sb": p.attrs["storeys_basis"], "lv": p.attrs["floor_level"],
                             "ab": p.attrs["floors_above"]} if p.attrs.get("storeys") else {})})

    agents = sorted(engine.agents.values(), key=lambda a: a.idx)
    people = []
    for a in agents:
        people.append({"n": a.name, "x": a.sex, "a": a.age,
                       "j": "visitor for the night" if a.visit else (a.job or "no regular work").replace("_", " "),
                       **({"v": a.visit["what"]} if a.visit else {}),
                       **({"le": "".join(str(int(round(a.leanings[k] * 2))) for k in LEANINGS)} if a.leanings else {}),
                       **({"sa": standing_words(a, engine)} if a.standing else {}),
                       **({"hh": household_words(a), **({"hp": a.household["printed"]} if a.household.get("printed") else {})}
                          if a.household else {}),
                       "e": p_index[a.employer] if a.employer else -1, "h": p_index[a.home],
                       "w": money.fmt(a.wage) if a.wage else "", "r": money.fmt(a.rent) if a.rent else "",
                       "p": p_index[a.local_pub] if a.local_pub else -1,
                       **({"rn": sources[a.named_in]["title"]} if a.named_in else {})})

    out_days = []
    for d in days:
        t0, t1 = d * DAY, (d + 1) * DAY
        segs = []
        for a in agents:
            mine = []
            for (s0, s1, kind, p_from, p_to, what) in engine.timeline[a.id]:
                if s1 <= t0 or s0 >= t1:
                    continue
                if kind == "walk":
                    path = world.street.route(world.premises[p_from].junction, world.premises[p_to].junction)
                    mine.append([s0, s1, 2, p_index[p_from], p_index[p_to], [j_index[j] for j in path]])
                elif kind == "attend" and what not in ("", "church", "show"):
                    mine.append([s0, s1, CODES[kind], p_index[p_to], what])     # an occasion: say which
                else:
                    mine.append([s0, s1, CODES[kind], p_index[p_to]])
            segs.append(mine)
        spend = defaultdict(list)
        id_to_idx = {a.id: a.idx for a in agents}
        rows = store.db.execute(
            "SELECT t,payer,payee,amount,reason FROM ledger WHERE t>=? AND t<? ORDER BY seq", (t0, t1))
        for t, payer, payee, amount, reason in rows:
            if payer in id_to_idx:
                where = payee[4:] if payee.startswith("biz:") else ""
                spend[id_to_idx[payer]].append([t, -amount, reason, p_index.get(where, -1)])
            if payee in id_to_idx:
                spend[id_to_idx[payee]].append([t, amount, reason, -1])
        notes = defaultdict(list)                  # what happened to each person that day, in the log's own words
        kinds = sorted(NOTABLE | SEEN_IN_A_DAY)
        marks = ",".join("?" * len(kinds))
        for t, kind, actor, data in store.db.execute(
                f"SELECT t,kind,actor,data FROM event WHERE kind IN ({marks}) AND t>=? AND t<? ORDER BY seq",
                (*kinds, t0, t1)):
            if kind == "pub_visit" and '"why"' not in data:
                continue
            if actor in id_to_idx and kind != "attend":       # outings already show in the day's list
                notes[id_to_idx[actor]].append([t, in_words({"t": t, "kind": kind, "data": json.loads(data)})])
        date = to_datetime(t0).date()
        rise, sett = sun_times(date, lat0, lon0)
        stats = next((s for s in engine.daily if s["day"] == d), {})
        if d < 0 and engine.lead_in and engine.lead_in["day"] == d:
            stats = engine.lead_in
        begins = engine.t0 - t0 if t0 < engine.t0 < t1 else 0      # the run begins part-way through this day
        out_days.append({"day": d, "label": fmt(t0)[:-6], "t0": t0, "from": begins, "sunrise": rise, "sunset": sett,
                         "segs": segs, "money": {str(k): v for k, v in spend.items()},
                         "notes": {str(k): v for k, v in notes.items()}, "stats": stats})

    grade_counts = defaultdict(int)
    for p in world.premises.values():
        grade_counts[p.grade] += 1
    return {
        "title": meta["title"], "seed": engine.seed,
        "junctions": [xy(*world.street.junctions[j]) for j in j_ids],
        "streets": [[j_index[a], j_index[b], name] for a, b, name in world.street.segments],
        "premises": premises, "people": people, "days": out_days,
        "grades": GRADES, "premises_by_grade": dict(grade_counts),
        "farthings_per_penny": money.F_PER_D,
    }


def write_viewer_file(data: dict, store, engine, path: str) -> None:
    """Write the export as a JSON array with one record per line: one line of
    world-level facts, then a line per place and a line per person."""
    import json
    meta = {"k": "meta", "title": data["title"], "seed": data["seed"],
            "centre_lat": store.meta("pack")["centre"]["lat"],
            "junctions": data["junctions"], "streets": data["streets"],
            "grades": data["grades"], "premises_by_grade": data["premises_by_grade"],
            "consts_by_grade": store.grade_counts("const"),
            "pubs_seen_in_print": sum(1 for p in engine.world.premises.values()
                                      if p.type == "pub" and p.attrs.get("seen_in_print")),
            "rule_violations": len(engine.violations),
            "books_balance": sum(engine.bal.values()) == 0,
            "residents": len(engine.residents), "visitors": len(engine.agents) - len(engine.residents),
            "days": [{k: d[k] for k in ("day", "label", "t0", "from", "sunrise", "sunset", "stats")} for d in data["days"]]}
    lines = [json.dumps(meta, separators=(",", ":"), ensure_ascii=False)]
    for p in data["premises"]:
        lines.append(json.dumps({"k": "place", **p}, separators=(",", ":"), ensure_ascii=False))
    for i, person in enumerate(data["people"]):
        per_day = {str(d["day"]): {"s": d["segs"][i], "m": d["money"].get(str(i), []),
                                   **({"n": d["notes"][str(i)]} if str(i) in d["notes"] else {})} for d in data["days"]}
        lines.append(json.dumps({"k": "person", **person, "d": per_day}, separators=(",", ":"), ensure_ascii=False))
    with open(path, "w") as f:
        f.write("[\n" + ",\n".join(lines) + "\n]\n")
