"""1927 Gus arrives (ledger job 8; Gus's answers of 8 December 2026).

Gus: arrives at "Charing Cross, 6pm New Year's Eve", with "Five shillings", and sleeps at "any place he finds that has
space or he can afford". He is added to a run only when a mind is to decide for him (`lw/mind.py`), never to the
ordinary soak, which has no mind to ask.

He has no home and no work. A bed is had by the night (or, in rooms, by the week): he must be in the place, it must
have a bed free, and he must pay its price; then he may sleep there until the bed's time is up. Beds free are the
place's beds less those who live there and anyone else who has taken one: Bruce House is licensed for 715 men and the
simulation houses 62 there; the rooms and block dwellings are full; a hotel's guests are not simulated, so a hotel
always has room at its price. Every figure is in the pack under `arrival.` and `price.`.
"""
from __future__ import annotations

from .agents import Agent
from .clock import DAY, minute_of_day

NIGHTLY = {"lodging_house": "price.lodging_bed", "hotel": "price.hotel_room"}
WEEKLY = {"rooms": "price.rent_room"}


def arrive(eng) -> Agent:
    """Add 1927 Gus to a run that has not started. Returns him."""
    w = eng.world
    if eng._started:
        raise RuntimeError("1927 Gus is added before the run begins")
    place = str(w.c["arrival.place"])
    gus = Agent(id="gus-1927", idx=max(a.idx for a in eng.agents.values()) + 1, name=str(w.c["arrival.name"]),
                sex="m", age=None, home=place, mind="external")
    gus.newcomer = {"at": place, "t": int(w.number("arrival.t")), "cash": w.amount("arrival.cash")}
    gus.things = list(w.c.get("arrival.things", ()))
    from .person import give
    give(w, gus, gus.newcomer["t"])                      # his birthday and age, his answers (ledger job 63)
    eng.agents[gus.id] = gus
    return gus


def bed_price(w, place: str) -> tuple[int, int] | None:
    """The price of a bed here and how many minutes it buys, or None if beds are not let here."""
    kind = w.premises[place].type
    if kind in NIGHTLY:
        return w.amount(NIGHTLY[kind]), DAY
    if kind in WEEKLY:
        return w.amount(WEEKLY[kind]), 7 * DAY
    return None


def beds_free(eng, place: str, t: int) -> bool:
    w = eng.world
    p = w.premises[place]
    if p.type == "hotel":
        return True                                   # guests are not simulated: a hotel has room at its price
    beds = p.attrs.get("licensed_for") or p.attrs.get("capacity")
    if not beds:
        return False
    taken = sum(1 for a in eng.agents.values()
                if a.home == place and (getattr(a, "bed_until", None) is None or a.bed_until > t))
    return taken < int(beds)


def bed_ends(t: int, minutes: int) -> int:
    """A night's bed runs to ten the next morning (a week's, to ten a week on)."""
    morning = t - minute_of_day(t) + 10 * 60
    if morning <= t:
        morning += DAY
    return morning + (minutes - DAY)
