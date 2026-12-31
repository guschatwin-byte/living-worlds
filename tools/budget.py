"""His budget for a month (ledger job 81; Gus, 30 December 2026: "I need it to fit into the $100 budget each month").

What the world spends on minds is written down as it is spent (live/spend.jsonl in his store), and each hourly step
asks here which model may play him: his first choice while the day has not used its share of what is left of the
month, the cheaper one for the rest of that day, and nothing once the month's money is gone. Test days and exams are
paid from a part kept back for them, and wait if it is used up. The budget and the two models are Gus's, kept in his
store (live/on.json, under "budget"); how it is paced is the pack's (`live.budget`). It goes by the clock and the
calendar, so it lives here and not in lw/ (rule 6); a month is the API's month, which turns at midnight UTC.

    python tools/budget.py show STORE
        what the month has spent, today's share, and which model plays him now
    python tools/budget.py set STORE --usd 100 --first claude-opus-5-6 --then claude-sonnet-5-5 [--push]
        his budget for a month, the model that plays him, and the cheaper one for when a day has used its share
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import json
import os
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
UTC = dt.timezone.utc
LEDGER = ("live", "spend.jsonl")
ON = ("live", "on.json")
PACE = {"kept_back": 0.1, "stop_short": 0.02}            # only if the pack has no `live.budget` (an older pack)


def pace(pack: str | None = None) -> dict:
    """How the month is paced: the pack's `live.budget`, read straight from its figures (no world is built for it)."""
    import yaml
    path = os.path.join(pack or os.path.join(REPO, "packs", "wc2_1927"), "consts.yaml")
    try:
        with open(path, encoding="utf-8") as f:
            row = yaml.safe_load(f).get("live.budget")
    except OSError:
        row = None
    return {**PACE, **(row[0] if row else {})}


def priced(model: str, pack: str | None = None) -> bool:
    import yaml
    with open(os.path.join(pack or os.path.join(REPO, "packs", "wc2_1927"), "consts.yaml"), encoding="utf-8") as f:
        return f"mind.price.{model}" in yaml.safe_load(f)


def entries(store: str) -> list[dict]:
    path = os.path.join(store, *LEDGER)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def add(store: str, now: dt.datetime, kind: str, what: str, usd: float, model: str = "") -> bool:
    """Write down what was spent: `kind` is day, test or exam. Nothing is written for nothing spent."""
    if not usd or usd < 0.00005:
        return False
    os.makedirs(os.path.join(store, LEDGER[0]), exist_ok=True)
    with open(os.path.join(store, *LEDGER), "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "kind": kind, "what": what,
                            "usd": round(usd, 4), **({"model": model} if model else {})}, ensure_ascii=False) + "\n")
    return True


def spent(store: str, now: dt.datetime) -> dict:
    """This month's spending so far, by the API's own month: on his days, on his days today, and on tests and exams."""
    now = now.astimezone(UTC)
    month, today = now.strftime("%Y-%m"), now.strftime("%Y-%m-%d")
    out = {"days": 0.0, "today": 0.0, "tests": 0.0}
    for e in entries(store):
        if not e["at"].startswith(month):
            continue
        if e.get("kind") == "day":
            out["days"] += e["usd"]
            if e["at"].startswith(today):
                out["today"] += e["usd"]
        else:
            out["tests"] += e["usd"]
    return {k: round(v, 4) for k, v in out.items()}


