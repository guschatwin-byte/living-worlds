"""What the replay page is given of each place (lw/export.py)."""
from lw.cli import _run
from lw.export import export_days


def test_the_replay_page_gets_each_places_address_and_position():
    # A comment written over them on 13 December swallowed both, and the page then drew no place at all (job 52).
    store, world, eng, _status, _secs = _run(0, 1927, timeline=True)
    data = export_days(store, world, eng, [-1])
    assert data["premises"]
    assert all("a" in p and isinstance(p["xy"], list) and len(p["xy"]) == 2 for p in data["premises"])
    assert not any("(placeholder)" in p["n"] for p in data["premises"])
