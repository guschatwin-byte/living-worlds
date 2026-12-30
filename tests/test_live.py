"""Live calls (lw/live.py, tools/live.py; ledger job 60; Gus, 20 December 2026). Everything here runs on the stand-ins:
no key, no cost, and nothing of his private repo."""
import json
import os
import subprocess
import sys

import pytest

from lw import feedback as fb
from lw import live
from lw.clock import DAY

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def _tool(*args, ok=True):
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "live.py"), *args], capture_output=True, text=True, env=ENV)
    assert (r.returncode == 0) == ok, r.stdout + r.stderr
    return r.stdout.strip()


def _json(store, *parts):
    with open(os.path.join(store, "live", *parts), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def played(tmp_path_factory):
    """His first evening and day, played in steps through Gus's own day (1 January 1927 on 1 January 2027), with a
    tap, an answer in his own words and a call left unanswered. Returns the store and what each step said."""
    store = str(tmp_path_factory.mktemp("live") / "store")
    subprocess.run(["git", "init", "-q", "-b", "main", store], check=True, env=ENV)
    subprocess.run(["git", "-C", store, "commit", "-q", "--allow-empty", "-m", "empty"], check=True, env=ENV)
    said = {"off": _tool("step", "stand-in", store, "--now", "2026-12-31T19:00:00")}
    _tool("on", store, "--date", "2027-01-01", "--day", "1")
    said["early"] = _tool("step", "stand-in", store, "--now", "2026-12-31T17:30:00")
    seen = {}
    hours = (["2026-12-31T18:20:00", "2026-12-31T21:20:00"] + [f"2027-01-01T{h:02d}:20:00" for h in range(0, 24, 3)]
             + ["2027-01-02T00:20:00"])            # every three hours, as long as the wait
    for now in hours:
        said[now] = _tool("step", "stand-in", store, "--now", now)
        if os.path.exists(os.path.join(store, "live", "call.json")):
            c = _json(store, "call.json")
            assert c["id"] not in seen
            seen[c["id"]] = {"call": c, "board": _json(store, "board.json"),
                             "waits": _tool("step", "stand-in", store, "--now", now[:14] + "30:00")}   # ten minutes on, no answer yet
            if len(seen) == 1:
                _tool("answer", store, c["id"], "--pick", str(c["order"].index("bolder")))
            elif len(seen) == 2:
                _tool("answer", store, c["id"], "--words", "Ask who is in charge and say I will start now")
            # the third is left: the wait runs out
    return store, said, seen


def test_live_calls_are_off_until_switched_on_and_a_day_does_not_begin_early(played):
    _store, said, _seen = played
    assert "off" in said["off"]
    assert "nothing to play yet" in said["early"]


def test_a_call_keeps_his_own_answer_sealed_until_it_is_closed(played):
    _store, _said, seen = played
    assert len(seen) >= 2, "the stand-in's day should hold at least two turning points"
    for v in seen.values():
        assert "waits for Gus" in v["waits"]
        c, shown = v["call"], [x for x in v["board"]["calls"] if x["id"] == v["call"]["id"]][0]
        assert shown["status"] == "open" and "result" not in shown and "sealed" not in shown and "ways" not in shown
        assert sorted(c["order"]) == sorted(live.KEYS) and len(shown["opts"]) == 3
        assert shown["opts"][c["order"].index("own")] == c["ways"]["own"]["say"]
        assert c["sealed"]["intents"] == c["ways"]["own"]["intents"]


def test_gus_decides_and_the_log_keeps_both(played):
    store, _said, seen = played
    closed = [json.loads(x) for x in open(os.path.join(store, "live", "calls.jsonl"), encoding="utf-8")]
    by_id = {c["id"]: c for c in closed}
    first, second = list(seen)[:2]
    assert by_id[first]["result"] == {"by": "gus", "how": "a tap", "pick": "bolder", "same": False, "nerve": -1}
    assert by_id[second]["result"]["by"] == "gus" and by_id[second]["result"]["how"] == "his own words"
    events, _ = fb.read_history(os.path.join(store, "days", "day-01", "history.jsonl.gz"))
    calls = {c["data"]["call"]["id"]: c["data"] for c in fb.logged_choices(events) if c["data"].get("call")}
    assert calls[first]["intents"] == by_id[first]["ways"]["bolder"]["intents"]          # what Gus chose is what he set out to do
    assert calls[first]["call"]["own"]["intents"] == by_id[first]["sealed"]["intents"]   # and his own answer is kept beside it
    if len(seen) > 2:                                                                    # unanswered: his own went through
        third = list(seen)[2]
        assert by_id[third]["result"]["by"] == "him" and calls[third]["intents"] == by_id[third]["sealed"]["intents"]
    assert len(closed) <= 3 and len({c["area"] for c in closed}) == len(closed)          # three a day at most, spread
    with open(os.path.join(store, "live", "learnt.md"), encoding="utf-8") as f:           # and his mind is given it
        learnt = f.read()
    assert by_id[first]["ways"]["bolder"]["say"] in learnt and by_id[first]["ways"]["own"]["say"] in learnt
    assert "Ask who is in charge and say I will start now" in learnt
    with open(os.path.join(store, "mind.md"), "w", encoding="utf-8") as f:
        f.write("STAND-IN STANDING PART\n")
    from lw import mind
    assert mind.standing_part(os.path.join(store, "mind.md")).endswith(learnt.strip() + "\n")
    os.remove(os.path.join(store, "mind.md"))
    shown = _json(store, "board.json")
    assert shown["score"][by_id[first]["area"]] == {"same": 0, "of": 1}
    tally = shown["tally"]                                # what the front of his dashboard is given: the day, and him now
    assert tally["kind"] == "tally" and tally["on"] is True and tally["areas"] == shown["score"]
    assert tally["day"]["played_on"] in ("2027-01-01", "2027-01-02") and tally["day"]["date"].endswith("January 1927")
    assert set(tally["him"]) == {"clock", "place", "doing", "purse"} and "thought" not in json.dumps(tally)


def test_a_day_played_in_steps_is_one_day_and_plays_back_the_same(played):
    """Standing rule 6: the day played in a dozen steps, each from the tape, is the day a single replay gives."""
    store, said, _seen = played
    assert "diary written" in said["2027-01-02T00:20:00"] and os.path.exists(os.path.join(store, "days", "day-01", "diary.md"))
    from lw.arrival import arrive
    from lw.build import build
    events, payments = fb.read_history(os.path.join(store, "days", "day-01", "history.jsonl.gz"))
    db, _world, eng = build()
    arrive(eng)
    out = fb.replay(eng, DAY, events)
    assert out["stopped"] is None
    assert fb.differs(db, eng.t0, DAY, events, payments) is None


def test_weigh_and_due_follow_the_pack():
    from lw.build import build
    _db, world, _eng = build()
    req = {"t": 10 * 60, "you": {}, "here": {}}
    assert live.weigh(world, req, {"intents": [{"do": "move", "to": "x"}, {"do": "eat", "at": "x", "meal": "m"}]}) is None
    assert live.weigh(world, req, {"intents": [{"do": "move", "to": "x"}, {"do": "ask_for_work", "to": "p", "say": "s"}]})["area"] == "work"
    assert live.weigh(world, req, {"intents": [{"do": "idle", "until": 10 * 60 + 20}]}) is None
    assert live.weigh(world, req, {"intents": [{"do": "idle", "until": 10 * 60 + 90}]})["area"] == "waiting"
    assert live.weigh(world, {**req, "t": 2 * 60}, {"intents": [{"do": "idle", "until": 2 * 60 + 90}]}) is None   # a man resting at night
    point = {"area": "work", "weight": 3}
    assert live.due(world, point, 600, [])
    assert not live.due(world, point, 600, [], left_to_him=("work",))
    assert not live.due(world, point, 600, [{"t": 590, "area": "money"}])                      # too soon after the last
    assert not live.due(world, point, 900, [{"t": 300, "area": "work"}])                       # that area has had its call
    assert not live.due(world, point, 1300, [{"t": 300, "area": "a"}, {"t": 600, "area": "b"}, {"t": 900, "area": "c"}])


def test_his_dashboard_shows_the_call_and_keeps_his_answer_in_its_own_store():
    """One place (Gus, 20 December, 21:55): the call is on his dashboard, read from the page's store, never built in;
    his answer is written there and the task that carries it is started by name."""
    with open(os.path.join(REPO, "viewer", "dashboard.html"), encoding="utf-8") as f:
        page = f.read()
    for hook in ("collection('calls')", "collection('replies')", "'replies/' + open.id", "'Living Worlds: his calls'",
                 "None of these: say it your way", 'id="wire"', "He would have", "How alike you are", 'id="hhead"'):
        assert hook in page, hook
    assert 'class="clock"' not in page                   # Gus, 17 December: "the clock is also unecessary" (trap 78)


def test_a_call_that_cannot_be_put_in_words_does_not_stall_the_world():
    """If his mind's three ways cannot be read, the choice goes through as his own; if Gus's own words cannot be
    turned into steps, they are asked again until the wait runs out, and then his own answer goes through."""
    from lw import mind
    from lw.build import build
    _db, world, _eng = build()

    class Muddled(mind.StandInMind):
        def ways(self, standing, request, reply):
            raise mind.Unreadable("no JSON")

        def told(self, standing, request, words, reply):
            raise mind.Unreadable("no JSON")

    req = {"t": 10 * 60, "you": {"purse": "1s"}, "here": {"name": "A place", "type": "pub", "id": "x"}, "people_here": [], "nearby": []}
    reply = {"thought": "ask", "intents": [{"do": "ask_for_work", "to": "p", "say": "s"}], "model": "m", "usage": {}, "cost_usd": 0.0}
    desk = live.Desk(world, 3, now_t=10 * 60)
    assert desk.settle(req, dict(reply), Muddled(), "S") == reply and desk.opened is None
    desk = live.Desk(world, 3, now_t=10 * 60)
    assert desk.settle(req, dict(reply), mind.StandInMind(), "S") is None and desk.opened["area"] == "work"
    call = desk.opened
    waiting = live.Desk(world, 3, open=call, answer={"words": "do it my way"}, expired=False, now_t=11 * 60)
    with pytest.raises(mind.Unreadable):
        waiting.settle(req, waiting.held(req), Muddled(), "S")
    over = live.Desk(world, 3, open=call, answer={"words": "do it my way"}, expired=True, now_t=14 * 60)
    out = over.settle(req, over.held(req), Muddled(), "S")
    assert out["intents"] == reply["intents"] and out["call"]["by"] == "him" and over.closed[0]["result"]["by"] == "him"


def test_the_days_own_code_is_copied_beside_his_store_where_it_finds_his_mind(tmp_path):
    """Ledger job 66: when the code changed during day 12, the step ran again on the day's own code from a copy in the
    temporary folder; that code looks for his mind beside itself, found nothing, and every step failed from 20:09 on
    23 December. The copy now goes beside his store, as the repo itself does."""
    import importlib.util
    from lw import mind
    spec = importlib.util.spec_from_file_location("live_tool", os.path.join(REPO, "tools", "live.py"))
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    store = tmp_path / "living-worlds-gus"
    tree = tool._pin_tree(str(store), "0123456789abcdef")
    assert os.path.dirname(tree) == str(tmp_path)
    # the repo finds his mind beside itself; a copy beside the store finds it in the same place
    assert mind.DEFAULT_FILE == os.path.join(os.path.dirname(REPO), "living-worlds-gus", "mind.md")
    assert os.path.join(os.path.dirname(tree), "living-worlds-gus", "mind.md") == str(store / "mind.md")
    # a store given as a relative path, as the hourly task gives it, ends in the same place
    here = os.getcwd()
    try:
        os.chdir(store.parent)
        assert os.path.dirname(tool._pin_tree("living-worlds-gus", "0123456789abcdef")) == str(tmp_path)
    finally:
        os.chdir(here)


@pytest.fixture(scope="module")
def afresh(played, tmp_path_factory):
    """Ledger job 62. The day played above, taken as a rehearsal of one day; the fresh start set for the 3rd, so that
    the rehearsal's last day would be the 1st and he arrives again on the evening of the 2nd."""
    import shutil
    store = str(tmp_path_factory.mktemp("fresh") / "store")
    shutil.copytree(played[0], store)
    said = {"set": _tool("fresh", store, "--date", "2027-01-03")}
    for now in ("2027-01-02T00:40:00", "2027-01-02T09:20:00", "2027-01-02T18:40:00"):
        said[now] = _tool("step", "stand-in", store, "--now", now)
    return store, said


def test_the_fresh_start_sets_the_rehearsal_aside_whole(played, afresh):
    before, (store, said) = played[0], afresh
    assert "set aside" in said["2027-01-02T00:40:00"] and "nothing to play yet" in said["2027-01-02T09:20:00"]
    kept = os.path.join(store, "rehearsal", "days", "day-01")
    for name in os.listdir(os.path.join(before, "days", "day-01")):
        with open(os.path.join(before, "days", "day-01", name), "rb") as a, open(os.path.join(kept, name), "rb") as b:
            assert a.read() == b.read(), name                       # a day Gus has read is never changed
    assert os.path.exists(os.path.join(store, "rehearsal", "live", "calls.jsonl"))
    assert not os.path.exists(os.path.join(store, "days"))
    saves = subprocess.run(["git", "-C", store, "ls-tree", "--name-only", "rehearsal-saves"], capture_output=True, text=True).stdout
    assert "day-01.db.gz" in saves                                  # and its last whole save can still be picked up
    assert not subprocess.run(["git", "-C", store, "ls-tree", "--name-only", "saves"], capture_output=True, text=True).stdout


def test_he_arrives_again_in_a_world_made_new(afresh):
    store, said = afresh
    cfg, now = _json(store, "on.json"), _json(store, "now.json")
    assert cfg["run"] == "live" and cfg["anchor"] == {"day": 1, "date": "2027-01-03"} and cfg["fresh"]["began"]
    assert now["day"] == {"n": 1, "date": "Friday 31 December 1926", "played_on": "2027-01-02"}     # the evening before day 1
    assert _json(store, "call.json")["t"] <= -350                   # his first turning point, minutes after six on New Year's Eve
    shown = _json(store, "board.json")
    assert all(c["id"].startswith("live-") for c in shown["calls"])   # a call is never taken for one of the rehearsal's
    old = [json.loads(x) for x in open(os.path.join(store, "rehearsal", "live", "calls.jsonl"), encoding="utf-8")]
    assert shown["tally"]["areas"] == live.score(old)               # how alike the two are carries over
    assert _tool("fresh", store, "--date", "2027-02-01", ok=False).startswith("NOTHING SET")


def test_none_of_the_rehearsals_moments_goes_with_him_and_they_are_kept_aside(afresh):
    """Gus, 30 December 2026 (job 74): "Clear every moment from the 18-day trial out of learnt.md, or reword them so
    they name nobody." None goes with him; the rehearsal keeps them."""
    store, _said = afresh
    assert not os.path.exists(os.path.join(store, "live", "pictured.md"))
    path = os.path.join(store, "live", "learnt.md")
    learnt = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    assert "asked to picture" not in learnt and "Ask who is in charge and say I will start now" not in learnt
    with open(os.path.join(store, "rehearsal", "live", "learnt.md"), encoding="utf-8") as f:
        assert "Ask who is in charge and say I will start now" in f.read()            # kept, with the rest of the rehearsal
    call = {"situation": "You are in the Lamb and Flag. Harry says to ask at Savoy Hill.", "result": {"by": "gus", "same": False, "pick": "bolder"},
            "ways": {"own": {"say": "Go home."}, "bolder": {"say": "Ask Mr Bates, then Harry Bates, for the Lamb and Flag's key."}}}
    text = live.pictured([call], 5, {"Lamb and Flag": "pub"}, {"Harry Bates": "barman at Lamb and Flag", "Ann Hill": "typist at the BBC"})
    assert "You are in the pub. The barman says to ask at Savoy Hill." in text
    assert "Ask the barman, then the barman, for the pub's key." in text


def test_nothing_is_played_if_the_saves_do_not_match_the_days(played, tmp_path):
    """If the whole saves cannot be read, a step must not begin him again from his arrival and write over his days."""
    import shutil
    store = str(tmp_path / "store")
    shutil.copytree(played[0], store)
    subprocess.run(["git", "-C", store, "branch", "-D", "saves"], check=True, capture_output=True, env=ENV)
    assert "NOTHING PLAYED" in _tool("step", "stand-in", store, "--now", "2027-01-02T10:20:00", ok=False)
