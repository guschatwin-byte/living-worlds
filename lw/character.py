"""Character: what makes two people in the same spot choose differently.

Stage two of the character engine (docs/character_engine.md). Each person has six lasting LEANINGS, drawn once
by seeded dice from the shares in the pack, and three WANTS that rise through the waking day and ease when
something answers them. In free time the pull of going out is weighed against the pull of staying in; the dice
then choose, favouring the stronger. Every figure is the pack's (`leaning.`, `want.`, `choice.`), every one a
modelling choice with no source, and every choice logs its main reasons.

Nothing here is a fact about anybody. A leaning drawn for one of the real people the directory names is
invented like the rest of what they do (Gus's decision of 4 December 2026), graded so, and left unmarked in what Gus
reads, where only what is genuine is marked (his ruling of 13 December 2026).
"""
from __future__ import annotations

import math
import random

LEANINGS = ("steady", "sociable", "drink", "thrift", "devout", "home", "neighbourly")
LEANING_WORDS = {"steady": "steady", "sociable": "sociable", "drink": "fond of drink", "thrift": "careful with money",
                 "devout": "devout", "home": "home-loving", "neighbourly": "neighbourly"}
LEVELS = ("low", "middling", "high")
WANTS = ("company", "amusement", "drink")
WANT_LEANING = {"company": "sociable", "amusement": None, "drink": "drink"}
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def draw_leanings(agents: list, world, seed: int) -> None:
    """Give everyone who lives or works here their leanings. The dice are their own, so that adding
    character changes nothing else about who a person is."""
    r = random.Random(seed * 71 + 13)
    shares, devout = world.c["leaning.shares"], world.c["leaning.devout"]
    for a in agents:
        if a.visit is not None:
            continue
        for name in LEANINGS:
            sh = devout["churchgoer" if a.churchgoer else "other"] if name == "devout" else shares[name]
            x = r.random()
            a.leanings[name] = 0.0 if x < sh[0] else (0.5 if x < sh[0] + sh[1] else 1.0)
        start = world.c["want.start"]
        for want in WANTS:
            a.wants[want] = float(start) * lean(a, WANT_LEANING[want])


def lean(a, name: str | None) -> float:
    """How strongly a leaning tells: half for low, one for middling, one and a half for high."""
    return 1.0 if name is None else 0.5 + a.leanings.get(name, 0.5)


def in_words(a) -> dict:
    """A person's leanings as words, for their card and for their own mind."""
    return {LEANING_WORDS[k]: LEVELS[int(round(a.leanings[k] * 2))] for k in LEANINGS if k in a.leanings}


def steady_now(a, t: int) -> float:
    """Steadiness as it stands today: someone lately docked for being late is on their guard for a while."""
    s = a.leanings.get("steady", 0.5)
    return min(1.0, s + 0.5) if a.careful_until is not None and t < a.careful_until else s


def favoured(rng: random.Random, score: float, noise: float) -> bool:
    """Dice that favour the stronger pull: true more often the higher the score, never certain either way."""
    return rng.random() < 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, score / max(noise, 1e-9)))))


def _squeeze(x: float) -> float:
    return max(0.0, min(1.0, x))


def tight(a, eng, pints: int) -> float:
    """How much that many pints would hurt the purse, 0 (not at all) to 1 (it is all they have)."""
    pint = eng.world.amount("price.pint_mild")
    spare = eng.balance(a.id) - a.rent - a.arrears
    return _squeeze(pints * pint / max(pint, spare))


def soon(t: int, must_be_up: int) -> float:
    """How near getting-up time is, 0 (ten hours off or more) to 1 (four hours or less)."""
    return _squeeze((10.0 - (must_be_up - t) / 60.0) / 6.0)


def pub_pull(a, eng, t: int, wd: int, must_be_up: int, asked: dict | None) -> tuple[float, list[str]]:
    """The pull of the pub less the pull of staying in, and the two strongest reasons for going."""
    w = eng.world
    c, h, L, W = w.c["choice.pub"], w.c["choice.stay_in"], a.leanings, a.wants
    terms = {"wanted company": c["company"] * W["company"] * lean(a, "sociable"),
             "wanted a drink": c["drink"] * W["drink"] * lean(a, "drink"),
             "wanted a change": c["amusement"] * W["amusement"], f"it was {DAYS[wd]}": c["day"][wd]}
    if asked:
        terms[f"asked along by {eng.agents[asked['by']].name}"] = c["asked"] * lean(a, "sociable") * eng.regard(a.id, asked["by"]) / 50.0
    if w.occasion_near(t):
        terms["it was a night for it"] = c["occasion"]
    drag = (c["cost"] * lean(a, "thrift") * tight(a, eng, 3)
            + c["early_start"] * (0.5 + steady_now(a, t)) * soon(t, must_be_up)
            + c["devout"] * L["devout"] + (c["women"] if a.sex == "f" else 0.0))
    stay_in = h["base"] + h["home"] * L["home"] + h["tired"] * a.fatigue
    kind = a.household.get("kind")
    if kind in ("family", "couple"):                 # someone to go home to: more so for the home-loving
        stay_in += h.get("family", 0.0) * lean(a, "home")
    elif kind == "lodger":                           # and nothing much to stay in for, alone in lodgings
        stay_in -= h.get("lodgings", 0.0)
    why = [k for k, v in sorted(terms.items(), key=lambda kv: (-kv[1], kv[0]))[:2] if v > 0]
    return sum(terms.values()) - drag - stay_in, why


def round_pull(a, eng, t: int, must_be_up: int, friends: int) -> tuple[float, list[str]]:
    """The pull of one more against the pull of going home, for someone already in the pub."""
    w = eng.world
    c, W = w.c["choice.another_round"], a.wants
    terms = {"wanted another": c["drink"] * W["drink"] + c["fond"] * a.leanings["drink"]}
    if friends:
        terms["friends were there"] = c["friends"] * min(friends, 2) * lean(a, "sociable")
    if w.occasion_near(t):
        terms["it was a night for it"] = c["occasion"]
    drag = (c["had"] * a.drink * (0.5 + steady_now(a, t)) + c["early_start"] * (0.5 + steady_now(a, t)) * soon(t, must_be_up)
            + c["cost"] * lean(a, "thrift") * tight(a, eng, 2) + c["tired"] * max(0.0, a.fatigue - 60.0))
    why = [k for k, v in sorted(terms.items(), key=lambda kv: (-kv[1], kv[0]))[:2] if v > 0]
    return sum(terms.values()) - drag, why
