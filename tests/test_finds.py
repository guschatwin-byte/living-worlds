"""Things to find (ledger job 76; lw/finds.py, packs/wc2_1927/finds.yaml).

Gus, 30 December 2026, 11:35: "Make ten true places or events in the district reachable, with what says they are real.
Start with Television Ltd at Motograph House." His decision A: a real public figure may be named, with true, sourced
facts said about them by others; invented staff front the place.
"""
import json

from lw import diary, finds, talk
from lw.arrival import arrive
from lw.brainslot import build_request
from lw.build import build
from lw.clock import DAY, tmin

from test_own import _at, _run

TV = "office-television-ltd-motograph-house"
BBC = "broadcaster-british-broadcasting-corporation-savoy-hill"


def _world():
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(DAY) == "waiting"
    return store, world, eng, gus


def test_there_are_ten_true_things_each_at_a_real_place_with_a_source_and_a_grade():
    store, world, eng, gus = _world()
    all_ = finds.all_finds(world)
    assert len(all_) >= 10 and "television-ltd" in all_
    for fid, f in all_.items():
        assert f["at"] in world.premises, fid                                   # a place he can walk to
        p = world.premises[f["at"]]
        assert p.type not in ("gateway", "beyond") and eng._staff.get(f["at"]), fid   # with people in it to tell of it
        source, grade = store.db.execute("SELECT source_id, grade FROM const WHERE key = ?", ("find." + fid,)).fetchone()
        assert grade in ("documented", "approximate"), fid                     # read from a source, never a guess
        title, url = store.db.execute("SELECT title, url FROM source WHERE id = ?", (source,)).fetchone()
        assert title and url.startswith("http"), fid                           # and the source can be opened
        assert len(f["text"]) > 40 and f["title"]
    tv = world.premises[TV]
    assert tv.grade == "documented" and tv.source == "po-directory-1927-streets" and "Motograph House" in tv.name
    assert world.walk_minutes("station-charing-cross-station", TV) < 30        # reachable on foot from where he arrives
    # no figure of history is a person in the world, so none can be given words: the staff are invented
    named = {n for f in all_.values() for n in f.get("figures", ())}
    assert "John Logie Baird" in named and not named & {b.name for b in eng.agents.values()}
    assert all(not b.named_in for b in eng._staff[TV])


def test_the_people_there_and_round_about_can_tell_of_it_and_what_he_is_told_is_kept_with_its_source():
    store, world, eng, gus = _world()
    _at(eng, gus, TV, tmin(1927, 1, 3, 11, 0))
    clerk = next(b for b in eng._staff[TV] if b.job == "clerk")
    clerk.loc, clerk.act = TV, {"kind": "work", "t0": eng.t, "t1": eng.t + 600, "place": TV}
    eng.submit(gus.id, [{"do": "talk", "to": clerk.id, "say": "What is it you make here?"}])
    (key,) = [k for k in eng.pending if k.startswith("author:")]
    req = eng.pending[key]
    (item,) = [g for g in req["genuine"] if g["id"] == "television-ltd"]
    assert item["you_know_it_as"] == "of your own place of work" and "Baird" in item["true"]
    assert item["people_of_history_in_it"] == ["John Logie Baird"]
    assert "'genuine'" in talk.AUTHOR_BRIEF and "no words in such a person's mouth" in talk.AUTHOR_BRIEF
    eng.submit_reply(key, {"reply": "Television, sir. Mr Baird's apparatus upstairs sends a face by wireless.",
                           "model": "test", "usage": {}, "cost_usd": 0.0, "genuine_told": ["television-ltd", "no-such-find"]})
    (found,) = [json.loads(d) for _s, _t, k, who, _p, d in eng._events if k == "found" and who == gus.id]
    assert found["find"] == "television-ltd" and found["source"] == "seven-dials-baird-plaque" and found["grade"] == "documented"
    assert finds.has(gus) == {"television-ltd"} and TV in gus.known_places
    assert _run(eng, eng.t + 30) == "waiting"
    you = eng.pending[gus.id]["you"]
    assert any("Baird" in x["what"] and x["told_you_by"] == clerk.name for x in you["what_you_have_found_out"])
    assert any("told him of Television Ltd" in line for line in you["today_so_far"])
    # told once: it is not offered to him as new again, by the clerk or anyone else
    assert "television-ltd" not in {g["id"] for g in talk.request(eng, gus, clerk, "And?", eng.t).get("genuine", ())}
    assert finds.told(eng, clerk, gus, ["television-ltd"], eng.t) == []
    # Gus sees it among what was genuine, with what says so
    eng.flush()
    pairs = dict(diary.genuine_pairs(store, world, eng, gus, 2 * DAY, 3 * DAY))
    assert "Seven Dials" in pairs["Television Ltd at Motograph House"]
    # someone whose patch it is on knows of it too; someone far off, of another trade, does not
    near = next(b for b in eng.agents.values() if b.employer and b.employer != TV and b.mind != "external"
                and world.premises[b.employer].type == "pub" and world.walk_minutes(b.employer, TV) <= world.number("people.patch_minutes"))
    far = next(b for b in eng.agents.values() if b.employer and world.premises[b.employer].type == "pub"
               and world.walk_minutes(b.employer, TV) > 12 and world.walk_minutes(b.employer, BBC) > 12)
    other = finds.genuine_for(eng, near, eng.t)
    assert any(g["id"] == "television-ltd" and g["you_know_it_as"] == "of a place on your patch" for g in other)
    assert "television-ltd" not in {g["id"] for g in finds.genuine_for(eng, far, eng.t)}
    engineer = next(b for b in eng._staff[BBC] if b.job == "engineer")
    assert any(g["id"] == "television-ltd" and g["you_know_it_as"] == "the talk of your trade" for g in finds.genuine_for(eng, engineer, eng.t))


def test_a_thing_that_happens_on_a_day_is_told_only_in_its_season():
    store, world, eng, gus = _world()
    clerk = next(b for b in eng._staff[BBC] if b.job == "clerk")
    ids = lambda t: {g["id"] for g in finds.genuine_for(eng, clerk, t)}        # noqa: E731
    assert "bbc-commentary" not in ids(tmin(1927, 1, 3, 10, 0))                # not yet talked of
    assert "bbc-commentary" in ids(tmin(1927, 1, 12, 10, 0))                   # the week of the match
    assert "bbc-commentary" not in ids(tmin(1927, 1, 30, 10, 0))               # old news
    assert "bbc-charter" in ids(tmin(1927, 1, 3, 10, 0))
