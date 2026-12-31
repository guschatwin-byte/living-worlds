"""The exam (ledger job 69; Gus, 27 December 2026, 08:38: "Yes, do that all now", to a test of the newest models
against his own answers). Would another model play him better?

Each moment Gus has settled on his dashboard by a tap is put again to each model, as the same three ways he was shown,
and the model, given his mind, says which it would take. Gus's own pick is the right answer. Every moment is put three
times with the ways in a different order each time, so that a model that leans to the first way gains nothing.

Two sittings for each model, because they answer two questions:
  mind         `mind.md` alone, none of his answers: how well the model knows him from his page;
  mind+taught  `mind.md` and what he has taught (`live/learnt.md`, as his mind is given it), with the moment being asked
               left out: whether his answers bring a model closer than a newer model does.
Two marks no model has to work for are given beside them: one pick in three by chance, and always taking the bolder way.

The key is only in Gus's Living Worlds environment, so an exam is asked for by leaving `live/exam.json` in his store:

    python tools/exam.py ask STORE ID MODEL [MODEL ...] [--most 5.0] [--push]

and the next hourly step (`tools/live.py`) sits it once the day has been played on, writes `exams/ID.json` and
`exams/ID.md` in the store, and takes the request away. To sit it here and now, with the key or on the stand-in:

    python tools/exam.py sit STORE [--push]

It changes nothing of his: which model plays him is his to choose. The moments and his answers are his private store's
and never come into this repo (trap 55). It is a small exam: with a handful of moments, a difference of one or two of
them is chance, and the page says so.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
REPO = os.path.dirname(_HERE)
sys.path.insert(0, REPO)

from concurrent.futures import ThreadPoolExecutor  # noqa: E402  (after tools/ is off the path: it looks for `queue`)

from lw import live, mind  # noqa: E402

SITTINGS = ("mind", "mind+taught")
ORDERS = ((0, 1, 2), (1, 2, 0), (2, 0, 1))
BOLD = {"own": 0, "safer": -1, "bolder": 1}
ASK = ("Below is a moment, and three ways you might go. Which one would you really take? Not the wisest, and not the one "
       "that reads best: the one you, being who you are, would do.\n"
       "Answer with JSON only: {\"why\": \"a few words\", \"take\": 1, 2 or 3}.\n\n")


def git(store: str, *args: str) -> str:
    r = subprocess.run(["git", "-C", store, *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"git {args[0]}: {r.stderr.strip()[:300]}")
    return r.stdout.strip()


def calls_of(store: str) -> list[dict]:
    """Every call that has closed, the rehearsal's first if it has been set aside."""
    out = []
    for folder in (os.path.join(store, "rehearsal", "live"), os.path.join(store, "live")):
        path = os.path.join(folder, "calls.jsonl")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                out += [json.loads(x) for x in f if x.strip()]
    return out


def tapped(calls: list[dict]) -> list[dict]:
    """The moments with a right answer among the three ways: those Gus settled by a tap."""
    return [c for c in calls if (c.get("result") or {}).get("by") == "gus" and c["result"].get("pick") in live.KEYS]


def question(c: dict, order: tuple) -> tuple[str, list[str]]:
    """The moment as it is put, and which way each number stands for."""
    keys = [c["order"][i] for i in order]
    s = c["state"]
    text = (f"{c['clock']}. {c['situation']}\nIn your purse: {s.get('purse')}. You are {s.get('hunger')} and {s.get('tiredness')}."
            + (f" Bed: {s['bed']}." if s.get("bed") else "") + "\n\n"
            + "\n".join(f"{n}. {c['ways'][k]['say']}" for n, k in enumerate(keys, 1)))
    return ASK + text, keys


def take(text: str) -> int | None:
    try:
        n = int(json.loads(text[text.find("{"):text.rfind("}") + 1])["take"])
        return n if n in (1, 2, 3) else None
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return None


