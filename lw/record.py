"""The person record: what a person carries with them from one day to the next.

Stage one of the character engine (docs/character_engine.md). A person's record is what both kinds of mind,
the routine in code and an outside mind, read: who they are, how they are, and what has happened to them.
Stage one holds the body (hunger, tiredness, drink) and a short memory of notable things. Leanings, wants,
ties and promises come with the later stages.

The memory is never invented: each line is an event the referee logged, kept in the person's own record
(standing rule 3). `in_words` turns one into plain English for a diary, the viewer, or the person's own mind.
"""
from __future__ import annotations

from . import money
from .clock import fmt

# The kinds of logged event a person would remember.
NOTABLE = {"overslept", "laid_up", "late_for_work", "stayed_away", "docked", "went_without", "rent_arrears",
           "made_up", "family_short", "arranged", "kept_word", "broke_word", "let_down", "put_off",
           "rise", "put_by", "drew_savings", "helped", "was_helped", "repaid",
           "casual_work_none", "casual_work_found", "attend",
           "ate_at_post", "kept_at_post", "found_full", "nobody_serving", "ate_with",
           "arrived", "took_bed", "no_room", "could_not_pay", "no_beds_here",
           "went_beyond", "came_back", "thought_better",
           "asked_for_work", "late_for_turn", "asked_back", "not_asked_back", "kept_on", "missed_turn", "let_go",
           "paid_weekly", "stepped_up",
           "birthday", "asked_the_way", "bought_paper", "bought", "wrote_letter", "pawned", "redeemed", "placed_bet", "bet_won", "bet_lost",
           "went_to_find_him", "missed_him", "spoke_of_him", "offered_turn",
           "runner_gone", "no_runner", "no_paper_here"}
# Everyday things a person would not carry in mind for long, but which belong in the account of their day.
SEEN_IN_A_DAY = {"pub_visit", "waited_for_cover", "carried_dinner", "tea_at_work",
                 "began_turn", "turn_paid", "fed_at_work", "turn_judged"}


def _why(cause: dict | None) -> str:
    """The reason a morning went wrong, as the log holds it: drink, too little sleep, both, or chance alone."""
    if not cause:
        return ""
    bits = []
    if cause.get("pints", 0) >= 0.5:
        bits.append("drink the night before")
    if cause.get("tiredness", 0) >= 16:
        bits.append("too little sleep")
    return " and ".join(bits) if bits else "no reason but chance"


