"""The person record: what a person carries with them from one day to the next.

Stage one of the character engine (docs/character_engine.md). A person's record is what both kinds of mind,
the routine in code and an outside mind, read: who they are, how they are, and what has happened to them.
Stage one holds the body (hunger, tiredness, drink) and a short memory of notable things. Leanings, wants,
ties and promises come with the later stages.

The memory is never invented: each line is an event the referee logged, kept in the person's own record
(standing rule 3). `in_words` turns one into plain English for a diary, the viewer, or the person's own mind.
"""
from __future__ import annotations

from .clock import fmt

# The kinds of logged event a person would remember.
NOTABLE = {"overslept", "laid_up", "late_for_work", "stayed_away", "went_without", "rent_arrears",
           "casual_work_none", "casual_work_found", "attend"}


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
    if kind == "went_without":
        return "went without a meal"
    if kind == "rent_arrears":
        return "could not pay the rent"
    if kind == "casual_work_none":
        return "looked for a day's work and found none"
    if kind == "casual_work_found":
        return "found a day's work"
    if kind == "attend":
        what = d.get("what") or "church"
        return {"church": "went to church", "show": "went to a show"}.get(what, f"an occasion: {what}")
    return str(kind)


def lately(memory: list, n: int = 5) -> list[str]:
    """The last few things a person remembers, each with its day and hour: for their own mind and nobody else's."""
    return [f"{fmt(m['t'])}: {in_words(m)}" for m in memory[-n:]]
