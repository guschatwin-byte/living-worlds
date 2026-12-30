"""His words count (ledger job 73).

Gus, 30 December 2026, 11:35, finding 3 of the independent review: "Before the dice on a job ask or a letter, judge
what he actually said against who he is asking, and let that move the odds. Evidence: four BBC letters came out
unread, unread, not liked, liked, whatever they said."

Until now the referee read nothing he said. Asking for work was a roll on the kind of place, the hour, the day and how
he looked; a letter was one roll, three ways. A man whose strength is talking people round was playing a fruit machine.

How it runs now (standing rule 3: the referee still decides, by seeded dice):

1. He asks someone who takes people on for work, or writes to a place that does. Before any dice, the clock stops as
   it does for a reply, and a judge is asked one thing: how would these words land with this person, as the world has
   them (`lw/people.py`: their trade, their place, what work is given there, what he has said to them before)? Or, for
   a letter, with whoever opens the post at such a place. The judge is told nothing of what the dice may hold.
2. The judge answers one of four: well, fairly, poorly, badly, with a few words of why as that person would put it.
3. That is logged (`words_weighed`, marked invented, with its cost), handed back word for word in a replay (standing
   rule 6), and goes into the scales: the pack's `words.ask` multiplies his chance of work; `words.letter` sets how
   often a letter is liked or counts against him (the rest are never read, as before).
4. Whoever writes the person's answer is told how his words struck them, so the reply fits it; and when he calls about
   a letter that was read, he is told why it was taken as it was.

Both sides (standing rule 10): words that speak to what the person needs raise his chance; words that puzzle, presume,
flatter or repeat what he has already been refused lower it. Fair words change nothing. The dice still have the last
word: a good letter may go unread, and a poor ask on a short-handed morning may still get him a turn.

The run decides whether words are weighed (`Engine.weighs_words`, set by `lw/mind.py` from the author it is given): a
world driven by hand in a test, with nobody to judge, asks and writes as before. Every figure is the pack's (`words.`).
"""
from __future__ import annotations

LANDS = ("well", "fairly", "poorly", "badly")

BRIEF = (
    "You judge one thing: how what a man has just said, or written, would land with the person it is meant for, in "
    "London in the winter of 1926 to 1927. You are given who that person is and their place of work as the world has "
    "them (or, for a letter, the place it is sent to and whoever opens the post there), what has passed between the "
    "two before, and his words. He is asking for work.\n"
    "Judge the words themselves against this reader: do they speak to what this person and this place actually need; "
    "is it clear what he can do and what he is asking for; is it something that is theirs to give; is the manner one "
    "a person of that station, in that year, would take to, or would it strike them as odd, forward, vague or not "
    "their business; is it addressed to the right person or department; and, if he has asked the same of them before "
    "and been answered, does he bring anything new. Be exact and unsentimental: most words land fairly. 'well' is for "
    "words that would make this particular person want to help; 'poorly' for words that give them no reason to; "
    "'badly' for words that would put them off him.\n"
    "Answer with JSON only: {\"lands\": \"well\" | \"fairly\" | \"poorly\" | \"badly\", \"why\": \"under 20 "
    "words, the reason as that reader would put it\"}."
)


def weighed(eng, a) -> bool:
    return bool(getattr(eng, "weighs_words", False)) and a.mind == "external" and "words.ask" in eng.world.c


def dice_wait_on(eng, a, b, pid: str, t: int) -> bool:
    """Is this an asking the dice will decide: of someone who takes people on here, with no turn already agreed?"""
    from .hiring import config
    w = eng.world
    cfg = config(w, pid)
    if not cfg or b.employer != pid or b.job not in cfg["by"]:
        return False
    rec = a.taken_on.get(pid)
    if rec and (rec["step"] > 0 or (rec.get("next") and rec["next"][0] - int(w.number("hire.early_minutes")) <= t < rec["next"][1])):
        return False
    return True


def request(eng, a, b, said: str, t: int, what: str, place: str | None = None) -> dict:
    """What the judge is shown: the reader, the place, what has passed before, and his words. Nothing of the dice."""
    from . import people
    from .brainslot import as_seen
    from .clock import fmt
    from .talk import who
    w = eng.world
    out = {"t": t, "speaker": a.id, "for": what, "said": said[:900]}
    if b is not None:
        pair = tuple(sorted((a.id, b.id)))
        out.update(listener=b.id, reader=who(eng, b, t), their_workplace=people.workplace(eng, b, t),
                   before=[{"who": "they" if x["by"] == b.id else "he", "said": x["words"], "clock": fmt(x["t"])}
                           for x in eng.talks.get(pair, [])[-8:]])
    else:
        p = w.premises[place]
        cfg = w.c.get("hire." + p.type) or {}
        earlier = [x for x in a.letters if x["to"] == place]
        out.update(place=place, sent_to={
            "name": p.name, "kind": (p.attrs.get("trade") or p.type).replace("_", " "),
            **({"address": p.attrs["address"]} if p.attrs.get("address") else {}),
            "work_given_to_a_man_who_asks": cfg.get("task", "none that is known"),
            "reader": "whoever opens the post there: a clerk or the keeper, busy, with no reason to know him",
            "letters_he_has_sent_there_before": len(earlier)})
    return as_seen(out)


def read(text: str) -> dict:
    """The judge's answer; anything that cannot be read is 'fairly', which changes nothing."""
    import json
    try:
        raw = json.loads(text[text.find("{"):text.rfind("}") + 1])
        lands = str(raw.get("lands", "")).strip().lower()
        if lands in LANDS:
            return {"lands": lands, "why": " ".join(str(raw.get("why", "")).split())[:160]}
    except (ValueError, TypeError, AttributeError):
        pass
    return {"lands": "fairly", "why": "", "unread": text[:200]}


def letter_odds(world, liked: float, not_liked: float, lands: str) -> tuple[float, float]:
    row = (world.c.get("words.letter") or {}).get(lands)
    return (float(row[0]), float(row[1])) if row else (liked, not_liked)


def settle(eng, req: dict, out: dict) -> None:
    """The judge has answered: log it, then let the referee carry the asking or the letter through with it."""
    w = eng.world
    a, t = eng.agents[req["speaker"]], req["t"]
    lands = out.get("lands") if out.get("lands") in LANDS else "fairly"
    why = str(out.get("why") or "")[:160]
    b = eng.agents.get(req.get("listener"))
    eng.note(t, "words_weighed", b if b is not None else a, {
        "to": a.id, "for": req["for"], "lands": lands, "why": why, "invented": True, "by": out.get("model"),
        "usage": out.get("usage", {}), "cost_usd": out.get("cost_usd", 0.0),
        **({"place": req["place"]} if req.get("place") else {})})
    if req["for"] == "ask_for_work":
        from .hiring import ask
        factor = float((w.c.get("words.ask") or {}).get(lands, 1.0))
        reason = {"well": "what he said went down well", "poorly": "what he said gave them little reason",
                  "badly": "what he said put them off"}.get(lands, "")
        res, what_happens, turn = ask(eng, a, b, a.loc, t, (factor, reason))
        eng.note(t, "asked_for_work", a, {**res, "words": lands})
        landed = {"well": "well", "fairly": "fairly: neither for nor against him", "poorly": "poorly", "badly": "badly"}[lands]
        eng._talk(a, b, req["said"], t, what_happens=what_happens, landed=landed + (f" ({why})" if why else ""), begun=True)
        if turn:
            a.plan = [{"do": "work", "until": turn[1]}]
    else:
        from .edge import write_to
        write_to(eng, a, req["place"], req["said"], t, landed=(lands, why))