class StandIn:
    """For tests: no key, no cost. Always takes the first way it is shown."""
    prices: dict = {}

    def _call(self, standing, content):
        return '{"why": "first", "take": 1}', "end_turn", {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}


def _ask(m, standing: str, content: str) -> tuple[str, dict]:
    for wait in (5, 20, 60, None):                      # a busy service is tried again; anything else is said at once
        try:
            text, _stop, usage = m._call(standing, content)
            return text, usage
        except mind.MindUnavailable as e:
            if wait is None or not any(x in str(e) for x in ("(429)", "(500)", "(503)", "(529)", "could not be reached")):
                raise
            time.sleep(wait)
    raise AssertionError


def sit(store: str, request: dict, world) -> dict:
    """Put the exam to each model. Returns the results; what went wrong with a model is said beside its name."""
    calls = calls_of(store)
    moments = tapped(calls)
    with open(os.path.join(store, "mind.md"), encoding="utf-8") as f:
        page = f.read()
    kept = int(world.number("live.learnt_kept"))
    out = {"id": request["id"], "moments": len(moments), "spent": 0.0, "models": {},
           "always bolder": sum(1 for c in moments if c["result"]["pick"] == "bolder"),
           "in the day": sum(1 for c in moments if c["result"]["pick"] == "own")}
    most = float(request.get("most", 5.0))
    for name in request["models"]:
        rows, failed = [], None
        try:
            m = StandIn() if name == "stand-in" else mind.ClaudeMind(name, mind.prices_for(world, name), max_tokens=mind.reply_room(world))
        except (mind.MindUnavailable, KeyError) as e:
            out["models"][name] = {"failed": str(e)[:300]}
            continue
        jobs = []
        for sitting in SITTINGS:
            for c in moments:
                standing = page
                if sitting == "mind+taught":
                    taught = live.learnt([x for x in calls if x["id"] != c["id"]], kept)
                    standing = page.rstrip("\n") + ("\n\n---\n\n" + taught if taught else "")
                for order in ORDERS:
                    jobs.append((sitting, c, order, standing))

        def one(job):
            sitting, c, order, standing = job
            if out["spent"] >= most:
                return None
            content, keys = question(c, order)
            text, usage = _ask(m, standing, content)
            spent = mind.cost(usage, m.prices)
            out["spent"] += spent
            n = take(text)
            return {"sitting": sitting, "id": c["id"], "gus": c["result"]["pick"], "took": keys[n - 1] if n else None, "cost_usd": spent}

        try:
            with ThreadPoolExecutor(1 if name == "stand-in" else 6) as pool:
                rows = [r for r in pool.map(one, jobs) if r]
        except mind.MindUnavailable as e:
            failed = str(e)[:300]
        res = {}
        for sitting in SITTINGS:
            mine = [r for r in rows if r["sitting"] == sitting]
            read = [r for r in mine if r["took"]]
            if read:
                res[sitting] = {"asked": len(mine), "read": len(read), "his": sum(r["took"] == r["gus"] for r in read),
                                "bolder_than_gus": round(sum(BOLD[r["took"]] - BOLD[r["gus"]] for r in read) / len(read), 2),
                                "by_moment": {c["id"]: sum(r["took"] == r["gus"] for r in read if r["id"] == c["id"]) for c in moments}}
        out["models"][name] = {**res, "cost_usd": round(sum(r["cost_usd"] for r in rows), 4), **({"failed": failed} if failed else {}),
                               **({"cut short": f"stopped at ${most:.2f}"} if out["spent"] >= most else {})}
    out["spent"] = round(out["spent"], 4)
    return out


