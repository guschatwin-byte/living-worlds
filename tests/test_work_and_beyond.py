"""Asking for work and work that carries on (ledger job 35), and nights beyond the district (ledger job 34).

Gus, 17 December 2026: once taken on, "that job would persist ongoing ... he'd be able to go back there the next day
and get ... another day's work, and then potentially work his way up"; and going over to Waterloo "definitely
shouldn't be free. And unless he's walking, he should have to pay for travel."
"""
import json

import pytest

from lw import circle, hiring
from lw.arrival import arrive
from lw.build import build
from lw.clock import DAY, minute_of_day, tmin
from lw.talk import AUTHOR_BRIEF, StandInAuthor

MONDAY_NOON = tmin(1927, 1, 3, 12, 0)
WATERLOO = "gateway-home-beyond-the-district-via-waterloo-bridge"


def _run(eng, gus, until):
    """Run to `until` or to his next decision, answering for anyone he speaks to with the stand-in author."""
    author = StandInAuthor()
    while True:
        status = eng.run_until(until)
        replies = [k for k in eng.pending if k.startswith("author:")]
        for k in replies:
            eng.submit_reply(k, author.write(eng.pending[k]))
        thoughts = [k for k in eng.pending if k.startswith("circle:")]      # the people around him (lw/circle.py): nothing today
        for k in thoughts:
            circle.settle(eng, k, {})
        if not replies and not thoughts:
            return status


def _events(eng, gus, kind):
    eng.flush()
    return [(r[0], json.loads(r[1])) for r in eng.world.store.db.execute(
        "SELECT t, data FROM event WHERE actor = ? AND kind = ? ORDER BY seq", (gus.id, kind))]


def _world_with_gus():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    return store, world, eng, gus


def _keeper_at_work(eng, world, t):
    """A dining room whose keeper is due at work at `t`."""
    for pid in sorted(world.of_type("dining_rooms")):
        ks = [s for s in eng._staff[pid] if s.job == "dining_room_keeper" and s.shift and world.shifts.is_open(s.shift, t)
              and world.is_open(pid, t)]
        if ks:
            return pid, ks[0]
    raise AssertionError("no dining room with its keeper due")


def _gus_at(eng, gus, pid, t):
    eng.submit(gus.id, [{"do": "move", "to": pid}, {"do": "idle", "until": t, "why": "waiting"}])
    assert _run(eng, gus, t + 1) == "waiting" and gus.id in eng.pending and gus.loc == pid


def _sure(monkeypatch, world, now):
    """Make the keeper's dice certain: always something, and now or later as asked."""
    monkeypatch.setattr(hiring, "chance", lambda *a, **k: (1.0, ["certain, for a test"]))
    world.c["hire.dining_rooms"] = {**world.c["hire.dining_rooms"], "now": 1.0 if now else 0.0}


def test_only_someone_who_takes_people_on_can_say_yes_and_the_others_say_who_does():
    store, world, eng, gus = _world_with_gus()
    pid, keeper = _keeper_at_work(eng, world, MONDAY_NOON + 10)
    _gus_at(eng, gus, pid, MONDAY_NOON)
    others = [s for s in eng._staff[pid] if s.job != "dining_room_keeper" and s.loc == pid and s.act.get("kind") == "work"]
    if not others:
        pytest.skip("nobody else at work there at that minute")
    eng.submit(gus.id, [{"do": "ask_for_work", "to": others[0].id, "say": "Any work going?"}])
    assert "author:" + gus.id in eng.pending
    req = eng.pending["author:" + gus.id]
    assert keeper.name in req["what_happens"] and "offer him no work" in req["what_happens"]
    (_, d), = _events(eng, gus, "asked_for_work")
    assert d["outcome"] == "ask_the_keeper" and d["keeper"] == keeper.name
    assert gus.taken_on == {}


def _keeper_in_the_back(eng, world, t):
    """A dining room with its keeper about the place but not out front, and someone else at work there."""
    pid, keeper = _keeper_at_work(eng, world, t)
    others = [s for s in eng._staff[pid] if s.job != "dining_room_keeper" and s.loc == pid and s.act.get("kind") == "work"]
    return pid, keeper, others


