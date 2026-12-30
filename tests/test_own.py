"""What he remembers (ledger job 71; lw/own.py).

Gus, 30 December 2026, 11:35: "At every choice show him what he has done today, and for each person what he has asked
and what they answered, across days", and "every refusal carries a plain reason; stop logging letter refusals twice".
His decision B: "His mind may be given a record of his own days."
"""
import json

from lw import circle, own
from lw.arrival import arrive
from lw.brainslot import build_request
from lw.build import build
from lw.clock import DAY, tmin
from lw.talk import StandInAuthor


def _run(eng, until):
    author = StandInAuthor()
    while True:
        status = eng.run_until(until)
        replies = [k for k in eng.pending if k.startswith(("author:", "weigh:"))]
        for k in replies:
            if k.startswith("weigh:"):
                eng.submit_weigh(k, author.weigh(eng.pending[k]))
            else:
                eng.submit_reply(k, author.write(eng.pending[k]))
        thoughts = [k for k in eng.pending if k.startswith("circle:")]
        for k in thoughts:
            circle.settle(eng, k, {})
        if not replies and not thoughts:
            return status


def _at(eng, gus, pid, t):
    if gus.id not in eng.pending:
        assert _run(eng, eng.t + 12 * 60) == "waiting" and gus.id in eng.pending
    eng.submit(gus.id, [{"do": "move", "to": pid}, {"do": "idle", "until": max(t, eng.t + 1), "why": "waiting"}])
    assert _run(eng, max(t, eng.t + 1) + 60) == "waiting" and gus.id in eng.pending and gus.loc == pid


def _someone_at_work(eng, gus):
    return next(b for b in sorted(eng.agents.values(), key=lambda b: b.idx)
                if b.loc == gus.loc and b.id != gus.id and b.act.get("kind") == "work")


def test_a_world_made_fresh_begins_with_no_memory_and_his_day_fills_as_he_lives_it():
    store, world, eng = build()
    gus = arrive(eng)
    assert gus.own == {} or not gus.own.get("earlier")                      # he has lived no days here
    assert eng.run_until(DAY) == "waiting"
    you = build_request(eng, gus, eng.t)["you"]
    assert you["your_earlier_days_here"] == [] and "lately" not in you
    pub = "pub-old-crown"
    _at(eng, gus, pub, eng.t + 30)
    back = eng.pending[gus.id]["here"]["id"]
    _at(eng, gus, "station-charing-cross-station", eng.t + 30)
    _at(eng, gus, pub, eng.t + 30)
    req = eng.pending[gus.id]
    assert any("Old Crown" in line for line in req["you"]["today_so_far"])
    assert req["here"]["been_here_today"].startswith("2 times") and back == pub
    someone = next(b for b in eng.agents.values() if b.mind != "external" and b.visit is None)
    other = build_request(eng, someone, eng.t)["you"]                        # nobody else is given a record of days
    assert "today_so_far" not in other and "lately" in other and someone.own == {}


def test_he_is_shown_what_he_asked_each_person_and_what_they_answered_on_every_day_since():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    _at(eng, gus, "pub-old-crown", tmin(1927, 1, 3, 12, 30))
    b = _someone_at_work(eng, gus)
    eng.submit(gus.id, [{"do": "talk", "to": b.id, "say": "Who opens the post here, do you know?"}])
    assert _run(eng, eng.t + 30) == "waiting"
    _at(eng, gus, "station-charing-cross-station", tmin(1927, 1, 5, 12, 0))   # two days on, somewhere else
    you = eng.pending[gus.id]["you"]
    (row,) = [p for p in you["people_you_know"] if p["id"] == b.id]
    (said,) = row["what_has_passed_between_you"]
    assert said["you_said"].startswith("Who opens the post") and said["they_answered"] and "here_now" not in row
    assert row["name"] == b.name and row["times_you_have_spoken_to_them"] == 1 and row["last_spoke"].startswith("Mon 3 Jan")
    days = you["your_earlier_days_here"]
    assert any(line.startswith("Mon 3 Jan 1927") and b.name in line and "Old Crown" in line for line in days)
    assert all(not line.startswith("Wed 5 Jan") for line in days)             # today is not yet an earlier day
    assert own.exchanges(eng, gus, b.id)[0]["they_answered"] == said["they_answered"]


def test_a_step_turned_away_is_logged_once_and_always_says_why():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    _at(eng, gus, "pub-old-crown", tmin(1927, 1, 3, 12, 30))
    bbc = "broadcaster-british-broadcasting-corporation-savoy-hill"
    tried = [{"do": "work", "until": eng.t + 60}, {"do": "sleep", "until": eng.t + 60},
             {"do": "take_bed", "at": bbc}, {"do": "talk", "to": "nobody-of-that-name", "say": "Hello"},
             {"do": "bet", "at": bbc, "stake": "1s", "on": "outsider"}]
    for intent in tried:
        before = eng._eseq
        eng.submit(gus.id, [intent])
        new = [(k, json.loads(d)) for s, _t, k, who, _p, d in eng._events if s > before and who == gus.id]
        refusals = [d for k, d in new if k == "refused"]
        assert len(refusals) == 1, (intent, new)                               # once, not twice
        assert refusals[0].get("why"), (intent, new)                           # and with a plain reason
        assert _run(eng, eng.t + 30) == "waiting"
        (failed,) = [x for x in eng.pending[gus.id]["you"]["did_not_come_off"] if x["tried"] == intent["do"]]
        assert failed["why"] == refusals[0]["why"]
    letter = {"do": "write_to", "at": bbc, "say": "Sir, an idea about reception."}
    _at(eng, gus, bbc, eng.t + 20)
    eng.submit(gus.id, [letter])
    assert _run(eng, eng.t + 60) == "waiting" and len(gus.letters) == 1
    before = eng._eseq
    eng.submit(gus.id, [letter])
    again = [json.loads(d) for s, _t, k, who, _p, d in eng._events if s > before and who == gus.id and k == "refused"]
    assert len(again) == 1 and "already sent" in again[0]["why"]               # the letter refusal, once
