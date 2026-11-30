"""Money, the clock, opening hours, streets and the level-of-detail rule."""
from datetime import date

import pytest

from lw import clock, money
from lw.geo import StreetMap
from lw.hours import Hours
from lw.lod import detail_for, plan_minds, separation


# ---------------------------------------------------------------- money
def test_money_units():
    assert money.lsd(1) == 960 and money.lsd(shillings=1) == 48 and money.lsd(pence=1) == 4


@pytest.mark.parametrize("text,farthings", [
    ("£1", 960), ("43s 6d", 43 * 48 + 24), ("9¾d", 39), ("6d", 24), ("2/6", 120),
    ("10/-", 480), ("£2 3s 6d", 1920 + 144 + 24), ("½d", 2), ("1s", 48),
])
def test_money_parse(text, farthings):
    assert money.parse(text) == farthings


@pytest.mark.parametrize("farthings,text", [
    (0, "0d"), (39, "9¾d"), (960, "£1"), (2088, "£2 3s 6d"), (3, "¾d"), (48, "1s"), (-24, "-6d"),
])
def test_money_format(farthings, text):
    assert money.fmt(farthings) == text


def test_money_round_trip():
    for amount in range(0, 3000, 7):
        assert money.parse(money.fmt(amount)) == amount


def test_money_rejects_nonsense():
    with pytest.raises(ValueError):
        money.parse("three and six")


# ---------------------------------------------------------------- clock
def test_first_day_is_a_saturday():
    assert clock.weekday(0) == 5
    assert clock.fmt(0) == "Sat 1 Jan 1927 00:00"
    assert clock.fmt(clock.tmin(1927, 1, 7, 18, 0)) == "Fri 7 Jan 1927 18:00"


def test_hundred_years_back():
    assert clock.sim_date_for_real(date(2027, 1, 1)) == date(1927, 1, 1)
    assert clock.sim_date_for_real(date(2028, 2, 29)) == date(1928, 2, 29)


def test_sunrise_and_sunset_in_london():
    rise, sett = clock.sun_times(date(1927, 1, 1), 51.51, -0.12)
    assert abs(rise - (8 * 60 + 6)) <= 6          # about 08:06
    assert abs(sett - (16 * 60 + 2)) <= 6         # about 16:02
    rise, sett = clock.sun_times(date(1927, 6, 21), 51.51, -0.12)
    assert abs(rise - (3 * 60 + 43)) <= 6         # about 03:43 GMT
    assert abs(sett - (20 * 60 + 21)) <= 6        # about 20:21 GMT
    assert clock.is_dark(clock.tmin(1927, 1, 1, 7, 0), 51.51, -0.12)
    assert not clock.is_dark(clock.tmin(1927, 1, 1, 12, 0), 51.51, -0.12)


# ---------------------------------------------------------------- hours
PUB = {"pub": {"mon-sat": [[690, 900], [1050, 1380]], "sun": [[750, 870], [1140, 1320]]},
       "night": {"mon": [[1320, 1860]]},
       "all": {"always": True}}


def test_pub_hours():
    h = Hours(PUB)
    sat_noon = clock.tmin(1927, 1, 1, 12, 0)
    assert h.is_open("pub", sat_noon)
    assert h.closes_at("pub", sat_noon) == clock.tmin(1927, 1, 1, 15, 0)
    assert not h.is_open("pub", clock.tmin(1927, 1, 1, 16, 0))            # afternoon gap
    assert h.next_opening("pub", clock.tmin(1927, 1, 1, 16, 0)) == clock.tmin(1927, 1, 1, 17, 30)
    assert not h.is_open("pub", clock.tmin(1927, 1, 2, 11, 45))           # Sunday opens later
    assert h.is_open("pub", clock.tmin(1927, 1, 2, 12, 45))
    assert h.closes_at("pub", clock.tmin(1927, 1, 2, 21, 0)) == clock.tmin(1927, 1, 2, 22, 0)
    assert h.next_opening("pub", clock.tmin(1927, 1, 1, 23, 30)) == clock.tmin(1927, 1, 2, 12, 30)


def test_hours_past_midnight():
    h = Hours(PUB)
    mon_late = clock.tmin(1927, 1, 3, 23, 0)
    tue_early = clock.tmin(1927, 1, 4, 3, 0)
    assert h.is_open("night", mon_late) and h.is_open("night", tue_early)
    assert h.closes_at("night", tue_early) == clock.tmin(1927, 1, 4, 7, 0)
    assert h.opened_at("night", tue_early) == clock.tmin(1927, 1, 3, 22, 0)
    assert not h.is_open("night", clock.tmin(1927, 1, 4, 8, 0))
    assert h.is_open("all", 12345)


# ---------------------------------------------------------------- streets
def little_map():
    return StreetMap({"a": (51.5100, -0.1300), "b": (51.5100, -0.1250), "c": (51.5130, -0.1250),
                      "d": (51.5200, -0.1000)},
                     [("a", "b", "First Street"), ("b", "c", "Second Street")])


def test_routes():
    m = little_map()
    assert m.route("a", "c") == ["a", "b", "c"]
    assert m.distance_m("a", "c") == pytest.approx(m.distance_m("c", "a"))
    assert 330 < m.distance_m("a", "b") < 360                       # 0.005 degrees of longitude here
    assert not m.is_connected()                                     # d is cut off
    with pytest.raises(ValueError):
        m.route("a", "d")
    assert m.point_on_route(["a", "b", "c"], 0.0) == m.junctions["a"]
    assert m.point_on_route(["a", "b", "c"], 1.0) == pytest.approx(m.junctions["c"])


# ---------------------------------------------------------------- detail
def test_level_of_detail():
    knows = {"gus": {"landlady", "boss"}, "landlady": {"gus", "lodger"}, "boss": {"gus"},
             "lodger": {"landlady", "cousin"}, "cousin": {"lodger", "stranger"}, "stranger": {"cousin"}}
    hops = separation("gus", knows)
    assert hops == {"gus": 0, "boss": 1, "landlady": 1, "lodger": 2, "cousin": 3}
    assert [detail_for(h) for h in (0, 1, 2, 3, None)] == ["full", "full", "light", "routine", "routine"]
    minds = plan_minds("gus", knows, together={"stranger"})
    assert minds["stranger"] == "full" and minds["lodger"] == "light" and minds["cousin"] == "routine"
