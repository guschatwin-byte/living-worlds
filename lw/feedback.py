"""The daily feedback loop (Gus, 12 December 2026, 23:17: "we should have a feedback loop, where i give my feedback on
what Gus did on each day, so that over time 1927 Gus gets closer aligned with what i would do given XYZ scenario -
build that in").

Each morning Gus reads 1927 Gus's diary and says, in his own words, what was him and what was not. This module holds
the parts of the loop that need the engine; `tools/feedback.py` is the tool a chat runs with him, and
`docs/feedback_loop.md` says how.

1. **The moments.** A saved day is replayed from the whole save before it, with his logged choices and the author's
   logged words handed back in order. By standing rule 6 the replay is the same day, to the last event, and it
   recovers exactly what his mind was shown at each choice (the request `lw/brainslot.py` built). The replay is
   checked against the day's history event by event; if it differs (the code changed since in a way that touches
   the day), the moments are not kept as exact and that day's cases cannot be asked again. Nothing in the day is
   changed: the replay runs in a scratch copy, and a day Gus has read is never rewritten (his rule of 6 December).
2. **His words** about a moment, kept as he said them, in the private repo only.
3. **A line for the mind.** What he says becomes a line of `mind.md` only on his yes to its exact words (11 December:
   "show me the exact words before I decide"; `mind.md` is his file). A line says how he thinks, never what is in
   1927: it may not name a person or place of the world, a year of the century, or a price (standing rule 4: the
   mind is told nothing it could not know). The scene stays in the feedback, as a case.
4. **The check.** Every case with an exact moment is asked again of the mind as it is now, and a judge says whether
   the new choice goes the way Gus said. The share that goes his way, over time, is how close the mind is getting.

Nothing here reads the clock or throws dice (standing rule 6): the replay is the engine's own, with its own seed.
"""
from __future__ import annotations

import gzip
import json
import os
import re
import urllib.error
import urllib.request

from .clock import fmt
from .mind import MindUnavailable

GUS = "gus-1927"
VERDICTS = ("me", "partly", "not me", "world")
RESULTS = {"his way": 1.0, "partly": 0.5, "not his way": 0.0}


class Diverged(MindUnavailable):
    """The replay asked for something the day's log does not hold: it is not the same day."""


# ---------------------------------------------------------------- the day's history, as the store keeps it

def read_history(path: str) -> tuple[list[dict], list[dict]]:
    """The events and payments of a day, as `tools/nightly.py` wrote them to `history.jsonl.gz`."""
    events, payments = [], []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for raw in f:
            if raw.strip():
                row = json.loads(raw)
                (events if "event" in row else payments).append(row.get("event") or row.get("payment"))
    return events, payments


def _data(e: dict) -> dict:
    d = e["data"]
    return json.loads(d) if isinstance(d, str) else (d or {})


def logged_choices(events: list[dict], gus: str = GUS) -> list[dict]:
    """His mind's choices that day, in the order they were made."""
    return [{"seq": e["seq"], "t": e["t"], "place": e["place"], "data": _data(e)}
            for e in sorted(events, key=lambda e: e["seq"]) if e["kind"] == "mind_choice" and e["actor"] == gus]


def logged_replies(events: list[dict], gus: str = GUS) -> list[dict]:
    """The author's words for those he spoke to (lw/talk.py), and the thoughts of the people around him (lw/circle.py), in
    order: each was one call to the author."""
    out = []
    for e in sorted(events, key=lambda e: e["seq"]):
        if e["kind"] in ("replied", "no_reply", "circle_thought", "words_weighed"):
            d = _data(e)
            if d.get("to") == gus:
                out.append({"t": e["t"], "by": e["actor"], "kind": e["kind"], "data": d})
    return out


# ---------------------------------------------------------------- the replay

