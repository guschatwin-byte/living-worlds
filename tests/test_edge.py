"""More for him to do, and a wider district (ledger jobs 47 and 48; lw/edge.py).

Gus, 17 December 2026, 22:40: "yes do them now", of the two causes the audit of why 1927 Gus waits left open: nothing
to do with an edge, and a world six minutes wide. Each test holds one thing and both of its sides (standing rule 10).
"""
import json

import pytest

from lw import circle, edge, hiring, money
from lw.arrival import arrive
from lw.brainslot import build_request
from lw.build import build
from lw.clock import DAY, tmin
from lw.record import in_words
from lw.talk import StandInAuthor

MONDAY_TEN = tmin(1927, 1, 3, 10, 0)


def _run(eng, until):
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
    return [json.loads(r[0]) for r in eng.world.store.db.execute(
        "SELECT data FROM event WHERE actor = ? AND kind = ? ORDER BY seq", (gus.id, kind))]


@pytest.fixture(scope="module")
def start():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    return world, eng, gus


def _at(eng, gus, pid, t):
    """Stand him in `pid` at `t`, owing a decision, whatever he was doing."""
    if gus.id not in eng.pending:
        assert _run(eng, eng.t + 12 * 60) == "waiting" and gus.id in eng.pending
    eng.submit(gus.id, [{"do": "move", "to": pid}, {"do": "idle", "until": max(t, eng.t + 1), "why": "waiting"}])
    assert _run(eng, max(t, eng.t + 1) + 60) == "waiting" and gus.id in eng.pending and gus.loc == pid


def _do(eng, gus, intent):
    eng.submit(gus.id, [intent])
    return _run(eng, eng.t + 1)


def test_he_arrives_with_a_coat_and_sees_the_landmarks_without_asking(start):
    world, eng, gus = start
    req = build_request(eng, gus, eng.t)
    assert req["you"]["things"] == {"on_you": ["overcoat"]}
    kinds = {x["type"] for x in req["landmarks"]}
    assert kinds <= set(world.c["see.landmarks"]) and "station" not in kinds        # he is standing in the station
    assert any(x["walk_minutes"] > 6 for x in req["landmarks"])                  # further than he could see before
    assert "places_you_know" not in req["you"]                                    # nothing told him yet
    assert all(i["do"] != "casual" for i in req["intents"])


def test_asking_the_way_tells_him_only_what_the_pack_holds_and_he_knows_it_after(start, monkeypatch):
    world, eng, gus = start
    someone = next(b for b in eng.agents.values() if b.visit is None and b.employer and b.id != gus.id)
    world.c["see.knows"] = 1.0
    out, told = edge.ask_way(eng, gus, someone, "pawn shop", eng.t)
    assert out["outcome"] == "told" and 1 <= len(out["places"]) <= 3
    assert all(edge.is_pawnbroker(world, pid) for pid in out["places"])
    assert all(world.premises[pid].name in told for pid in out["places"]) and "no others" in told
    assert gus.known_places[-len(out["places"]):] == out["places"]
    known = build_request(eng, gus, eng.t)["you"]["places_you_know"]
    assert {k["id"] for k in known} >= set(out["places"])
    out, told = edge.ask_way(eng, gus, someone, "a shop selling aeroplanes", eng.t)      # the other side: none to tell of
    assert out["outcome"] == "none_hereabouts" and "make nothing up" in told
    world.c["see.knows"] = 0.0
    out, told = edge.ask_way(eng, gus, someone, "pawnbroker", eng.t)                  # and: they do not know
    assert out["outcome"] == "does_not_know" and "name no place" in told
    world.c["see.knows"] = 0.8


