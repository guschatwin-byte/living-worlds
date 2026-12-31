"""Test days on the code as it is, with his real mind, and the five numbers Gus asked for (ledger job 77).

Gus, 30 December 2026, 11:35: "Before 18:00 on 31 December, run two test days on the new code and report these five
numbers, nothing else:
- times he put the same question to the same person, counted from the log (target: none)
- places visited more than three times in a day with nothing new (none)
- refusals per day (under five, each with a reason, none repeated)
- true things in each diary that are not in his mind file, each with its source (at least one)
- times someone came to him, and whether his note names a person and a next step"
and: "do not call it the launch until those five pass three days running."

    python tools/trial.py ask STORE ID [--days 2] [--model M] [--most 8] [--push]
        leave the request in his store (live/trial.json). Only his Living Worlds environment holds the key for his
        mind, so the hourly step (tools/live.py) runs the days when his store asks, as it sits the exam.
    python tools/trial.py run MODEL STORE [--days 2] [--most 8] [--out FOLDER]
        run them here and print the numbers (the stand-in mind needs no key and costs nothing: for the tests)
    python tools/trial.py count STORE
        the same five numbers for the live days his store holds (days/day-NN/history.jsonl.gz), newest last:
        how "three days running" is counted once he has arrived

A test day is played in a world made new, from his arrival, exactly as the fresh start plays it, with no calls put to
Gus (he goes his own way each time) and nothing written to his days: the world, its save and his diaries are in a
scratch folder, and only the numbers and the diaries' words go into the store, under trials/. His mind is given
`mind.md` and what stands beside it, without the rehearsal's moments (which do not go with him: job 74).

How each number is counted is in `numbers` below, and written out in the result, so that it can be argued with.
"""
import argparse
import datetime as dt
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]      # trap 30
REPO = os.path.dirname(_HERE)
sys.path.insert(0, REPO)

from lw.clock import DAY, fmt  # noqa: E402

GUS = "gus-1927"
TURNED_AWAY = ("refused", "no_room", "no_beds_here", "could_not_pay", "found_closed", "nobody_serving", "found_full",
               "no_paper_here", "no_runner", "thought_better", "kept_at_post")
SOMETHING = ("was_given", "found", "began_turn", "turn_paid", "took_bed", "sleep", "meal", "fed_at_work", "pub_visit",
             "bought_paper", "bought", "wrote_letter", "placed_bet", "bet_won", "bet_lost", "pawned", "redeemed", "attend",
             "offered_turn", "was_helped", "casual_work_found", "kept_on", "asked_back", "went_beyond", "came_back")
DEAD_ENDS = ("no", "ask_the_keeper", "not_theirs", "none_here")
STOP = set("a an and are as at be been but by can could did do does for from get got had has have he her here him his how i "
           "if in is it its just me my no not of on or our out so some than that the their them then there they this to up "
           "was we were what when where which who will with would you your about any after again all also am before into "
           "know like may might more much need now only over really see should sir still tell thanks thank very want well "
           "morning evening afternoon good mate mr mrs miss please sorry right yes bit one two".split())
HOW = [
    "1. The same question to the same person: an asking for work of someone who had already turned him down or sent him "
    "elsewhere that day; asking the way to the same thing of the same person again; or words to a person that share six "
    "in ten or more of their content words with something he had already said to that person on any test day.",
    "2. A place he came into more than three times in one day, where on a visit after the third nothing came of his being "
    "there: no meal, bed, work, purchase, letter, bet, thing told or given, and no talk with anyone he had not already "
    "spoken to there that day.",
    "3. Every step the world turned away that day (refused, no room, could not pay, shut, nobody serving and the like); "
    "how many carried no reason; how many were the same step at the same place for the same reason as one before it.",
    "4. True things he was told that day, each a line of the pack read from a source (lw/finds.py), or true news in a "
    "paper he bought; left out if its naming words are all in his mind file; with whether his diary's words take it up.",
    "5. Times someone came up to him unasked that day; and whether the note he wrote that night names someone he knows "
    "and has something under NEXT.",
]


