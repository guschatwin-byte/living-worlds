"""A plain account of 1927 Gus's day, written from the log and from nothing else (standing rule 3).

Every line is something the log holds: where he went, what he paid, what he was thinking (his mind's own words,
logged as `mind_choice`), what he said, and what was said to him. It is what a night's run leaves behind for checking,
and the material his diary (ledger job 11) is written from. By Gus's ruling of 13 December 2026, what he reads marks
what is genuine, not what is invented (lw/diary.py), so neither the words said to him nor a place's "(placeholder)"
is labelled here: anything his diary does not mark genuine is invented (standing rule 2).
"""
from __future__ import annotations

import json

from . import money
from .clock import fmt
from .record import NOTABLE, SEEN_IN_A_DAY, in_words

PLACEHOLDER = " (placeholder)"     # the pack's word on a place it invented to stand in for one not yet read


def events_of(store, gus_id: str, t0: int, t1: int):
    """His own events between t0 and t1, and what was said to him, in the order they happened."""
    rows = store.db.execute(
        "SELECT t, kind, actor, place, data FROM event WHERE t >= ? AND t < ? AND (actor = ? OR "
        "(kind IN ('replied', 'no_reply', 'no_words', 'said') AND data LIKE ?)) ORDER BY seq",
        (t0, t1, gus_id, f'%"to": "{gus_id}"%'))
    for t, kind, actor, place, data in rows:
        yield t, kind, actor, place, json.loads(data)


def what_they_do(world, b) -> str:
    """What a person does, as the world has it (ledger job 20; Gus, 12 December: "It should say what the job is of the
    person he's talking to"): their work and where, a visitor's occasion, or not in work. Genuine where the person is
    (their trade and address are the source's); the simulation's otherwise, and left unmarked (standing rule 2)."""
    if b.job:
        job = b.job.replace("_", " ")
        where = world.premises[b.employer].name.removesuffix(PLACEHOLDER) if b.employer in world.premises else ""
        return f"{job} at {where}" if where else job
    if b.visit:
        return "a visitor" + (f", {b.visit['what']}" if b.visit.get("what") else "")
    return "not in work"


def line(world, eng, t: int, kind: str, actor: str, place: str | None, d: dict, for_him: bool = False) -> str | None:
    """One event in plain words, or None for one that says nothing on its own (setting off on a walk). `for_him`
    is for his own mind writing his diary: it leaves out what only Gus is told (that no words are written for a real
    public figure, rule 2); place names are as his mind was shown them, without the pack's "(placeholder)" (job 25)."""
    where = world.premises[place].name if place in world.premises else ""
    if where.endswith(PLACEHOLDER):          # Gus's ruling of 13 December: the invented goes unlabelled; his mind never saw it (job 25)
        where = where[:-len(PLACEHOLDER)]
    if place in world.premises and world.premises[place].type in ("gateway", "beyond"):
        from .brainslot import _way_name
        where = _way_name(where)
    at = f", {where}" if where else ""
    who = eng.agents[actor].name if actor in eng.agents else actor
    if kind == "mind_choice":
        return f"{fmt(t)}  (thinking) {d.get('thought', '')}"
    if not for_him and kind in ("replied", "no_reply", "no_words") and actor in eng.agents:
        who = f"{who} ({what_they_do(world, eng.agents[actor])})"      # Gus: "say what the job is" (job 20)
    if kind == "aim":
        return (f"{fmt(t)}  (your note of your plan, as you have just written it) {d.get('text', '')}" if for_him else
                f"{fmt(t)}  (the note he keeps of his plan, brought up to date) {d.get('text', '')}")
    if kind == "said" and d.get("unasked"):           # someone came up to him (lw/circle.py)
        b = eng.agents[actor]
        return f"{fmt(t)}  {b.name}" + ("" if for_him else f" ({what_they_do(world, b)})") + f" comes up to him and says: \"{d['words']}\""
    if kind == "said":
        b = eng.agents[d["to"]]
        return f"{fmt(t)}  he says to {b.name}" + ("" if for_him else f" ({what_they_do(world, b)})") + f": \"{d['words']}\""
    if kind == "replied":
        return f"{fmt(t)}  {who} answers: \"{d['words']}\""
    if kind == "no_reply":
        return f"{fmt(t)}  {who} gives no answer that could be read"
    if kind == "no_words":
        return f"{fmt(t)}  {who} answers" + ("" if for_him else ", but no words are written for them (standing rule 2)")
    if kind == "arrive":
        return f"{fmt(t)}  at {where}"
    if kind == "depart":
        return None
    if kind == "meal":
        return f"{fmt(t)}  ate, {money.fmt(d.get('price', 0))}{at}"
    if kind == "sleep":
        return f"{fmt(t)}  to bed{at}"
    if kind == "refused":
        return (f"{fmt(t)}  could not {str(d.get('intent', 'do that')).replace('_', ' ')}"
                + (f" ({d['why']})" if d.get("why") else "") + at)
    if kind == "found":                                       # a true thing he was told (lw/finds.py, job 76)
        return f"{fmt(t)}  {d.get('by')} told him of {d.get('title')}: {d.get('true')}"
    if kind == "was_given":                                   # what someone told or gave him (lw/people.py, job 72)
        bits = []
        if d.get("name"):
            bits.append(f"named {d['name']['name']} ({d['name']['is']}) as someone to see")
        if d.get("place"):
            bits.append(f"sent him to {d['place']['name'].removesuffix(PLACEHOLDER)}")
        f = d.get("favour")
        if f:
            what = "put in a word for him" + (f" with {f['with']}" if f.get("with") else "") if f["what"] == "a_word" else "gave him a cup of tea and a bite"
            bits.append(what if f.get("granted") else ("would not, in the end, " + ("put in a word" if f["what"] == "a_word" else "spare him a bite")))
        for text in d.get("true", ()):
            bits.append(f"told him: {text}")
        return f"{fmt(t)}  {d.get('by')} " + "; ".join(bits) if bits else None
    if kind == "turned_down":
        return f"{fmt(t)}  {d.get('with')} would not meet ({d.get('why')})"
    if kind in NOTABLE or kind in SEEN_IN_A_DAY:
        return f"{fmt(t)}  {in_words({'kind': kind, 'data': d})}{at}"
    return f"{fmt(t)}  {kind.replace('_', ' ')}{at}"


def lines_of(store, world, eng, gus, t0: int, t1: int) -> list[str]:
    out = []
    for t, kind, actor, place, d in events_of(store, gus.id, t0, t1):
        text = line(world, eng, t, kind, actor, place, d)
        if text:
            out.append(text)
    return out


def write_account(store, world, eng, gus, t0: int, t1: int, path: str, run: dict | None = None) -> None:
    """Write the account of his day from t0 to t1 to `path`, with what the minds cost if a run is given."""
    lines = lines_of(store, world, eng, gus, t0, t1)
    lines.append(f"\nEnds with {money.fmt(eng.balance(gus.id))} in his purse.")
    if run:
        lines.append(f"Mind and author calls: {run['calls']}; cost ${run['cost_usd']:.4f}; tokens {run['usage']}."
                     + (f"\nSTOPPED: {run['stopped']}" if run.get("stopped") else ""))
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