@pytest.mark.parametrize("fetched", [1.0, 0.0])
def test_a_keeper_in_the_back_may_be_fetched_and_then_answers_himself(monkeypatch, fetched):
    """Job 45 (Gus, 17 December: why 1927 Gus waits at doors): the one asked cannot take him on, but the one who can
    is on the premises, not out front. By the pack's dice they fetch him and he answers as if asked; or they say he
    is busy. Both sides (standing rule 10): a hearing from the one who decides, or no hearing."""
    store, world, eng, gus = _world_with_gus()
    _sure(monkeypatch, world, now=True)
    world.c["hire.fetched"] = fetched
    pid, keeper, others = _keeper_in_the_back(eng, world, MONDAY_NOON + 10)
    _gus_at(eng, gus, pid, MONDAY_NOON)
    others = [s for s in eng._staff[pid] if s.job != "dining_room_keeper" and s.loc == pid and s.act.get("kind") == "work"]
    if not others:
        pytest.skip("nobody else at work there at that minute")
    keeper.loc, keeper.act = pid, {"kind": "idle", "until": MONDAY_NOON + 60, "why": "at his book"}
    eng.submit(gus.id, [{"do": "ask_for_work", "to": others[0].id, "say": "Any work going?"}])
    req = eng.pending["author:" + gus.id]
    (_, d), = _events(eng, gus, "asked_for_work")
    if fetched:
        assert d["fetched_by"] == others[0].name and d["of"] == keeper.name and d["outcome"] == "now"
        assert "fetches " + keeper.name in req["what_happens"] and "take him on now" in req["what_happens"]
        assert keeper.id in eng.knows.get(gus.id, set())
    else:
        assert d["outcome"] == "ask_the_keeper" and d["keeper_is"] == "here, busy in the back"
        assert "will not fetch him" in req["what_happens"] and gus.taken_on == {}


def test_plain_talk_never_takes_him_on():
    """The author is told that words alone offer no work, no trial and no hour to come back (trap 60)."""
    assert "unless you are given 'what_happens'" in AUTHOR_BRIEF and "no hour to come back" in AUTHOR_BRIEF


def test_taken_on_now_he_works_is_paid_and_fed_and_judged(monkeypatch):
    store, world, eng, gus = _world_with_gus()
    _sure(monkeypatch, world, now=True)
    pid, keeper = _keeper_at_work(eng, world, MONDAY_NOON + 10)
    _gus_at(eng, gus, pid, MONDAY_NOON)
    purse, cfg = eng.balance(gus.id), world.c["hire.dining_rooms"]
    eng.submit(gus.id, [{"do": "ask_for_work", "to": keeper.id, "say": "Any work going?"}])
    req = eng.pending["author:" + gus.id]
    assert "take him on now" in req["what_happens"]
    _run(eng, gus, MONDAY_NOON + 20)
    assert gus.act["kind"] == "work" and gus.act["hire"] == pid
    _run(eng, gus, MONDAY_NOON + 8 * 60)
    (_, paid), = _events(eng, gus, "turn_paid")
    assert paid["pay"] == hiring.pay_of(world, cfg) and eng.balance(gus.id) >= purse + paid["pay"] - 4 * 12
    assert _events(eng, gus, "fed_at_work")
    judged = _events(eng, gus, "asked_back") + _events(eng, gus, "not_asked_back")
    assert len(judged) == 1