def test_a_paper_costs_a_penny_and_shows_the_days_advertisers_and_helps_there(start):
    world, eng, gus = start
    shop = next(pid for pid in sorted(world.premises) if edge.sells_papers(world, pid)
                and world.premises[pid].type == "small_shop" and world.is_open(pid, MONDAY_TEN + 30))
    _at(eng, gus, shop, MONDAY_TEN)
    assert build_request(eng, gus, eng.t)["here"]["newspaper"] == "1d"
    purse = eng.balance(gus.id)
    _do(eng, gus, {"do": "buy_paper", "at": shop})
    assert eng.balance(gus.id) == purse - world.amount("price.newspaper")
    (d,) = _events(eng, gus, "bought_paper")
    assert d["wanted"] == edge.advertising(eng, eng.t) and len(d["wanted"]) == world.c["edge.paper"]["wanted"]
    paper = build_request(eng, gus, eng.t)["you"]["paper"]
    assert [x["id"] for x in paper["wanted"]] == d["wanted"] and all(x["for"] for x in paper["wanted"])
    place = d["wanted"][0]
    keeper = hiring.takers(eng, place, eng.t)[0]
    p, why = hiring.chance(eng, gus, keeper, place, hiring.config(world, place), eng.t)
    assert "they are advertising for a hand" in why
    assert edge.paper_words(eng, gus, eng.t + DAY) is None                           # yesterday's paper is no use
    other = next(pid for pid in sorted(world.premises) if world.premises[pid].type == "pub")
    assert not edge.buy_paper(eng, gus, other, eng.t)                                 # none to be had in a pub


def test_a_letter_is_judged_when_sent_and_he_learns_only_by_calling(start):
    world, eng, gus = start
    bbc = "broadcaster-british-broadcasting-corporation-savoy-hill"
    _at(eng, gus, bbc, tmin(1927, 1, 3, 12, 0))
    purse = eng.balance(gus.id)
    _do(eng, gus, {"do": "write_to", "at": bbc, "say": "Sir, I have run kitchens and sold to hundreds of firms."})
    assert eng.balance(gus.id) == purse - world.amount("price.notepaper")            # handed in: no stamp
    (rec,) = gus.letters
    assert rec["outcome"] in ("liked", "not_liked", "unread") and rec["ready"] > eng.t
    shown = build_request(eng, gus, eng.t)["you"]["letters"]
    assert "none yet" in shown[0]["answer"] and "outcome" not in json.dumps(shown)
    assert "liked" not in in_words({"kind": "wrote_letter", "data": _events(eng, gus, "wrote_letter")[0]})
    assert edge.letter_at_the_door(eng, gus, bbc, eng.t) == (1.0, None)              # not read yet
    assert not edge.write_to(eng, gus, bbc, "again", eng.t)                           # one letter a day to a place
    for outcome, factor in (("liked", world.c["edge.letter"]["liked_factor"]),
                            ("not_liked", world.c["edge.letter"]["not_liked_factor"]), ("unread", 1.0)):
        rec.update(outcome=outcome, told=False)
        f, why = edge.letter_at_the_door(eng, gus, bbc, rec["ready"])
        assert f == factor and why and rec["told"]
    assert "none yet" not in build_request(eng, gus, eng.t)["you"]["letters"][0]["answer"]
    church = next(pid for pid in world.premises if world.premises[pid].type == "church")
    assert not edge.write_to(eng, gus, church, "Dear Sir", eng.t)                     # nobody there takes people on


def test_his_coat_can_be_pawned_and_redeemed_and_he_looks_it_meanwhile(start):
    world, eng, gus = start
    shop = next(pid for pid in sorted(world.premises) if edge.is_pawnbroker(world, pid)
                and world.is_open(pid, tmin(1927, 1, 4, 10, 30)))
    _at(eng, gus, shop, tmin(1927, 1, 4, 10, 0))
    assert build_request(eng, gus, eng.t)["here"].get("pawnbroker")
    if not eng.someone_serving(shop):
        pytest.skip("nobody serving at that pawnbroker at that minute")
    purse = eng.balance(gus.id)
    assert not edge.pawn(eng, gus, shop, "gold watch", eng.t)                         # he has none
    _do(eng, gus, {"do": "pawn", "at": shop, "what": "overcoat"})
    (rec,) = gus.pawned
    lo, hi = (money.parse(v) for v in world.c["edge.pawn"]["loans"]["overcoat"])
    assert lo <= rec["loan"] <= hi and eng.balance(gus.id) == purse + rec["loan"] and gus.things == []
    assert edge.looks_factor(eng, gus) == (world.c["edge.pawn"]["shows_factor"], "no coat on him")
    things = build_request(eng, gus, eng.t)["you"]["things"]
    assert things["on_you"] == [] and things["in_pawn"][0]["what"] == "overcoat"
    price = edge.redeem_price(world, rec, eng.t)
    assert price > rec["loan"] and edge.redeem_price(world, rec, eng.t + 40 * DAY) > price    # interest by the month
    assert edge.redeem(eng, gus, shop, "overcoat", eng.t)
    assert gus.things == ["overcoat"] and gus.pawned == [] and eng.balance(gus.id) == purse + rec["loan"] - price
    assert edge.looks_factor(eng, gus) == (1.0, None)


