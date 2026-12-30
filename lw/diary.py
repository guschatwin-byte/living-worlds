"""His diary (ledger job 11; Gus, 6 December 2026: "I read his day as a diary the next morning").

At the end of each day his own mind writes his diary: the same model as decides for him, given `mind.md` whole as
always (Gus, 8 December) and, below it, his day as he lived it, from the log and from nothing else (standing rule 3):
where he went, what he paid, what he was thinking at the time, what he said and what was said to him. It is told to
add no happening, person, place, price or words that are not there; how he felt about it is his.

It is written to Gus (Gus, 8 December 2026: he knows Gus reads his diary; 20 December 2026, 20:09: "it reads like he
is just some guy in 1927 that has no job. He should have more purpose, be more surprised and curious about what its
like and be more exciting to share with me in the present day what he's experiencing and trying to strategise how he
maximises his life in that time"). Until 20 December the ask said "for nobody but yourself", which was the builder's
mistake (trap 81). So the ask now has him tell Gus what it is like set against home, where his plan stands
(lw/aims.py) and what is next; what happened is still only what the list holds.

The file Gus reads, `day-NN-diary.md`, is the story and nothing else (Gus, 13 December 2026: "all i see is
actionable or helps tell the story ... Dont over explain or show me checks and balances"): the date, his entry, and
under it each genuine place he was at and real person he dealt with that day, marked with what says so (his ruling of
13 December: "mention when something is genuine - this is more interesting"). Anything unmarked is the simulation's
(standing rule 2). What the entry rests on is the builder's, in a file beside it, `day-NN-diary-basis.md`:
1. What it rests on: the day from the log, a line marked where a genuine place or person is in it.
2. A check: any name of a person or place in the entry that is not in his days so far is listed. None should be.
3. Whether the entry was cut off.

A diary is written once and never again (like the words of those he talks to): a file already there is refused. It
names no model, so the two diaries of the blind test (job 14) can be read without knowing which is which.
"""
from __future__ import annotations

import os
import re
import urllib.error
import urllib.request
import json

from .account import events_of, line, what_they_do
from .clock import fmt

ASK = ("It is the end of {date}. Before you sleep you write your diary. It is your line home: Gus, back in your own "
       "time, reads every entry, so write it to him, the way you would tell him about your day if you could ring him.\n"
       "Below is your day as you lived it, in order: where you went, what you paid, what was going through your mind at "
       "the time, what you said and what was said to you, and last the note you keep of your plan, if you have one. "
       "Write today's entry in your own voice.\n"
       "You are a man out of your own time, living this. So tell him:\n"
       "- what it is actually like here: what struck you, surprised you or made you laugh today, set against the life "
       "you know at home (a price, a job, a habit, the way people talk, what is not here yet). Only things that are in "
       "the list below, seen with your eyes;\n"
       "- where you stand: how today moved your plan to make the most of this time on, or did not, and what you are "
       "working towards;\n"
       "- what is next.\n"
       "For everything that happened, keep to what is in the list: add no happening, person, place, price or words "
       "that are not there, and do not say what anyone else was thinking. What you feel, what you make of it and how it "
       "compares with home are yours. Do not walk through every errand: pick what matters and tell it. Write the entry "
       "and nothing else.\n\n")


def _source_title(world, source_id: str) -> str:
    row = world.store.db.execute("SELECT title FROM source WHERE id = ?", (source_id,)).fetchone() if world.store else None
    return row[0] if row else source_id


def _const_source(world, key: str) -> str:
    row = world.store.db.execute("SELECT source_id FROM const WHERE key = ?", (key,)).fetchone() if world.store else None
    return row[0] if row else key


GENUINE = "\u2726"      # the mark Gus reads beside what is genuine (a four-pointed star)
SPOKE = "Who he spoke to:"   # the list under his entry of each person he spoke to and what they do (job 20)


def genuine_place(world, pid: str) -> str | None:
    """What says a place is genuine, or None for an invented place or a way off the map."""
    p = world.premises[pid]
    if p.type in ("gateway", "beyond") or p.grade == "synthetic" or p.source == "placeholder":
        return None
    if p.grade in ("unverified", "lore"):
        return "genuine place, not yet checked against a source"
    return f"genuine place: {_source_title(world, p.source)}"


