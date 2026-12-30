"""What the people he speaks to know and can give (ledger job 72).

Gus, 30 December 2026, 11:35, finding 2 of the independent review: "Rewrite the brief for those he speaks to. Each
knows their own workplace and patch, and can give a name, a fact or a small favour. What they say is written into the
world and stays true. What they say must agree with the world: on day 5 at 08:33 the cook said hiring was 'for the
governor' when he is the one who hires." And his decision A of the same message: "invented is allowed if it is
plausible for 1927, is marked as invented, and stays fixed once said. Real public figures still get no invented words
or actions. They may be named, and true, sourced facts said about them by others."

Until now the author who writes a person's words was told who they were and what had been said, and was forbidden to
name an event, a place or anyone but a workmate. So everybody he met knew nothing and could give nothing, and a cook
could say the wrong man did the hiring because nobody had told the author who did.

What is here:

1. **Their workplace, as the world has it** (`workplace`): its name and address, who takes people on there and whether
   that is them, who they work beside, what casual work is given and for what, whether it is open. A reply may not
   contradict it.
2. **Their patch** (`patch`): the places within a few minutes of where they work (or live), by name and trade. These
   are the pack's places, most of them read from the 1927 directory, so what they point him to is there.
3. **What has been said already** (`already_true`): everything anyone has said, and the world has kept, about this
   person, their workplace or their street. It is true from then on: a later reply builds on it and never
   contradicts it.
4. **What they may give** (`give`), through the referee (standing rule 3): a **name** (someone they know: he knows of
   them from then on, and who told him), a **place** on their patch (he knows of it from then on), a **fact** (kept,
   as above), or a **small favour**: a word put in for him with someone they know, or something to eat. A name, a place
   and a fact are theirs to give. A favour is decided by seeded dice on how kindly they are and what they think of him.

Everything given is logged as invented (the name and trade of a real person and the address of a real place are the
source's; that this person said so, and anything else, is the simulation's), and is fixed: `Engine.said_true`.

Both sides (standing rule 10). Right: a name that opens a door, a fact that saves a wasted walk, a cup of tea, a word
put in. Wrong: someone who knows and will not say, a word that is not listened to, a favour refused, a name that leads
to someone who has no time for him. No figure of history is given words or deeds: the author is told so, and anyone
flagged a public figure or alive today is given no words at all (`lw/talk.py` `no_words`).

Every figure is the pack's, under `people.`, graded as a guess.
"""
from __future__ import annotations

from .character import lean
from .clock import hhmm, minute_of_day

MOST_FACT = 200


def _does(eng, x) -> str:
    from .account import what_they_do
    return what_they_do(eng.world, x)


def workplace(eng, b, t: int) -> dict | None:
    """Where this person works, as the world has it: for whoever writes their words."""
    from .hiring import _on_duty_here, config, pay_of, takers
    from . import money
    w = eng.world
    pid = b.employer
    if not pid or pid not in w.premises:
        return None
    p = w.premises[pid]
    cfg = config(w, pid)
    out = {"name": p.name, "kind": (p.attrs.get("trade") or p.type).replace("_", " "),
           **({"address": p.attrs["address"]} if p.attrs.get("address") else {}),
           "open_now": w.is_open(pid, t)}
    closes = w.closes_at(pid, t)
    if closes is not None:
        out["closes_at"] = hhmm(minute_of_day(closes))
    if cfg:
        keepers = takers(eng, pid, t)
        out["you_take_people_on_here"] = b.job in cfg["by"]
        out["who_takes_people_on_here"] = [
            {"name": k.name, "is": (k.job or "").replace("_", " "), **({"that_is_you": True} if k.id == b.id else {}),
             "now": "here at work" if _on_duty_here(eng, k, pid, t) else "about the place" if k.loc == pid else "not in"}
            for k in keepers[:3]] or "nobody you know of"
        out["casual_work_given_here"] = (f"{cfg['task']}, {money.fmt(pay_of(w, cfg))} a turn"
                                         + (" and a meal" if cfg.get("meal") else ""))
    else:
        out["nobody_is_taken_on_casually_here"] = True
    mates = [s for s in eng._staff.get(pid, ()) if s is not b]
    if mates:
        out["you_work_beside"] = [{"id": s.id, "name": s.name, "is": (s.job or "").replace("_", " ")}
                                  for s in mates[:int(w.number("people.mates_shown", 8))]]
    return out


