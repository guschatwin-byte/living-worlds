"""What the people he speaks to know and can give (ledger job 72; lw/people.py).

Gus, 30 December 2026, 11:35: "Each knows their own workplace and patch, and can give a name, a fact or a small favour.
What they say is written into the world and stays true. What they say must agree with the world." His decision A:
invented is allowed if plausible, marked as invented, and fixed once said. Each test holds both sides (rule 10).
"""
import json

from lw import circle, hiring, people, talk
from lw.arrival import arrive
from lw.brainslot import build_circle_request
from lw.build import build
from lw.clock import DAY, tmin
from lw.feedback import ReplayAuthor
from lw.talk import StandInAuthor

from test_own import _at, _run


def _world():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    return world, eng, gus


def _keeper_and_other(eng, world):
    """A place open at noon on a Monday with the one who takes people on at work, and someone beside them who does not."""
    for pid in sorted(world.premises):
        cfg = hiring.config(world, pid)
        staff = eng._staff.get(pid, ())
        if cfg and len(staff) >= 2 and world.is_open(pid, tmin(1927, 1, 3, 12, 30)):
            keepers = [s for s in staff if s.job in cfg["by"]]
            others = [s for s in staff if s.job not in cfg["by"]]
            if keepers and others:
                return pid, keepers[0], others[0]
    raise AssertionError("no such place")


def test_whoever_writes_their_words_is_told_who_takes_people_on_and_what_lies_round_about():
    world, eng, gus = _world()
    pid, keeper, other = _keeper_and_other(eng, world)
    t = tmin(1927, 1, 3, 12, 30)
    mine = talk.request(eng, gus, keeper, "Is there work going?", t)
    theirs = talk.request(eng, gus, other, "Is there work going?", t)
    assert mine["your_workplace"]["you_take_people_on_here"] is True          # the cook of 5 January: he is the one
    assert theirs["your_workplace"]["you_take_people_on_here"] is False
    named = theirs["your_workplace"]["who_takes_people_on_here"]
    assert keeper.name in {k["name"] for k in named} and "casual_work_given_here" in theirs["your_workplace"]
    assert all(p["walk_minutes"] <= world.number("people.patch_minutes") and p["id"] in world.premises for p in mine["your_patch"])
    assert mine["your_patch"] and gus.id not in {x["id"] for x in mine["people_you_know"]}
    assert "(placeholder)" not in json.dumps(mine)
    assert "your_workplace" in talk.AUTHOR_BRIEF and "already_true" in talk.AUTHOR_BRIEF     # the brief leans on them
    assert "no words in such a person's mouth" in talk.AUTHOR_BRIEF                            # rule 2 holds


def test_what_someone_tells_and_gives_him_is_kept_stays_true_and_goes_through_the_referee():
    world, eng, gus = _world()
    pid, keeper, other = _keeper_and_other(eng, world)
    _at(eng, gus, pid, tmin(1927, 1, 3, 12, 30))
    other.loc, other.act = pid, {"kind": "work", "t0": eng.t, "t1": eng.t + 600, "place": pid}
    patch = people.patch(eng, other)
    place = patch[0]["id"]
    out = {"reply": f"You want {keeper.name}. And try over the way.", "model": "test", "usage": {}, "cost_usd": 0.0,
           "true_now": ["The governor does the books on a Monday morning and will see nobody before eleven."],
           "gives": {"name": keeper.id, "place": place, "favour": "something_to_eat"}}
    hunger = gus.hunger = 60.0
    eng.submit(gus.id, [{"do": "talk", "to": other.id, "say": "Who should I see about work?"}])
    (key,) = [k for k in eng.pending if k.startswith("author:")]
    req = eng.pending[key]
    eng.submit_reply(key, out)
    (fact,) = eng.said_true
    assert fact["by"] == other.id and fact["place"] == pid and "Monday morning" in fact["text"]
    assert keeper.id in eng.knows[gus.id] and gus.own["heard_of"][keeper.id]["by"] == other.id
    assert place in gus.known_places
    events = {k: json.loads(d) for _s, _t, k, who, _p, d in eng._events if k in ("replied", "was_given")}
    assert events["replied"]["invented"] is True and events["replied"]["true_now"] == out["true_now"]
    favour = events["was_given"]["favour"]
    assert (gus.hunger < hunger) == favour["granted"]                           # the dice decide the favour: given or not
    # it stays true: whoever speaks for that place next is shown it, and so is the same person
    assert _run(eng, eng.t + 30) == "waiting"
    assert fact["text"] in talk.request(eng, gus, keeper, "Morning.", eng.t)["already_true"]
    assert fact["text"] in talk.request(eng, gus, other, "Morning.", eng.t)["already_true"]
    you = eng.pending[gus.id]["you"]
    (row,) = [p for p in you["people_you_know"] if p["id"] == keeper.id]
    assert "never_spoken" in row or row.get("times_you_have_spoken_to_them")   # he knows of the keeper by name now
    assert any("named " + keeper.name in line for line in you["today_so_far"])
    # an id that is not theirs to give is not given; a second telling of the same fact is not kept twice
    stranger = next(b for b in eng.agents.values() if b.employer != pid and b.id not in eng.knows.get(other.id, ()) and b.mind != "external")
    assert people.give(eng, other, gus, {"name": stranger.id, "place": "no-such-place"}, eng.t) == {}
    assert people.keep_true(eng, other, gus, out["true_now"], eng.t) == [] and len(eng.said_true) == 1
    # a replay hands the same words, facts and gifts back
    again = ReplayAuthor([{"t": req["t"], "by": other.id, "kind": "replied", "data": events["replied"]}]).write(req)
    assert again["true_now"] == out["true_now"] and again["gives"] == out["gives"]


def test_the_stand_in_gives_nothing_and_a_fresh_world_has_nothing_said():
    world, eng, gus = _world()
    assert eng.said_true == []
    out = StandInAuthor().write({"before": []})
    assert "true_now" not in out and "gives" not in out


def test_the_people_around_him_are_shown_reasons_of_their_own_and_when_they_last_acted():
    world, eng, gus = _world()
    pid, keeper, other = _keeper_and_other(eng, world)
    t = tmin(1927, 1, 4, 5, 30)
    req = build_circle_request(eng, keeper, gus, t)
    assert req["days_since_you_did_anything_about_him"] == "you never have"
    assert any("take people on" in r for r in req["reasons_you_might_have"])   # they could offer him a turn
    plain = build_circle_request(eng, other, gus, t)
    assert not any("take people on at your place" in r for r in plain.get("reasons_you_might_have", ()))
    eng.pending["circle:" + keeper.id] = req
    circle.settle(eng, "circle:" + keeper.id, {"view": "A willing lad.", "feeling": "warmer",
                                              "today": {"do": "tell_him", "say": "Come by at eleven, the sink is full."}})
    assert eng.circle_acted[keeper.id] == t
    assert build_circle_request(eng, keeper, gus, t + 2 * DAY)["days_since_you_did_anything_about_him"] == 2
    assert "common" in talk.CIRCLE_BRIEF and "reasons_you_might_have" in talk.CIRCLE_BRIEF
