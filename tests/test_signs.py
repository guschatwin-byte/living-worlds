"""Star signs (ledger job 16). Gus's idea of 9 December 2026: every person gets a birthday, and with it a sign, and the
sign shifts the odds of who they turn out to be. His rulings: a real birthday where one is known (9 December); a sign
leans the dice and never decides ("it's not impossible to get a shy Leo", 10 December); both ends of the coin (10
December); the size as proposed, and the signs may move the district's shares (13 December)."""
import json

import pytest

from lw.build import build
from lw.character import LEANINGS, draw_birthdays, shifted, sign_of, sign_way
from lw.clock import DAY, tmin


@pytest.fixture(scope="module")
def made():
    return build()


def test_the_fixed_dates_give_each_day_one_sign(made):
    _s, world, _e = made
    dates = world.c["sign.dates"]
    assert len(dates) == 12
    for (m, d), want in {(3, 21): "aries", (3, 20): "pisces", (1, 1): "capricorn", (12, 31): "capricorn", (12, 21): "sagittarius",
                         (1, 19): "capricorn", (1, 20): "aquarius", (7, 23): "leo", (8, 22): "leo", (8, 23): "virgo"}.items():
        assert sign_of(m, d, dates) == want, (m, d)


def test_everyone_has_a_birthday_and_the_same_seed_gives_the_same_ones(made):
    _s, world, eng = made
    res = eng.residents
    assert all(a.birthday and 1 <= a.birthday[0] <= 12 and a.sign == sign_of(*a.birthday, world.c["sign.dates"]) for a in res)
    assert all(a.birthday != [2, 29] for a in res)
    assert all(a.birthday is None for a in eng.agents.values() if a.visit)        # a crowd, not characters
    _s2, _w2, eng2 = build()
    assert [(a.id, a.birthday, a.sign, a.leanings) for a in eng2.residents] == [(a.id, a.birthday, a.sign, a.leanings) for a in res]
    per = {}
    for a in res:
        per[a.sign] = per.get(a.sign, 0) + 1
    assert len(per) == 12 and min(per.values()) > len(res) / 12 * 0.75             # spread over the year
    card = res[0].card()
    assert card["sign"] == res[0].sign and card["birthday_is"].startswith("invented")


def test_a_sign_leans_the_dice_and_never_decides(made):
    _s, world, eng = made
    res, size, base = eng.residents, world.c["sign.size"], world.c["leaning.shares"]["sociable"]
    share = lambda sign, lv: (lambda g: sum(1 for a in g if a.leanings["sociable"] == lv) / len(g))([a for a in res if a.sign == sign])  # noqa: E731
    assert shifted(base, "up", size)[2] == pytest.approx(0.375) and shifted(base, "down", size)[0] == pytest.approx(0.375)
    assert shifted(base, None, size) == base and sum(shifted([0.7, 0.3, 0.0], "down", size)) == pytest.approx(1.0)
    assert share("leo", 1.0) > share("taurus", 1.0) > share("capricorn", 1.0)       # up, untouched, down
    assert share("leo", 0.0) > 0.05                                                 # Gus: "a shy Leo" is not impossible
    assert share("capricorn", 1.0) > 0.05                                           # nor an outgoing Capricorn


def test_every_leaning_is_pushed_both_ways_across_the_twelve(made):
    _s, world, _e = made
    rules = world.c["sign.leanings"]
    assert set(rules) == {name for name, _d in world.c["sign.dates"]}
    for leaning in LEANINGS:
        ways = {sign_way(world, sign, leaning) for sign in rules}
        assert {"up", "down"} <= ways, leaning                                      # standing rule 10
    assert all(not (set(r["up"]) & set(r["down"])) and set(r["up"]) | set(r["down"]) <= set(LEANINGS) for r in rules.values())


def test_a_real_birthday_is_used_where_the_pack_holds_one_and_moves_nobody_elses(made):
    _s, world, eng = made
    real = next(a for a in eng.residents if a.named_in)
    other = [(a.id, a.birthday) for a in eng.residents if a is not real]
    world.c["sign.known_birthdays"] = {real.name: {"born": "1880-08-01", "source": "a test"}}
    try:
        agents = list(eng.agents.values())
        draw_birthdays(agents, world, eng.seed)
        assert real.birthday == [8, 1] and real.sign == "leo" and real.born_from == "a test"
        assert real.card()["birthday_is"] == "from a test"
        assert [(a.id, a.birthday) for a in eng.residents if a is not real] == other
    finally:
        world.c["sign.known_birthdays"] = {}
        real.born_from = None
        draw_birthdays(list(eng.agents.values()), world, eng.seed)


def test_people_turn_a_year_older_on_their_birthday():
    store, world, eng = build()
    born = [a for a in eng.residents if a.birthday == [1, 2] and a.age is not None]
    assert born
    ages = {a.id: a.age for a in born}
    eng.run_until(tmin(1927, 1, 2, 0, 5))
    eng.flush()
    rows = {r[0]: json.loads(r[1]) for r in store.db.execute("SELECT actor, data FROM event WHERE kind = 'birthday'")}
    first = {a.id for a in eng.residents if a.birthday == [1, 1]}                 # the midnight before: New Year's Day
    assert set(rows) == set(ages) | first and all(a.age == ages[a.id] + 1 == rows[a.id]["age"] for a in born)
