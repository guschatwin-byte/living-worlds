"""The people around him: minds for those he deals with most (ledger job 70; Gus, 27 December 2026, 08:38: "Yes, do that
all now", to giving minds to the ten people around 1927 Gus, put to him as a change to his decision of 6 December that
only 1927 Gus has one). The design is his own of 30 November: full agents in his close circle, rules for everyone else.

Until now nobody in the world ever wanted anything of him. They answered when he spoke and forgot him when he left, so
nothing came to him that he had not gone and knocked for. Now up to ten people, those he has dealt with most, each
think about him once a day, early, as themselves:

1. **Who.** `members`: how much each has had to do with him lately (words passed, work given, an evening arranged,
   money lent), weighed by the pack's `circle.weighs`. Nobody is chosen by hand: whom he keeps meeting is what puts
   them there, and someone he stops seeing drops out. No public figure and nobody alive today (standing rule 2).
2. **What they are shown.** `lw/brainslot.py` `build_circle_request`: who they are, what has happened to them lately,
   what has passed between the two of them, whom they know, and what they could do about him today. Nothing of his that
   they could not know (standing rule 4), and nothing of the future.
3. **What they say.** What they now make of him, whether they have warmed or cooled, and one thing they mean to do about
   him today, which on most days is nothing: tell him something when they next see him; go and look for him; speak for
   him, or against him, to someone they know; lend him the price of a meal; or, if they take people on, offer him a turn.
4. **What happens** is the referee's (standing rule 3). They must really meet the person, in their own time and never
   leaving a post; whether a word lands or an offer stands is seeded dice on the figures in the pack; and it may all
   come to nothing. When one of them comes up to him, he hears it and decides what to do about it.

Both sides (standing rule 10). Right: a word put in for him that makes a keeper think better of him, a turn offered, a
loan, a warning, somebody glad to see him. Wrong: a word against him, somebody cooling, a wasted walk to find him, a
word that is not listened to. A thought is logged (`circle_thought`) with what it cost, and handed back word for word in
a replay (standing rule 6). He is never told what they think: only what they say to him and do.
"""
from __future__ import annotations

from . import money
from .character import lean
from .clock import DAY, fmt, minute_of_day

DOES = ("nothing", "tell_him", "look_for_him", "speak_for_him", "speak_against_him", "lend_to_him", "offer_him_work")
TO_HIM = ("tell_him", "look_for_him", "lend_to_him", "offer_him_work")          # what is done face to face with him
AWAY = ("sleep", "walk", "away")


def him(eng):
    """The person with an outside mind whom the circle is around, or None (the thirty-day soak has none)."""
    return next((a for a in eng.agents.values() if a.mind == "external"), None)


def dealings(eng, gus, t: int) -> dict[str, float]:
    """How much each person has had to do with him over the last while (`circle.days`), as the pack weighs it."""
    w = eng.world.c["circle.weighs"]
    since, out = t - int(eng.world.number("circle.days")) * DAY, {}
    for pair, lines in eng.talks.items():
        if gus.id in pair:
            n = sum(1 for x in lines if x["t"] >= since and x["by"] == gus.id)
            if n:
                other = pair[0] if pair[1] == gus.id else pair[1]
                out[other] = out.get(other, 0.0) + w["word"] * n
    for rec in gus.taken_on.values():
        out[rec["boss"]] = out.get(rec["boss"], 0.0) + w["boss"]
    for p in gus.promises:
        if p["when"] >= since:
            out[p["with"]] = out.get(p["with"], 0.0) + w["arranged"]
    for d in gus.owes:
        out[d["to"]] = out.get(d["to"], 0.0) + w["money"]
    return out


def members(eng, t: int) -> list:
    """The people around him now, those he has most to do with first."""
    from .talk import no_words
    gus = him(eng)
    if gus is None or "circle.size" not in eng.world.c:
        return []
    least = eng.world.number("circle.least")
    found = [(-score, eng.agents[i].idx, eng.agents[i]) for i, score in dealings(eng, gus, t).items()
             if score >= least and i in eng.agents and eng.agents[i].mind != "external" and eng.agents[i].visit is None
             and not no_words(eng.agents[i])]
    return [b for _s, _i, b in sorted(found, key=lambda x: x[:2])[:int(eng.world.number("circle.size"))]]