def test_a_bet_wins_or_loses_by_the_packs_dice_and_he_is_not_told_before_six(start):
    world, eng, gus = start
    day = tmin(1927, 1, 5, 12, 0)
    pubs = [pid for pid in sorted(world.premises) if world.premises[pid].type == "pub" and world.is_open(pid, day + 30)]
    with_runner = next(pid for pid in pubs if edge.runner_about(eng, pid, day))
    without = next(pid for pid in pubs if not edge.runner_about(eng, pid, day))
    _at(eng, gus, without, day)
    assert "a_man_taking_bets" not in build_request(eng, gus, eng.t)["here"]
    assert not edge.bet(eng, gus, without, "1s", "favourite", eng.t)                  # nobody taking bets there
    _at(eng, gus, with_runner, eng.t + 5)
    assert build_request(eng, gus, eng.t)["here"]["a_man_taking_bets"]["on"]["outsider"] == "8 to 1"
    assert not edge.bet(eng, gus, with_runner, "£5", "favourite", eng.t)              # more than he will take
    assert not edge.bet(eng, gus, with_runner, "1s", "the 3.30 at Kempton", eng.t)    # no named race
    purse = eng.balance(gus.id)
    _do(eng, gus, {"do": "bet", "at": with_runner, "stake": "6d", "on": "favourite"})
    (b,) = gus.bets
    assert eng.balance(gus.id) == purse - money.parse("6d")
    shown = build_request(eng, gus, eng.t)["you"]["bets"][0]
    assert shown["result"].startswith("not known until") and "won" not in json.dumps(shown)
    assert "won" not in in_words({"kind": "placed_bet", "data": _events(eng, gus, "placed_bet")[0]})
    assert not edge.collect(eng, gus, with_runner, eng.t)                             # not settled yet
    for won, pays, kind in ((True, True, "bet_won"), (True, False, "runner_gone"), (False, True, "bet_lost")):
        b.update(won=won, pays=pays, done=False)
        before = eng.balance(gus.id)
        t = b["settle"] + 1
        if not world.is_open(with_runner, t):
            pytest.skip("that house is shut at six")
        assert edge.collect(eng, gus, with_runner, t)
        assert eng.balance(gus.id) == before + (money.parse("6d") * 2 if kind == "bet_won" else 0)
        gus.act = {}
    assert all(c < 1 / (p + 1) for p, c in world.c["edge.bet"]["prices"].values())    # the bookmaker gains


def test_offices_take_a_man_on_rarely_and_a_mind_cannot_claim_what_is_the_referees(start):
    world, eng, gus = start
    for kind in ("office", "broadcaster", "press", "shop"):
        cfg = world.c["hire." + kind]
        assert cfg["chance"] <= 0.12 and money.parse(cfg["pay"]) > 0
        assert all(key in world.c for _role, key in cfg["ladder"])
    gus.plan = []
    assert not eng._try(gus, {"do": "bet", "at": gus.loc}, eng.t)                     # missing what it needs: refused
    assert not eng._try(gus, {"do": "pawn", "at": "no-such-place", "what": "overcoat"}, eng.t)


