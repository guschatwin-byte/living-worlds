"""The daily feedback loop: Gus says what was him in 1927 Gus's day, and his mind is brought closer to him (Gus,
12 December 2026, 23:17: "we should have a feedback loop, where i give my feedback on what Gus did on each day, so
that over time 1927 Gus gets closer aligned with what i would do given XYZ scenario - build that in").

How a chat uses it with him is in `docs/feedback_loop.md`. STORE is a clone of the private repo `living-worlds-gus`,
which holds his mind and the saved days; everything this writes goes there, under `feedback/`, and nowhere else.

    python tools/feedback.py moments STORE DAY
        replay the day from the saved day before it, keep exactly what his mind was shown at each choice
        (feedback/moments/day-NN.jsonl.gz), and write the numbered list of his choices (day-NN.md)
    python tools/feedback.py add STORE DAY MOMENT VERDICT "his words" [--instead "what he would have done"]
        keep what Gus said about a moment (M7, or - for the day as a whole), as he said it.
        VERDICT is one of: me, partly, "not me", world (about the world or someone else, not his mind)
    python tools/feedback.py draft STORE "SECTION" "the line" --cases F1,F3
        keep a line drafted from his words, waiting for his yes (so any chat can show it to him)
    python tools/feedback.py apply STORE --draft D1 --approved "Gus, 13 Dec 09:14: yes"
    python tools/feedback.py apply STORE "SECTION" "the line" --cases F1,F3 --approved "Gus, 13 Dec 09:14: yes"
        put a line into mind.md under its section, on his yes to the exact words, with its row in mind-notes.md
        (--replaces "a bullet of mind.md, word for word" rewords that line where it stands)
    python tools/feedback.py strike STORE A2 --approved "Gus, ...: take it out"   (a reworded line goes back)
    python tools/feedback.py check STORE [--model M] [--max-usd 2] [--stand-in]
        ask every case with an exact moment again of his mind as it is now, and judge it against what he said
    python tools/feedback.py score STORE
        print how close it is: his own marks day by day, and each check
    python tools/feedback.py save STORE "what changed" [--push]

Only `check` calls the API (his Living Worlds environment holds the key); it says what it cost.
"""
import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != _HERE]   # trap 30
sys.path.insert(0, os.path.dirname(_HERE))

from lw import checkpoint, feedback as fb, mind  # noqa: E402
from lw.arrival import arrive  # noqa: E402
from lw.build import build  # noqa: E402
from lw.clock import DAY  # noqa: E402

LONDON = ZoneInfo("Europe/London")
NIGHT = ((3, 0), (5, 30))        # the nightly run starts at 03:17 and pushes to the store's main; keep off it then