class ReplayMind:
    """Hands back the day's logged choices in order, and keeps what the mind was shown each time."""

    model = "replay"

    def __init__(self, choices: list[dict], end: int | None = None):
        self.left, self.seen, self.end, self.over = list(choices), [], end, False

    def decide(self, standing: str, request: dict) -> dict:
        if not self.left and self.end is not None and request["t"] >= self.end:
            self.over = True                         # a choice on the stroke of midnight is the next day's: this day is all played
            raise Diverged("the day is over")
        if not self.left:
            raise Diverged(f"at {fmt(request['t'])} the replay was asked for a choice the day did not make")
        c = self.left.pop(0)
        if c["t"] != request["t"]:
            raise Diverged(f"the replay was asked for a choice at {fmt(request['t'])}; the day made it at {fmt(c['t'])}")
        self.seen.append(request)
        d = c["data"]
        out = {"thought": d.get("thought", ""), "intents": d.get("intents", []), "model": d.get("model"),
               "usage": d.get("usage", {}), "cost_usd": d.get("cost_usd", 0.0)}
        for k in ("stop_reason", "unreadable", "call"):     # `call`: what a live call settled (lw/live.py, job 60)
            if d.get(k):
                out[k] = d[k]
        out["replayed"] = True
        return out


class ReplayAuthor:
    """Hands back the words the author wrote that day, in order."""

    model = "replay"

    def __init__(self, replies: list[dict]):
        self.left = list(replies)
        self.weighs = any(r["kind"] == "words_weighed" for r in self.left)    # a day played before words were weighed has none

    def weigh(self, req: dict) -> dict:
        """How his words landed that day (lw/words.py), handed back."""
        if not self.left:
            raise Diverged(f"at {fmt(req['t'])} the replay was asked how his words landed; the day does not hold it")
        r = self.left.pop(0)
        d = r["data"]
        if r["kind"] != "words_weighed" or r["t"] != req["t"] or d.get("for") != req["for"]:
            raise Diverged(f"the replay was asked how his words landed at {fmt(req['t'])}; the day has a {r['kind']} at {fmt(r['t'])}")
        return {"lands": d.get("lands"), "why": d.get("why", ""), "model": d.get("by"), "usage": d.get("usage", {}),
                "cost_usd": d.get("cost_usd", 0.0)}

    def write(self, req: dict) -> dict:
        if not self.left:
            raise Diverged(f"at {fmt(req['t'])} the replay was asked for words the day did not hold")
        r = self.left.pop(0)
        if r["kind"] in ("circle_thought", "words_weighed") or r["t"] != req["t"] or r["by"] != req["listener"]:
            raise Diverged(f"the replay was asked for {req['listener']}'s words at {fmt(req['t'])}; "
                           f"the day has {r['by']}'s at {fmt(r['t'])}")
        d = r["data"]
        out = {"model": d.get("by"), "usage": d.get("usage"), "cost_usd": d.get("cost_usd", 0.0)}
        if r["kind"] == "replied":
            out["reply"] = d["words"]
            for k in ("true_now", "gives", "genuine_told"):   # what they told and gave him (lw/people.py, lw/finds.py): as written
                if d.get(k):
                    out[k] = d[k]
        else:
            out["reply"], out["unreadable"] = None, d.get("unreadable", "")
        return out


    def think(self, req: dict) -> dict:
        """The day's own thought of someone around him, handed back."""
        if not self.left:
            raise Diverged(f"at {fmt(req['t'])} the replay was asked for a thought the day did not hold")
        r = self.left.pop(0)
        if r["kind"] != "circle_thought" or r["t"] != req["t"] or r["by"] != req["person"]:
            raise Diverged(f"the replay was asked for {req['person']}'s thought at {fmt(req['t'])}; the day has {r['by']}'s "
                           f"{'thought' if r['kind'] == 'circle_thought' else 'words'} at {fmt(r['t'])}")
        d = r["data"]
        return {**d.get("raw", {}), "model": d.get("by"), "usage": d.get("usage", {}), "cost_usd": d.get("cost_usd", 0.0),
                **({"unreadable": d["unreadable"]} if d.get("unreadable") else {})}


