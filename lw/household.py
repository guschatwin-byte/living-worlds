"""Households: who a person lives with, who depends on them, and what that does to their week.

Stage three of the character engine (docs/character_engine.md). Each person who lives or works in the district is
given a household by seeded dice: single, married or widowed, by their age and sex, from the 1921 census; children
at home, from the same census; and for the single, whether they live in at work, with their parents, or in lodgings.

The others in the household (a wife at home, children, parents) are COUNTED, NOT SIMULATED: they do not walk the
streets, shop or speak. What the household changes is the person: what leaves their purse on payday and whether
that is enough, who gets them up in the morning, and what there is to go home to.

Everything here is invented for the person it is drawn for, real people included (Gus, 4 December 2026), with one
exception: where the directory prints "Mrs" or "Miss" before a real person's name, that is kept.
"""
from __future__ import annotations

import math
import random


def _band(table: list, age: int):
    """The entry for an age in a table of [oldest age it covers, value] rows."""
    for upper, value in table:
        if age <= upper:
            return value
    return table[-1][1]


def _poisson(r: random.Random, mean: float) -> int:
    limit, k, p = math.exp(-mean), 0, 1.0
    while True:
        p *= r.random()
        if p <= limit:
            return k
        k += 1


def draw_households(agents: list, world, seed: int) -> None:
    """Give everyone who lives or works here a household. The dice are their own (four throws a person, always),
    so that adding households changes nothing else about who anybody is."""
    r = random.Random(seed * 89 + 17)
    c = world.c
    for a in agents:
        if a.visit is not None:
            continue
        x, y, z, n = r.random(), r.random(), r.random(), r.random()
        title = a.name.split()[0].rstrip(".") if a.named_in else ""
        married, widowed = _band(c["household.married_men" if a.sex == "m" else "household.married_working_women"], a.age)
        if title == "Miss":
            status = "single"
        elif title == "Mrs":                         # married or widowed: which, the directory does not say
            status = "married" if x < married / max(married + widowed, 1e-9) else "widowed"
        else:
            status = "married" if x < married else ("widowed" if x < married + widowed else "single")
        children = 0
        if status != "single":
            key = {("m", "married"): "married_men", ("m", "widowed"): "widowers",
                   ("f", "married"): "married_women", ("f", "widowed"): "widows"}[(a.sex, status)]
            children = min(8, _poisson(random.Random(int(n * 2 ** 53)), _band(c["household.children_mean"][key], a.age)))
        lives_in, beyond = a.home == a.employer, world.premises[a.home].type == "gateway"
        if status == "married" or children:
            kind = "family" if children else "couple"
        elif lives_in:
            kind = "lives_in"
        elif status == "single" and beyond and y < _band(c["household.single_with_parents"], a.age):
            kind = "with_parents"
        else:
            kind = "lodger"
        a.household = {"status": status, "kind": kind, "children": children,
                       "printed": title if title in ("Mrs", "Miss") else "",
                       "someone_at_home": kind in ("couple", "with_parents", "lives_in") or status == "married"}


def in_words(a) -> str:
    """A person's household in plain English, for their card and for their own mind."""
    h = a.household
    if not h:
        return ""
    kids = h["children"]
    brood = f"{kids} child{'ren' if kids != 1 else ''}"
    if h["status"] == "married":
        if a.sex == "m":
            return "married; wife" + (f" and {brood}" if kids else "") + " at home"
        return "married" + (f"; {brood} at home" if kids else "")
    if h["status"] == "widowed":
        return ("widower" if a.sex == "m" else "widow") + (f"; {brood} at home" if kids else "")
    return {"lives_in": "single; lives in at work", "with_parents": "single; lives with parents",
            "lodger": "single; in lodgings"}[h["kind"]]


def keeps_others(a) -> bool:
    """Does anyone at home depend on what this person brings in?"""
    return bool(a.household) and a.household["kind"] in ("family", "couple")


def hand_over(a, eng) -> dict:
    """What leaves a person's purse on payday for the household, and whether it is enough.

    With others to keep: a share of what is spare (the old stand-in share, more for the home-loving, less for
    those who are not), set against what the household needs. Where it falls short, someone of middling or
    high home-lovingness gives up pocket money to make it up, as far as they can: family first. Someone who
    is not home-loving keeps their pocket money, and the family goes short. On their own: board to their
    parents or their lodgings, or something sent home."""
    w = eng.world
    c, h = w.c, a.household
    home = int(round(a.leanings.get("home", 0.5) * 2))
    lives_in, beyond = a.home == a.employer, eng.lives_outside(a)
    if lives_in:
        spare, base = a.wage, w.number("share.household_live_in")
    elif beyond:
        spare, base = max(0, a.wage - 6 * w.amount("price.fare_return")), w.number("share.keep_commuter")
    else:
        spare, base = max(0, a.wage - a.rent - 21 * w.amount("price.meal_home")), w.number("share.household_renter")
    out = {"handed": 0, "need": 0, "made_up": 0, "short": 0, "what": "housekeeping"}
    if keeps_others(a):
        need_of = c["household.need"]
        need = need_of["child"] * h["children"]
        if a.sex == "m" and h["status"] == "married":
            need += need_of["wife"]
        if beyond and (a.sex == "m" or h["status"] == "widowed"):       # the rent and their own food at home are in it too
            need += need_of["rent_beyond"] + need_of["own_food"]
        handed = int(spare * min(c["household.most_share"], base + c["household.hand_over_adjust"][home]))
        if handed < need and home >= 1:
            top = min(need, int(spare * c["household.most_share"]))
            out["made_up"] = max(0, top - handed)
            handed += out["made_up"]
        out.update(handed=handed, need=need, short=max(0, need - handed))
    elif h["kind"] == "with_parents":
        out.update(handed=int(spare * (c["household.board_share"] + c["household.board_adjust"][home])), what="board, to their mother")
    elif lives_in:
        out.update(handed=int(a.wage * c["household.live_in_sends"][home]), what="sent home")
    elif beyond:
        out.update(handed=int(spare * c["household.lodgings_share"]), what="board and lodging")
    else:
        out.update(handed=int(spare * c["household.lodger_sends"][home]), what="sent home")
    return out