def genuine_person(world, b) -> str | None:
    """What says a person's name, trade and address are genuine, or None for an invented person."""
    if b.named_in:
        return f"genuine name, trade and address: {_source_title(world, b.named_in)}"
    return None


def _genuine_in(world, eng, kind: str, actor: str, place, d: dict) -> list[tuple[str, str]]:
    """The genuine places and people in one event of his: (name, what says so)."""
    found = []
    if kind == "said" and d.get("to") in eng.agents:
        b = eng.agents[actor if d.get("unasked") else d["to"]]
        found.append((b.name, genuine_person(world, b)))
    elif kind in ("replied", "no_reply", "no_words") and actor in eng.agents:
        b = eng.agents[actor]
        found.append((b.name, genuine_person(world, b)))
    elif kind == "arrive" and place in world.premises:
        found.append((world.premises[place].name, genuine_place(world, place)))
    elif kind == "found":                                   # a true thing he was told, with what says so (lw/finds.py)
        found.append((d.get("title", "A true thing he was told"), "genuine: " + _source_title(world, d.get("source", ""))))
    elif kind == "bought_paper" and d.get("printed"):       # the day's real news and football (lw/spine.py)
        found.append(("The news and the football in his paper", "genuine news: " + "; ".join(
            sorted({_source_title(world, _const_source(world, k)) for k in d.get("from", ())}))))
    return [(name, why) for name, why in found if why]


def spoke_with(store, world, eng, gus, t0: int, t1: int) -> list[tuple[str, str, bool]]:
    """Everyone he spoke to or who answered him between t0 and t1, once each, in the order he met them: their name,
    what they do (lw/account.py what_they_do) and whether they are genuine (ledger job 20)."""
    out, seen = [], set()
    for _t, kind, actor, _place, d in events_of(store, gus.id, t0, t1):
        pid = d.get("to") if kind == "said" and not d.get("unasked") else actor if kind in ("said", "replied", "no_reply", "no_words") else None
        if pid in eng.agents and pid not in seen and pid != gus.id:
            seen.add(pid)
            b = eng.agents[pid]
            out.append((b.name, what_they_do(world, b), bool(b.named_in)))
    return out


def marked(store, world, eng, gus, t0: int, t1: int) -> list[str]:
    """The day from the log, a line marked where a genuine place or person is in it."""
    out = []
    for t, kind, actor, place, d in events_of(store, gus.id, t0, t1):
        text = line(world, eng, t, kind, actor, place, d)
        if not text:
            continue
        marks = [why for _, why in _genuine_in(world, eng, kind, actor, place, d)]
        out.append(text + (f"  {GENUINE} {'; '.join(marks)}" if marks else ""))
    return out


def plain_why(why: str) -> str:
    """What says a thing is genuine, as Gus reads it under the entry: the source by its first words only (the
    builder's file has it whole)."""
    if why.startswith("genuine place, not yet checked"):
        return "a real place (not yet checked)"
    short = lambda title: "the " + title.split(", ")[0] if title.startswith("Post Office") else title.split(", ")[0]
    if why.startswith("genuine place: "):
        return "a real place, named in " + short(why[len("genuine place: "):])
    if why.startswith("genuine news: "):
        return "what the papers really carried that day"
    if why.startswith("genuine name, trade and address: "):
        return "a real person, named in " + short(why[len("genuine name, trade and address: "):])
    return why


def basis_of(path: str) -> str:
    """The builder's file beside a diary: what it rests on and its check."""
    return path[:-3] + "-basis.md" if path.endswith(".md") else path + "-basis"


def genuine_pairs(store, world, eng, gus, t0: int, t1: int) -> list[tuple[str, str]]:
    """Each genuine place he was at and each real person he dealt with between t0 and t1, once each, in order:
    (name, what says so)."""
    seen = {}
    for t, kind, actor, place, d in events_of(store, gus.id, t0, t1):
        for name, why in _genuine_in(world, eng, kind, actor, place, d):
            seen.setdefault(name, why)
    return list(seen.items())