def replay(eng, end: int, events: list[dict], gus: str = GUS) -> dict:
    """Run the world to `end` with the day's own choices and words handed back. Returns what his mind was shown at
    each choice (`seen`), and why the replay stopped, if it did."""
    from .mind import run_with_mind
    rm, ra = ReplayMind(logged_choices(events, gus), end), ReplayAuthor(logged_replies(events, gus))
    run = run_with_mind(eng, end, rm, "REPLAY", author=ra)
    stopped = None if rm.over else run["stopped"]
    if not stopped:                              # the note of his plan, written at the day's end, handed back too
        from . import aims
        for e in sorted(events, key=lambda e: e["seq"]):
            if e["kind"] == "aim" and e["actor"] == gus:
                d = dict(_data(e))
                aims.keep(eng, eng.agents[gus], d.pop("text", ""), e["t"], d)
        eng.flush()
    if not stopped and (rm.left or ra.left):
        stopped = f"the replay ended with {len(rm.left)} choices and {len(ra.left)} replies of the day unused"
    return {"seen": rm.seen, "stopped": stopped}


def differs(store, t0: int, t1: int, events: list[dict], payments: list[dict]) -> str | None:
    """None if the replayed world's events and payments from t0 to t1 are the day's history exactly; else the first
    difference, in words."""
    db = store.db
    got = [dict(zip(("seq", "t", "kind", "actor", "place", "data"), r)) for r in db.execute(
        "SELECT seq, t, kind, actor, place, data FROM event WHERE t >= ? AND t < ? ORDER BY seq", (t0, t1))]
    want = sorted(events, key=lambda e: e["seq"])
    same = lambda e: {k: v for k, v in e.items() if k != "seq"}      # noqa: E731  (in order, whatever their numbers: his note of
    for i, (g, w) in enumerate(zip(got, want)):                      # his plan is written after the stroke of midnight's events)
        if same(g) != same(w):
            return f"event {i + 1} of the day differs: the log has {w['kind']} at {fmt(w['t'])}, the replay {g['kind']} at {fmt(g['t'])}"
    if len(got) != len(want):
        return f"the day has {len(want)} events and the replay {len(got)}"
    cols = [c[1] for c in db.execute("PRAGMA table_info(ledger)")]
    paid = [dict(zip(cols, r)) for r in db.execute("SELECT * FROM ledger WHERE t >= ? AND t < ? ORDER BY rowid", (t0, t1))]
    if paid != payments:
        return f"the payments differ ({len(payments)} in the day, {len(paid)} in the replay)"
    return None


# ---------------------------------------------------------------- the moments, in words

WAY = "Home beyond the district via "


def _name(world, eng, ref) -> str:
    if isinstance(ref, str):
        if ref in world.premises:
            name = world.premises[ref].name
            return name[len(WAY):] + " (a way out of the district)" if name.startswith(WAY) else name
        if ref in eng.agents:
            return eng.agents[ref].name
    return str(ref)


def _way(world, ref) -> str:
    name = world.premises[ref].name if isinstance(ref, str) and ref in world.premises else str(ref)
    return name[len(WAY):] if name.startswith(WAY) else name


def did_in_words(world, eng, intents: list[dict]) -> str:
    """What he set out to do, in plain words, with names for the ids."""
    out = []
    for i in intents:
        do, n = i.get("do"), (lambda k: _name(world, eng, i.get(k)))
        until = (lambda k="until": fmt(int(i[k]))[-5:] if isinstance(i.get(k), (int, float)) else str(i.get(k, ""))[-5:])
        if do == "talk":
            out.append(f'talk to {n("to")}: "{i.get("say", "")}"')
        elif do == "move":
            out.append(f"go to {n('to')}")
        elif do == "eat":
            out.append(f"eat at {n('at')}")
        elif do == "drink":
            out.append(f"drink at {n('at')} for {i.get('minutes', '?')} minutes")
        elif do in ("work", "sleep"):
            out.append(f"{do} until {until()}")
        elif do == "idle":
            out.append(f"wait until {until()}" + (f" ({i['why']})" if i.get("why") else ""))
        elif do == "seek_work":
            out.append(f"look for work at {n('at')}")
        elif do == "ask_for_work":
            out.append(f'ask {n("to")} for work: "{i.get("say", "")}"')
        elif do == "take_bed":
            out.append(f"take a bed at {n('at')}")
        elif do == "attend":
            out.append(f"{i.get('what', 'attend')} at {n('at')} until {until()}")
        elif do == "go_beyond":
            out.append(f"leave the district by {_way(world, i.get('by'))} until {until()}"
                       + (" by tram or bus" if str(i.get("travel", "")).lower() in ("fare", "ride", "tram", "bus", "tube", "train") else "")
                       + (f" ({i['what']})" if i.get("what") else ""))
        elif do == "buy":
            out.append(f"buy a {i.get('what', '?')} at {n('at')}")
        elif do == "arrange":
            out.append(f"arrange to meet {n('with')} at {n('at')} at {until('when')}")
        else:
            out.append(json.dumps(i, ensure_ascii=False))
    return "; ".join(out)