def _nightly():
    import importlib.util                        # tools/nightly.py, loaded by its path (trap 30)
    spec = importlib.util.spec_from_file_location("nightly", os.path.join(_HERE, "nightly.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def now() -> str:
    return datetime.now(LONDON).strftime("%Y-%m-%d %H:%M")


def fdir(store: str, *parts: str) -> str:
    return os.path.join(store, "feedback", *parts)


def read_jsonl(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def append_jsonl(path: str, row: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def day_name(day) -> str:
    """A day as its files are named: 03, or R03 for a day of the rehearsal once it is over (ledger job 62)."""
    return f"{day:02d}" if isinstance(day, int) else f"R{int(str(day).lstrip('R')):02d}"


def day_order(day) -> tuple[int, int]:
    return (1, day) if isinstance(day, int) else (0, int(str(day).lstrip("R")))


def moments_path(store: str, day) -> str:
    return fdir(store, "moments", f"day-{day_name(day)}.jsonl.gz")


def rehearsal_over(store: str) -> None:
    """The fresh start (tools/live.py): what Gus said of the rehearsal's days is kept, and each moment can still be
    asked again, under the day's name with an R before it, so that it is never taken for a day of the live run."""
    path = fdir(store, "cases.jsonl")
    cases = read_jsonl(path)
    if cases:
        with open(path, "w", encoding="utf-8") as f:
            for c in cases:
                f.write(json.dumps({**c, "day": f"R{c['day']}" if isinstance(c["day"], int) else c["day"]}, ensure_ascii=False) + "\n")
    folder = fdir(store, "moments")
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.startswith("day-") and name[4:6].isdigit():
            os.rename(os.path.join(folder, name), os.path.join(folder, "day-R" + name[4:]))
    if cases:
        write_record(store)


def load_moments(store: str, day: int) -> tuple[dict, list[dict]] | None:
    path = moments_path(store, day)
    if not os.path.exists(path):
        return None
    with gzip.open(path, "rt", encoding="utf-8") as f:
        rows = [json.loads(x) for x in f if x.strip()]
    return rows[0], rows[1:]


# ---------------------------------------------------------------- moments

def cmd_moments(store: str, day: int) -> int:
    hist = os.path.join(store, "days", f"day-{day:02d}", "history.jsonl.gz")
    if not os.path.exists(hist):
        print(f"day {day} is not in the store ({hist})")
        return 1
    had = load_moments(store, day)
    if had and had[0]["exact"]:
        print(f"day {day}'s moments are already kept, exact: {fdir(store, 'moments', f'day-{day:02d}.md')}")
        return 0
    events, payments = fb.read_history(hist)
    work, why, seen = None, None, None
    try:
        if day == 1:
            s, w, e = build()
            arrive(e)
            t0, end = -10 ** 9, DAY
        else:
            nightly = _nightly()
            if day - 1 not in nightly.saved_in_store(store):
                why = f"the whole save of day {day - 1} is no longer kept (the store keeps the last three)"
                s, w, e = build()
            else:
                work = tempfile.mkdtemp(prefix="feedback-")
                nightly.unpack(store, day - 1, work)
                try:
                    s, w, e = checkpoint.load(work)
                except checkpoint.MapChanged as err:
                    why = f"the saved day cannot be picked up with today's map: {err}"
                    s, w, e = build()
            t0, end = (day - 1) * DAY, day * DAY
        if why is None:
            out = fb.replay(e, end, events)
            why = out["stopped"] or fb.differs(s, t0, end, events, payments)
            seen = out["seen"] if why is None else None
        exact = why is None
        ms = fb.moments(w, e, events, seen)
    finally:
        if work:
            shutil.rmtree(work, ignore_errors=True)
    made = {}
    dj = os.path.join(store, "days", f"day-{day:02d}", "day.json")
    if os.path.exists(dj):
        made = json.load(open(dj))
    head = {"day": day, "exact": exact, "why": why, "made_with": made.get("made_with"),
            "replayed_with": checkpoint._code_and_pack(), "kept": now()}
    os.makedirs(fdir(store, "moments"), exist_ok=True)
    with gzip.open(moments_path(store, day), "wt", encoding="utf-8") as f:
        for row in [head] + ms:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    md = fdir(store, "moments", f"day-{day:02d}.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write(fb.moments_in_words(day, ms, exact, why) + "\n")
    print(f"day {day}: {len(ms)} choices, " + ("exact: each can be asked again" if exact else f"NOT exact ({why})")
          + f"\nthe numbered list: {md}")
    return 0


# ---------------------------------------------------------------- what he said

def moment_of(store: str, day: int, n: int) -> dict | None:
    got = load_moments(store, day)
    if not got:
        return None
    return next((m for m in got[1] if m["n"] == n), None)


def cmd_add(store: str, day: int, moment: str, verdict: str, words: str, instead: str, given: str = "") -> int:
    verdict = verdict.strip().lower()
    if verdict not in fb.VERDICTS:
        print(f"the verdict must be one of: {', '.join(fb.VERDICTS)}")
        return 2
    if not words.strip():
        print("his words are the record: give them as he said them")
        return 2
    n = None
    if moment.strip() not in ("-", ""):
        try:
            n = int(moment.strip().lstrip("Mm"))
        except ValueError:
            print("the moment is M and its number from the day's list (M7), or - for the day as a whole")
            return 2
        if load_moments(store, day) is None:
            print(f"run first: python tools/feedback.py moments STORE {day}")
            return 1
        if moment_of(store, day, n) is None:
            print(f"day {day} has no moment M{n}")
            return 1
    cases = read_jsonl(fdir(store, "cases.jsonl"))
    case = {"id": f"F{len(cases) + 1}", "given": given.strip() or now(), "day": day, "moment": n, "verdict": verdict,
            "words": words.strip(), **({"instead": instead.strip()} if instead.strip() else {})}
    append_jsonl(fdir(store, "cases.jsonl"), case)
    write_record(store)
    print(f"{case['id']} kept: day {day}, " + (f"M{n}" if n else "the day as a whole") + f", {verdict}")
    return 0


# ---------------------------------------------------------------- his mind

def _mind_files(store: str) -> tuple[str, str]:
    return os.path.join(store, "mind.md"), os.path.join(store, "mind-notes.md")


def _vet(store: str, section: str, line: str, ids: list[str], replaces: str, despite: str):
    """The checks a line for his mind must pass, drafted or put in. Returns (code, said, mind.md now, mind.md after,
    problems)."""
    cases = {c["id"]: c for c in read_jsonl(fdir(store, "cases.jsonl"))}
    if not ids or any(i not in cases for i in ids):
        return 2, f"refused: every line comes from what he said; unknown or missing cases: {', '.join(ids)!r}", None, None, []
    if any(cases[i]["verdict"] == "world" for i in ids):
        return 2, "refused: a case about the world is for the builder, not his mind", None, None, []
    text = open(_mind_files(store)[0], encoding="utf-8").read()
    if section not in fb.sections(text):
        return 1, f"refused: mind.md has no section '{section}'; its sections are: {', '.join(fb.sections(text))}", None, None, []
    s, w, e = build()
    problems = fb.problems_with(line, text, w, e)
    if problems and not despite.strip():
        return 1, ("refused (standing rule 4: the mind is told nothing it could not know):\n- " + "\n- ".join(problems)
                   + "\nReword it as how he thinks, or give --despite with why it should go in as it is."), None, None, problems
    try:
        new = fb.replace_line(text, replaces, line) if replaces.strip() else fb.insert_line(text, section, line)
    except (KeyError, ValueError) as err:
        return 1, f"refused: {err}", None, None, problems
    return 0, "", text, new, problems


def cmd_draft(store: str, section: str, line: str, cases_arg: str, standing: str, despite: str, replaces: str) -> int:
    """Keep a line drafted from his words, waiting for his yes, so that any chat can show it to him and put it in."""
    ids = [x.strip() for x in cases_arg.split(",") if x.strip()]
    code, said, _text, _new, problems = _vet(store, section, line, ids, replaces, despite)
    if code:
        print(said)
        return code
    drafts = read_jsonl(fdir(store, "drafts.jsonl"))
    did = f"D{len(drafts) + 1}"
    append_jsonl(fdir(store, "drafts.jsonl"), {"id": did, "when": now(), "section": section, "line": line.strip(),
                                                "cases": ids, "standing": standing,
                                                **({"replaces": replaces.strip()} if replaces.strip() else {}),
                                                **({"despite": despite.strip(), "problems": problems} if problems else {})})
    write_record(store)
    print(f"{did} waits for his yes to its exact words (feedback/feedback.md, 'Waiting for his yes'). On his yes: "
          f"python tools/feedback.py apply STORE --draft {did} --approved \"Gus, <when>: <his words>\"")
    return 0


def cmd_apply(store: str, section: str | None, line: str | None, cases_arg: str, approved: str, standing: str,
              despite: str, replaces: str = "", draft: str = "", who_he_is: bool = False) -> int:
    if not approved.strip():
        print("refused: a line goes into mind.md only on Gus's yes to its exact words (11 December: \"show me the "
              "exact words before I decide\"). Give his yes, with when, in --approved.")
        return 2
    applied = read_jsonl(fdir(store, "applied.jsonl"))
    if draft:
        d = next((x for x in read_jsonl(fdir(store, "drafts.jsonl")) if x["id"] == draft), None)
        if d is None or any(a.get("draft") == draft for a in applied):
            print(f"no draft {draft} waiting for his yes")
            return 1
        section, line, ids, standing = d["section"], d["line"], d["cases"], d["standing"]
        replaces, despite = d.get("replaces", ""), d.get("despite", "")
    else:
        if not section or not line:
            print("give the section and the line, or --draft and its number")
            return 2
        ids = [x.strip() for x in cases_arg.split(",") if x.strip()]
    if not who_he_is:
        # Gus, 30 December 2026, decision C: "My remarks on a single day no longer go into mind.md as standing rules.
        # They go in as examples of one moment." A line drawn from what he said of a day is such a remark, unless what
        # he said was plainly about who he is at all times; whoever applies it must say so (--who-he-is).
        print("refused: what Gus says of a single day no longer goes into mind.md as a standing line (his decision C of "
              "30 December 2026). Put it beside his mind as one moment: `moment STORE CASE`. Only where his words are "
              "plainly about who he is at all times, not about that day, does a line still go in on his yes: say so "
              "with --who-he-is.")
        return 2
    code, said, _text, new, problems = _vet(store, section, line, ids, replaces, despite)
    if code:
        print(said)
        return code
    cases = {c["id"]: c for c in read_jsonl(fdir(store, "cases.jsonl"))}
    mind_md, notes_md = _mind_files(store)
    aid = f"A{sum(1 for a in applied if 'line' in a) + 1}"
    where = ", ".join(f"{i} (day {cases[i]['day']}" + (f", M{cases[i]['moment']})" if cases[i]["moment"] else ")") for i in ids)
    row = (f"| {aid} | {line.strip()} | {section} | {where} | {standing}"
           + (f"; rewords \"{replaces.strip()}\"" if replaces.strip() else "")
           + (f"; put in despite: {', '.join(problems)} ({despite.strip()})" if problems else "") + f" | {approved.strip()} |")
    notes = fb.notes_with_row(open(notes_md, encoding="utf-8").read(), row)
    with open(mind_md, "w", encoding="utf-8") as f:
        f.write(new)
    with open(notes_md, "w", encoding="utf-8") as f:
        f.write(notes)
    append_jsonl(fdir(store, "applied.jsonl"), {"id": aid, "when": now(), "section": section, "line": line.strip(),
                                                 "cases": ids, "standing": standing, "approved": approved.strip(),
                                                 **({"draft": draft} if draft else {}),
                                                 **({"replaces": replaces.strip()} if replaces.strip() else {}),
                                                 **({"despite": despite.strip(), "problems": problems} if problems else {})})
    write_record(store)
    print(f"{aid} is in mind.md under '{section}'. The next day run uses it; a day already run is not changed.\n"
          "Next: python tools/feedback.py check STORE, and test 1 (python tools/mind_check.py) for his hindsight.")
    return 0


MOMENTS_TOP = ("# Moments from one day or another, and what you say you would have done\n\n"
               "Each of these is one moment, looked back on. They are not rules. They show how you really decide: let "
               "them tell on how you choose, where a moment is like one of them, and not otherwise.\n")


def cmd_moment(store: str, case_id: str) -> int:
    """What Gus said of one moment of one day, put beside his mind as an example of that moment (his decision C of
    30 December 2026). It goes into examples.md, which the mind is given after mind.md (lw/mind.py), in his words."""
    case = next((c for c in read_jsonl(fdir(store, "cases.jsonl")) if c["id"] == case_id), None)
    if case is None:
        print(f"no case {case_id}")
        return 1
    path = os.path.join(store, "examples.md")
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else MOMENTS_TOP
    if f"[{case_id}]" in text:
        print(f"{case_id} is already there")
        return 1
    m = moment_of(store, case["day"], case["moment"]) if case.get("moment") is not None else None
    scene = ""
    if m:
        scene = " ".join(str(m.get(k, "")) for k in ("situation", "thought") if m.get(k)).strip()
    line = (f"- [{case_id}] One moment" + (f": {scene}" if scene else "") + f" Looking back, you said: \"{case['words'].strip()}\""
            + (f" What you would have done: {case['instead'].strip()}" if case.get("instead") else ""))
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip("\n") + "\n" + line + "\n")
    print(f"{case_id} is beside his mind as one moment (examples.md). The next day run uses it.")
    return 0


def cmd_strike(store: str, aid: str, approved: str) -> int:
    if not approved.strip():
        print("refused: give Gus's word to take it out, with when, in --approved")
        return 2
    applied = read_jsonl(fdir(store, "applied.jsonl"))
    a = next((x for x in applied if x.get("id") == aid and "line" in x), None)
    if a is None or any(x.get("struck") == aid for x in applied):
        print(f"no line {aid} in mind.md to take out")
        return 1
    mind_md, notes_md = _mind_files(store)
    try:
        text = open(mind_md, encoding="utf-8").read()
        new = fb.replace_line(text, a["line"], a["replaces"]) if a.get("replaces") else fb.strike_line(text, a["line"])
    except (KeyError, ValueError) as err:
        print(f"refused: {err}")
        return 1
    with open(mind_md, "w", encoding="utf-8") as f:
        f.write(new)
    row = f"| {aid}, taken out | ~~{a['line']}~~ | {a['section']} | | | {approved.strip()} |"
    with open(notes_md, "w", encoding="utf-8") as f:
        f.write(fb.notes_with_row(open(notes_md, encoding="utf-8").read(), row))
    append_jsonl(fdir(store, "applied.jsonl"), {"struck": aid, "when": now(), "approved": approved.strip()})
    write_record(store)
    print(f"{aid} is out of mind.md" + (", and the line it reworded is back" if a.get("replaces") else "")
          + ". The next day run goes without it.")
    return 0


# ---------------------------------------------------------------- the check

def mind_fingerprint(store: str) -> str:
    return hashlib.sha256(open(os.path.join(store, "mind.md"), "rb").read()).hexdigest()[:12]


def checkable(store: str) -> list[tuple[dict, dict]]:
    out = []
    for c in read_jsonl(fdir(store, "cases.jsonl")):
        if c["verdict"] == "world" or not c["moment"]:
            continue
        got = load_moments(store, c["day"])
        if got and got[0]["exact"]:
            m = next((x for x in got[1] if x["n"] == c["moment"]), None)
            if m and m.get("seen"):
                out.append((c, m))
    return out


def cmd_check(store: str, model: str | None, judge_model: str | None, max_usd: float, stand_in: bool) -> int:
    pairs = checkable(store)
    if not pairs:
        print("nothing to check yet: no case of his has an exact moment")
        return 0
    s, w, e = build()
    if stand_in:
        his_mind, judge, model = mind.StandInMind(), fb.StandInJudge(), "stand-in"
    else:
        model = model or next((m["model"] for _c, m in reversed(pairs) if m.get("model")), None)
        if not model:
            print("say which model his mind runs on: --model")
            return 2
        his_mind = mind.ClaudeMind(model, mind.prices_for(w, model), max_tokens=mind.reply_room(w))
        jm = judge_model or model
        judge = fb.ClaudeJudge(jm, mind.prices_for(w, jm))
    standing = mind.standing_part(os.path.join(store, "mind.md"))
    print(f"asking {len(pairs)} moments again" + ("" if stand_in else f" (about ${0.02 * len(pairs):.2f}, a guess from day 1's calls on Sonnet 5.5; stops at ${max_usd:.2f})"))
    rows, spent, results, before = [], 0.0, [], []
    for c, m in pairs:
        if spent >= max_usd:
            rows.append((c, m, None, None, f"not asked: the ${max_usd:.2f} limit was reached"))
            continue
        try:
            new = his_mind.decide(standing, m["seen"])
        except mind.MindUnavailable as err:
            print(f"STOPPED: {err}")
            return 1
        spent += new.get("cost_usd", 0.0)
        if new.get("unreadable"):
            rows.append((c, m, new, None, "the mind's reply could not be read"))
            results.append(None)
            before.append(fb.as_first_run(c["verdict"]))
            continue
        did = fb.did_in_words(w, e, new["intents"])
        try:
            j = judge.judge(fb.judge_input(c, m, new, did), m["choice"]["intents"], new["intents"])
        except mind.MindUnavailable as err:
            print(f"STOPPED: {err}")
            return 1
        spent += j.get("cost_usd", 0.0)
        new["did"] = did
        rows.append((c, m, new, j, None))
        results.append(j["result"])
        before.append(fb.as_first_run(c["verdict"]))
    now_score, first = fb.score(results), fb.score(before)
    when = now()
    summary = {"when": when, "mind": mind_fingerprint(store), "model": model,
               "judge": getattr(judge, "model", "?"), "cases": len(results), **{k: now_score[k] for k in fb.RESULTS},
               "unread": now_score["unread"], "share": now_score["share"], "first_share": first["share"],
               "cost_usd": round(spent, 4)}
    append_jsonl(fdir(store, "checks.jsonl"), summary)
    report = fdir(store, "checks", when.replace(" ", "-").replace(":", "") + ".md")
    os.makedirs(os.path.dirname(report), exist_ok=True)
    with open(report, "w", encoding="utf-8") as f:
        f.write(check_in_words(summary, rows) + "\n")
    write_record(store)
    print(f"{summary['his way']} of {len(results)} go his way, {summary['partly']} partly, {summary['not his way']} not"
          f" ({now_score['share']}%; the days themselves, on the same cases: {first['share']}%). "
          f"Cost ${spent:.4f}. Report: {report}")
    return 0


def check_in_words(summary: dict, rows: list) -> str:
    out = [f"# Check of {summary['when']}", "",
           f"His mind as it is now (`mind.md` {summary['mind']}, on {summary['model']}) was asked each moment again; a "
           f"judge ({summary['judge']}) compared each new choice with what Gus said. One asking each: a single answer "
           "can go either way, so read the trend over several checks, not one.", "",
           f"**{summary['his way']} of {summary['cases']} his way, {summary['partly']} partly, {summary['not his way']} "
           f"not his way: {summary['share']}%.** The days themselves, on the same cases, by his own marks: "
           f"{summary['first_share']}%. Cost ${summary['cost_usd']:.4f}.", ""]
    for c, m, new, j, note in rows:
        out.append(f"## {c['id']} · day {c['day']}, M{c['moment']} · {m['clock'][4:]} · {m['where']}")
        out.append(f"- first: {m['did']}")
        out.append(f"- Gus: **{c['verdict']}**: \"{c['words']}\"" + (f" Instead: \"{c['instead']}\"" if c.get("instead") else ""))
        if new:
            out.append(f"- now thinking: {new.get('thought', '')}")
            out.append(f"- now sets out to: {new.get('did', '')}")
        out.append(f"- **{j['result'] if j and j.get('result') else '?'}**: {j['why'] if j else note}")
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- the record

def write_record(store: str) -> None:
    """feedback/feedback.md: his words, what went into his mind, and how close it is. Written from the files each
    time, so it never disagrees with them."""
    cases = read_jsonl(fdir(store, "cases.jsonl"))
    applied = read_jsonl(fdir(store, "applied.jsonl"))
    checks = read_jsonl(fdir(store, "checks.jsonl"))
    struck = {a["struck"]: a for a in applied if "struck" in a}
    lines_from = {}
    for a in applied:
        for i in a.get("cases", []):
            lines_from.setdefault(i, []).append(a["id"])
    out = ["# His feedback on 1927 Gus's days", "",
           "Kept by `tools/feedback.py` (the public repo's `docs/feedback_loop.md` says how). His words are as he said "
           "them. **Private:** never copied to the public repo, and never given to the mind: only a line he has said "
           "yes to goes into `mind.md`.", "", "## How close: his own marks, day by day", ""]
    days = sorted({c["day"] for c in cases}, key=day_order)
    if days:
        out += ["| Day | Me | Partly | Not me | About the world |", "|---|---|---|---|---|"]
        for d in days:
            n = {v: sum(1 for c in cases if c["day"] == d and c["verdict"] == v) for v in fb.VERDICTS}
            out.append(f"| {d} | {n['me']} | {n['partly']} | {n['not me']} | {n['world']} |")
    else:
        out.append("Nothing yet.")
    out += ["", "## How close: each moment asked again", ""]
    if checks:
        out += ["| When | mind.md | Cases | His way | Partly | Not his way | Share | The days themselves | Cost |",
                "|---|---|---|---|---|---|---|---|---|"]
        out += [f"| {c['when']} | {c['mind']} | {c['cases']} | {c['his way']} | {c['partly']} | {c['not his way']} | "
                f"{c['share']}% | {c['first_share']}% | ${c['cost_usd']:.4f} |" for c in checks]
    else:
        out.append("No check yet.")
    out += ["", "## What he said", ""]
    for d in days:
        out.append(f"### Day {d}")
        out.append("")
        for c in (x for x in cases if x["day"] == d):
            m = moment_of(store, d, c["moment"]) if c["moment"] else None
            at = f"M{c['moment']}, {m['clock'][4:]}, {m['where']}" if m else ("the day as a whole" if not c["moment"] else f"M{c['moment']}")
            led = f" → {', '.join(lines_from[c['id']])}" if c["id"] in lines_from else ""
            out.append(f"- **{c['id']}** · {at} · **{c['verdict']}** · \"{c['words']}\""
                       + (f" · instead: \"{c['instead']}\"" if c.get("instead") else "") + f" · {c['given']}{led}")
        out.append("")
    out += ["## What went into his mind", ""]
    put = [a for a in applied if "line" in a]
    out += [f"- **{a['id']}** · {a['section']} · \"{a['line']}\"" + (f" (rewording \"{a['replaces']}\")" if a.get("replaces") else "")
            + f" · from {', '.join(a['cases'])} · {a['standing']} · "
            f"his yes: {a['approved']}" + (f" · **taken out** {struck[a['id']]['when']}: {struck[a['id']]['approved']}"
                                            if a["id"] in struck else "") for a in put] or ["Nothing yet."]
    done = {a.get("draft") for a in applied}
    waiting = [d for d in read_jsonl(fdir(store, "drafts.jsonl")) if d["id"] not in done]
    out += ["", "## Waiting for his yes", ""]
    out += [f"- **{d['id']}** · {d['section']} · \"{d['line']}\"" + (f" (rewording \"{d['replaces']}\")" if d.get("replaces") else "")
            + f" · from {', '.join(d['cases'])} · {d['standing']} · drafted {d['when']}" for d in waiting] or ["Nothing."]
    world = [c for c in cases if c["verdict"] == "world"]
    out += ["", "## For the builder: about the world, not his mind", ""]
    out += [f"- **{c['id']}** · day {c['day']}" + (f", M{c['moment']}" if c["moment"] else "") + f" · \"{c['words']}\""
            for c in world] or ["Nothing yet."]
    os.makedirs(fdir(store), exist_ok=True)
    with open(fdir(store, "feedback.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def cmd_score(store: str) -> int:
    write_record(store)
    text = open(fdir(store, "feedback.md"), encoding="utf-8").read()
    print(text.split("## What he said")[0].rstrip())
    return 0


# ---------------------------------------------------------------- saving

def in_the_night(t: datetime) -> bool:
    (h0, m0), (h1, m1) = NIGHT
    return (h0, m0) <= (t.hour, t.minute) < (h1, m1)


def cmd_save(store: str, message: str, push: bool) -> int:
    if push and in_the_night(datetime.now(LONDON)):
        print("refused: the nightly run pushes to the store between 03:17 and about 05:00; a push now could cost a "
              "night. Save after half past five.")
        return 1

    def git(*args):
        r = subprocess.run(["git", "-C", store, *args], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
        return r.stdout.strip()

    git("add", "feedback", "mind.md", "mind-notes.md", *(["examples.md"] if os.path.exists(os.path.join(store, "examples.md")) else []))
    if not git("status", "--porcelain", "--", "feedback", "mind.md", "mind-notes.md", "examples.md"):
        print("nothing to save")
        return 0
    git("commit", "-q", "-m", f"Feedback: {message}")
    if push:
        git("pull", "-q", "--rebase", "origin", "main")
        git("push", "-q", "origin", "HEAD:main")
    print("saved" + (" and pushed" if push else ", not pushed"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("moments"); p.add_argument("store"); p.add_argument("day", type=int)
    p = sub.add_parser("add"); p.add_argument("store"); p.add_argument("day", type=int); p.add_argument("moment")
    p.add_argument("verdict"); p.add_argument("words"); p.add_argument("--instead", default="")
    p.add_argument("--given", default="", help="when and where he said it, if not now in this chat")
    for name in ("draft", "apply"):
        p = sub.add_parser(name); p.add_argument("store")
        p.add_argument("section", nargs="?" if name == "apply" else None)
        p.add_argument("line", nargs="?" if name == "apply" else None)
        p.add_argument("--cases", required=(name == "draft"), default="")
        p.add_argument("--standing", default="his words", help="his words, or my reading (a chat's wording of what he said)")
        p.add_argument("--despite", default="")
        p.add_argument("--replaces", default="", help="a bullet of mind.md, word for word, that this line rewords in place")
        if name == "apply":
            p.add_argument("--approved", default=""); p.add_argument("--draft", default="")
            p.add_argument("--who-he-is", action="store_true",
                           help="his words are about who he is at all times, not a remark on one day (decision C, 30 December)")
    p = sub.add_parser("moment"); p.add_argument("store"); p.add_argument("case")
    p = sub.add_parser("strike"); p.add_argument("store"); p.add_argument("id"); p.add_argument("--approved", default="")
    p = sub.add_parser("check"); p.add_argument("store"); p.add_argument("--model"); p.add_argument("--judge-model")
    p.add_argument("--max-usd", type=float, default=2.0, help="stop asking once this much is spent (the builder's figure)")
    p.add_argument("--stand-in", action="store_true")
    p = sub.add_parser("score"); p.add_argument("store")
    p = sub.add_parser("save"); p.add_argument("store"); p.add_argument("message"); p.add_argument("--push", action="store_true")
    a = ap.parse_args()
    if a.cmd == "moments":
        return cmd_moments(a.store, a.day)
    if a.cmd == "add":
        return cmd_add(a.store, a.day, a.moment, a.verdict, a.words, a.instead, a.given)
    if a.cmd == "draft":
        return cmd_draft(a.store, a.section, a.line, a.cases, a.standing, a.despite, a.replaces)
    if a.cmd == "apply":
        return cmd_apply(a.store, a.section, a.line, a.cases, a.approved, a.standing, a.despite, a.replaces, a.draft, a.who_he_is)
    if a.cmd == "moment":
        return cmd_moment(a.store, a.case)
    if a.cmd == "strike":
        return cmd_strike(a.store, a.id, a.approved)
    if a.cmd == "check":
        return cmd_check(a.store, a.model, a.judge_model, a.max_usd, a.stand_in)
    if a.cmd == "score":
        return cmd_score(a.store)
    return cmd_save(a.store, a.message, a.push)


if __name__ == "__main__":
    sys.exit(main())
