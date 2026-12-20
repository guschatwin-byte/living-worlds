"""London after dark: the evening's crowd and the constables' beats (lw/afterdark.py)."""
from lw.build import build
from lw.clock import DAY


def test_an_evening_brings_an_audience_that_goes_home_and_constables_walk_their_beats_with_the_station_manned():
    store, world, eng = build()
    station = next(pid for pid, p in world.premises.items() if p.type == "police_station")

    def visitors_at(kinds):
        return sum(1 for a in eng.agents.values() if a.visit is not None and a.act.get("kind") == "attend"
                   and world.premises[a.act["place"]].type in kinds)

    out_on_beat = set()
    seen_points = set()
    for minute in range(2 * DAY + 20 * 60, 3 * DAY + 6 * 60, 20):          # Monday evening to Tuesday morning
        eng.run_until(minute)
        for a in eng.agents.values():
            if a.act.get("beat"):
                out_on_beat.add(a.id)
                seen_points.add(a.act["place"])
                assert a.job == "constable" and a.act["place"] != station
        if minute == 2 * DAY + 20 * 60 + 40:                                # 20:40: the house is in
            assert visitors_at({"theatre"}) > 500
        if minute == 2 * DAY + 23 * 60 + 20:                                # 23:20: out, and not all gone straight home
            assert visitors_at({"theatre"}) == 0
            assert visitors_at({"coffee_stall", "square", "station", "tube_station", "restaurant", "corner_house"}) > 50
        if minute == 3 * DAY + 2 * 60:                                      # two in the morning: the visitors are gone
            assert not any(a.visit is not None and a.loc != a.home for a in eng.agents.values())
    assert len(out_on_beat) >= 5 and len(seen_points) >= 10                 # more than one man, more than one round
    eng.run_until(3 * DAY + 20 * 60)
    eng.flush()
    assert not eng.violations
    left = store.db.execute("SELECT COUNT(*) FROM event WHERE kind = 'unattended' AND place = ?", (station,)).fetchone()[0]
    assert left == 0                                                        # someone is always at the station
    sunday = store.db.execute("SELECT COUNT(*) FROM event WHERE kind = 'evening_crowd' AND t >= ? AND t < ?", (DAY, 2 * DAY)).fetchone()[0]
    assert sunday == 0                                                      # the theatres are shut on Sunday