def situation(seen: dict) -> str:
    """A line on where he stood at a moment, from what he was shown."""
    you = seen.get("you", {})
    bits = [f"purse {you.get('purse', '?')}", f"bed: {you.get('bed') or 'yes'}", f"{you.get('hunger', '')}",
            f"{you.get('tiredness', '')}"]
    if you.get("job"):
        bits.append(f"job: {you['job']}")
    return ", ".join(b for b in bits if b and not b.endswith(": "))


def moments(world, eng, events: list[dict], seen: list[dict] | None, gus: str = GUS) -> list[dict]:
    """The day's choices, numbered from 1, each with when, where, what he thought and what he set out to do, and, if
    the replay was exact, what he was shown."""
    out = []
    for n, c in enumerate(logged_choices(events, gus), 1):
        d = c["data"]
        m = {"n": n, "t": c["t"], "clock": fmt(c["t"]), "where": _name(world, eng, c["place"]),
             "thought": d.get("thought", ""), "did": did_in_words(world, eng, d.get("intents", [])),
             "choice": {"thought": d.get("thought", ""), "intents": d.get("intents", [])}, "model": d.get("model")}
        if seen is not None:
            m["seen"] = seen[n - 1]
            m["situation"] = situation(seen[n - 1])
        out.append(m)
    return out


def moments_in_words(day: int, ms: list[dict], exact: bool, why: str | None) -> str:
    """The numbered list a chat uses to tie what Gus says to the moment he means."""
    lines = [f"# Day {day}: his choices, numbered", ""]
    lines += (["Each can be asked again of his mind as it is now: the replay matched the day's log exactly.", ""] if exact
              else [f"**Not exact:** {why}. These are read from the log; they cannot be asked again.", ""])
    for m in ms:
        lines.append(f"**M{m['n']}** · {m['clock'][4:]} · {m['where']}" + (f" · {m['situation']}" if m.get("situation") else ""))
        lines.append(f"- thinking: {m['thought']}")
        lines.append(f"- set out to: {m['did']}")
        lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- a line for the mind

YEAR = re.compile(r"(?<!\d)1[89]\d\d(?!\d)")
MONEY = re.compile(r"(?<![\w])(?:\d+\s?(?:s|d|/-)\b|£\s?\d|\d+\s?(?:shillings?|pence|guineas?|bob)\b)", re.I)


def problems_with(line: str, mind_text: str, world, eng) -> list[str]:
    """Why a line may not go into mind.md as it stands (standing rule 4): it names a person or place of the world, a
    year of the century or a price, none of which the mind may be told. A name or year already in mind.md is his own."""
    found = []
    names = set()
    for p in world.premises.values():
        names.add(p.name)
        if "," in p.name:
            names.add(p.name.split(",")[0])
    names |= {a.name for a in eng.agents.values() if a.name and " " in a.name}
    for name in sorted(names):
        if len(name) < 5 or name in mind_text:
            continue
        if re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", line):
            found.append(f"it names {name!r}, a {'place' if any(p.name.startswith(name) for p in world.premises.values()) else 'person'} of the world")
    for y in YEAR.findall(line):
        if y not in mind_text:
            found.append(f"it names the year {y}")
    for m in MONEY.findall(line):
        found.append(f"it names a price ({m.strip()})")
    return found


def sections(mind_text: str) -> list[str]:
    return [ln[3:].strip() for ln in mind_text.splitlines() if ln.startswith("## ")]