def ensure(eng) -> bool:
    """See that this day has its hour for the circle: a day saved before there was one has none queued. True if added."""
    if him(eng) is None or "circle.think_at" not in eng.world.c or any(k == "sys" and r == "circle" for _t, _s, k, r in eng._q):
        return False
    at = eng.t - minute_of_day(eng.t) + int(eng.world.number("circle.think_at"))
    if at <= eng.t:
        return False
    eng._push(at, "sys", "circle")
    return True


def think(eng, t: int) -> None:
    """The hour has come: ask each of them. The clock stops until they have answered."""
    from .brainslot import build_circle_request
    gus = him(eng)
    now = members(eng, t)
    for b in eng.agents.values():                     # yesterday's errand is over; whoever has dropped out lets him be
        if b.errand is not None:
            b.errand = None
    for b in now:
        eng.pending["circle:" + b.id] = build_circle_request(eng, b, gus, t)


def ways(eng, b, gus, t: int) -> list[dict]:
    """What this person could do about him today, with the ids each needs."""
    w = eng.world
    out = [{"do": "nothing", "note": "get on with your own day: what most people do on most days"},
           {"do": "tell_him", "say": "<your words to him>", "note": "if your paths cross today; you do not go out of your way"}]
    places = [p for p in dict.fromkeys(x["at"] for x in eng.talks.get(tuple(sorted((b.id, gus.id))), []) if x.get("at"))
              if p in w.premises and w.premises[p].type not in ("gateway", "beyond")]
    if places:
        out.append({"do": "look_for_him", "at": "<one of these ids>", "say": "<your words to him>",
                    "where_you_have_met": [{"id": p, "name": w.premises[p].name} for p in places[-4:]],
                    "note": "in your own time, when you are not at work; he may not be there"})
    if people(eng, b, gus):
        for do, how in (("speak_for_him", "put in a good word for him"), ("speak_against_him", "warn them off him")):
            out.append({"do": do, "with": "<id of someone you know>", "say": "<your words to him if they listened>",
                        "say_if_not": "<your words to him if they did not>" if do == "speak_for_him" else "",
                        "note": how + "; when you next see them. 'say' may be empty if you would not tell him"})
    loan = int(w.number("help.meals")) * w.amount("price.meal_home")
    if eng.balance(b.id) >= loan * (1 + w.number("help.lender_keeps_meals") / w.number("help.meals")):
        out.append({"do": "lend_to_him", "say": "<your words to him>", "note": f"{money.fmt(loan)}, if you see him today and he is short"})
    if can_offer(eng, b, gus):
        out.append({"do": "offer_him_work", "say": "<your words to him>",
                    "note": "a turn at your place, on the usual terms, if you see him today and there is one to give; leave the "
                            "hour and the pay out of your words, he will be told them"})
    return out


