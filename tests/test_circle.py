"""The people around him (lw/circle.py; ledger job 70). On the stand-ins: no key, no cost."""
import json

import pytest

from lw import circle, mind
from lw import feedback as fb
from lw.arrival import arrive
from lw.build import build
from lw.clock import DAY
from lw.talk import StandInAuthor

SPENT = {"usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}


class Sociable(mind.StandInMind):
    """The stand-in, but he passes the time of day with whoever is about, and answers anyone who comes up to him."""

    def __init__(self):
        self.seen = []

    def decide(self, standing, req):
        self.seen.append(req)
        out = super().decide(standing, req)
        came = [c for c in req.get("come_to_you", ()) if c["still_here"]]
        if came:
            return {**out, "intents": [{"do": "talk", "to": came[0]["id"], "say": "Hello again."}]}
        about = [p for p in req["people_here"] if p["doing"] not in ("sleep", "walk")]
        if about and req["t"] % DAY > 540 and req["t"] % 7 < 4 and out["intents"][0]["do"] in ("idle", "talk"):
            return {**out, "intents": [{"do": "talk", "to": about[req["t"] % len(about)]["id"], "say": "Morning."}]}
        return out


class Keeping(StandInAuthor):
    def __init__(self):
        self.asked, self.words = [], []

    def think(self, req):
        self.asked.append(req)
        return super().think(req)

    def write(self, req):
        self.words.append(req)
        return super().write(req)


@pytest.fixture(scope="module")
def week():
    store, world, eng = build()
    gus = arrive(eng)
    his, author = Sociable(), Keeping()
    out = mind.run_with_mind(eng, 5 * DAY, his, "STAND-IN", author=author)
    assert out["stopped"] is None
    return store, world, eng, gus, his, author


def _events(store, kind):
    return [(t, a, json.loads(d)) for t, a, d in store.db.execute("SELECT t, actor, data FROM event WHERE kind = ? ORDER BY seq", (kind,))]


def test_only_those_he_deals_with_have_minds_and_each_thinks_once_a_day(week):
    store, world, eng, gus, _his, _author = week
    thoughts = _events(store, "circle_thought")
    assert thoughts and len({(t // DAY, a) for t, a, _d in thoughts}) == len(thoughts)
    assert all(t % DAY == world.number("circle.think_at") for t, _a, _d in thoughts)
    spoken = {d["to"] for _t, a, d in _events(store, "said") if a == gus.id}
    bosses = {a for a in (r["boss"] for r in gus.taken_on.values())}
    assert {a for _t, a, _d in thoughts} <= spoken | bosses
    assert len(circle.members(eng, eng.t)) <= world.number("circle.size") == 10
    assert not eng.violations


def test_they_are_shown_only_what_is_theirs(week):
    """Standing rule 4: not where he is, what he has, what he thinks or where he comes from, nor anyone else's thoughts."""
    store, _world, eng, gus, _his, author = week
    for req in author.asked:
        him = json.dumps(req["him"])
        assert "purse" not in him and "bed" not in him and "plan" not in him
        text = json.dumps(req)
        assert "2026" not in text and "2027" not in text and "(placeholder)" not in text
        heard = {x["words"] for x in eng.talks[tuple(sorted((req["person"], gus.id)))]}
        assert {x["said"] for x in req["what_has_passed_between_you"]} <= heard
        assert req["ways"][0]["do"] == "nothing"


def test_he_hears_them_and_never_their_thoughts(week):
    store, world, eng, gus, his, _author = week
    came = [d for _t, a, d in _events(store, "said") if d.get("unasked")]
    assert came and all(d["to"] == gus.id for d in came)
    assert any(r.get("come_to_you") for r in his.seen)                   # and he is shown who has come up to him
    assert not any("He seems decent enough." in json.dumps(r) for r in his.seen)
    from lw.account import lines_of
    lived = "\n".join(lines_of(store, world, eng, gus, -360, 5 * DAY))
    assert "comes up to him and says" in lived and "decent enough" not in lived


def test_what_they_think_tells_on_their_own_words_and_on_nobody_elses(week):
    _store, _world, eng, _gus, _his, author = week
    told = [r for r in author.words if r.get("their_own_mind")]
    assert told and all(r["their_own_mind"].get("what_you_make_of_him") or r["their_own_mind"].get("what_others_have_told_you_of_him") for r in told)
    assert any(not r.get("their_own_mind") for r in author.words)        # a stranger has no view of him


def test_the_same_days_play_back_from_the_log_thoughts_and_all(week):
    store, _world, _eng, _gus, _his, _author = week
    events = [dict(zip(("seq", "t", "kind", "actor", "place", "data"), r)) for r in store.db.execute(
        "SELECT seq, t, kind, actor, place, data FROM event ORDER BY seq")]
    payments = [dict(r) for r in store.db.execute("SELECT * FROM ledger ORDER BY rowid")]
    db2, _w2, eng2 = build()
    arrive(eng2)
    got = fb.replay(eng2, 5 * DAY, events)
    assert got["stopped"] is None
    assert fb.differs(db2, eng2.t0, 10 ** 9, events, payments) is None


def _face_to_face(do, **more):
    """1927 Gus standing in a dining room with its keeper, who means to do something about him."""
    store, world, eng = build()
    gus = arrive(eng)
    eng.run_until(-359)
    pid = next(p for p in world.of_type("dining_rooms") if any(s.job == "dining_room_keeper" for s in eng._staff[p]))
    b = next(s for s in eng._staff[pid] if s.job == "dining_room_keeper")
    for x in (gus, b):
        x.loc = pid
    b.act, gus.act = {}, {"kind": "idle", "t0": 700, "t1": 760, "place": pid}
    b.errand = {"do": do, "t": 330, "say": "A word with you.", **more}
    return store, world, eng, gus, b


def test_a_turn_offered_is_his_and_a_loan_is_owed():
    _s, world, eng, gus, b = _face_to_face("offer_him_work")
    tries = 0
    while b.employer not in gus.taken_on and tries < 20:                  # the dice may say there is no turn to give
        b.errand, b.decisions, tries = {"do": "offer_him_work", "t": 330, "say": "A word."}, b.decisions + 1, tries + 1
        circle.come_up_to_him(eng, b, gus, 700)
    rec = gus.taken_on[b.employer]
    assert rec["boss"] == b.id and rec["next"][0] > 700 and not circle.can_offer(eng, b, gus)
    _s, world, eng, gus, b = _face_to_face("lend_to_him")
    eng.transfer(700, "EXTERNAL", b.id, 2000, "test")
    eng.transfer(700, gus.id, "EXTERNAL", eng.balance(gus.id), "test")
    circle.come_up_to_him(eng, b, gus, 700)
    assert eng.balance(gus.id) > 0 and gus.owes[-1]["to"] == b.id
    assert gus.act["t1"] == 701                                          # he was only passing the time: he turns to them now


def test_a_word_for_him_or_against_him_moves_what_the_listener_thinks():
    for do, up in (("speak_for_him", True), ("speak_against_him", False)):
        _s, _world, eng, gus, b = _face_to_face(do)
        x = next(s for s in eng._staff[b.employer] if s is not b)
        x.loc, x.act = b.loc, {"kind": "work", "t0": 600, "t1": 900, "place": b.loc}
        before = eng.regard(x.id, gus.id)
        for _ in range(20):
            b.errand, b.decisions = {"do": do, "t": 330, "with": x.id, "say": "", "say_if_not": ""}, b.decisions + 1
            circle.at_leisure(eng, b, 700)
        assert (eng.regard(x.id, gus.id) > before) == up and x.told_of and all(y["well"] == up for y in x.told_of)


def test_a_thought_that_does_not_hold_up_comes_to_nothing():
    _s, _world, eng, gus, b = _face_to_face("tell_him")
    eng.talks[tuple(sorted((b.id, gus.id)))] = [{"t": 600, "by": gus.id, "name": gus.name, "words": "Evening.", "at": b.loc}] * 3
    for today in ({"do": "rob_him", "say": "x"}, {"do": "tell_him", "say": ""}, {"do": "look_for_him", "at": "nowhere", "say": "x"},
                  {"do": "speak_for_him", "with": "nobody", "say": "x"}, "not a plan", None):
        eng.pending["circle:" + b.id] = __import__("lw.brainslot", fromlist=["x"]).build_circle_request(eng, b, gus, 700)
        circle.settle(eng, "circle:" + b.id, {"view": "v", "feeling": "same", "today": today, **SPENT})
        assert b.errand is None


def test_someone_who_comes_up_to_him_may_be_a_turning_point():
    from lw import live
    _db, world, _eng = build()
    req = {"t": 600, "you": {}, "here": {}, "come_to_you": [{"id": "p"}]}
    point = live.weigh(world, req, {"intents": [{"do": "talk", "to": "p", "say": "s"}]})
    assert point["area"] == "people" and live.due(world, point, 600, [])
    assert live.weigh(world, req, {"intents": [{"do": "ask_for_work", "to": "p", "say": "s"}]})["area"] == "work"