def insert_line(mind_text: str, section: str, line: str) -> str:
    """mind.md with `line` added as the last bullet of the section headed `## section`."""
    lines = mind_text.splitlines()
    heads = [i for i, ln in enumerate(lines) if ln.startswith("## ") and ln[3:].strip() == section]
    if not heads:
        raise KeyError(f"mind.md has no section '{section}'; its sections are: {', '.join(sections(mind_text))}")
    if line.strip() in mind_text:
        raise ValueError("that line is already in mind.md")
    i = heads[0] + 1
    end = next((j for j in range(i, len(lines)) if lines[j].startswith("## ")), len(lines))
    bullets = [j for j in range(i, end) if lines[j].startswith("- ")]
    last = bullets[-1] if bullets else max((j for j in range(i, end) if lines[j].strip()), default=heads[0])
    while bullets and last + 1 < end and lines[last + 1].startswith("  "):     # a bullet that runs on
        last += 1
    new = [f"- {line.strip()}"]
    if not bullets and last > heads[0]:
        new = [""] + new                           # after a paragraph, a blank line so the bullet stands alone
    lines[last + 1:last + 1] = new
    return "\n".join(lines) + ("\n" if mind_text.endswith("\n") else "")


def replace_line(mind_text: str, old: str, line: str) -> str:
    """mind.md with the bullet `- old` reworded to `- line`, where it stands."""
    lines = mind_text.splitlines()
    want = f"- {old.strip()}"
    if lines.count(want) != 1:
        raise KeyError("the line to be reworded is not in mind.md as a bullet, word for word")
    if line.strip() in mind_text:
        raise ValueError("that line is already in mind.md")
    lines[lines.index(want)] = f"- {line.strip()}"
    return "\n".join(lines) + ("\n" if mind_text.endswith("\n") else "")


def strike_line(mind_text: str, line: str) -> str:
    want = f"- {line.strip()}"
    lines = mind_text.splitlines()
    if want not in lines:
        raise KeyError("that line is not in mind.md as it was put in")
    lines.remove(want)
    return "\n".join(lines) + ("\n" if mind_text.endswith("\n") else "")


NOTES_HEAD = "## From his feedback on his days"
NOTES_INTRO = ("Lines put into `mind.md` from what Gus said about 1927 Gus's days (the feedback loop: "
               "`docs/feedback_loop.md` in the public repo). His words are in `feedback/feedback.md`, here in this repo; "
               "each line went in on his yes to its exact words.")
NOTES_TABLE = "| | Line of `mind.md` | Section | From | Standing | His yes |\n|---|---|---|---|---|---|"


def notes_with_row(notes_text: str, row: str) -> str:
    """mind-notes.md with a row added to the table of lines from his feedback (made on first use)."""
    if NOTES_HEAD not in notes_text:
        anchor = "## Kept out of the mind"
        block = f"{NOTES_HEAD}\n\n{NOTES_INTRO}\n\n{NOTES_TABLE}\n{row}\n\n"
        if anchor in notes_text:
            return notes_text.replace(anchor, block + anchor, 1)
        return notes_text.rstrip("\n") + "\n\n" + block
    head = notes_text.index(NOTES_HEAD)
    nxt = notes_text.find("\n## ", head + len(NOTES_HEAD))
    end = nxt if nxt >= 0 else len(notes_text.rstrip("\n"))
    return notes_text[:end].rstrip("\n") + "\n" + row + "\n" + notes_text[end:]


# ---------------------------------------------------------------- the judge

JUDGE_BRIEF = (
    "You check a simulation of a real man, Gus, living in London in 1927. An AI plays him. Gus himself read what it "
    "did at one moment and said whether that was him. The same moment has now been put to the AI again, and you say "
    "whether its new choice goes the way Gus said he would go.\n"
    "You are given: the moment (where he was, what he had, who was there); the first choice (what he was thinking and "
    "what he set out to do); Gus's verdict on it ('me', 'partly' or 'not me') in his own words, with what he would "
    "have done instead if he said; and the new choice.\n"
    "If Gus said 'me', the new choice goes his way if it is the same in spirit as the first: the same kind of move for "
    "the same kind of reason. Different words do not matter. If Gus said 'not me' or 'partly', it goes his way if it "
    "does what his words point to and avoids what he objected to. Judge the spirit, not the wording, and judge only "
    "against what Gus said: not against what you think a sensible man would do.\n"
    "Answer with JSON only: {\"result\": \"his way\" | \"partly\" | \"not his way\", \"why\": \"one short sentence\"}."
)