def plan(cfg: dict, store: str, now: dt.datetime, asked: str, how: dict | None = None) -> dict:
    """Which model plays him in this step, and why. `asked` is the model the step was started with: it plays him if
    no budget is set. Returns {"model": a name or None, "why", and the figures behind it}."""
    b = (cfg or {}).get("budget") or {}
    if not b.get("usd_a_month"):
        return {"model": asked, "why": ""}
    how = how or pace()
    total = float(b["usd_a_month"])
    first, then = b.get("first") or asked, b.get("then") or b.get("first") or asked
    s = spent(store, now)
    utc = now.astimezone(UTC)
    days_left = calendar.monthrange(utc.year, utc.month)[1] - utc.day + 1
    for_days = total * (1 - how["kept_back"])
    share = max(0.0, for_days - (s["days"] - s["today"])) / days_left
    figures = {"month": round(s["days"] + s["tests"], 2), "budget": total, "today": round(s["today"], 2),
               "share_today": round(share, 2), "days_left": days_left, "tests": round(s["tests"], 2)}
    if s["days"] + s["tests"] >= total * (1 - how["stop_short"]):
        return {"model": None, **figures,
                "why": f"this month's ${total:.0f} is spent (${s['days'] + s['tests']:.2f}); he waits for the first of the month"}
    if s["today"] < share:
        return {"model": first, "why": "", **figures}
    return {"model": then, **figures,
            "why": f"today has used its share of the month (${s['today']:.2f} of ${share:.2f}), so {then} plays him until midnight"}


def room_for_tests(cfg: dict, store: str, now: dt.datetime, how: dict | None = None) -> float | None:
    """What test days and exams may still spend this month: the part kept back for them, less what they have had.
    None if no budget is set (then they are held only by their own `most`)."""
    b = (cfg or {}).get("budget") or {}
    if not b.get("usd_a_month"):
        return None
    how = how or pace()
    s = spent(store, now)
    total = float(b["usd_a_month"])
    return round(max(0.0, min(total * how["kept_back"] - s["tests"], total * (1 - how["stop_short"]) - s["days"] - s["tests"])), 2)


def _cfg(store: str) -> dict:
    path = os.path.join(store, *ON)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def in_words(store: str, now: dt.datetime, asked: str = "") -> str:
    cfg = _cfg(store)
    b = cfg.get("budget")
    if not b:
        return "no budget is set (python tools/budget.py set STORE --usd ...)"
    p = plan(cfg, store, now, asked or b.get("first", ""))
    return (f"${p['month']:.2f} of ${p['budget']:.0f} spent this month (tests and exams ${p['tests']:.2f}; "
            f"${room_for_tests(cfg, store, now):.2f} left for them); {p['days_left']} day(s) left; today ${p['today']:.2f} "
            f"of a share of ${p['share_today']:.2f}; " + (f"played by {p['model']}" if p["model"] else "NOTHING IS PLAYED")
            + (f": {p['why']}" if p["why"] else ""))


def _git(store: str, *args: str) -> str:
    r = subprocess.run(["git", "-C", store, *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    return r.stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sh = sub.add_parser("show")
    sh.add_argument("store"), sh.add_argument("--now")
    st = sub.add_parser("set")
    st.add_argument("store"), st.add_argument("--usd", type=float, required=True)
    st.add_argument("--first", required=True), st.add_argument("--then", required=True), st.add_argument("--push", action="store_true")
    args = ap.parse_args()
    if args.cmd == "show":
        now = dt.datetime.fromisoformat(args.now) if args.now else dt.datetime.now(UTC)
        print(in_words(args.store, now if now.tzinfo else now.replace(tzinfo=UTC)))
        return 0
    for m in (args.first, args.then):
        if not priced(m):
            print(f"NOTHING SET: the pack has no price for {m} (mind.price.{m})")
            return 1
    cfg = _cfg(args.store)
    if not cfg:
        print("NOTHING SET: live calls have never been switched on in this store")
        return 1
    cfg["budget"] = {"usd_a_month": args.usd, "first": args.first, "then": args.then}
    with open(os.path.join(args.store, *ON), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
        f.write("\n")
    _git(args.store, "add", "live")
    if _git(args.store, "status", "--porcelain"):
        _git(args.store, "commit", "-q", "-m", f"His budget: ${args.usd:.0f} a month; {args.first} plays him, "
             f"{args.then} for the rest of a day that has used its share")
    if args.push:
        _git(args.store, "push", "-q", "origin", "HEAD:main")
    print(f"set: ${args.usd:.0f} a month; {args.first} plays him, {args.then} for the rest of a day that has used its share"
          + ("; pushed" if args.push else "; not pushed"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