def test_a_stationer_sells_him_a_notebook_and_he_writes_his_day_in_it_after(monkeypatch):
    """Job 28. Gus, 13 December: "a rough scrap of paper ... then as he makes his way we can make it more
    appropriate". Right side: a notebook of his own, his diary kept in it. Wrong side: pennies spent, or none to spend.
    A world of its own: the module's has been bet, pawned and lettered in."""
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    shops = [pid for pid in sorted(world.premises) if edge.stationer_sells(world, pid)]
    assert len(shops) == 7 and all(edge._trade(world.premises[pid]) == "stationer"
                                   and world.premises[pid].grade == "documented" for pid in shops)   # the 1927 directory's
    assert all(edge.stationer_sells(world, pid) == [] for pid in sorted(world.premises)
               if world.premises[pid].type != "small_shop")
    day = tmin(1927, 1, 3, 11, 0)
    shop = next((pid for pid in shops if world.is_open(pid, day + 30)), None)
    if shop is None:
        pytest.skip("no stationer open that morning")
    assert build_request(eng, gus, eng.t)["you"]["your_diary"].endswith("on a scrap of paper, having no notebook")
    _at(eng, gus, shop, day)
    req = build_request(eng, gus, eng.t)
    assert req["here"]["stationer"] == {"notebook": "2d", "pencil": "1d"}
    assert any(i["do"] == "buy" for i in req["intents"])
    if not eng.someone_serving(shop):
        pytest.skip("nobody serving at that stationer's at that minute")
    assert not edge.buy(eng, gus, shop, "typewriter", eng.t)                       # not sold there
    monkeypatch.setitem(world._money, "price.pencil", eng.balance(gus.id) + 1)       # more than he has
    assert not edge.buy(eng, gus, shop, "pencil", eng.t) and "pencil" not in gus.things
    assert _events(eng, gus, "could_not_pay")[-1] == {"wanted": "a pencil", "price": eng.balance(gus.id) + 1}
    purse = eng.balance(gus.id)
    _do(eng, gus, {"do": "buy", "at": shop, "what": "notebook"})
    assert "notebook" in gus.things and eng.balance(gus.id) == purse - money.parse("2d")
    assert _events(eng, gus, "bought")[-1] == {"what": "notebook", "price": money.parse("2d")}
    assert in_words({"kind": "bought", "data": {"what": "notebook", "price": 8}}) == "bought a notebook for 2d"
    assert not edge.buy(eng, gus, shop, "notebook", eng.t)                         # one will do
    you = build_request(eng, gus, eng.t)["you"]
    assert "notebook" in you["things"]["on_you"] and you["your_diary"].endswith("in your notebook")
    assert not edge.pawn(eng, gus, shop, "notebook", eng.t)                        # nobody lends on it here
    someone = next(b for b in eng.agents.values() if b.mind != "external" and b.visit is None)
    assert "your_diary" not in build_request(eng, someone, eng.t)["you"]          # only he keeps a diary


def test_a_step_that_does_not_come_off_is_known_to_him_and_a_new_day_takes_a_new_letter(start):
    """Ledger job 65: on 12 January he stood at the BBC all day handing in a letter that was refused each time."""
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    bbc = "broadcaster-british-broadcasting-corporation-savoy-hill"
    _at(eng, gus, bbc, tmin(1927, 1, 4, 12, 0))
    letter = {"do": "write_to", "at": bbc, "say": "Sir, an idea about reception."}
    _do(eng, gus, letter)
    assert _run(eng, eng.t + 60) == "waiting" and len(gus.letters) == 1
    assert "did_not_come_off" not in eng.pending[gus.id]["you"]
    for times in (1, 2):
        eng.submit(gus.id, [letter, {"do": "move", "to": "pub-old-crown"}])
        assert _run(eng, eng.t + 60) == "waiting" and len(gus.letters) == 1
        (failed,) = eng.pending[gus.id]["you"]["did_not_come_off"]
        assert failed["tried"] == "write_to" and failed["times"] == times and "already sent" in failed["why"]
    _at(eng, gus, bbc, tmin(1927, 1, 5, 12, 0))                                       # the first never asked about
    assert "did_not_come_off" not in eng.pending[gus.id]["you"]                       # yesterday's is past
    _do(eng, gus, letter)
    assert len(gus.letters) == 2
    gus.letters[0].update(outcome="liked"), gus.letters[1].update(outcome="unread")
    f, why = edge.letter_at_the_door(eng, gus, bbc, max(x["ready"] for x in gus.letters))
    assert f == world.c["edge.letter"]["liked_factor"] and all(x["told"] for x in gus.letters)