def patch(eng, b) -> list[dict]:
    """The places this person passes every day: within a few minutes of where they work, or of home."""
    w = eng.world
    centre = b.employer if b.employer in w.premises else b.home
    if centre not in w.premises or w.premises[centre].type in ("gateway", "beyond"):
        return []
    reach = int(w.number("people.patch_minutes", 4))
    rows = []
    for pid, p in w.premises.items():
        if pid == centre or p.type in ("gateway", "beyond", "dwelling"):
            continue
        walk = w.walk_minutes(centre, pid)
        if walk <= reach:
            rows.append((walk, pid, p))
    rows.sort(key=lambda r: (r[0], r[1]))
    return [{"id": pid, "name": p.name, "kind": (p.attrs.get("trade") or p.type).replace("_", " "), "walk_minutes": walk}
            for walk, pid, p in rows[:int(w.number("people.patch_shown", 14))]]


def acquaintance(eng, b, a) -> list[dict]:
    """Whom they could name: those they work beside, then the rest of those they know. Never him."""
    from .circle import people
    return [{"id": x.id, "name": x.name, "is": _does(eng, x)} for x in people(eng, b, a)]


def already_true(eng, b) -> list[str]:
    """What has been said and kept about this person, their workplace or by them: it stays true."""
    rows = [f for f in getattr(eng, "said_true", ()) if f["by"] == b.id or (b.employer and f.get("place") == b.employer)
            or b.id in f.get("of", ())]
    return [f["text"] for f in rows[-int(eng.world.number("people.true_shown", 14)):]]


def keep_true(eng, b, a, facts, t: int) -> list[str]:
    """Take in what a reply has newly said of the world: kept, marked invented, never rewritten."""
    w = eng.world
    kept = []
    if not isinstance(facts, list):
        return kept
    for text in facts[:int(w.number("people.facts_a_reply", 3))]:
        text = " ".join(str(text).split())[:MOST_FACT]
        if len(text) < 8 or any(f["text"] == text for f in eng.said_true):
            continue
        eng.said_true.append({"t": t, "by": b.id, "to": a.id, "place": b.employer or a.loc, "text": text})
        kept.append(text)
    return kept


def give(eng, b, a, gives, t: int) -> dict:
    """What this person gives him with their words, as far as the referee lets it stand. Returns what is logged."""
    w = eng.world
    out: dict = {}
    if not isinstance(gives, dict):
        return out
    known = {x["id"] for x in acquaintance(eng, b, a)}
    who = str(gives.get("name") or "")
    if who in known and who in eng.agents:
        x = eng.agents[who]
        eng.knows.setdefault(a.id, set()).add(x.id)             # he knows of them; they do not yet know him
        a.own.setdefault("heard_of", {})[x.id] = {"by": b.id, "t": t}
        out["name"] = {"id": x.id, "name": x.name, "is": _does(eng, x)}
    place = str(gives.get("place") or "")
    if place in {p["id"] for p in patch(eng, b)} | ({b.employer} if b.employer else set()):
        from .edge import _learn
        _learn(a, place)
        out["place"] = {"id": place, "name": w.premises[place].name}
    favour = str(gives.get("favour") or "").strip().lower()
    if favour in ("a_word", "something_to_eat"):
        p = w.number("people.favour_chance", 0.5) * lean(b, "neighbourly") * eng.regard(b.id, a.id) / 50.0
        granted = eng._rng(a, salt=7201).random() < min(0.95, p)
        row = {"what": favour, "granted": granted}
        if granted and favour == "something_to_eat":
            a.hunger = max(0.0, a.hunger - w.number("people.bite_relief", 20))
        elif granted and favour == "a_word":
            x = eng.agents.get(str(gives.get("with") or who))
            if x is not None and x.id in known:
                from .circle import _regard
                _regard(eng, x.id, a.id, w.c["circle.regard"]["word_for"] if "circle.regard" in w.c else 10)
                x.told_of = (x.told_of + [{"t": t, "by": b.name, "well": True}])[-3:]
                eng.knows.setdefault(a.id, set()).add(x.id)
                row["with"] = x.name
            else:
                row["granted"] = False
        out["favour"] = row
    return out