def in_words(item: dict) -> str:
    """One remembered thing, in plain English. `item` is {'t', 'kind', 'data'}: an event as the referee logged it."""
    kind, d = item.get("kind"), item.get("data") or {}
    if kind == "overslept":
        return f"slept through by {d.get('minutes')} minutes ({_why(d)})"
    if kind == "laid_up":
        return f"too ill to get up, in bed {round(d.get('minutes', 0) / 60, 1)} hours longer ({_why(d)})"
    if kind == "late_for_work":
        cause = d.get("cause")
        return f"{d.get('minutes')} minutes late for work" + (
            f" ({cause.get('why')}: {_why(cause)})" if cause else " (no cause recorded)")
    if kind == "stayed_away":
        cause = d.get("cause")
        return "did not get to work at all" + (f" ({cause.get('why')}: {_why(cause)})" if cause else "")
    if kind == "docked":
        return f"docked {money.fmt(d.get('pay', 0))} for {d.get('minutes')} minutes' lateness"
    if kind == "rise":
        return f"given a rise of {money.fmt(d.get('by', 0))} a week, after weeks without being late"
    if kind == "put_by":
        return f"put {money.fmt(d.get('amount', 0))} by ({money.fmt(d.get('saved', 0))} saved)"
    if kind == "drew_savings":
        return f"drew {money.fmt(d.get('amount', 0))} from what was put by, for {d.get('for', 'a meal')}"
    if kind == "helped":
        return f"lent {d.get('whom')} {money.fmt(d.get('amount', 0))} for a meal"
    if kind == "was_helped":
        return f"was lent {money.fmt(d.get('amount', 0))} for a meal by {d.get('by')}"
    if kind == "repaid":
        return f"paid back {money.fmt(d.get('amount', 0))} to {d.get('to')}"
    if kind == "arranged":
        return f"arranged to meet {d.get('with')} at {d.get('at')}, {fmt(d.get('when', 0))}"
    if kind == "kept_word":
        return f"met {d.get('with')} as arranged"
    if kind == "broke_word":
        return f"did not meet {d.get('with')} as arranged ({d.get('why', 'did not get away')})"
    if kind == "let_down":
        return f"waited for {d.get('by')}, who did not come"
    if kind == "put_off":
        return f"put off paying {d.get('to')} back"
    if kind == "made_up":
        return (f"gave up {money.fmt(d.get('gave_up', 0))} of pocket money so that the family had what it needs"
                + (f" (still {money.fmt(d['short'])} short)" if d.get("short") else ""))
    if kind == "family_short":
        return f"the housekeeping was {money.fmt(d.get('short_by', 0))} short of what the family needs ({money.fmt(d.get('kept', 0))} kept in the purse)"
    if kind == "went_without":
        return "went without a meal"
    if kind == "rent_arrears":
        return "could not pay the rent"
    if kind == "casual_work_none":
        return "looked for a day's work and found none"
    if kind == "casual_work_found":
        return "found a day's work"
    if kind == "pub_visit":
        why = "; ".join(d.get("why") or [])
        return ("stayed for another" if d.get("round") else "went for a drink") + (f": {why}" if why else "")
    if kind == "arrived":
        return "arrived at Charing Cross with what was in your pockets"
    if kind == "took_bed":
        return "paid for a bed"
    if kind == "no_room":
        return "was told there was no room"
    if kind == "could_not_pay":
        return f"could not pay for {d.get('wanted', 'it')}"
    if kind == "no_beds_here":
        return "found they let no beds there"
    if kind == "went_beyond":
        how = (f"by tram or bus, {money.fmt(d['fare'])}" if d.get("fare")
               else "on foot" + (" (could not pay the fare)" if d.get("walked") else ""))
        out = f"went out of the district until {fmt(d.get('until', 0))}, {how}" + (f" ({d['what']})" if d.get("what") else "")
        if d.get("ate"):
            out += f"; a bite at a stall, {money.fmt(d['ate'])}"
        if d.get("full"):
            out += "; no room at " + ", ".join(d["full"])
        if d.get("could_not_pay"):
            out += "; could not pay for " + ", ".join(d["could_not_pay"])
        if d.get("bed_price"):
            out += f"; a bed at {d['slept']}, {money.fmt(d['bed_price'])}"
        elif d.get("rough"):
            out += f"; slept rough, {d['slept']}"
        return out
    if kind == "came_back":
        out = "came back into the district"
        if d.get("fare"):
            out += f" by tram or bus, {money.fmt(d['fare'])}"
        elif d.get("walked"):
            out += " on foot (could not pay the fare)"
        if d.get("slept") is not None and "hours_asleep" in d:
            out += f", after about {d['hours_asleep']} hours' sleep"
        return out
    # jobs 47 and 48 (lw/edge.py). Only what he knows: never how a letter went or a bet came out before he is told.
    if kind == "birthday":
        return "their birthday" + (f": {d['age']} today" if d.get("age") else "")
    if kind == "asked_the_way":
        o = d.get("outcome")
        return (f"asked {d.get('of', 'someone')} where to find {d.get('for')}: "
                + ("was told" if o == "told" else "they knew of none hereabouts" if o == "none_hereabouts" else "they did not know"))
    if kind == "bought_paper":
        printed = d.get("printed") or {}
        news = "; in the news: " + " ".join(printed["news"]) if printed.get("news") else ""
        ball = (f"; the football ({printed['football']['what']}): " + "; ".join(printed["football"]["results"])
                if printed.get("football") else "")
        return f"bought a newspaper ({len(d.get('wanted', ()))} places advertising for a hand{news}{ball})"
    if kind == "bought":
        return f"bought a {d.get('what')} for {money.fmt(d.get('price', 0))}"
    if kind == "wrote_letter":
        return "wrote a letter and " + ("handed it in" if d.get("by_hand") else "posted it")
    if kind == "pawned":
        return f"pawned his {d.get('what')} for {money.fmt(d.get('loan', 0))}"
    if kind == "redeemed":
        return f"redeemed his {d.get('what')} for {money.fmt(d.get('price', 0))}"
    if kind == "placed_bet":
        return f"put {money.fmt(d.get('stake', 0))} on the {d.get('on')} at {d.get('to_one')} to 1"
    if kind == "bet_won":
        return f"collected {money.fmt(d.get('paid', 0))} from the runner"
    if kind == "bet_lost":
        return f"lost his {money.fmt(d.get('stake', 0))} bet"
    if kind == "runner_gone":
        return f"won, but the runner was not there to pay ({money.fmt(d.get('owed', 0))} owed)"
    if kind == "no_runner":
        return "wanted a bet: " + str(d.get("why", "nobody taking bets"))
    if kind == "no_paper_here":
        return "wanted a newspaper: none to be had there"
    if kind == "asked_for_work":
        o = d.get("outcome")
        who = d.get("of", "them")
        if d.get("fetched_by"):
            who = f"{who} (fetched by {d['fetched_by']})"
        if o == "now":
            return f"asked {who} for work and was taken on there and then, until {fmt(d.get('until', 0))[-5:]}"
        if o == "come_back":
            return f"asked {who} for work and was told to come back at {fmt(d.get('at', 0))}"
        if o == "start":
            return f"came for the turn agreed with {who}"
        if o == "ask_the_keeper":
            return f"asked {who} for work; it is not theirs to give" + (f" ({d['keeper']} takes people on)" if d.get("keeper") else "")
        if o == "works_here":
            return f"asked {who} for work, and works there already"
        if o in ("not_theirs", "none_here"):
            return f"asked {who} for work; nobody is taken on there by them"
        return f"asked {who} for work and was turned down"
    if kind == "began_turn":
        return f"started work ({d.get('task', 'a turn')}) until {fmt(d.get('until', 0))[-5:]}"
    if kind == "late_for_turn":
        return f"{d.get('minutes')} minutes late for the turn at {d.get('at')}"
    if kind == "turn_paid":
        return f"paid {money.fmt(d.get('pay', 0))} for the turn"
    if kind == "fed_at_work":
        return "given a meal with the work"
    if kind == "turn_judged":
        return "the day's work " + ("passed" if d.get("well") else "was found wanting") + (f" ({', '.join(d['why'])})" if d.get("why") else "")
    if kind == "asked_back":
        return f"told to come back at {fmt(d.get('next', 0))}" + ("" if d.get("well") else ", though the work was found wanting")
    if kind == "not_asked_back":
        return f"told there was nothing more at {d.get('at')}" + (f" ({', '.join(d['why'])})" if d.get("why") else "")
    if kind == "kept_on":
        return f"kept on regular at {d.get('at')} as {d.get('as')}, {money.fmt(d.get('wage', 0))} a week"
    if kind == "missed_turn":
        return f"missed the turn at {d.get('at')}" + ("; still to come back" if d.get("kept") else "; the work is gone")
    if kind == "let_go":
        return f"let go at {d.get('at')} ({d.get('why')})"
    if kind == "paid_weekly":
        return f"paid {money.fmt(d.get('pay', 0))}, the week's wages at {d.get('at')}"
    if kind == "stepped_up":
        return f"moved up at {d.get('at')} to {d.get('as')}, {money.fmt(d.get('wage', 0))} a week"
    if kind == "went_to_find_him":
        return f"went to look for him at {d.get('at')}"
    if kind == "missed_him":
        return f"looked for {d.get('whom')} at {d.get('at')} and did not find him"
    if kind == "spoke_of_him":
        return (f"spoke {'up for' if d.get('well') else 'against'} {d.get('whom')} to {d.get('to_whom')}, who "
                + ("listened" if d.get("listened") else "did not take it up"))
    if kind == "offered_turn":
        return (f"was offered work by {d.get('by')} at {d.get('at')}: {d.get('task')}, {fmt(d.get('next', 0))} until "
                f"{fmt(d.get('until', 0))[-5:]}, {money.fmt(d.get('pay', 0))}" + (" and a meal" if d.get("meal") else ""))
    if kind == "thought_better":
        return ("thought better of another drink" if d.get("why") == "drunk and disorderly"
                else f"thought better of it ({d.get('wanted')}): a constable would have stopped it")
    if kind == "ate_at_post":
        return "ate at their post: there was nobody else to serve"
    if kind == "kept_at_post":
        return "could not leave: there was nobody else to serve"
    if kind == "waited_for_cover":
        return "worked on until a workmate was back before stopping to eat"
    if kind == "carried_dinner":
        return "ate the dinner brought from home"
    if kind == "tea_at_work":
        return "had tea at work"
    if kind == "found_full":
        return f"found the place full when wanting {d.get('wanted', 'a meal')}"
    if kind == "nobody_serving":
        return f"found nobody serving when wanting {d.get('wanted', 'a meal')}"
    if kind == "ate_with":
        return f"ate where {d.get('whom')} was eating"
    if kind == "attend":
        what = d.get("what") or "church"
        return {"church": "went to church", "show": "went to a show"}.get(what, f"an occasion: {what}")
    return str(kind)


def lately(memory: list, n: int = 5) -> list[str]:
    """The last few things a person remembers, each with its day and hour: for their own mind and nobody else's."""
    return [f"{fmt(m['t'])}: {in_words(m)}" for m in memory[-n:]]
