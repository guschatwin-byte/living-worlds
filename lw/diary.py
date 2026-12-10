"""His diary (ledger job 11; Gus, 6 December 2026: "I read his day as a diary the next morning").

At the end of each day his own mind writes his diary: the same model as decides for him, given `mind.md` whole as
always (Gus, 8 December) and, below it, his day as he lived it, from the log and from nothing else (standing rule 3):
where he went, what he paid, what he was thinking at the time, what he said and what was said to him. It is told to
add no happening, person, place, price or words that are not there; how he felt about it is his.

The file Gus reads, `day-NN-diary.md`, has three parts, so that what is real and what is invented is marked:
1. The entry, in his voice. All of its writing is invented by his mind; the happenings in it are in the log.
2. What it rests on: the day from the log, each line marked. A place is real (with the source that names it), real
   but not yet checked, or invented; a person is real (their name, trade and address from a source, everything else
   invented) or invented; what anyone says to him is invented; his thoughts and his words are his mind's.
3. A check: any name of a person or place in the entry that is not in his days so far is listed. None should be.

A diary is written once and never again (like the words of those he talks to): a file already there is refused. It
names no model, so the two diaries of the blind test (job 14) can be read without knowing which is which.
"""
from __future__ import annotations

import os
import re
import urllib.error
import urllib.request
import json

from .account import events_of, line
from .clock import fmt

ASK = ("It is the end of {date}. Before you sleep you write your diary, for nobody but yourself.\n"
       "Below is your day as you lived it, in order: where you went, what you paid, what was going through your mind at "
       "the time, what you said and what was said to you. Write today's entry in your own voice. Keep to what is in "
       "the list: say what you felt about it and what you make of it, but add no happening, person, place, price or "
       "words that are not there, and do not say what anyone else was thinking. Write the entry and nothing else.\n\n")


def _source_title(world, source_id: str) -> str:
    row = world.store.db.execute("SELECT title FROM source WHERE id = ?", (source_id,)).fetchone() if world.store else None
    return row[0] if row else source_id


def place_mark(world, pid: str) -> str:
    p = world.premises[pid]
    if p.type in ("gateway", "beyond"):
        return "a way off the map: a device of the simulation"
    if p.grade == "synthetic" or p.source == "placeholder":
        return "invented place"
    if p.grade in ("unverified", "lore"):
        return "real place, not yet checked against a source"
    return f"real place: {_source_title(world, p.source)}"


def person_mark(world, b) -> str:
    if b.named_in:
        return f"real name, trade and address: {_source_title(world, b.named_in)}; all else about them invented"
    return "invented person"


def marked(store, world, eng, gus, t0: int, t1: int) -> list[str]:
    """The day from the log, each line with what it rests on."""
    out = []
    for t, kind, actor, place, d in events_of(store, gus.id, t0, t1):
        text = line(world, eng, t, kind, actor, place, d)
        if not text:
            continue
        marks = []
        if kind == "mind_choice":
            marks.append("his mind's")
        elif kind == "said":
            marks += ["his words, his mind's", person_mark(world, eng.agents[d["to"]])]
        elif kind in ("replied", "no_reply", "no_words"):
            marks.append(person_mark(world, eng.agents[actor]))
            if kind == "replied":
                marks.append("their words invented")
        elif kind == "arrive" and place in world.premises:
            marks.append(place_mark(world, place))
        out.append(text + (f"  [{'; '.join(marks)}]" if marks else ""))
    return out


def as_lived(store, world, eng, gus, t0: int, t1: int) -> list[str]:
    """The same day as he lived it, for his own mind: no marks, which are for Gus."""
    return [x for x in (line(world, eng, t, kind, actor, place, d, for_him=True)
                        for t, kind, actor, place, d in events_of(store, gus.id, t0, t1)) if x]


def names_not_his(world, eng, gus, store, entry: str, t1: int) -> list[str]:
    """Names of people and places that appear in the entry but in none of his days so far."""
    his, heard = set(), []
    for t, kind, actor, place, d in events_of(store, gus.id, -10 ** 9, t1):
        if place in world.premises:
            his.add(world.premises[place].name)
        for key in ("to",):
            if d.get(key) in eng.agents:
                his.add(eng.agents[d[key]].name)
        if actor in eng.agents:
            his.add(eng.agents[actor].name)
        for key in ("with", "whom", "by", "at"):
            if isinstance(d.get(key), str):
                his.add(d[key])
        for key in ("thought", "words"):              # what he thought, said and was told: he knows those names
            if isinstance(d.get(key), str):
                heard.append(d[key])
    heard_text = "\n".join(heard)
    found = []
    names = {p.name for p in world.premises.values()} | {a.name for a in eng.agents.values()}
    for name in sorted(names):
        if name in his or name in heard_text or (" " not in name and len(name) < 6):
            continue
        if re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", entry):
            found.append(name)
    return found