def test_told_to_come_back_he_can_work_only_at_that_hour_and_his_mind_is_told(monkeypatch):
    store, world, eng, gus = _world_with_gus()
    _sure(monkeypatch, world, now=False)
    pid, keeper = _keeper_at_work(eng, world, MONDAY_NOON + 10)
    _gus_at(eng, gus, pid, MONDAY_NOON)
    eng.submit(gus.id, [{"do": "ask_for_work", "to": keeper.id, "say": "Any work going?"}])
    assert "come back at" in eng.pending["author:" + gus.id]["what_happens"]
    _run(eng, gus, MONDAY_NOON + 30)
    start, end = gus.taken_on[pid]["next"]
    assert start >= MONDAY_NOON + 30 and minute_of_day(start) in (11 * 60, 17 * 60)
    agreed = eng.pending[gus.id]["you"]["agreed"]
    assert agreed[0]["at"] == pid and agreed[0]["next_turn"]
    t = eng.pending[gus.id]["t"]
    eng.submit(gus.id, [{"do": "work", "until": t + 60}])        # too early: refused
    assert _events(eng, gus, "refused")[-1][1]["intent"] == "work"
    _run(eng, gus, t + 16)
    eng.submit(gus.id, [{"do": "idle", "until": start - 5, "why": "waiting"}])
    _run(eng, gus, start)
    eng.submit(gus.id, [{"do": "work", "until": end}])
    assert gus.act["kind"] == "work" and gus.act["hire"] == pid and not _events(eng, gus, "late_for_turn")


def test_a_turn_missed_is_noticed_at_midnight(monkeypatch):
    store, world, eng, gus = _world_with_gus()
    _sure(monkeypatch, world, now=False)
    pid, keeper = _keeper_at_work(eng, world, MONDAY_NOON + 10)
    _gus_at(eng, gus, pid, MONDAY_NOON)
    eng.submit(gus.id, [{"do": "ask_for_work", "to": keeper.id, "say": "Any work going?"}])
    _run(eng, gus, MONDAY_NOON + 30)
    start, end = gus.taken_on[pid]["next"]
    t = eng.pending[gus.id]["t"]
    eng.submit(gus.id, [{"do": "idle", "until": end + 60, "why": "elsewhere"}])
    midnight = end - minute_of_day(end) + DAY
    while eng.t < midnight + 1:
        _run(eng, gus, midnight + 1)
        if gus.id in eng.pending and eng.t < midnight + 1:
            eng.submit(gus.id, [{"do": "idle", "until": midnight + 30, "why": "elsewhere"}])
    (_, d), = _events(eng, gus, "missed_turn")
    assert d["at"] == world.premises[pid].name
    assert keeper.id and eng.regard(keeper.id, gus.id) < 50


def test_days_done_properly_can_bring_regular_work_paid_on_friday(monkeypatch):
    """Both sides: done properly he is asked back and may be kept on regular; his days are paid on Friday."""
    store, world, eng, gus = _world_with_gus()
    _sure(monkeypatch, world, now=True)
    world.c["hire.asked_back"] = 3.0                 # certain, whatever the keeper's character
    world.c["hire.done_well"] = 1.0
    world.c["hire.tired"] = [101, 0.6]             # he has not slept since he came: not what this test is about
    world.c["hire.regular_after"] = 1
    world.c["hire.regular_chance"] = 3.0
    pid, keeper = _keeper_at_work(eng, world, MONDAY_NOON + 10)
    _gus_at(eng, gus, pid, MONDAY_NOON)
    eng.submit(gus.id, [{"do": "ask_for_work", "to": keeper.id, "say": "Any work going?"}])
    _run(eng, gus, MONDAY_NOON + 8 * 60)
    rec = gus.taken_on[pid]
    assert rec["step"] == 1 and rec["wage"] == world.amount("wage.kitchen_porter") and rec["next"]
    (_, kept), = _events(eng, gus, "kept_on")
    assert kept["as"] == "kitchen hand"
    friday = tmin(1927, 1, 7, 18, 0)
    while eng.t < friday + 1:                      # he keeps his hours every day until Friday's pay
        _run(eng, gus, friday + 1)
        if gus.id not in eng.pending:
            break
        t = eng.pending[gus.id]["t"]
        nxt = gus.taken_on.get(pid, {}).get("next")
        if nxt and nxt[0] - 30 <= t < nxt[1]:
            eng.submit(gus.id, [{"do": "work", "until": nxt[1]}])
        elif nxt and t < nxt[0]:
            eng.submit(gus.id, [{"do": "idle", "until": min(nxt[0], friday + 1), "why": "till my turn"}])
        else:
            eng.submit(gus.id, [{"do": "idle", "until": t + 60, "why": "about"}])
    paid = _events(eng, gus, "paid_weekly")
    assert paid and paid[0][1]["pay"] > 0 and gus.taken_on[pid]["owed"] == 0


