"""January 1927 day by day: the weather a person is shown and the news in a paper he buys (lw/spine.py)."""
import re

from lw import edge, spine
from lw.arrival import arrive
from lw.brainslot import build_request
from lw.build import build
from lw.clock import DAY

GUS = "gus-1927"


def test_every_line_of_the_spine_has_a_source_and_no_racing_and_the_weather_is_words_not_figures():
    store, world, eng = build()
    rows = store.db.execute("SELECT key, grade, source_id FROM const WHERE key LIKE 'spine.19%'").fetchall()
    assert len(rows) >= 60 and all(r["grade"] and r["source_id"] != "general-knowledge" for r in rows)
    text = " ".join(str(world.c[r["key"]]) for r in rows).lower()
    for word in ("racing", "handicap", "steeplechase", "odds"):          # Gus, 20 December: no horses
        assert word not in text
    days = [spine.weather_words(world, d * DAY + 600) for d in range(0, 31)]
    assert all(days) and not any(re.search(r"\d", w) for w in days)
    assert "hard frost" in spine.weather_words(world, 19 * DAY + 600)             # 20 January: the coldest night
    assert spine.weather_words(world, 8 * DAY + 600) == "mild for the time of year"   # 9 January
    assert spine.weather_words(world, 40 * DAY) is None                            # nothing for February yet


def test_a_paper_bought_carries_that_days_news_and_football_and_nobody_sees_it_without_buying():
    store, world, eng = build()
    gus = arrive(eng)
    seller = next(pid for pid in sorted(world.premises) if edge.sells_papers(world, pid) and world.is_open(pid, 9 * DAY + 600))
    t = 9 * DAY + 600                                   # Monday 10 January, ten in the morning
    gus.loc = seller
    before = build_request(eng, gus, t)
    assert "paper" not in before["you"] and before["weather"]
    eng.transfer(t, "bank", gus.id, 240, "test") if eng.balance(gus.id) < 4 else None
    assert edge.buy_paper(eng, gus, seller, t)
    shown = build_request(eng, gus, t)["you"]["paper"]
    assert shown["football"]["what"].startswith("The Cup, third round")
    assert "Sheffield United 2, Arsenal 3" in shown["football"]["results"] and len(shown["football"]["results"]) == 12
    eng.flush()
    row = store.db.execute("SELECT data FROM event WHERE kind = 'bought_paper' ORDER BY seq DESC").fetchone()
    assert "spine.1927-01-10.football" in row["data"]
    assert "news" not in build_request(eng, gus, t + DAY)["you"].get("paper", {})      # yesterday's paper is gone
    t2 = 18 * DAY + 600                                 # Wednesday 19 January
    gus.loc = seller
    assert edge.buy_paper(eng, gus, seller, t2)
    news = build_request(eng, gus, t2)["you"]["paper"]["news"]
    assert any("Chaplin" in n for n in news) and len(news) == 2