class StandInDiarist:
    """For tests and dry runs: no key, no cost. A plain entry from the first and last of the day."""

    def write(self, standing: str, date: str, lived: list[str]) -> dict:
        places = [x.split("  at ", 1)[1] for x in lived if "  at " in x]
        said = sum(1 for x in lived if "  he says to " in x)
        entry = (f"Today I was at {', '.join(dict.fromkeys(places)) or 'one place all day'}. "
                 f"I spoke to people {said} times.")
        return {"entry": entry, "usage": {}, "cost_usd": 0.0}


class ClaudeDiarist:
    """His own mind, writing: the Claude API with mind.md cached, as for his choices."""

    def __init__(self, model: str, prices: dict, key: str | None = None, max_tokens: int = 6000):
        from .mind import KEY_ENV, MindUnavailable
        self.model, self.prices, self.max_tokens = model, prices, max_tokens
        self.key = key or os.environ.get(KEY_ENV)
        if not self.key:
            raise MindUnavailable(f"no key: {KEY_ENV} is set only in Gus's Living Worlds cloud environment")

    def write(self, standing: str, date: str, lived: list[str]) -> dict:
        from .mind import API, MindUnavailable, cost
        body = {"model": self.model, "max_tokens": self.max_tokens,
                "system": [{"type": "text", "text": standing, "cache_control": {"type": "ephemeral"}}],
                "messages": [{"role": "user", "content": ASK.format(date=date) + "\n".join(lived)}]}
        r = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
            "x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=300) as f:
                resp = json.load(f)
        except urllib.error.HTTPError as e:
            raise MindUnavailable(f"the API refused the diary's call ({e.code}): {e.read()[:300]!r}") from None
        except urllib.error.URLError as e:
            raise MindUnavailable(f"the API could not be reached: {e.reason}") from None
        text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text").strip()
        u = resp.get("usage", {})
        usage = {"in": u.get("input_tokens", 0), "out": u.get("output_tokens", 0),
                 "cache_read": u.get("cache_read_input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0)}
        out = {"entry": text, "usage": usage, "cost_usd": cost(usage, self.prices)}
        if resp.get("stop_reason") != "end_turn" or not text:
            out["unfinished"] = f"stopped: {resp.get('stop_reason')}"
        return out


def diarist_for(world, model: str):
    if model == "stand-in":
        return StandInDiarist()
    from .mind import prices_for
    return ClaudeDiarist(model, prices_for(world, model), max_tokens=int(world.number("diary.reply_tokens")))


def write_diary(store, world, eng, gus, t0: int, t1: int, path: str, diarist, standing: str) -> dict:
    """Write his diary for t0 to t1 to `path`, once. Returns what the call cost."""
    if os.path.exists(path):
        raise FileExistsError(f"{path} is already written; a diary is never written again")
    date = fmt(t1 - 1)[:-6]
    lived = as_lived(store, world, eng, gus, t0, t1)
    got = diarist.write(standing, date, lived)
    entry = got["entry"]
    stray = names_not_his(world, eng, gus, store, entry, t1)
    parts = [f"# His diary: {date}", "",
             "*Written by his own mind at the end of the day, from the day's log. The writing is invented; every "
             "happening in it should be in the log, listed below with what each line rests on.*", ""]
    if got.get("unfinished"):
        parts += [f"*The entry was not finished ({got['unfinished']}).*", ""]
    parts += [entry, "", "## What it rests on", "",
              "Each line is from the log. Prices are the pack's, each with its grade in the verification queue.", ""]
    parts += [f"- {x}" for x in marked(store, world, eng, gus, t0, t1)]
    parts += ["", "## The check", ""]
    parts += (["Every name of a person or place in the entry is in his days so far."] if not stray else
              ["Names in the entry that the log of his days does not hold (rule 3). He may have passed them (what he "
               "passes is not logged), a word may match a name by chance, or the entry has invented them:"]
              + [f"- {n}" for n in stray])
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    return {"cost_usd": got["cost_usd"], "usage": got["usage"], "stray": stray}
