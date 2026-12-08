"""Command line: build the world, run it, prove it, export it.

    python -m lw.cli info
    python -m lw.cli run --days 7
    python -m lw.cli soak --days 30
    python -m lw.cli export --days 0 6 --out viewer/data.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter

from . import money
from .build import build
from .measures import character_bars, promise_bars, society_holds, serving_bar
from .clock import DAY, fmt


def cmd_info(args) -> int:
    store, world, eng = build(seed=args.seed)
    kinds = Counter(p.type for p in world.premises.values())
    print(store.meta("pack")["title"])
    print(f"junctions {len(world.street.junctions)}, street segments {len(world.street.segments)}, "
          f"connected: {world.street.is_connected()}")
    print(f"premises {len(world.premises)}: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    print("premises by evidence grade:", dict(Counter(p.grade for p in world.premises.values())))
    print("rule constants by grade:", store.grade_counts("const"))
    jobs = Counter(a.job or "no regular work" for a in eng.residents)
    print(f"people {len(eng.residents)}; living in the district "
          f"{sum(1 for a in eng.residents if world.premises[a.home].type != 'gateway')}; "
          f"visitors for an occasion {len(eng.agents) - len(eng.residents)}")
    print("largest occupations:", ", ".join(f"{j} {n}" for j, n in jobs.most_common(8)))
    return 0


def _run(days: int, seed: int, db: str = ":memory:", timeline: bool = False):
    store, world, eng = build(seed=seed, db=db, record_timeline=timeline)
    started = time.time()
    status = eng.run_until(days * DAY)
    eng.flush()
    return store, world, eng, status, time.time() - started


def cmd_run(args) -> int:
    store, world, eng, status, secs = _run(args.days, args.seed, args.db)
    print(f"ran to {fmt(eng.t)} in {secs:.1f}s; status {status}; violations {len(eng.violations)}")
    for s in eng.daily:
        ev = s["events"]
        print(f"  day {s['day']:>2}: meals {ev.get('meal', 0):>5}  pub visits {ev.get('pub_visit', 0):>4}  "
              f"went without {ev.get('went_without', 0):>3}  median purse {money.fmt(s['median_cash']):>10}  "
              f"broke {s['broke']:>3}  in arrears {s['in_arrears']:>3}  slept through {s.get('slept_through', 0):>3}  late for work {s['late_for_work']:>3}")
    return 1 if eng.violations else 0


def cmd_day(args) -> int:
    """One day at a time (lw/checkpoint.py): with --start, run to the end of the first day and save it; otherwise
    pick up the latest saved day in the folder, run the next, and save it."""
    from . import checkpoint as cp
    if args.start:
        store, world, eng = build(seed=args.seed)
        eng.run_until(DAY)
        base = cp.save(world, eng, args.folder)
    else:
        base, _status = cp.next_day(args.folder)
    print(f"saved {base}")
    return 0


def cmd_diary(args) -> int:
    """Print one person's day straight from the engine's record."""
    store, world, eng, status, secs = _run(args.day + 1, args.seed, timeline=True)
    a = sorted(eng.agents.values(), key=lambda x: x.idx)[args.person]
    home = world.premises[a.home].name
    print(f"{a.name}, {a.age}, {(a.job or 'no regular work').replace('_', ' ')}"
          + (f" at {world.premises[a.employer].name}" if a.employer else "") + f"; lives: {home}")
    t0, t1 = args.day * DAY, (args.day + 1) * DAY
    for (s0, s1, kind, p_from, p_to, what) in eng.timeline[a.id]:
        if s1 <= t0 or s0 >= t1:
            continue
        where = world.premises[p_to].name
        text = (f"walks from {world.premises[p_from].name} to {where}" if kind == "walk"
                else f"{kind} at {where}" + (f" ({what})" if what else ""))
        print(f"  {fmt(s0)[-5:]}-{fmt(s1)[-5:]}  {text}")
    rows = store.db.execute("SELECT t,payer,payee,amount,reason FROM ledger WHERE t>=? AND t<? AND (payer=? OR payee=?) ORDER BY seq",
                            (t0, t1, a.id, a.id))
    for t, payer, payee, amount, reason in rows:
        sign = "-" if payer == a.id else "+"
        print(f"  {fmt(t)[-5:]}  {sign}{money.fmt(amount):>8}  {reason}")
    print(f"  purse at the end of the run: {eng.purse(a)}")
    return 0


def cmd_soak(args) -> int:
    """The bar: N days with no AI, zero rule violations, and the same result twice."""
    store, world, eng, status, secs = _run(args.days, args.seed)
    h1 = store.log_hash()
    events = store.db.execute("SELECT COUNT(*) FROM event").fetchone()[0]
    payments = store.db.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]
    check_days = min(args.days, 7)
    s2, _, e2, _, _ = _run(check_days, args.seed)
    s3, _, e3, _, _ = _run(check_days, args.seed)
    s4, _, e4, _, _ = _run(check_days, args.seed + 1)
    same = s2.log_hash() == s3.log_hash()
    differs = s2.log_hash() != s4.log_hash()
    days_and_lead_in = eng.daily + ([eng.lead_in] if eng.lead_in else [])       # the evening before 1 January counts too
    stuck = sum(s["events"].get("stuck", 0) for s in days_and_lead_in)
    # The bar "nobody is late" was retired on 4 December 2026 (docs/character_engine.md). In its place: every
    # late arrival and every missed shift has a cause in the log, and lateness holds steady over the run.
    late_rows = [json.loads(r[0]) for r in store.db.execute(
        "SELECT data FROM event WHERE kind IN ('late_for_work', 'stayed_away')").fetchall()]
    no_cause = sum(1 for d in late_rows if not d.get("cause"))
    late_by_day = [d["late_for_work"] + d.get("stayed_away", 0) for d in eng.daily]
    early, late_on = sum(late_by_day[2:9]), sum(late_by_day[-7:])        # two whole weeks, clear of New Year's Day
    steady = len(late_by_day) < 16 or late_on <= 2 * early + 10
    character = character_bars(store, eng) if args.days >= 16 and any(a.leanings for a in eng.residents) else None
    society = society_holds(eng)
    promises = promise_bars(store, eng) if character and "promise.keep" in world.c else None
    serving = serving_bar(store, also=world.c.get("rota.cover", ()))
    report = {
        "days": args.days, "seed": args.seed, "people": len(eng.residents), "visitors_for_an_occasion": len(eng.agents) - len(eng.residents), "premises": len(world.premises),
        "events": events, "payments": payments, "seconds": round(secs, 1),
        "rule_violations": len(eng.violations), "first_violations": eng.violations[:10],
        "times_someone_could_not_decide": stuck,
        "books_balance": sum(eng.bal.values()) == 0,
        "same_seed_same_history": same, "different_seed_different_history": differs,
        "log_fingerprint": h1[:16],
        "averages_over_the_run": {
            "sleep_hours_per_person_per_day": round(sum(d["sleep_hours_per_person"] for d in eng.daily) / len(eng.daily), 2),
            "work_hours_per_worker_per_week": round(7 * sum(d["work_hours_per_worker"] for d in eng.daily) / len(eng.daily), 1),
            "meals_per_person_per_day": round(sum(d["events"].get("meal", 0) for d in eng.daily) / len(eng.daily) / len(eng.residents), 2),
            "pub_visits_per_day": round(sum(d["events"].get("pub_visit", 0) for d in eng.daily) / len(eng.daily), 1),
            "times_someone_went_without_a_meal_per_day": round(sum(d["events"].get("went_without", 0) for d in eng.daily) / len(eng.daily), 1),
            "late_arrivals_at_work": sum(d["late_for_work"] for d in days_and_lead_in),
            "late_arrivals_on_1_january": eng.daily[0]["late_for_work"] if eng.daily else 0,
            "times_someone_slept_through": sum(d.get("slept_through", 0) for d in days_and_lead_in),
            "shifts_missed_altogether": sum(d.get("stayed_away", 0) for d in days_and_lead_in),
            "late_or_absent_with_no_cause_in_the_log": no_cause,
            "late_or_absent_days_2_to_8": early, "late_or_absent_last_7_days": late_on, "lateness_holds_steady": steady,
        },
        "character": character or "not measured: needs sixteen days and people with leanings",
        "society": society,
        "promises": promises or "not measured",
        "serving": serving,
        "the_evening_before_1_january": eng.lead_in or {},
        "last_day": eng.daily[-1] if eng.daily else {},
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.out:
        with open(args.out, "w") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
    ok = (not eng.violations and same and differs and report["books_balance"] and stuck == 0
          and no_cause == 0 and steady and society["holds"]
          and (character is None or (character["sameness"] and character["difference"]))
          and (promises is None or (promises["accounted"] and promises["kept_by_character"]))
          and serving["holds"])
    print("SOAK PASSED" if ok else "SOAK FAILED")
    return 0 if ok else 1


def cmd_export(args) -> int:
    from .export import export_days
    last = max(args.days) + 1
    store, world, eng, status, secs = _run(last, args.seed, timeline=True)
    from .export import write_viewer_file
    data = export_days(store, world, eng, args.days)
    write_viewer_file(data, store, eng, args.out)
    print(f"wrote {args.out}: {len(data['people'])} people, {len(data['premises'])} premises, "
          f"days {args.days}, violations {len(eng.violations)}")
    return 1 if eng.violations else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="lw")
    ap.add_argument("--seed", type=int, default=1927)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("info").set_defaults(fn=cmd_info)
    r = sub.add_parser("run"); r.add_argument("--days", type=int, default=7)
    r.add_argument("--db", default=":memory:"); r.set_defaults(fn=cmd_run)
    s = sub.add_parser("soak"); s.add_argument("--days", type=int, default=30)
    s.add_argument("--out", default=""); s.set_defaults(fn=cmd_soak)
    dd = sub.add_parser("day"); dd.add_argument("folder"); dd.add_argument("--start", action="store_true")
    dd.add_argument("--seed", type=int, default=1927); dd.set_defaults(fn=cmd_day)
    d = sub.add_parser("diary"); d.add_argument("--person", type=int, default=0)
    d.add_argument("--day", type=int, default=0, help="0 is 1 January 1927; -1 is the evening before"); d.set_defaults(fn=cmd_diary)
    e = sub.add_parser("export"); e.add_argument("--days", type=int, nargs="+", default=[0], help="0 is 1 January 1927; -1 is the evening of 31 December 1926")
    e.add_argument("--out", default="viewer/data.json"); e.set_defaults(fn=cmd_export)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