def in_words(r: dict) -> str:
    n = r["moments"]
    lines = [f"# Exam {r['id']}", "", f"{n} moments Gus settled by a tap, each put three times. Spent ${r['spent']:.2f}.", "",
             "| Model | From his page alone | With what Gus has taught | Bolder (+) or more careful (-) than Gus |", "|---|---|---|---|"]
    pct = lambda x: f"{x['his']} of {x['read']} ({100 * x['his'] // x['read']}%)" if x else "-"          # noqa: E731
    for name, m in r["models"].items():
        a, b = m.get("mind"), m.get("mind+taught")
        lines.append(f"| {name} | {pct(a)} | {pct(b)} | " + " / ".join(f"{x['bolder_than_gus']:+.2f}" for x in (a, b) if x) + " |"
                     + (f" {m.get('failed') or m.get('cut short')}" if m.get("failed") or m.get("cut short") else ""))
    if n:
        lines += [f"| *By chance* | 33% | 33% | |", f"| *Always the bolder way* | {100 * r['always bolder'] // n}% | {100 * r['always bolder'] // n}% | |"]
        lines += ["", f"In the days themselves his first thought was Gus's pick in {r['in the day']} of these {n}. With {n} moments, one more "
                      f"or fewer is worth {100 // n} points: a gap of one or two moments is chance."]
    return "\n".join(lines) + "\n"


def errand(store: str, world=None) -> str | None:
    """Sit the exam his store asks for, if it asks for one. Returns what was done, or None. Leaves the push to the caller."""
    path = os.path.join(store, "live", "exam.json")
    if not os.path.exists(path):
        return None
    if world is None:
        from lw.build import build
        _db, world, _eng = build()
    with open(path, encoding="utf-8") as f:
        request = json.load(f)
    # His budget (job 81): an exam is paid from the part of the month kept back for tests, and waits if it is used up.
    import importlib.util
    spec = importlib.util.spec_from_file_location("lw_tool_budget", os.path.join(os.path.dirname(os.path.abspath(__file__)), "budget.py"))
    budget = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(budget)
    cfg, now = {}, dt.datetime.now(dt.timezone.utc)
    if os.path.exists(os.path.join(store, "live", "on.json")):
        with open(os.path.join(store, "live", "on.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    room = budget.room_for_tests(cfg, store, now)
    if room is not None:
        if room < budget.pace().get("least_for_a_test", 0.5):
            return f"exam {request['id']} waits: this month's money for tests is used up (${room:.2f} left of it)"
        request = {**request, "most": min(float(request.get("most", 5.0)), room)}
    result = {**sit(store, request, world), "sat": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    budget.add(store, now, "exam", f"exam {request['id']}", result["spent"])
    os.makedirs(os.path.join(store, "exams"), exist_ok=True)
    base = os.path.join(store, "exams", request["id"])
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(in_words(result))
    os.remove(path)
    git(store, "add", "live", "exams")
    git(store, "commit", "-q", "-m", f"Exam {request['id']}: {len(result['models'])} models, ${result['spent']:.2f}")
    return f"exam {request['id']} sat (${result['spent']:.2f})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask")
    a.add_argument("store"), a.add_argument("id"), a.add_argument("models", nargs="+")
    a.add_argument("--most", type=float, default=5.0, help="the most it may spend, in dollars"), a.add_argument("--push", action="store_true")
    s = sub.add_parser("sit")
    s.add_argument("store"), s.add_argument("--push", action="store_true")
    args = ap.parse_args()
    if args.cmd == "ask":
        if not args.id.replace("-", "").isalnum() or os.path.exists(os.path.join(args.store, "exams", args.id + ".json")):
            print("NOTHING ASKED: the exam's name is letters, digits and dashes, and not one already sat")
            return 1
        with open(os.path.join(args.store, "live", "exam.json"), "w", encoding="utf-8") as f:
            json.dump({"id": args.id, "models": args.models, "most": args.most}, f, indent=1)
        git(args.store, "add", "live/exam.json")
        git(args.store, "commit", "-q", "-m", f"Exam {args.id} asked for")
        said = f"exam {args.id} asked for: the next step sits it"
    else:
        said = errand(args.store) or "no exam is asked for"
    if args.push:
        git(args.store, "pull", "-q", "--rebase", "origin", "main")
        git(args.store, "push", "-q", "origin", "HEAD:main")
    print(said)
    return 0


if __name__ == "__main__":
    sys.exit(main())