def test_a_mind_cannot_claim_casual_pay_and_the_call_on_is_only_at_a_market():
    store, world, eng, gus = _world_with_gus()
    t = eng.pending[gus.id]["t"]
    eng.submit(gus.id, [{"do": "work", "until": t + 120, "casual": True}])
    assert gus.act.get("kind") != "work"
    assert _events(eng, gus, "refused")[-1][1]["intent"] == "work"
    _run(eng, gus, t + 16)
    eng.submit(gus.id, [{"do": "seek_work", "at": gus.loc}])
    assert _events(eng, gus, "refused")[-1][1]["intent"] == "seek_work"


def _gus_at_waterloo(eng, gus, t):
    eng.submit(gus.id, [{"do": "move", "to": WATERLOO}, {"do": "idle", "until": t, "why": "waiting"}])
    assert _run(eng, gus, t + 1) == "waiting" and gus.loc == WATERLOO


def test_a_night_over_the_river_costs_a_bed_or_he_sleeps_rough_and_riding_costs_the_fare():
    store, world, eng, gus = _world_with_gus()
    evening = tmin(1927, 1, 1, 21, 0)
    _gus_at_waterloo(eng, gus, evening)
    purse = eng.balance(gus.id)
    eng.submit(gus.id, [{"do": "go_beyond", "by": WATERLOO, "until": evening + 11 * 60, "what": "a bed", "travel": "fare"}])
    (_, went), = _events(eng, gus, "went_beyond")
    fare = world.amount("beyond.fare_each_way")
    assert went["fare"] == fare
    spent = purse - eng.balance(gus.id)
    assert ("bed_price" in went and spent == fare + went["bed_price"]) or (went.get("rough") and spent == fare)
    _run(eng, gus, evening + 11 * 60 + 1)
    (_, back), = _events(eng, gus, "came_back")
    assert back.get("fare") == fare or back.get("walked")
    assert "hours_asleep" in back


def test_with_no_money_he_walks_and_sleeps_rough_and_gets_less_rest():
    store, world, eng, gus = _world_with_gus()
    evening = tmin(1927, 1, 1, 21, 0)
    _gus_at_waterloo(eng, gus, evening)
    eng.transfer(evening, gus.id, "EXTERNAL", eng.balance(gus.id), "emptied for a test")
    tired = gus.fatigue
    eng.submit(gus.id, [{"do": "go_beyond", "by": WATERLOO, "until": evening + 11 * 60, "travel": "fare"}])
    (_, went), = _events(eng, gus, "went_beyond")
    assert went.get("walked") and went.get("rough") and went.get("could_not_pay")
    _run(eng, gus, evening + 11 * 60 + 1)
    (_, back), = _events(eng, gus, "came_back")
    rest = world.c["beyond.rough"]["rest"]
    assert back["hours_asleep"] > 0 and back["hours_asleep"] <= 11 * rest


def test_a_trip_begun_under_the_old_rule_ends_under_it():
    """Day 6 ended with him over the river under the old rule (nothing beyond simulated): picked up, that night
    costs nothing and leaves his body as it was, and the new rule holds from his next trip (a fix never rewrites a
    day he has read)."""
    from lw.beyond import back
    store, world, eng, gus = _world_with_gus()
    gus.act = {"kind": "away", "t0": 0, "t1": 600, "place": WATERLOO, "what": "old"}
    gus.loc = WATERLOO
    hunger, tired = gus.hunger, gus.fatigue
    assert back(eng, gus, 600) == {"by": WATERLOO} and (gus.hunger, gus.fatigue) == (hunger, tired)