def genuine_today(store, world, eng, gus, t0: int, t1: int) -> list[str]:
    """The same, as the builder's list: "✦ name: what says so"."""
    return [f"{GENUINE} {name}: {why}" for name, why in genuine_pairs(store, world, eng, gus, t0, t1)]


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
        for key in ("thought", "words", "text"):      # what he thought, said, was told and noted: he knows those names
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

    def ask(self, standing: str, content: str) -> dict:
        """The note of his plan, for tests and dry runs: one plain line, the same every time."""
        return {"entry": "WHERE THINGS STAND: nothing open yet.\nWHO: nobody yet.\nNEXT: ask for work.",
                "usage": {}, "cost_usd": 0.0}


class ClaudeDiarist:
    """His own mind, writing: the Claude API with mind.md cached, as for his choices."""

    def __init__(self, model: str, prices: dict, key: str | None = None, max_tokens: int = 6000):
        from .mind import KEY_ENV, MindUnavailable
        self.model, self.prices, self.max_tokens = model, prices, max_tokens
        self.key = key or os.environ.get(KEY_ENV)
        if not self.key:
            raise MindUnavailable(f"no key: {KEY_ENV} is set only in Gus's Living Worlds cloud environment")

    def write(self, standing: str, date: str, lived: list[str]) -> dict:
        return self.ask(standing, ASK.format(date=date) + "\n".join(lived))

    def ask(self, standing: str, content: str) -> dict:
        """One piece of his own writing (his diary, the note of his plan): mind.md cached, then what is asked."""
        from .mind import API, MindUnavailable, cost
        body = {"model": self.model, "max_tokens": self.max_tokens,
                "system": [{"type": "text", "text": standing, "cache_control": {"type": "ephemeral"}}],
                "messages": [{"role": "user", "content": content}]}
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


def long_date(date: str) -> str:
    """"Sun 2 Jan 1927" -> "Sunday 2 January 1927"."""
    from datetime import datetime
    try:
        return datetime.strptime(date, "%a %d %b %Y").strftime("%A %-d %B %Y")
    except ValueError:
        return date


def write_diary(store, world, eng, gus, t0: int, t1: int, path: str, diarist, standing: str) -> dict:
    """Write his diary for t0 to t1 to `path`, and what it rests on beside it, once. Returns what the call cost."""
    basis = basis_of(path)
    for p in (path, basis):
        if os.path.exists(p):
            raise FileExistsError(f"{p} is already written; a diary is never written again")
    date = fmt(t1 - 1)[:-6]
    lived = as_lived(store, world, eng, gus, t0, t1)
    got = diarist.write(standing, date, lived)
    entry = got["entry"]
    stray = names_not_his(world, eng, gus, store, entry, t1)
    pairs = genuine_pairs(store, world, eng, gus, t0, t1)
    genuine = [f"{GENUINE} {name}: {why}" for name, why in pairs]
    spoke = spoke_with(store, world, eng, gus, t0, t1)
    parts = [f"# {long_date(date)}", "", entry.strip()]
    if pairs or spoke:
        parts += ["", "---", ""]
        parts += [f"{GENUINE} {name}: {plain_why(why)}  " for name, why in pairs]
    if spoke:
        parts += ["", SPOKE, ""]
        parts += [f"- {GENUINE + ' ' if real else ''}{name}: {does}" for name, does, real in spoke]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts).rstrip() + "\n")
    rest = [f"# What his diary of {date} rests on", "",
            f"For the builder, not for Gus: his diary is `{os.path.basename(path)}`.", ""]
    if got.get("unfinished"):
        rest += [f"The entry was not finished ({got['unfinished']}).", ""]
    rest += ["## What was genuine", ""]
    rest += ([f"- {x}" for x in genuine] or ["None of the places he was at or the people he dealt with is marked genuine."])
    rest += ["", "## What it rests on", "",
             "Each line is from the log. Prices are the pack's, each with its grade in the verification queue.", ""]
    rest += [f"- {x}" for x in marked(store, world, eng, gus, t0, t1)]
    rest += ["", "## The check", ""]
    rest += (["Every name of a person or place in the entry is in his days so far."] if not stray else
             ["Names in the entry that the log of his days does not hold (rule 3). He may have passed them (what he "
              "passes is not logged), a word may match a name by chance, or the entry has invented them:"]
             + [f"- {n}" for n in stray])
    with open(basis, "w", encoding="utf-8") as f:
        f.write("\n".join(rest) + "\n")
    return {"cost_usd": got["cost_usd"], "usage": got["usage"], "stray": stray, "basis": basis}