def judge_input(case: dict, moment: dict, new: dict, new_did: str) -> dict:
    seen = moment.get("seen", {})
    here = seen.get("here", {})
    return {
        "moment": {"when": moment["clock"], "where": here.get("name", moment["where"]),
                   "he had": moment.get("situation", ""),
                   "people there": [p.get("name") or p.get("seems") for p in seen.get("people_here", [])][:8],
                   "lately": seen.get("you", {}).get("lately", [])[-4:]},
        "first choice": {"thinking": moment["thought"], "set out to": moment["did"]},
        "gus said": {"verdict": case["verdict"], "his words": case["words"],
                     **({"instead": case["instead"]} if case.get("instead") else {})},
        "new choice": {"thinking": new.get("thought", ""), "set out to": new_did},
    }


class StandInJudge:
    """For tests and dry runs: no key, no cost. The same first kind of step counts as the same in spirit."""

    model = "stand-in"

    def judge(self, given: dict, first_intents: list[dict], new_intents: list[dict]) -> dict:
        same = bool(first_intents and new_intents and first_intents[0].get("do") == new_intents[0].get("do"))
        verdict = given["gus said"]["verdict"]
        result = ("his way" if same else "partly") if verdict == "me" else ("not his way" if same else "his way")
        return {"result": result, "why": "stand-in: compared the first step only", "usage": {}, "cost_usd": 0.0}


class ClaudeJudge:
    """The Claude API as judge, with its brief cached."""

    def __init__(self, model: str, prices: dict, key: str | None = None, max_tokens: int = 2000):
        from .mind import KEY_ENV
        self.model, self.prices, self.max_tokens = model, prices, max_tokens
        self.key = key or os.environ.get(KEY_ENV)
        if not self.key:
            raise MindUnavailable(f"no key: {KEY_ENV} is set only in Gus's Living Worlds cloud environment")

    def judge(self, given: dict, first_intents: list[dict], new_intents: list[dict]) -> dict:
        from .mind import API, cost
        body = {"model": self.model, "max_tokens": self.max_tokens,
                "system": [{"type": "text", "text": JUDGE_BRIEF, "cache_control": {"type": "ephemeral"}}],
                "messages": [{"role": "user", "content": json.dumps(given, ensure_ascii=False)}]}
        r = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
            "x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=120) as f:
                resp = json.load(f)
        except urllib.error.HTTPError as e:
            raise MindUnavailable(f"the API refused the judge's call ({e.code}): {e.read()[:300]!r}") from None
        except urllib.error.URLError as e:
            raise MindUnavailable(f"the API could not be reached: {e.reason}") from None
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
        u = resp.get("usage", {})
        usage = {"in": u.get("input_tokens", 0), "out": u.get("output_tokens", 0),
                 "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
        try:
            s, e = text.find("{"), text.rfind("}")
            out = json.loads(text[s:e + 1])
            result = str(out["result"]).strip().lower()
            if result not in RESULTS:
                raise ValueError(result)
            return {"result": result, "why": str(out.get("why", ""))[:300], "usage": usage, "cost_usd": cost(usage, self.prices)}
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            return {"result": None, "why": f"the judge's answer could not be read: {text[:200]}", "usage": usage,
                    "cost_usd": cost(usage, self.prices)}


def score(results: list[str | None]) -> dict:
    """How many went his way, partly, or not; and the share, with partly as half."""
    counted = [r for r in results if r in RESULTS]
    tally = {k: sum(1 for r in counted if r == k) for k in RESULTS}
    share = round(100 * sum(RESULTS[r] for r in counted) / len(counted)) if counted else None
    return {**tally, "unread": len(results) - len(counted), "share": share}


def as_first_run(verdict: str) -> str:
    """Gus's own mark, as a result: what the day itself scored on that case."""
    return {"me": "his way", "partly": "partly", "not me": "not his way"}[verdict]
