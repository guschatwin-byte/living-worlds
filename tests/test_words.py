"""His words count (ledger job 73; lw/words.py).

Gus, 30 December 2026, 11:35: "Before the dice on a job ask or a letter, judge what he actually said against who he is
asking, and let that move the odds." Each test holds both sides (standing rule 10): good words help, bad words hurt,
fair words change nothing, and the dice still decide.
"""
import json

from lw import hiring, mind, words
from lw.arrival import arrive
from lw.build import build
from lw.clock import DAY, tmin
from lw.feedback import ReplayAuthor, logged_replies
from lw.talk import StandInAuthor

from test_own import _at, _run
from test_people import _keeper_and_other

BBC = "broadcaster-british-broadcasting-corporation-savoy-hill"


def _world():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    return world, eng, gus


def _events(eng, kind):
    return [(who, json.loads(d)) for _s, _t, k, who, _p, d in eng._events if k == kind]


def test_asking_someone_who_takes_people_on_is_judged_first_and_moves_the_odds_both_ways():
    world, eng, gus = _world()
    pid, keeper, other = _keeper_and_other(eng, world)
    _at(eng, gus, pid, tmin(1927, 1, 3, 12, 30))
    for b in (keeper, other):
        b.loc, b.act = pid, {"kind": "work", "t0": eng.t, "t1": eng.t + 600, "place": pid}
    eng.weighs_words = True
    # someone who does not take people on: no dice wait on it, so nothing is judged
    eng.submit(gus.id, [{"do": "ask_for_work", "to": other.id, "say": "Any work going?"}])
    assert not [k for k in eng.pending if k.startswith("weigh:")] and _events(eng, "asked_for_work")[-1][1]["outcome"] == "ask_the_keeper"
    assert _run(eng, eng.t + 30) == "waiting"
    # the one who does: the clock stops for the judging, and nothing is decided until it is in
    asked = len(_events(eng, "asked_for_work"))
    eng.submit(gus.id, [{"do": "ask_for_work", "to": keeper.id, "say": "Your sink is full and your girl is run off her feet. Give me the pans till four."}])
    (key,) = [k for k in eng.pending if k.startswith("weigh:")]
    req = eng.pending[key]
    assert req["for"] == "ask_for_work" and req["their_workplace"]["you_take_people_on_here"] and "chance" not in json.dumps(req)
    assert len(_events(eng, "asked_for_work")) == asked
    eng.submit_weigh(key, {"lands": "well", "why": "He has looked at my kitchen before opening his mouth.", "model": "test"})
    (_who, weighed), = _events(eng, "words_weighed")
    assert weighed["lands"] == "well" and weighed["invented"] is True and weighed["to"] == gus.id
    res = _events(eng, "asked_for_work")[-1][1]
    assert res["words"] == "well" and "what he said went down well" in res["leaning"]
    (akey,) = [k for k in eng.pending if k.startswith("author:")]
    assert eng.pending[akey]["how_his_words_landed"].startswith("well")          # the reply is written to fit
    # the same asking, with the same dice, at each of the four: the chance moves with the words and no further
    cfg = hiring.config(world, pid)
    base, _why = hiring.chance(eng, gus, keeper, pid, cfg, eng.t)
    factors = world.c["words.ask"]
    assert factors["well"] > factors["fairly"] == 1.0 > factors["poorly"] > factors["badly"] > 0
    assert round(res["chance"], 3) == round(min(0.95, res["chance"] / factors["well"] * factors["well"]), 3)
    assert base > 0


def test_a_letter_is_judged_before_the_dice_and_he_is_told_why_it_was_taken_as_it_was():
    world, eng, gus = _world()
    _at(eng, gus, BBC, tmin(1927, 1, 4, 12, 0))
    eng.weighs_words = True
    purse = eng.balance(gus.id)
    eng.submit(gus.id, [{"do": "write_to", "at": BBC, "say": "To the Chief Engineer. Sir, I can sort your listeners' letters on reception by district."}])
    (key,) = [k for k in eng.pending if k.startswith("weigh:")]
    req = eng.pending[key]
    assert req["for"] == "write_to" and req["sent_to"]["name"].startswith("British Broadcasting") and "listener" not in req
    assert gus.letters == [] and eng.balance(gus.id) == purse                    # nothing sent or paid for until it is judged
    eng.submit_weigh(key, {"lands": "well", "why": "Addressed to the right department with something we lack.", "model": "test"})
    (letter,) = gus.letters
    assert eng.balance(gus.id) < purse and letter["why"].startswith("Addressed")
    (_who, wrote), = _events(eng, "wrote_letter")
    assert wrote["landed"] == "well" and wrote["outcome"] in ("liked", "not_liked", "unread")
    odds = world.c["words.letter"]
    assert odds["well"][0] > odds["fairly"][0] > odds["poorly"][0] > odds["badly"][0]        # liked more often the better it lands
    assert odds["well"][1] < odds["fairly"][1] < odds["poorly"][1] < odds["badly"][1]        # and held against him more often the worse
    assert all(a + b < 1 for a, b in odds.values())                                          # some of every kind are never read
    assert words.letter_odds(world, 0.2, 0.2, "fairly") == (0.2, 0.2)                        # fair words leave the dice as they were
    # a letter the dice let be read: he is told why when he calls
    letter.update(outcome="liked", ready=eng.t)
    factor, reason = __import__("lw.edge", fromlist=["x"]).letter_at_the_door(eng, gus, BBC, eng.t + 1)
    assert reason == "his letter was liked" and "Addressed to the right department" in letter["told"]


def test_with_nobody_to_judge_he_asks_and_writes_as_before_and_a_replay_hands_the_judging_back():
    world, eng, gus = _world()
    _at(eng, gus, BBC, tmin(1927, 1, 4, 12, 0))
    assert eng.weighs_words is False
    eng.submit(gus.id, [{"do": "write_to", "at": BBC, "say": "Sir, an idea."}])
    assert len(gus.letters) == 1 and not [k for k in eng.pending if k.startswith("weigh:")]
    assert words.read("no json here")["lands"] == "fairly" and words.read('{"lands": "badly", "why": "Rude."}') == {"lands": "badly", "why": "Rude."}
    # a run with the stand-in author weighs (fairly), logs it, and the log plays back
    store, world, eng = build()
    gus = arrive(eng)
    run = mind.run_with_mind(eng, 2 * DAY, mind.StandInMind(), "STAND-IN", author=StandInAuthor())
    assert not run["stopped"] and eng.weighs_words is True
    eng.flush()
    events = [{"seq": s, "t": t, "kind": k, "actor": a, "place": p, "data": d} for s, t, k, a, p, d in
              store.db.execute("SELECT seq, t, kind, actor, place, data FROM event ORDER BY seq")]
    replies = logged_replies(events)
    kinds = {r["kind"] for r in replies}
    assert "words_weighed" in kinds and ReplayAuthor(replies).weighs is True
    assert ReplayAuthor([r for r in replies if r["kind"] != "words_weighed"]).weighs is False      # a day from before has none