def reasons(eng, b, gus, t: int) -> dict:
    """What might bring him to this person's mind today, as the world has it (job 72; Gus, 30 December 2026: "The ten
    around him should sometimes act; they did nothing in 18 of 20 thoughts"). Each is a plain fact of their own
    situation, never a wish of his: whether they act on it is theirs."""
    from .account import what_they_do
    from .hiring import config, short_handed
    w = eng.world
    if "people.patch_minutes" not in w.c:
        return {}
    why = []
    if can_offer(eng, b, gus):
        why.append("you take people on at your place" + (", and it is short of one of its own people this morning"
                                                         if short_handed(eng, b.employer, t) else ""))
    if any(rec["boss"] == b.id for rec in gus.taken_on.values()):
        why.append("he works for you: you may have a word to say about his work, good or bad")
    for x in people(eng, b, gus):
        cfg = config(w, x.employer) if x.employer else None
        if cfg and x.job in cfg["by"] and x.employer != b.employer and x.employer not in gus.taken_on:
            why.append(f"you know {x.name}, {what_they_do(w, x)}, who takes people on there")
            break
    thinks = eng.regard(b.id, gus.id)
    if thinks >= 60:
        why.append("you have come to think well of him")
    elif thinks <= 40:
        why.append("he has tried your patience")
    if any(d["to"] == b.id for d in gus.owes):
        why.append("he owes you money")
    days = sorted({x["t"] // DAY for x in eng.talks.get(tuple(sorted((b.id, gus.id))), ())})
    acted = getattr(eng, "circle_acted", {}).get(b.id)
    since = (t // DAY - acted // DAY) if acted is not None else None
    return {"days_you_have_spoken_with_him": len(days),
            "days_since_you_did_anything_about_him": since if since is not None else "you never have",
            **({"reasons_you_might_have": why} if why else {})}


def people(eng, b, gus) -> list:
    """Whom they know and could speak to: those they work beside first, then the rest of their acquaintance."""
    beside = [s for s in eng._staff.get(b.employer, ()) if s is not b] if b.employer else []
    rest = [eng.agents[i] for i in sorted(getattr(eng, "knows", {}).get(b.id, ())) if i in eng.agents]
    seen, out = {b.id, gus.id}, []
    for x in beside + rest:
        if x.id not in seen and x.visit is None and x.mind != "external":
            seen.add(x.id)
            out.append(x)
    return out[:int(eng.world.number("circle.people_shown"))]


def can_offer(eng, b, gus) -> bool:
    from .hiring import config
    cfg = config(eng.world, b.employer) if b.employer else None
    return bool(cfg and b.job in cfg["by"] and b.employer not in gus.taken_on)


def settle(eng, key: str, out: dict) -> None:
    """Take in one person's thought: logged, kept on them, and their errand for the day set down as far as it holds up."""
    req = eng.pending.pop(key)
    b, gus, t = eng.agents[req["person"]], him(eng), req["t"]
    today = out.get("today") if isinstance(out.get("today"), dict) else {}
    do = str(today.get("do", "nothing")).strip().lower()
    allowed = {x["do"]: x for x in req["ways"]}
    why_not = "" if do in allowed else "not something they could do"
    words = {k: str(today.get(k) or "").strip()[:600] for k in ("say", "say_if_not")}
    errand = {"do": do, "t": t, **{k: v for k, v in words.items() if v}}
    if not why_not and do in TO_HIM and not words["say"]:
        why_not = "nothing to say to him"
    if not why_not and do == "look_for_him":
        errand["at"] = str(today.get("at", ""))
        if errand["at"] not in {p["id"] for p in allowed[do]["where_you_have_met"]}:
            why_not = "no such place"
    if not why_not and do in ("speak_for_him", "speak_against_him"):
        errand["with"] = str(today.get("with", ""))
        if errand["with"] not in {p["id"] for p in req["people_you_know"]}:
            why_not = "nobody they know"
    view = str(out.get("view") or "").strip()[:400]
    if view:
        b.view = {"t": t, "text": view}
    feeling = str(out.get("feeling", "same")).strip().lower()
    moved = eng.world.c["circle.regard"].get(feeling, 0) if feeling in ("warmer", "cooler") else 0
    if moved:
        _regard(eng, b.id, gus.id, moved)
    b.errand = None if why_not or do == "nothing" else errand
    if b.errand is not None:
        if not hasattr(eng, "circle_acted"):
            eng.circle_acted = {}
        eng.circle_acted[b.id] = t
    eng.note(t, "circle_thought", b, {
        "to": gus.id, "view": view, "feeling": feeling, "today": {**errand, **({"dropped": why_not} if why_not else {})},
        "raw": {k: out.get(k) for k in ("view", "feeling", "today")}, "invented": True, "by": out.get("model"),
        "usage": out.get("usage", {}), "cost_usd": out.get("cost_usd", 0.0),
        **({"unreadable": out["unreadable"][:300]} if out.get("unreadable") else {})})


def _regard(eng, a_id: str, b_id: str, by: float) -> None:
    eng._regard[(a_id, b_id)] = max(0.0, min(100.0, eng.regard(a_id, b_id) + by))


def _about(x) -> bool:
    return bool(x.act) and x.act.get("kind") not in AWAY


# ---------------------------------------------------------------- the errand, as the day goes on

def at_leisure(eng, b, t: int) -> None:
    """Someone with an errand is between one thing and the next: whoever they need may be in the same place; and if they
    meant to go and look for him, this may be the time. Called as they finish what they were doing, before they plan."""
    e, gus = b.errand, him(eng)
    if e is None or gus is None or e.get("told"):
        return None
    if eng.world.premises[b.loc].type in ("gateway", "beyond"):
        return _set_out(eng, b, t) if e["do"] == "look_for_him" else None
    if e["do"] in ("speak_for_him", "speak_against_him") and not e.get("done"):
        x = eng.agents.get(e["with"])
        if x is not None and x.loc == b.loc and _about(x):
            _speak_of_him(eng, b, x, gus, t)
    if ready_for_him(b) and gus.loc == b.loc and gus.act and gus.act.get("kind") not in (*AWAY, "work"):
        come_up_to_him(eng, b, gus, t)
        return None
    if e["do"] == "look_for_him":
        if e.get("gone") and b.loc == e["at"]:
            eng.note(t, "missed_him", b, {"whom": gus.name, "at": eng.world.premises[b.loc].name})
            e["do"] = "tell_him"                       # they have had their walk; if they meet him after all, they say it
        elif not e.get("gone"):
            _set_out(eng, b, t)
    return None


def ready_for_him(b) -> bool:
    e = b.errand
    return bool(e and e.get("say") and not e.get("told") and (e["do"] in TO_HIM or e.get("done")))


def _set_out(eng, b, t: int) -> None:
    """Go and look for him: in their own time, at an hour to be calling, with time to be back for work, and only where the
    place is open. Otherwise the errand waits for a better moment."""
    w, e = eng.world, b.errand
    wait = int(w.number("circle.wait_minutes"))
    lo, hi = w.c["circle.hours"]
    if b.plan or e.get("gone") or eng.on_duty(b, t) or not lo * 60 <= minute_of_day(t) < hi * 60:
        return
    there = eng.trip_minutes(b, b.loc, e["at"])
    nxt = w.shifts.next_opening(b.shift, t) if b.employed and b.shift else None
    if nxt is not None and t + there + wait + eng.trip_minutes(b, e["at"], b.employer) + 10 >= nxt:
        return
    if not w.is_open(e["at"], t + there) or not w.is_open(e["at"], t + there + wait):
        return
    e["gone"] = True
    eng.note(t, "went_to_find_him", b, {"at": w.premises[e["at"]].name})
    b.plan = ([] if b.loc == e["at"] else [{"do": "move", "to": e["at"]}]) + [
        {"do": "idle", "until": t + there + wait, "why": "looking out for someone"}]


def _speak_of_him(eng, b, x, gus, t: int) -> None:
    """A word for him or against him, to someone they know, who is there. Whether it lands is dice: on how much the
    listener thinks of the speaker, and on how kindly they take things."""
    w, e = eng.world, b.errand
    well = e["do"] == "speak_for_him"
    p = w.number("circle.word_lands") * eng.regard(x.id, b.id) / 50.0 * (lean(x, "neighbourly") if well else 1.0)
    lands = eng._rng(b, salt=6911).random() < min(0.95, p)
    e["done"] = True
    if lands:
        _regard(eng, x.id, gus.id, w.c["circle.regard"]["word_for" if well else "word_against"])
        x.told_of = (x.told_of + [{"t": t, "by": b.name, "well": well}])[-3:]
    e["say"] = e.get("say", "") if lands or not well else e.get("say_if_not", "")
    eng.note(t, "spoke_of_him", b, {"whom": gus.name, "to_whom": x.name, "well": well, "listened": lands})


def come_up_to_him(eng, b, gus, t: int) -> None:
    """They come up to him and say it. He hears it; if he was only passing the time, he turns to them now."""
    w, e = eng.world, b.errand
    e["told"] = True
    said = e["say"]
    pair = tuple(sorted((b.id, gus.id)))
    eng.talks.setdefault(pair, []).append({"t": t, "by": b.id, "name": b.name, "words": said, "at": b.loc, "unasked": True})
    eng.note(t, "said", b, {"to": gus.id, "words": said, "invented": True, "unasked": True})
    if e["do"] == "lend_to_him":
        amount = int(w.number("help.meals")) * w.amount("price.meal_home")
        if eng.balance(b.id) >= amount and eng.balance(gus.id) < w.number("circle.short_meals") * w.amount("price.meal_home"):
            eng.transfer(t, b.id, gus.id, amount, "lent to someone they know")
            gus.owes.append({"to": b.id, "amount": amount})
            eng.note(t, "was_helped", gus, {"by": b.name, "amount": amount})
            eng.note(t, "helped", b, {"whom": gus.name, "amount": amount})
    elif e["do"] == "offer_him_work" and can_offer(eng, b, gus):
        _offer(eng, b, gus, t)
    act = gus.act
    if act.get("kind") == "idle" and act.get("why") != "talking" and act["t1"] > t + 1:
        eng._day_minutes["idle"] -= act["t1"] - (t + 1)
        if eng.timeline is not None and eng.timeline[gus.id]:
            last = eng.timeline[gus.id][-1]
            eng.timeline[gus.id][-1] = (last[0], t + 1, *last[2:])
        act["t1"] = t + 1
        gus.plan = []
        eng._push(t + 1, "agent", gus.id)


def _offer(eng, b, gus, t: int) -> None:
    """Someone who takes people on wants him for a turn: is there one to give? Dice, on the place's own terms."""
    from .hiring import _new_record, config, next_busy
    w, pid = eng.world, b.employer
    cfg = config(w, pid)
    turn = next_busy(eng, pid, cfg, t + int(w.number("hire.come_back_least")))
    if turn is None or eng._rng(b, salt=6917).random() >= w.number("circle.turn_to_give"):
        eng.note(t, "no_turn_to_give", b, {"whom": gus.name})
        return
    rec = _new_record(b, pid, cfg, w, t)
    rec["next"] = list(turn)
    gus.taken_on[pid] = rec
    eng.note(t, "offered_turn", gus, {"by": b.name, "at": w.premises[pid].name, "next": turn[0], "until": turn[1],
                                      "task": rec["task"], "pay": rec["pay"], "meal": rec["meal"]})


def to_him(eng, gus, t: int) -> None:
    """He has come in somewhere, or finished what he was doing there: one person there who has something to say to him
    comes up and says it. (Nobody stops him at his work: they catch him as he leaves off.)"""
    if eng.world.premises[gus.loc].type in ("gateway", "beyond"):
        return
    for b in sorted((x for x in eng.agents.values() if x.errand and x.loc == gus.loc), key=lambda x: x.idx):
        if ready_for_him(b) and _about(b):
            come_up_to_him(eng, b, gus, t)
            return


def come_to_him(eng, gus, t: int) -> list[dict]:
    """Those who have come up to him and whom he has not answered yet, for his own mind."""
    from .account import what_they_do
    out, back = [], int(eng.world.number("talk.heard_minutes"))
    for pair, lines in eng.talks.items():
        if gus.id in pair and lines and lines[-1].get("unasked") and t - lines[-1]["t"] <= back:
            x = lines[-1]
            b = eng.agents[x["by"]]
            out.append({"id": b.id, "name": b.name, "does": what_they_do(eng.world, b), "said": x["words"], "clock": fmt(x["t"]),
                        "still_here": b.loc == gus.loc})
    return out


# ---------------------------------------------------------------- their own mind, as the author of their words is given it

def own_mind(eng, b, gus) -> dict:
    """What someone he speaks to makes of him, for whoever writes their words (lw/talk.py): only what is theirs."""
    out = {}
    if b.view:
        out["what_you_make_of_him"] = b.view["text"]
        if b.errand and not b.errand.get("told"):
            e = b.errand
            mean = {"tell_him": "to tell him", "look_for_him": "to find him and say", "lend_to_him": "to lend him the price of a meal, saying",
                    "offer_him_work": "to offer him a turn of work", "speak_for_him": "to put in a word for him",
                    "speak_against_him": "to warn someone off him"}[e["do"]]
            out["what_you_mean_to_do_today"] = mean + (f": {e['say']}" if e.get("say") and e["do"] in ("tell_him", "look_for_him", "lend_to_him") else "")
        from .account import what_they_do
        out["people_you_know"] = [{"name": x.name, "does": what_they_do(eng.world, x)} for x in people(eng, b, gus)]
    if b.told_of:
        out["what_others_have_told_you_of_him"] = [f"{x['by']} spoke {'well' if x['well'] else 'ill'} of him" for x in b.told_of]
    return out
