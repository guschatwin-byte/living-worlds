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


MONTH_NAMES = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December")
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def sign_of(month: int, day: int, dates: list) -> str:
    """The sign a birthday falls under. `dates` is the pack's list of [sign, "MM-DD" its first day]."""
    starts = sorted(((int(d[:2]), int(d[3:])), name) for name, d in dates)
    under = [name for start, name in starts if start <= (month, day)]
    return under[-1] if under else starts[-1][1]          # early January belongs to the sign that began in December


def draw_birthdays(agents: list, world, seed: int) -> None:
    """Give everyone who lives or works here a birthday and its sign (ledger job 16; Gus, 9 December 2026). A real
    birthday the pack holds with its source is used (Gus: "If people have known real birthdays, then we should use
    their real birthday"); everyone else's is drawn by dice of its own, any day of an ordinary year as likely as
    another. 29 February is never drawn."""
    r = random.Random(seed * 73 + 29)
    dates, known = world.c["sign.dates"], world.c.get("sign.known_birthdays") or {}
    for a in agents:
        if a.visit is not None:
            continue
        n = r.randrange(365)                              # drawn for everyone, so a real birthday moves nobody else's
        real = known.get(a.name) if a.named_in else None
        if real:
            month, day = int(real["born"][-5:-3]), int(real["born"][-2:])
            a.born_from = str(real["source"])
        else:
            month = 0
            while n >= MONTH_DAYS[month]:
                n -= MONTH_DAYS[month]
                month += 1
            month, day = month + 1, n + 1
        a.birthday, a.sign = [month, day], sign_of(month, day, dates)


def carry_signs_over(agents: list, world, seed: int) -> int:
    """Star signs for a world made before job 16 (ledger job 53; Gus, 20 December 2026: "Star sign stuff should be
    running now"). Everyone who lives or works here is given the birthday and sign a world made today gives them (the
    same dice as draw_birthdays), and each of their leanings is read again from its own die with the sign's shift, as
    draw_leanings reads it. A leaning is read again only where its die, read without a sign, gives what the person
    has, so a character the dice do not account for is left alone. Their wants and all else about them stay as they
    are. `agents` must be in the order the people-maker made them. Returns how many leanings changed."""
    draw_birthdays(agents, world, seed)
    size = world.c.get("sign.size")
    if not size:
        return 0
    r = random.Random(seed * 71 + 13)                       # draw_leanings' own dice, in its own order
    shares, devout = world.c["leaning.shares"], world.c["leaning.devout"]
    changed = 0
    for a in agents:
        if a.visit is not None:
            continue
        for name in LEANINGS:
            sh = devout["churchgoer" if a.churchgoer else "other"] if name == "devout" else shares[name]
            x = r.random()
            read = lambda s: 0.0 if x < s[0] else (0.5 if x < s[0] + s[1] else 1.0)   # noqa: E731
            if a.sign and a.leanings.get(name) == read(sh):
                now = read(shifted(sh, sign_way(world, a.sign, name), size))
                changed += now != a.leanings[name]
                a.leanings[name] = now
    return changed


def shifted(sh: list, way: str | None, size: dict) -> list:
    """The shares of low, middling and high for a leaning, as a sign shifts them. Gus, 10 December 2026: "it's more
    likely they'd be outgoing, but it's not impossible to get a shy Leo". Up: high is `more` times as likely and low
    `less` times; down, the reverse; middling takes up the rest."""
    if way is None:
        return list(sh)
    low, mid, high = sh
    if way == "up":
        low, high = low * size["less"], high * size["more"]
    else:
        low, high = low * size["more"], high * size["less"]
    over = low + high
    if over > 1.0:
        low, high = low / over, high / over
    return [low, max(0.0, 1.0 - low - high), high]


def sign_way(world, sign: str | None, leaning: str) -> str | None:
    rule = (world.c.get("sign.leanings") or {}).get(sign) if sign else None
    if not rule:
        return None
    return "up" if leaning in rule.get("up", ()) else "down" if leaning in rule.get("down", ()) else None


def draw_leanings(agents: list, world, seed: int) -> None:
    """Give everyone who lives or works here their leanings. The dice are their own, so that adding
    character changes nothing else about who a person is. A person's sign, if they have one, shifts the shares the
    dice are read against (job 16); the dice themselves are the same ones as before."""
    r = random.Random(seed * 71 + 13)
    shares, devout = world.c["leaning.shares"], world.c["leaning.devout"]
    size = world.c.get("sign.size")
    for a in agents:
        if a.visit is not None:
            continue
        for name in LEANINGS:
            sh = devout["churchgoer" if a.churchgoer else "other"] if name == "devout" else shares[name]
            if size and a.sign:
                sh = shifted(sh, sign_way(world, a.sign, name), size)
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