def git(folder: str, *args: str) -> str:
    r = subprocess.run(["git", "-C", folder, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[:300]}")
    return r.stdout.strip()


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z']{3,}", text.lower()) if w not in STOP}


def _alike(a: str, b: str) -> bool:
    x, y = _words(a), _words(b)
    return len(x) >= 4 and len(y) >= 4 and len(x & y) / len(x | y) >= 0.6


def numbers(events: list[dict], names: dict[str, str], places: dict[str, str], mind_text: str, diary: str,
            before: dict | None = None) -> dict:
    """The five numbers for one day, from that day's events (each {t, kind, actor, place, data}), in order.
    `names` is each person's name by id; `places` each place's name; `before` carries what he had said to whom on the
    days before (and is brought up to date), so that a question put again on a later day is caught."""
    said_before = before if before is not None else {}
    mine = [e for e in events if e["actor"] == GUS]
    # 1. the same question to the same person
    same, turned, way = [], {}, set()
    for e in events:
        d = e["data"]
        if e["actor"] == GUS and e["kind"] == "asked_for_work":
            who = d.get("of_id")
            if turned.get(who):
                same.append(f"{fmt(e['t'])[-5:]} asked {d.get('of')} for work again after: {turned[who]}")
            if d.get("outcome") in DEAD_ENDS:
                turned[who] = d.get("outcome").replace("_", " ")
        elif e["actor"] == GUS and e["kind"] == "asked_the_way":
            key = (d.get("of_id"), " ".join(sorted(_words(str(d.get("for", ""))))))
            if key in way:
                same.append(f"{fmt(e['t'])[-5:]} asked {d.get('of')} the way to {d.get('for')} again")
            way.add(key)
        elif e["actor"] == GUS and e["kind"] == "said" and not d.get("unasked"):
            earlier = said_before.setdefault(d.get("to"), [])
            if any(_alike(d.get("words", ""), x) for x in earlier):
                same.append(f"{fmt(e['t'])[-5:]} said to {names.get(d.get('to'), d.get('to'))} much what he had said before: "
                            f"\"{d.get('words', '')[:90]}\"")
            earlier.append(d.get("words", ""))
    # 2. places come into more than three times with nothing new
    visits: dict[str, list[dict]] = {}
    here = None
    for e in events:
        d = e["data"]
        if e["actor"] == GUS and e["kind"] == "arrive":
            here = {"t": e["t"], "something": False, "spoke": set()}
            visits.setdefault(e["place"], []).append(here)
        elif here is not None and e["actor"] == GUS and e["kind"] in SOMETHING:
            here["something"] = True
        elif here is not None and e["actor"] == GUS and e["kind"] == "asked_for_work" and d.get("outcome") in ("now", "come_back", "start"):
            here["something"] = True
        elif here is not None and e["actor"] == GUS and e["kind"] == "said" and not d.get("unasked"):
            here["spoke"].add(d.get("to"))
        elif here is not None and e["kind"] == "said" and d.get("unasked") and d.get("to") == GUS:
            here["something"] = True
    circles = []
    for pid, rows in visits.items():
        met: set = set()
        empty = 0
        for n, v in enumerate(rows, 1):
            new_people = v["spoke"] - met
            met |= v["spoke"]
            if n > 3 and not v["something"] and not new_people:
                empty += 1
        if len(rows) > 3 and empty:
            circles.append(f"{places.get(pid, pid)}: {len(rows)} times, {empty} of them for nothing")
    # 3. what the world turned away
    away = [e for e in mine if e["kind"] in TURNED_AWAY]
    from lw.engine import WHY_IN_WORDS
    seen, again, bare = set(), 0, 0
    for e in away:
        d = e["data"]
        why = d.get("why") or WHY_IN_WORDS.get(e["kind"]) or ("he could not pay" if e["kind"] == "could_not_pay" else "")
        bare += 0 if why else 1
        key = (e["kind"], d.get("intent") or d.get("wanted"), e["place"], why)
        again += 1 if key in seen else 0
        seen.add(key)
    # 4. true things told him that are not in his mind file
    true = []
    low = mind_text.lower()
    for e in mine:
        d = e["data"]
        if e["kind"] == "found":
            naming = [w for w in re.findall(r"[A-Z][a-z]{3,}", d.get("title", "") + " " + d.get("true", ""))]
            new = [w for w in naming if w.lower() not in low]
            if new:
                true.append({"what": d.get("title"), "source": d.get("source"), "told_by": d.get("by"),
                             "in_his_diary": any(w.lower() in diary.lower() for w in new)})
        elif e["kind"] == "bought_paper" and d.get("printed"):
            for line in (d["printed"].get("news") or []):
                naming = [w for w in re.findall(r"[A-Z][a-z]{3,}", str(line))]
                new = [w for w in naming if w.lower() not in low]
                if new:
                    true.append({"what": str(line)[:120], "source": ", ".join(d.get("from", ())), "told_by": "his newspaper",
                                 "in_his_diary": any(w.lower() in diary.lower() for w in new)})
    # 5. who came to him, and his note
    came = [f"{fmt(e['t'])[-5:]} {names.get(e['actor'], e['actor'])}" for e in events
            if e["kind"] == "said" and e["data"].get("unasked") and e["data"].get("to") == GUS]
    note = next((e["data"].get("text", "") for e in reversed(mine) if e["kind"] == "aim"), "")
    known = {names[k] for k in {x for e in mine if e["kind"] == "said" for x in [e["data"].get("to")]} | set(said_before) if k in names}
    named = sorted(n for n in known if any(part in note for part in n.split() if len(part) > 2))
    nxt = note.split("NEXT", 1)[1].strip(" :\n") if "NEXT" in note else ""
    return {
        "same_question_to_same_person": {"n": len(same), "which": same[:8]},
        "places_gone_round": {"n": len(circles), "which": circles},
        "turned_away": {"n": len(away), "without_a_reason": bare, "repeated": again},
        "true_things_new_to_him": {"n": len(true), "which": true},
        "came_to_him": {"n": len(came), "who": came, "note_names_a_person": bool(named), "note_names": named[:5],
                        "note_has_a_next_step": len(nxt) > 15},
        "choices": sum(1 for e in mine if e["kind"] == "mind_choice"),
    }


def passes(n: dict) -> dict:
    """Each of the five against the target Gus set."""
    return {"1": n["same_question_to_same_person"]["n"] == 0,
            "2": n["places_gone_round"]["n"] == 0,
            "3": n["turned_away"]["n"] < 5 and n["turned_away"]["without_a_reason"] == 0 and n["turned_away"]["repeated"] == 0,
            "4": n["true_things_new_to_him"]["n"] >= 1,
            "5": n["came_to_him"]["note_names_a_person"] and n["came_to_him"]["note_has_a_next_step"]}


def _events_of(db, t0: int, t1: int) -> list[dict]:
    return [{"t": t, "kind": k, "actor": a, "place": p, "data": json.loads(d)} for t, k, a, p, d in db.db.execute(
        "SELECT t, kind, actor, place, data FROM event WHERE t >= ? AND t < ? ORDER BY seq", (t0, t1))]


def _mind_text(store: str) -> str:
    path = os.path.join(store, "mind.md")
    return open(path, encoding="utf-8").read() if os.path.exists(path) else ""


def run(model: str, store: str, days: int = 2, most: float = 8.0, out: str | None = None, minutes: float = 50.0) -> dict:
    """Play `days` test days from his arrival in a world made new, and count. Nothing in his store is changed. It stops,
    and says so, once it has spent `most` dollars or run for `minutes` by the clock (the hourly step must not be held up)."""
    import time
    began = time.time()
    from lw import live, mind
    from lw.arrival import arrive
    from lw.build import build
    from lw.diary import diarist_for
    import importlib.util
    spec = importlib.util.spec_from_file_location("lw_tools_night", os.path.join(_HERE, "night.py"))
    night = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(night)
    db, world, eng = build()
    gus = arrive(eng)
    if model == "stand-in":
        his_mind, author, standing = mind.StandInMind(), __import__("lw.talk", fromlist=["x"]).StandInAuthor(), "STAND-IN"
    else:
        from lw.talk import ClaudeAuthor
        prices, room = mind.prices_for(world, model), mind.reply_room(world)
        his_mind, author = mind.ClaudeMind(model, prices, max_tokens=room), ClaudeAuthor(model, prices, max_tokens=room)
        standing = mind.standing_part(os.path.join(store, "mind.md"), learnt=False)
    work = out or tempfile.mkdtemp(prefix="trial-")
    os.makedirs(work, exist_ok=True)
    names = {b.id: b.name for b in eng.agents.values()}
    places = {pid: p.name.replace(" (placeholder)", "") for pid, p in world.premises.items()}
    mind_text = _mind_text(store)
    result = {"model": model, "days": [], "spent": 0.0, "how_counted": HOW,
              "mind_md": __import__("hashlib").sha256(mind_text.encode()).hexdigest()[:12]}
    said_before: dict = {}
    would_call = []

    class Watched:
        """His mind, with each choice weighed as a live day would weigh it, so the calls a day would bring are counted."""
        def decide(self, standing_, request):
            reply = his_mind.decide(standing_, request)
            try:
                point = live.weigh(world, request, reply)
                if point:
                    would_call.append({"t": request["t"], "area": point["area"], "why": point.get("why", ""),
                                       "own_way_possible": live.possible(eng, gus, reply["intents"], request["t"]) is None})
            except Exception as e:                       # noqa: BLE001 (the count must never stop a day)
                would_call.append({"t": request["t"], "error": str(e)[:120]})
            return reply

    start = eng.t0
    try:
        for d in range(1, days + 1):
            end = d * DAY
            stopped, t = None, max(start, eng.t)
            while t < end and not stopped:               # three hours at a time, so the spend can be watched
                t = min(end, t + 180)
                got = mind.run_with_mind(eng, t, Watched(), standing, author=author)
                result["spent"] = round(result["spent"] + got["cost_usd"], 4)
                stopped = got["stopped"]
                if result["spent"] > most:
                    stopped = stopped or f"the most it may spend (${most:.2f}) was reached"
                if time.time() - began > minutes * 60:
                    stopped = stopped or f"it had run for {minutes:.0f} minutes, at {fmt(eng.t)}"
            diary, closed = "", ""
            if not stopped:
                folder = os.path.join(work, f"day-{d:02d}")
                os.makedirs(folder, exist_ok=True)
                run_ = {"calls": 0, "cost_usd": 0.0, "usage": {}, "stopped": None}
                closed = night.close_day(model, db, world, eng, gus, start, end, folder, run_, standing)
                m = re.search(r"\$(\d+\.\d+)", closed)
                result["spent"] = round(result["spent"] + (float(m.group(1)) if m else 0.0), 4)
                for name in sorted(os.listdir(folder)):
                    if name.endswith("-diary.md"):
                        diary = open(os.path.join(folder, name), encoding="utf-8").read()
                    if name.endswith((".db", ".db.gz", ".pkl", ".pkl.gz", ".pickle")) and not out:
                        os.remove(os.path.join(folder, name))        # the whole save is not wanted: the numbers are
            eng.flush()
            events = _events_of(db, start, end)
            n = numbers(events, names, places, mind_text, diary, said_before)
            calls = [c for c in would_call if start <= c["t"] < end]
            result["days"].append({"day": d, "date": fmt(end - 1)[:-6], "numbers": n, "passes": passes(n),
                                   "calls_a_live_day_would_bring": calls[:12], "diary": diary, "closed": closed,
                                   "purse": __import__("lw.money", fromlist=["x"]).fmt(eng.balance(gus.id)),
                                   **({"stopped": stopped} if stopped else {})})
            if stopped:
                break
            start = end
    finally:
        if not out:
            shutil.rmtree(work, ignore_errors=True)
    result["all_pass"] = bool(result["days"]) and all(all(d["passes"].values()) and not d.get("stopped") for d in result["days"])
    return result


def in_words(r: dict) -> str:
    out = [f"# Test days ({r['model']}; ${r['spent']:.2f}; his mind file {r.get('mind_md', '')})", ""]
    for d in r["days"]:
        n, p = d["numbers"], d["passes"]
        ok = lambda k: "pass" if p[k] else "NOT YET"            # noqa: E731
        out += [f"## Day {d['day']}, {d['date']}" + (f" (STOPPED: {d['stopped']})" if d.get("stopped") else ""), "",
                f"1. The same question to the same person: **{n['same_question_to_same_person']['n']}** (target none): {ok('1')}",
                *[f"   - {x}" for x in n["same_question_to_same_person"]["which"]],
                f"2. Places gone into more than three times for nothing: **{n['places_gone_round']['n']}** (none): {ok('2')}",
                *[f"   - {x}" for x in n["places_gone_round"]["which"]],
                f"3. Turned away: **{n['turned_away']['n']}** (under five), {n['turned_away']['without_a_reason']} without a "
                f"reason (none), {n['turned_away']['repeated']} repeated (none): {ok('3')}",
                f"4. True things new to him: **{n['true_things_new_to_him']['n']}** (at least one): {ok('4')}",
                *[f"   - {x['what']} (source: {x['source']}; told by {x['told_by']}; in his diary: {'yes' if x['in_his_diary'] else 'no'})"
                  for x in n["true_things_new_to_him"]["which"]],
                f"5. Someone came to him: **{n['came_to_him']['n']}** time(s)" + (": " + "; ".join(n["came_to_him"]["who"]) if n["came_to_him"]["who"] else "")
                + f". His note names a person: {'yes (' + ', '.join(n['came_to_him']['note_names']) + ')' if n['came_to_him']['note_names_a_person'] else 'no'}; "
                f"a next step: {'yes' if n['came_to_him']['note_has_a_next_step'] else 'no'}: {ok('5')}", "",
                f"Choices: {n['choices']}. Calls a live day would have brought: {len(d['calls_a_live_day_would_bring'])}. Ends with {d['purse']}.", ""]
    out += ["## How each is counted", "", *r["how_counted"], ""]
    for d in r["days"]:
        if d.get("diary"):
            out += [f"## His diary, day {d['day']}", "", d["diary"], ""]
    return "\n".join(out) + "\n"


def _budget():
    import importlib.util
    spec = importlib.util.spec_from_file_location("lw_tool_budget", os.path.join(os.path.dirname(os.path.abspath(__file__)), "budget.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def errand(store: str, model: str, push: bool = False) -> str | None:
    """Run the test days his store asks for, if it asks. Returns what was done, or None. Leaves the last push to the caller.

    Before it runs, it writes down that it has begun (and pushes that, if pushing), so that a run cut off by the session
    it lives in is tried once more and never a third time: his credit is not spent hour after hour on a run that cannot
    finish."""
    path = os.path.join(store, "live", "trial.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        request = json.load(f)
    tries = int(request.get("tries", 0))
    if tries >= 2:
        return None                                    # begun twice and never finished: left for the builder (it stays in the store)
    # His budget (job 81): test days are paid from the part of the month kept back for them, and wait if it is used up.
    budget, cfg, now = _budget(), {}, dt.datetime.now(dt.timezone.utc)
    if os.path.exists(os.path.join(store, "live", "on.json")):
        with open(os.path.join(store, "live", "on.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    room = budget.room_for_tests(cfg, store, now)
    most = float(request.get("most", 8.0))
    if room is not None:
        if room < budget.pace().get("least_for_a_test", 0.5):
            return f"test days {request['id']} wait: this month's money for tests is used up (${room:.2f} left of it)"
        most = min(most, room)
    model = request.get("model") or (cfg.get("budget") or {}).get("first") or model
    request["tries"] = tries + 1
    with open(path, "w", encoding="utf-8") as f:
        json.dump(request, f)
    git(store, "add", "live/trial.json")
    git(store, "commit", "-q", "-m", f"Test days {request['id']}: begun (try {tries + 1} of 2)")
    if push:
        try:
            git(store, "push", "-q", "origin", "HEAD:main")
        except RuntimeError:
            git(store, "pull", "-q", "--rebase", "origin", "main")
            git(store, "push", "-q", "origin", "HEAD:main")
    result = run(model, store, int(request.get("days", 2)), most, minutes=float(request.get("minutes", 50.0)))
    budget.add(store, now, "test", f"test days {request['id']}", result["spent"], model)
    result["ran"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result["code"] = git(REPO, "rev-parse", "--short", "HEAD")
    os.makedirs(os.path.join(store, "trials"), exist_ok=True)
    base = os.path.join(store, "trials", request["id"])
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(in_words(result))
    os.remove(path)
    git(store, "add", "live", "trials")
    git(store, "commit", "-q", "-m", f"Test days {request['id']}: {len(result['days'])} day(s), ${result['spent']:.2f}, "
        + ("all five pass" if result["all_pass"] else "not all five pass"))
    return f"test days {request['id']} run (${result['spent']:.2f}; " + ("all five pass" if result["all_pass"] else "not all five pass") + ")"


def count(store: str) -> dict:
    """The same five numbers for the live days his store holds, so 'three days running' can be counted."""
    from lw.build import build
    _db, world, eng = build()
    names = {b.id: b.name for b in eng.agents.values()}
    places = {pid: p.name.replace(" (placeholder)", "") for pid, p in world.premises.items()}
    mind_text, out, before = _mind_text(store), [], {}
    root = os.path.join(store, "days")
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        path = os.path.join(root, name, "history.jsonl.gz")
        if not os.path.exists(path):
            continue
        events = []
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for raw in f:
                row = json.loads(raw) if raw.strip() else {}
                e = row.get("event")
                if e:
                    events.append({"t": e["t"], "kind": e["kind"], "actor": e["actor"], "place": e["place"],
                                   "data": json.loads(e["data"]) if isinstance(e["data"], str) else e["data"]})
        diary = os.path.join(root, name, "diary.md")
        n = numbers(events, names, places, mind_text, open(diary, encoding="utf-8").read() if os.path.exists(diary) else "", before)
        out.append({"day": name, "numbers": n, "passes": passes(n)})
    running = 0
    for d in reversed(out):
        if not all(d["passes"].values()):
            break
        running += 1
    return {"days": out, "days_running_that_all_five_pass": running}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ask")
    a.add_argument("store"), a.add_argument("id"), a.add_argument("--days", type=int, default=2)
    a.add_argument("--model", default=""), a.add_argument("--most", type=float, default=8.0), a.add_argument("--push", action="store_true")
    r = sub.add_parser("run")
    r.add_argument("model"), r.add_argument("store"), r.add_argument("--days", type=int, default=2)
    r.add_argument("--most", type=float, default=8.0), r.add_argument("--out", default="")
    c = sub.add_parser("count")
    c.add_argument("store")
    args = ap.parse_args()
    if args.cmd == "ask":
        os.makedirs(os.path.join(args.store, "live"), exist_ok=True)
        with open(os.path.join(args.store, "live", "trial.json"), "w", encoding="utf-8") as f:
            json.dump({"id": args.id, "days": args.days, "most": args.most, **({"model": args.model} if args.model else {})}, f)
        git(args.store, "add", "live/trial.json")
        git(args.store, "commit", "-q", "-m", f"Ask for test days {args.id}: {args.days} day(s), at most ${args.most:.2f}")
        if args.push:
            git(args.store, "push", "-q", "origin", "HEAD:main")
        print(f"asked: the next hourly step runs {args.days} test day(s) and leaves trials/{args.id}.md in the store")
        return 0
    if args.cmd == "run":
        result = run(args.model, args.store, args.days, args.most, args.out or None)
        print(in_words(result))
        return 0 if result["all_pass"] else 1
    got = count(args.store)
    for d in got["days"]:
        print(d["day"], {k: ("pass" if v else "no") for k, v in d["passes"].items()})
    print("days running that all five pass:", got["days_running_that_all_five_pass"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
