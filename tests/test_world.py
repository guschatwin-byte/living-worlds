"""The district pack and the running world: the bars it has to clear."""
import os
import json

import pytest

from lw import money
from lw.build import build
from lw.clock import DAY, tmin
from lw.store import GRADES, Store


@pytest.fixture(scope="module")
def built():
    return build()


@pytest.fixture(scope="module")
def week():
    store, world, eng = build()
    status = eng.run_until(7 * DAY)
    eng.flush()
    return store, world, eng, status


# ------------------------------------------------------------- the pack
def test_nothing_enters_without_a_source_and_grade():
    s = Store()
    with pytest.raises(ValueError):
        s.add_node("x", "premises", "X", "documented", "no-such-source")
    s.add_source("src", "A source")
    with pytest.raises(ValueError):
        s.add_node("x", "premises", "X", "probably", "src")
    s.add_node("x", "premises", "X", "documented", "src")


def test_every_row_is_graded_and_sourced(built):
    store, world, eng = built
    for table in ("node", "edge", "const"):
        rows = store.db.execute(
            f"SELECT COUNT(*) FROM {table} WHERE grade NOT IN ({','.join('?' * len(GRADES))}) "
            f"OR source_id NOT IN (SELECT id FROM source)", tuple(GRADES)).fetchone()[0]
        assert rows == 0, table


def test_pubs_come_from_the_1927_directory(built):
    store, world, eng = built
    pubs = [world.premises[p] for p in world.of_type("pub")]
    # 113 in the transcription under WC2, + 2 from the printed page, - 1 listed twice (White Bear),
    # + 59 of other postal districts that stand inside the map (Gus, 1 December 2026), + 2 more of those from the printed page, + 6 placed once their streets were read,
    # - 1 (Crown, Brewer street) that the printed page showed to stand past the map's edge,
    # + 8 on High Holborn once its pages were read: 4 the page could now place, and 4 it confirmed (Henekeys, the two
    #   Irish Houses, and a White Hart that had been taken for the one on Drury lane),
    # + 1 on New Oxford street once it was read (Hand & Crown),
    # + 31 when the map's west edge moved to take in Regent Street (Gus's decision of 3 December): 28 placed from
    #   today's map on streets not yet read, and 3 that the page had shown to stand past the old edge
    assert len(pubs) == 220
    import csv
    from pathlib import Path
    pack = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"
    past = list(csv.DictReader(open(pack / "pubs_beyond_the_map.csv"), delimiter="|"))
    # the 8 on Tottenham court road that their numbers put past the map's north edge (those past the old west edge
    # came off this list when the edge moved to Regent Street)
    assert len(past) == 8 and not any((p.name, p.address) == (r["name"], r["address"]) for p in pubs for r in past)
    assert any(p.name == "Blue Posts" and p.address == "22 Berwick street, Soho W1" for p in pubs)
    outside_wc2 = [p for p in pubs if "WC2" not in p.address]
    assert len(outside_wc2) == 106 and all(not p.attrs["position_method"].startswith("hand") for p in outside_wc2)
    assert any(p.name == "Irish House" and p.address == "8 Shaftesbury avenue W1" for p in outside_wc2)
    # a namesake is not the same house: today's White Hart on Drury lane is 750 m from no. 39 High Holborn
    hart = next(p for p in pubs if p.address == "39 High Holborn WC1")
    olde = next(p for p in pubs if p.address == "191 Drury Lane WC2")
    assert hart.attrs["position_method"] != "same place today" and (hart.attrs["lat"], hart.attrs["lon"]) != (olde.attrs["lat"], olde.attrs["lon"])
    bear = [p for p in pubs if p.name == "White Bear"]
    assert len(bear) == 1 and "Little Newport" in bear[0].attrs["also_at"]      # one corner house, two addresses
    assert all(p.grade == "documented" for p in pubs)
    from_print = sorted((p.name, p.address) for p in pubs if p.source != "po-directory-1927-pubs")
    assert from_print == [("Horse & Groom", "22 Whitcomb street WC2"), ("Prince Albert", "5 Upper St Martin's lane WC2"),
                          ("Three Greyhounds", "25 Greek street W1"), ("White Horse", "37 Rupert street W1")]
    assert all(p.source in ("po-directory-1927-pubs", "po-directory-1927-streets") for p in pubs)
    assert all(p.address.strip() for p in pubs)
    assert any(p.name == "Lamb & Flag" and "Rose st" in p.address for p in pubs)
    # the two page tails the first reading could not reach
    assert any(p.name == "Duncannon" for p in pubs) and any(p.name == "Porcupine" for p in pubs)


def test_pub_corrections_keep_what_the_transcription_says(built):
    store, world, eng = built
    import json
    rows = store.db.execute("SELECT name, attrs FROM node WHERE kind='premises'").fetchall()
    attrs = {name: json.loads(a) for name, a in rows}
    assert "Porlugal" in attrs["George IV"]["transcribed_as"]       # the source's own spelling is kept
    assert attrs["Enterprise"]["transcribed_as"].endswith("WC")     # district number supplied by us
    assert "district number" in attrs["Enterprise"]["note"]


def test_streets_join_up_and_every_door_is_on_one(built):
    store, world, eng = built
    assert world.street.is_connected()
    for p in world.premises.values():
        assert p.junction in world.street.junctions
        assert world.walk_minutes(p.id, next(iter(world.premises))) < 60


def test_pack_refers_only_to_things_that_exist(built):
    store, world, eng = built
    for p in world.premises.values():
        assert p.type in world.types, p.type
        assert world.hours_rule(p.id) in world.hours.rules
    for name, cfg in world.types.items():
        for job, _count in cfg.get("staff", []):
            assert job in world.jobs, job
        for key in ("meal", "rent"):
            if cfg.get(key):
                assert world.amount(cfg[key]) > 0
    for job, cfg in world.jobs.items():
        assert world.amount(cfg["wage"]) > 0
        for shift in cfg["shifts"]:
            assert shift in world.shifts.rules, shift
    for key in world.c:
        if key.startswith(("price.", "wage.")):
            assert world.amount(key) > 0


def test_people_are_complete_and_real_ones_are_marked(built):
    store, world, eng = built
    assert len(eng.agents) > 1000
    real = [a for a in eng.agents.values() if a.named_in]
    assert len(real) >= 60                                        # licensees the 1927 directory names
    assert all(a.job in ("publican", "shopkeeper", "dining_room_keeper") for a in real)   # only the keeper of a place is real
    assert all(a.named_in in ("po-directory-1927-pubs", "po-directory-1927-streets") for a in real)
    from_page = {a.name: world.premises[a.employer].address for a in real
                 if a.named_in == "po-directory-1927-streets" and a.job == "publican"}
    assert from_page == {"Hugh Algernon Dowding": "25 Whetstone park WC2", "Benjamin Foley": "37 Bow street WC2",
                         "Mrs E. Mary Garrod": "22 Whitcomb street WC2", "Henry Levy": "5 Upper St Martin's lane WC2",
                         "John Battista Pecorini": "119A Charing Cross road WC2", "John H. Woolf": "37 Rupert street W1",
                         "Mrs Sara Rothstein": "7 Greek street W1",
                         "Mrs Emilie Rebecca Ramm": "11 Macclesfield street, Soho W1",
                         "Alfred Ewart Hale": "17 Mercer street, Long acre WC2",
                         "Walter Lewis Carter": "31 Newton Street, High Holborn WC2",
                         "H Frost": "3 Duncannon street, Strand WC2",
                         "Mrs Madeline Yeomans": "83 Chancery Lane WC2",
                         "Mrs Sara Elizabeth Pheasant": "12 & 13 Duke Street, Adelphi WC2",
                         "John Worster": "16 Ingestre place, Golden square W1"}
    assert len({a.name.lower() for a in real}) == len(real)       # one real person, one house
    assert sum(1 for a in real if a.name.endswith("Hislop")) == 1  # named at three houses, kept as one man
    knight = next(a for a in real if a.name == "William Cecil Knight")
    assert world.premises[knight.employer].name == "Blackamoors Head"
    assert not any(a.name.startswith("Levy") or "bros" in a.name.lower() for a in real)   # a firm is not a person
    import json
    for name, grade, source, attrs in store.db.execute("SELECT name, grade, source_id, attrs FROM node WHERE kind='person'"):
        card = json.loads(attrs)
        if card.get("named_in"):                                  # the name is sourced, the life is declared invented
            assert grade == "documented" and source == card["named_in"] and "invented" in card
        else:
            assert (grade, source) == ("synthetic", "popsynth")
    for a in eng.agents.values():
        assert a.home in world.premises
        assert (a.employer is None) or (a.employer in world.premises and a.wage > 0 and a.shift)
    assert len({a.name for a in eng.agents.values()}) > 0.9 * len(eng.agents)


# ------------------------------------------------------- the running world
def test_a_week_runs_clean(week):
    store, world, eng, status = week
    assert status == "done"
    assert eng.violations == []
    assert sum(eng.bal.values()) == 0                                  # every farthing accounted for
    assert all(eng.bal[a.id] >= 0 for a in eng.agents.values())
    kinds = dict(store.db.execute("SELECT kind, COUNT(*) FROM event GROUP BY kind").fetchall())
    assert kinds.get("stuck", 0) == 0
    # 'nobody is late' was retired on 4 December 2026: people are late now, and each lateness has its cause
    late = [json.loads(r[0]) for r in store.db.execute("SELECT data FROM event WHERE kind='late_for_work'").fetchall()]
    assert late and all(d["cause"] and d["cause"]["why"] in ("slept through", "laid up") for d in late)
    assert kinds["meal"] > 2.0 * len(eng.residents) * 7                # people eat
    assert kinds["sleep"] > 0.9 * len(eng.residents) * 7               # and sleep
    assert kinds["pub_visit"] > 100


def test_the_ledger_matches_the_purses(week):
    store, world, eng, status = week
    from collections import defaultdict
    bal = defaultdict(int)
    for payer, payee, amount in store.db.execute("SELECT payer, payee, amount FROM ledger"):
        bal[payer] -= amount
        bal[payee] += amount
    for a in eng.agents.values():
        assert bal[a.id] == eng.bal[a.id]


def test_wages_are_paid_on_friday(week):
    store, world, eng, status = week
    friday_6pm = tmin(1927, 1, 7, 18, 0)
    paid = store.db.execute("SELECT COUNT(*) FROM ledger WHERE reason=? AND t=?",
                            ("week's wages", friday_6pm)).fetchone()[0]
    assert paid == sum(1 for a in eng.agents.values() if a.employed)


def test_same_seed_same_history_and_different_seed_differs():
    def fingerprint(seed):
        store, world, eng = build(seed=seed)
        eng.run_until(2 * DAY)
        eng.flush()
        return store.log_hash()
    assert fingerprint(1927) == fingerprint(1927)
    assert fingerprint(1927) != fingerprint(1928)


def test_nobody_drinks_after_time_or_on_tick():
    store, world, eng = build()
    eng.start()
    pub = world.of_type("pub")[0]
    a = next(x for x in eng.agents.values() if x.employer != pub)
    monday_late = tmin(1927, 1, 3, 22, 30)
    a.loc, a.act = pub, {}
    eng.bal[a.id] += 0                                                 # purse as dealt
    eng.transfer(monday_late, "EXTERNAL", a.id, money.lsd(shillings=5), "test float")
    assert eng._apply(a, {"do": "drink", "at": pub, "minutes": 120}, monday_late)
    assert a.act["t1"] == tmin(1927, 1, 3, 23, 0)                      # put out at closing time
    b = next(x for x in eng.agents.values() if x.id != a.id and x.employer != pub)
    b.loc, b.act = pub, {}
    eng.transfer(monday_late, b.id, "EXTERNAL", eng.bal[b.id], "test: empty the purse")
    assert not eng._apply(b, {"do": "drink", "at": pub, "minutes": 60}, monday_late)      # no money, no beer
    c = next(x for x in eng.agents.values() if x.id not in (a.id, b.id) and x.employer != pub)
    c.loc, c.act = pub, {}
    sunday_early = tmin(1927, 1, 2, 9, 0)
    assert not eng._apply(c, {"do": "drink", "at": pub, "minutes": 60}, sunday_early)     # shut


# ----------------------------------------------------- the slot for AI minds
def test_an_outside_mind_sees_only_what_its_person_could():
    store, world, eng = build()
    walker = next(a for a in eng.agents.values()
                  if a.job == "clerk" and world.premises[a.home].type != "gateway")
    walker.mind = "external"
    assert eng.run_until(DAY) == "waiting"                             # the clock stops for the mind
    req = eng.pending[walker.id]
    assert req["agent"] == walker.id and req["here"]["id"] == walker.loc
    assert all(n["walk_minutes"] <= 6 for n in req["nearby"])          # nothing beyond a short walk
    known = eng.knows.get(walker.id, set())
    for person in req["people_here"]:
        assert (person["name"] is None) == (person["id"] not in known)  # strangers have no names
    text = json.dumps(req)
    assert "wage" not in text and "seed" not in text                   # no ledgers, no engine internals
    stopped_at = eng.t
    assert eng.run_until(DAY) == "waiting" and eng.t == stopped_at     # still waiting
    eng.submit(walker.id, [{"do": "idle", "until": req["t"] + 30, "why": "getting my bearings"}])
    assert walker.id not in eng.pending and walker.act["kind"] == "idle"


def test_the_referee_overrules_an_impossible_intent():
    store, world, eng = build()
    a = next(x for x in eng.agents.values()
             if x.job == "clerk" and world.premises[x.home].type != "gateway")
    a.mind = "external"
    eng.run_until(DAY)
    req = eng.pending[a.id]
    pub = world.of_type("pub")[0]
    eng.submit(a.id, [{"do": "drink", "at": pub, "minutes": 60}])       # not in a pub, and it is not open
    assert a.act["kind"] == "idle" and a.loc == req["here"]["id"]
    eng.flush()
    refused = store.db.execute("SELECT COUNT(*) FROM event WHERE kind='refused' AND actor=?", (a.id,)).fetchone()[0]
    assert refused == 1
    assert eng.violations == []


def test_streets_come_from_the_survey(built):
    store, world, eng = built
    assert len(world.street.junctions) > 1500                     # real centre-lines, not 53 hand-placed points
    names = {name for _a, _b, name in world.street.segments}
    for street in ("Strand", "Rose Street", "Bull Inn Court", "Long Acre", "Drury Lane", "Kingsway"):
        assert street in names
    rows = store.db.execute("SELECT DISTINCT source_id, grade FROM node WHERE kind='junction'").fetchall()
    assert [tuple(r) for r in rows] == [("osm-survey-2026", "approximate")]


def test_every_door_says_how_it_was_placed(built):
    store, world, eng = built
    methods = [p.attrs.get("position_method", "") for p in world.premises.values()]
    assert all(methods)
    from_map = [m for m in methods if not m.startswith("hand")]
    assert len(from_map) >= 150                                   # two thirds placed from the map
    for p in world.premises.values():                             # memory is never dressed up as survey
        from_memory = p.attrs["position_method"].startswith("hand")
        assert p.attrs["position_grade"] == ("unverified" if from_memory else "approximate")
        want = ("estimate-geometry" if from_memory else
                "po-directory-1927-streets" if p.attrs["position_method"] == "1927 directory" else "osm-survey-2026")
        assert p.attrs["position_source"] == want


def test_the_printed_directory_places_a_door_between_its_cross_streets(built):
    store, world, eng = built
    granby = next(p for p in world.premises.values() if p.name == "Marquis of Granby" and "Chandos" in p.address)
    assert granby.attrs["position_method"] == "1927 directory"
    assert "north side" in granby.attrs["position_evidence"] and "Bedfordbury" in granby.attrs["position_evidence"]
    hand = next(p for p in world.premises.values() if p.name == "Horse & Groom" and "Whetstone" in p.address)
    assert hand.attrs["position_method"].startswith("hand")       # direction of the listing unknown: not guessed


def test_a_known_walk_is_about_the_right_length(built):
    store, world, eng = built
    by_name = {p.name: p for p in world.premises.values()}
    lamb, opera = by_name["Lamb & Flag"], by_name["Royal Opera House"]
    metres = world.street.distance_m(lamb.junction, opera.junction)
    assert 250 < metres < 900                                     # Rose Street to Bow Street on foot


def test_the_pack_follows_the_printed_page_where_memory_was_wrong(built):
    store, world, eng = built
    names = {p.name for p in world.premises.values()}
    assert "Morley's Hotel" not in names                          # the 1927 page prints no hotel on Trafalgar square
    row = store.db.execute("SELECT grade, source_id FROM node WHERE name='Union of South Africa'").fetchone()
    assert tuple(row) == ("documented", "po-directory-1927-streets")
    grapes = next(p for p in world.premises.values() if p.name == "Grapes" and "Bow" in p.address)
    assert grapes.attrs["position_method"] == "1927 directory" and "Floral street" in grapes.attrs["position_evidence"]


def test_the_printed_page_overrules_the_transcription(built):
    store, world, eng = built
    pubs = {(p.name, p.address): p for p in (world.premises[i] for i in world.of_type("pub"))}
    whetstone = pubs[("Horse & Groom", "25 Whetstone park WC2")]
    assert whetstone.attrs["licensee"] == "Hugh Algernon Dowding"           # as printed on p.683
    assert "Garrod" in whetstone.attrs["licensee_transcribed"]              # what the transcription said is kept beside it
    assert pubs[("Globe Tavern", "37 Bow street WC2")].attrs["licensee"] == "Benjamin Foley"
    assert "high zoom" in whetstone.attrs["seen_in_print"]
    opera = next(p for p in world.premises.values() if p.name == "Royal Opera House")
    assert (opera.grade, opera.source) == ("documented", "po-directory-1927-streets")
    lyric = next(p for p in world.premises.values() if p.name == "Lyric Theatre")
    assert lyric.grade == "unverified"                                      # seen only at low zoom: not raised yet


def test_shops_and_eating_places_come_from_the_printed_page(built):
    store, world, eng = built
    made = [p for p in world.premises.values() if p.type in ("small_shop", "dining_rooms")]
    assert len(made) >= 150
    by_map = 0
    for p in made:                                                # read from the page, placed from the page
        assert (p.grade, p.source) == ("documented", "po-directory-1927-streets")
        assert p.attrs["trade"] and p.attrs["printed_page"]
        if p.attrs["position_method"] != "1927 directory":        # unless the page can only place the door roughly
            assert p.attrs["position_method"] == "house number"   # and today's map has the same number
            assert "the printed page is rough here" in p.attrs["position_evidence"]
            by_map += 1
    assert by_map < len(made) / 10
    by_address = {p.address: p for p in made}
    pie = by_address["14 Little Earl street"]                     # p.427: "14 Nutley Thomas, eel pie house"
    assert pie.type == "dining_rooms" and pie.attrs["trade"] == "eel pie house" and pie.attrs["licensee"] == "Thomas Nutley"
    keeper = next(a for a in eng.agents.values() if a.employer == pie.id and a.job == "dining_room_keeper")
    assert keeper.name == "Thomas Nutley" and keeper.named_in == "po-directory-1927-streets"
    firm = by_address["7 Little Earl street"]                     # "Frost W. & Sons (London) Ltd": a firm names nobody
    assert "licensee" not in firm.attrs
    assert not any(a.named_in for a in eng.agents.values() if a.employer == firm.id)
    names = {p.name for p in world.premises.values()}
    assert "Dining rooms, Seven Dials (placeholder)" not in names  # an invented one gives way where real ones stand
    assert "Dining rooms, St Giles (placeholder)" not in names
    import tools.directory_premises as dp
    assert dp.person("Scheggia Mrs. Stefanina") == "Mrs Stefanina Scheggia"
    assert dp.person("Da Costa Gerald") == "Gerald Da Costa" and dp.person("Girling George Hy.") == "George Henry Girling"
    assert dp.person("Hillard Saml. John & Sons") == "" and dp.person("Maiza") == ""


def test_a_printed_side_lies_clearly_to_one_side_of_its_street():
    """'East side' of a street that runs east and west tells the code nothing: it once put both sides of High street,
    St Giles, across the road. Every side that is placed must be labelled with a direction that points away from the
    street's line, not along it."""
    import csv
    import math
    import sys
    from pathlib import Path

    import yaml
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root / "tools"))
    from directory import COMPASS, Directory, court_mouths, norm
    pack = root / "packs" / "wc2_1927"
    junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(pack / "junctions.csv"))}
    segs = [(r["a"], r["b"], r["street"]) for r in csv.DictReader(open(pack / "segments.csv"))]
    cross = {norm(r["old"]): [norm(r["new"])] for r in csv.DictReader(open(pack / "street_renames.csv"), delimiter="|")}
    for r in csv.DictReader(open(pack / "cross_street_names.csv"), delimiter="|"):
        cross[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
    records = yaml.safe_load((pack / "street_directory_1927.yaml").read_text())
    d = Directory(records, junction, segs, cross, lambda name: frozenset(), court_mouths(pack))
    checked = 0
    for rec in records:
        got = None if rec.get("placing") is False else d.path(rec)
        if not got:
            continue
        pts, _cum = got
        for side in rec.get("sides", []):
            c = COMPASS.get(side.get("side"))
            if not c:
                continue
            total = across = 0.0
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                length = math.hypot(x2 - x1, y2 - y1)
                if length:
                    total += length
                    across += abs(-(y2 - y1) * c[0] + (x2 - x1) * c[1])     # |normal . side| x length
            checked += 1
            assert across / total > 0.25, f"{rec['street']}: '{side['side']} side' runs along the street"
    assert checked > 100


def test_every_place_has_a_floor_and_upstairs_is_only_over_a_shop(built):
    """Gus, 3 December 2026: every building was only its ground floor. Now each place has a floor by a rule of thumb
    (tools/floors.py), graded as a guess, and a place is upstairs only where its house has someone at street level."""
    store, world, eng = built
    from collections import defaultdict
    by_house = defaultdict(list)
    for p in world.premises.values():
        assert p.attrs["floor"] in ("ground", "upstairs"), p.name
        assert (p.attrs["floor_grade"], p.attrs["floor_source"]) == ("unverified", "floor-rule-of-thumb")
        assert p.attrs["floor_rule"]
        by_house[p.address].append(p)
    up = [p for p in world.premises.values() if p.attrs["floor"] == "upstairs"]
    assert 40 <= len(up) <= 200
    assert {p.type for p in up} == {"small_shop"}                       # never a pub or an eating place
    import tools.floors as fl
    for p in up:
        assert p.attrs["trade"].replace(" ", "_") in fl.UPSTAIRS
        assert p.attrs["floor_rule"].startswith(("an upstairs trade sharing", "upstairs trades sharing"))
    tailor = next(p for p in up if p.address == "43 Brewer street")      # a tailor and a tobacconist at one number
    shop =next(p for p in world.premises.values() if p.address == "43 Brewer street" and p.attrs["floor"] == "ground")
    assert shop.attrs["trade"] == "tobacconist" and tailor.attrs["trade"] == "tailor"
    assert fl.houses("17 & 18") == ["17", "18"] and fl.houses("37 to 39") == ["37", "38", "39"] and fl.houses("4A") == ["4A"]
    assert fl.floors_above(4.5) == 4 and fl.floors_above(4) == 3


def test_a_mind_is_told_when_a_place_is_upstairs():
    store, world, eng = build()
    walker = next(a for a in eng.agents.values()
                  if a.job == "clerk" and world.premises[a.home].type != "gateway")
    up = next(p for p in world.premises.values() if p.attrs.get("floor") == "upstairs")
    walker.mind = "external"
    walker.loc = up.id
    req = __import__("lw.brainslot", fromlist=["build_request"]).build_request(eng, walker, 0)
    assert req["here"].get("upstairs") is True
    near = [n for n in req["nearby"] if n["id"] in world.premises and world.premises[n["id"]].attrs["floor"] == "upstairs"]
    assert all(n.get("upstairs") for n in near)
    assert not any(n.get("upstairs") for n in req["nearby"] if world.premises[n["id"]].attrs["floor"] == "ground")


def test_a_failed_goad_check_sends_a_business_down_or_marks_it():
    """Gus, 3 December 2026 (23:24): where Goad's plan shows too few floors for everyone the rule puts upstairs, the
    likeliest shop front comes back to street level; where it shows no shop at street level, nobody moves but
    everyone upstairs there is marked doubtful."""
    import tools.floors as fl

    def row(kind, order):
        return {"floor": "upstairs", "rule": "r", "goad_1888": "", "goad_check": "", "doubt": "", "_kind": kind, "_order": order}

    def goad(storeys, ground):
        return {"year": "1889", "sheet": "X", "storeys": storeys, "ground": ground, "upstairs": "", "note": ""}

    # Two storeys leave one floor above the ground; three were put there. The hairdresser and the tailor come down.
    hair, tailor, photo = row("hairdresser", 2), row("tailor", 0), row("photographer", 1)
    n = fl.check_against_goad({("A street", "1"): [photo, tailor, hair]}, {("A street", "1"): goad("2", "S.")})
    assert [r["floor"] for r in (hair, tailor, photo)] == ["ground", "ground", "upstairs"]
    assert hair["rule"] == tailor["rule"] == fl.SENT_DOWN and "NO ROOM" in hair["goad_check"]
    assert photo["goad_check"].startswith("room for 1 upstairs once 2 sent back") and not photo["doubt"]
    assert (n["no room"], n["sent down"], n["doubtful"]) == (1, 2, 0)
    # A single storey has nothing above the ground: everyone comes down. Two tailors come down in page order.
    t1, t2 = row("tailor", 5), row("tailor", 3)
    fl.check_against_goad({("B street", "2"): [t1, t2]}, {("B street", "2"): goad("1", "S.")})
    assert t1["floor"] == t2["floor"] == "ground"
    # Room, but tenements at street level in 1889: both stay upstairs and both are marked.
    a, b = row("tailor", 0), row("costumier", 1)
    n = fl.check_against_goad({("C street", "3"): [a, b]}, {("C street", "3"): goad("4", "Tens.")})
    assert a["floor"] == b["floor"] == "upstairs" and a["doubt"] == b["doubt"] == fl.DOUBT
    assert (n["room"], n["no shop"], n["sent down"], n["doubtful"]) == (1, 1, 0, 2)
    # A house Goad has not been read for is left alone.
    c = row("tailor", 0)
    n = fl.check_against_goad({("D street", "4"): [c]}, {})
    assert c["floor"] == "upstairs" and not c["doubt"] and n["not read"] == 1


def test_doubtful_floors_are_marked_in_the_world_and_never_told_to_a_mind():
    store, world, eng = build()
    up = [p for p in world.premises.values() if p.attrs["floor"] == "upstairs"]
    doubted = [p for p in up if p.attrs.get("floor_doubt")]
    # every upstairs place whose house Goad shows without a shop front is marked, and nothing else is
    assert {p.id for p in doubted} == {p.id for p in up if "no shop" in p.attrs.get("floor_goad_1888", "")}
    assert "19 Gerrard street" in {p.address for p in doubted}
    assert not any(p.attrs.get("floor_doubt") for p in world.premises.values() if p.attrs["floor"] == "ground")
    # nobody is left upstairs in a building Goad shows to have had no room for them
    assert not any("NO ROOM" in p.attrs.get("floor_goad_1888", "") for p in up)
    # standing rule 4: the doubt is ours, not something a person in the street could see
    import json
    walker = next(a for a in eng.agents.values() if a.job == "clerk" and world.premises[a.home].type != "gateway")
    walker.mind, walker.loc = "external", doubted[0].id
    req = __import__("lw.brainslot", fromlist=["build_request"]).build_request(eng, walker, 0)
    assert req["here"].get("upstairs") is True
    assert "Goad" not in json.dumps(req) and "doubt" not in json.dumps(req).lower()


def test_every_shop_and_pub_has_storeys_and_a_floor_level(built):
    """Gus, 4 December 2026: research what the buildings were like and apply a rule of thumb (tools/buildings.py).
    Every shop, eating place and pub with a house number has its storeys, graded; an upstairs place has a floor."""
    store, world, eng = built
    import tools.buildings as b
    import tools.floors as fl
    housed = [p for p in world.premises.values() if p.type in b.HOUSE_TYPES and b.split_address(p.address)]
    assert len(housed) > 1200
    for p in housed:
        st = fl.storeys_value(p.attrs["storeys"])
        assert 1 <= st <= 8, p.name
        assert p.attrs["storeys_grade"] in ("approximate", "unverified") and p.attrs["storeys_basis"]
        assert p.attrs["storeys_source"] in store._sources and p.attrs["floors_above_source"] in store._sources
        # a reading of Goad is only ever 'approximate' for 1927; a rule from the readings is 'unverified'
        if p.attrs["storeys_basis"].startswith("read on Goad"):
            assert (p.attrs["storeys_grade"], p.attrs["storeys_source"]) == ("approximate", "goad-1888-89")
        level = p.attrs["floor_level"]
        assert (level > 0) == (p.attrs["floor"] == "upstairs"), p.name
        assert level <= max(1, fl.floors_above(st)), p.name
        if p.attrs.get("trade") == "photographer" and level:
            assert level == max(1, fl.floors_above(st))            # at the top, for the light
    # the two streets of 1886-7 take the Survey of London's figure
    new = [p for p in housed if b.split_address(p.address)[1].lower() in ("shaftesbury avenue", "charing cross road")
           and not p.attrs["storeys_basis"].startswith("read on Goad")]
    assert new and all(p.attrs["storeys"] == "5" and p.attrs["storeys_source"] == "survey-of-london-33-34" for p in new)
    # a theatre, a station or a church is not a house: the rule leaves it alone
    assert not any("storeys" in p.attrs for p in world.premises.values() if p.type in ("theatre", "tube_station", "church"))
    assert b.split_address("33 Rose street, Covent garden WC2") == ("33", "Rose street") and b.split_address("Strand") is None
    assert b.half(4.25) == 4.5 and b.show(4.5) == "4½" and b.show(4.0) == "4"


def test_the_storeys_rule_is_tested_against_the_houses_read():
    """Each house read on Goad's plan is set aside in turn and the rule asked what it would have said."""
    import csv
    import yaml
    import tools.buildings as b
    import tools.floors as fl
    goad = {(r["street"], r["number"]): r for r in csv.DictReader(open(b.PACK / "goad_1888.csv"), delimiter="|")}
    rule = b.Rule(goad, yaml.safe_load((b.PACK / "consts.yaml").read_text()))
    out = [abs(rule.storeys(s, n, without_reading=True)[0] - fl.storeys_value(g["storeys"])) for (s, n), g in goad.items()]
    assert len(out) >= 60
    assert sum(1 for d in out if d <= 0.5) / len(out) > 0.75          # 55 of 66 on 4 December 2026
    read = rule.storeys("King street", "6")
    assert read[0] == 4 and read[2] == "approximate"                   # the Essex Serpent's house, as Goad drew it
    assert rule.storeys("King street", "6", without_reading=True)[2] == "unverified"


# ------------------------------------------------- the night of 31 December
@pytest.fixture(scope="module")
def new_year():
    """The world run from its start, six in the evening of 31 December 1926, to the end of 2 January,
    with a note of where everybody was at the start, at eight, at midnight, at one and at three."""
    store, world, eng = build()
    eng.start()
    seen = {"start": {a.id: (a.loc, a.act.get("kind"), a.act.get("what", "")) for a in eng.agents.values()}}
    for label, t in (("20:00", tmin(1926, 12, 31, 20)), ("midnight", 0), ("01:00", 60), ("03:00", 180)):
        eng.run_until(t)
        seen[label] = {a.id: (a.loc, a.act.get("kind"), a.act.get("what", "")) for a in eng.agents.values()}
    eng.run_until(2 * DAY)
    eng.flush()
    return store, world, eng, seen


def test_the_run_begins_on_the_evening_of_31_december(new_year):
    """Gus, 4 December 2026 ('run them'): begin the evening before, so that midnight arrives with people
    where they would have been and not all in bed."""
    store, world, eng, seen = new_year
    assert eng.t0 == tmin(1926, 12, 31, 18) == -360
    kinds = [kind for _, kind, _ in seen["start"].values()]
    assert kinds.count("sleep") == 0 and kinds.count("work") > 1000        # six o'clock: at work or at home, awake
    # the hours before 1 January are kept apart; the daily figures still begin with 1 January
    assert eng.lead_in["day"] == -1 and [d["day"] for d in eng.daily] == [0, 1]
    # Friday 31 December was a payday: the cash people start with stands for it, so nobody is paid twice
    assert store.db.execute("SELECT COUNT(*) FROM ledger WHERE t < 0 AND reason = ?", ("week's wages",)).fetchone()[0] == 0
    assert store.db.execute("SELECT MIN(t) FROM ledger").fetchone()[0] == eng.t0
    # people eat that evening (a mistake found on 4 December: a rule that assumed the clock never read below nought)
    assert eng.lead_in["events"]["meal"] > 1500
    assert not eng.violations


def test_people_are_out_at_midnight_on_new_years_eve(new_year):
    """Gus, 3 December 2026: 'there is no one outside at midnight or the following few hours, even though
    its new years day, that is not realistic at all.' Before this, 4,272 of 4,325 were asleep at half past twelve."""
    store, world, eng, seen = new_year
    from collections import Counter
    out = [(i, loc, what) for i, (loc, kind, what) in seen["midnight"].items() if kind == "attend"]
    by_what = Counter(what for _, _, what in out)
    assert by_what["seeing the New Year in"] > 800           # Trafalgar Square and Piccadilly Circus
    assert by_what["gone on to St Paul's"] > 300
    assert by_what["New Year's Eve party"] == 600             # four hotels
    assert by_what["watch-night service"] > 20               # nobody leaves a watch-night service before midnight
    assert sum(1 for i, _, _ in out if eng.agents[i].visit is None) > 400     # the district's own people too
    assert {world.premises[loc].type for _, loc, _ in out} == {"square", "hotel", "church", "beyond"}
    # nothing has begun at eight (the hotel parties begin at half past), and by three everyone has gone home
    assert not any(kind == "attend" for _, kind, _ in seen["20:00"].values())
    assert not any(kind in ("attend", "walk") and eng.agents[i].visit for i, (_, kind, _) in seen["03:00"].items())
    assert not any(kind == "attend" for _, kind, _ in seen["03:00"].values())
    # since the rotas of 6 December some turns begin that evening, so someone can be late for one; each has its
    # cause, as every lateness must, and the morning after is the worst (see the tests of the body)
    evening = [json.loads(d) for (d,) in store.db.execute("SELECT data FROM event WHERE kind='late_for_work' AND t<0")]
    assert eng.lead_in["late_for_work"] == len(evening) <= 3 and all(d["cause"] for d in evening)


def test_visitors_are_invented_marked_and_kept_out_of_the_figures(new_year):
    store, world, eng, seen = new_year
    visitors = [a for a in eng.agents.values() if a.visit]
    expected = sum(p["visitors"] * len(p["places"]) for parts in world.occasions.values() for p in parts)
    assert len(visitors) == expected == 1700
    for a in visitors[::97]:
        attrs, grade, source = store.db.execute("SELECT attrs, grade, source_id FROM node WHERE id=?", (a.id,)).fetchone()
        assert (grade, source) == ("synthetic", "popsynth") and json.loads(attrs)["visitor_for"] == a.visit.get("first_for", a.visit["what"])
    assert all(not a.named_in and not a.employer for a in visitors)
    # they are not counted among the district's people, carry no money and buy nothing
    assert len(eng.residents) == len(eng.agents) - len(visitors)
    assert all(d["people"] == len(eng.residents) for d in [eng.lead_in] + eng.daily)
    assert store.db.execute("SELECT COUNT(*) FROM ledger WHERE payer LIKE 'v%' OR payee LIKE 'v%'").fetchone()[0] == 0
    # nobody here knows them, and once home they stay home
    assert not any(a.id in eng.knows or any(a.id in k for k in eng.knows.values()) for a in visitors[::97])
    assert all(a.loc == a.home and a.act.get("kind") == "idle" for a in visitors)
    # adding them did not change who lives and works here: the residents are numbered first
    assert all(a.idx < len(eng.residents) for a in eng.residents)


def test_every_new_year_figure_is_marked_as_a_guess(built):
    """No report gives a number of people for any place inside the map (docs/new_year_1927.md)."""
    store, world, eng = built
    rows = store.db.execute("SELECT key, grade, source_id, note FROM const WHERE key LIKE 'occasion.%'").fetchall()
    assert len(rows) == 4
    for key, grade, source, note in rows:
        assert (grade, source) == ("unverified", "new-year-reports"), key
        assert "guess" in note or "inference" in note, key
    for key in ("sim.start", "outing.decide_hours_before", "outing.rest_before_work_hours", "visitor.share_men"):
        assert store.db.execute("SELECT grade FROM const WHERE key=?", (key,)).fetchone()[0] == "synthetic"
    squares = [world.premises[p] for p in world.of_type("square")]
    assert {p.name for p in squares} == {"Trafalgar Square", "Piccadilly Circus"} and all(p.grade == "unverified" for p in squares)
    assert [world.premises[p].grade for p in world.of_type("beyond")] == ["synthetic"]
    # the way to St Paul's is not one of the ways home: nobody is given it to live at
    assert not any(a.home in world.of_type("beyond", "square") for a in eng.agents.values())


def test_a_church_opens_late_only_for_the_watch_night_service(built):
    store, world, eng = built
    church = world.of_type("church")[0]
    assert not world.is_open(church, tmin(1926, 12, 31, 22, 30))
    assert world.is_open(church, tmin(1926, 12, 31, 23, 30))
    assert world.closes_at(church, tmin(1926, 12, 31, 23, 30)) == tmin(1927, 1, 1, 0, 30)
    assert not world.is_open(church, tmin(1927, 1, 1, 23, 30))             # an ordinary night


def test_hotel_staff_stay_on_until_the_party_is_over(new_year):
    store, world, eng, seen = new_year
    by_name = {p.name: p.id for p in world.premises.values()}
    savoy, waldorf = by_name["Savoy Hotel"], by_name["Waldorf Hotel"]
    # those on duty when the party begins at half past eight stay on (since 6 December hotel staff have rotas)
    start = -210
    kept = [a for a in eng.residents if a.employer == savoy and world.shifts.is_open(a.shift, start)
            and not world.shifts.is_open(a.shift, 60)]
    assert len(kept) > 3 and all(seen["01:00"][a.id][:2] == (savoy, "work") for a in kept)
    assert not any(seen["03:00"][a.id][1] == "work" for a in kept)          # let go at a quarter past two
    # a hotel with no party reported keeps its usual hours: at one in the morning only its night turn is at work
    at_work = [a for a in eng.residents if a.employer == waldorf and seen["01:00"][a.id][1] == "work"]
    assert all(world.shifts.is_open(a.shift, 60) for a in at_work)


def test_a_mind_is_told_what_is_going_on_where_it_stands_and_nothing_to_come():
    """Standing rule 4. Someone standing in Trafalgar Square can see a crowd seeing the New Year in.
    They cannot see, at eight in the evening, that there will be one."""
    from lw.brainslot import build_request
    store, world, eng = build()
    eng.start()
    square = next(p.id for p in world.premises.values() if p.name == "Trafalgar Square")
    walker = next(a for a in eng.residents if a.job == "clerk" and world.premises[a.home].type != "gateway")
    walker.mind, walker.loc = "external", square
    early = build_request(eng, walker, tmin(1926, 12, 31, 20))
    assert "going_on" not in early["here"] and "New Year" not in json.dumps(early)
    late = build_request(eng, walker, tmin(1926, 12, 31, 23, 40))
    assert late["here"]["going_on"] == "seeing the New Year in"
    after = build_request(eng, walker, tmin(1927, 1, 1, 1))
    assert "going_on" not in after["here"]
    for req in (early, late, after):            # never the pack's figures: chances, numbers of visitors, hours to come
        text = json.dumps(req)
        assert "visitors" not in text and "resident_chance" not in text and "occasion" not in text


# ------------------------------------------------- the character engine, stage one: bodies that fail
def test_drink_tells_on_a_person_and_wears_off():
    store, world, eng = build()
    eng.start()
    a = next(x for x in eng.residents if x.local_pub and world.premises[x.home].type != "gateway")
    t = tmin(1927, 1, 3, 20)
    eng.run_until(t)
    a.act, a.loc, a.drink, a.needs_t = {}, a.local_pub, 0.0, t
    eng.transfer(t, "EXTERNAL", a.id, money.lsd(shillings=5), "test float")
    assert eng._apply(a, {"do": "drink", "at": a.local_pub, "minutes": 105}, t)
    pints = a.act["pints"]
    assert pints == 3 and a.drink == 0.0                 # it tells once it is drunk, not when it is ordered
    eng.run_until(t + 105)
    assert a.drink >= pints - 0.01
    before = a.drink
    eng._needs(a, eng.t + 150)                           # two and a half hours on: a pint has worn off
    assert abs((before - a.drink) - 2.5 * world.number("body.drink.wears_off_per_hour")) < 0.01
    eng._needs(a, eng.t + 3000)
    assert a.drink == 0.0                                # and it never goes below nought


def test_every_late_arrival_has_its_cause_and_the_morning_after_new_year_is_the_worst(new_year):
    """Gus, 4 December 2026: 'the fact no-one is late for work on New Years day is not realistic'. The bar
    'nobody is late' is retired; in its place every lateness has a cause in the log."""
    store, world, eng, seen = new_year
    rows = store.db.execute("SELECT t, actor, data FROM event WHERE kind='late_for_work' ORDER BY seq").fetchall()
    assert rows
    for t, actor, data in rows:
        d = json.loads(data)
        assert d["cause"] and d["cause"]["why"] in ("slept through", "laid up"), (actor, t)
        # the cause is that person's own morning: an oversleeping logged for them earlier the same day
        earlier = store.db.execute("SELECT COUNT(*) FROM event WHERE actor=? AND kind IN ('overslept','laid_up') "
                                   "AND t<? AND t>?", (actor, t, t - 12 * 60)).fetchone()[0]
        assert earlier == 1, (actor, t)
    # more people sleep through on 1 January than on the Sunday after, and most of them are short of sleep
    over = [json.loads(r[0]) for r in store.db.execute(
        "SELECT data FROM event WHERE kind='overslept' AND t>=0 AND t<?", (DAY,)).fetchall()]
    assert eng.daily[0]["slept_through"] == len(over) > 2 * eng.daily[1]["slept_through"]
    assert sum(1 for d in over if d["tiredness"] > world.number("body.rested_below")) > len(over) / 2
    assert eng.daily[0]["late_for_work"] > 10
    assert not eng.violations


def test_someone_with_a_great_deal_of_drink_on_them_may_not_get_up_at_all():
    """No one in the run drinks enough for this yet, so the case is forced: it waits for heavier nights."""
    store, world, eng = build()
    world.c["body.laid_up.chance"] = 1.0
    eng.start()
    a = next(x for x in eng.residents if x.shift == "shop" and world.premises[x.home].type != "gateway")
    t = tmin(1927, 1, 4, 1)                               # one in the morning, Tuesday
    eng.run_until(t)
    a.act, a.loc, a.plan, a.fatigue, a.needs_t = {}, a.home, [], 60.0, t
    wake = world.shifts.next_opening(a.shift, t) - 90
    assert eng._apply(a, {"do": "sleep", "until": wake}, t)
    a.drink = 6.0                                        # six pints still telling at one in the morning
    eng.run_until(wake + 10 * 60)
    kinds = [m["kind"] for m in a.memory]
    assert "laid_up" in kinds and ("late_for_work" in kinds or "stayed_away" in kinds)
    bad = next(m for m in a.memory if m["kind"] in ("late_for_work", "stayed_away"))
    assert bad["data"]["cause"]["why"] == "laid up" and bad["data"]["cause"]["pints"] >= world.number("body.laid_up.pints_left")


def test_a_person_remembers_their_own_bad_morning_and_a_mind_is_told_only_its_own(new_year):
    from lw.brainslot import build_request
    from lw.record import in_words
    store, world, eng, seen = new_year
    late = next(a for a in eng.residents if any(m["kind"] == "late_for_work" for m in a.memory))
    other = next(a for a in eng.residents if not a.memory)
    told = build_request(eng, late, eng.t)["you"]
    assert any("late for work" in line for line in told["lately"]) and told["drink"] == "clear-headed"
    assert build_request(eng, other, eng.t)["you"]["lately"] == []
    assert late.name not in json.dumps(build_request(eng, other, eng.t)["you"])
    assert len(late.memory) <= world.number("record.memory_keep")
    # every remembered thing is an event the referee logged, word for word
    for m in late.memory:
        row = store.db.execute("SELECT data FROM event WHERE actor=? AND t=? AND kind=?", (late.id, m["t"], m["kind"])).fetchone()
        assert row and json.loads(row[0]) == m["data"] and in_words(m)


def test_the_figures_for_the_body_are_all_marked_as_choices_and_real_people_are_not_spared(new_year):
    store, world, eng, seen = new_year
    rows = store.db.execute("SELECT key, grade, source_id FROM const WHERE key LIKE 'body.%' OR key LIKE 'record.%'").fetchall()
    assert len(rows) == 15 and all((g, s) == ("synthetic", "character-engine") for _, g, s in rows)
    # Gus, 4 December: the real people the directory names get an invented character like anyone else
    real = {a.id for a in eng.residents if a.named_in}
    hit = {r[0] for r in store.db.execute("SELECT DISTINCT actor FROM event WHERE kind='overslept'").fetchall()}
    assert real & hit


# ------------------------------------------------- the character engine, stage two: leanings and competing wants
@pytest.fixture(scope="module")
def fortnight():
    """Sixteen days from the start, for the bars that need two whole weeks."""
    store, world, eng = build()
    eng.run_until(16 * DAY)
    eng.flush()
    return store, world, eng


def test_everyone_has_a_character_and_it_is_marked_as_invented(fortnight):
    from lw.character import LEANINGS
    store, world, eng = fortnight
    res = eng.residents
    assert all(set(a.leanings) == set(LEANINGS) and all(v in (0.0, 0.5, 1.0) for v in a.leanings.values()) for a in res)
    assert all(not a.leanings for a in eng.agents.values() if a.visit)            # visitors are a crowd, not characters
    from lw.character import shifted, sign_way
    shares, size = world.c["leaning.shares"], world.c["sign.size"]
    for name, base in shares.items():                 # the dice give what the pack asks for, as each person's sign shifts it
        want = [sum(shifted(base, sign_way(world, a.sign, name), size)[i] for a in res) / len(res) for i in range(3)]
        got = [sum(1 for a in res if a.leanings[name] == lv) / len(res) for lv in (0.0, 0.5, 1.0)]
        assert all(abs(g - w) < 0.03 for g, w in zip(got, want)), (name, got, want)
    assert all(a.leanings["devout"] >= 0.5 for a in res if a.churchgoer)
    # Gus, 4 December: the real people the directory names get an invented character like anyone else, and it says so
    real = next(a for a in res if a.named_in)
    attrs = json.loads(store.db.execute("SELECT attrs FROM node WHERE id=?", (real.id,)).fetchone()[0])
    assert set(attrs["leanings"]) == {"steady", "sociable", "fond of drink", "careful with money", "devout", "home-loving",
                                      "neighbourly"}
    assert attrs["leanings_are"].startswith("invented")
    keys = [r[0] for r in store.db.execute("SELECT key FROM const WHERE (key LIKE 'leaning.%' OR key LIKE 'want.%' "
                                           "OR key LIKE 'choice.%' OR key LIKE 'work.%' OR key LIKE 'save.%' OR key LIKE 'help.%') "
                                           "AND grade='synthetic' AND source_id='character-engine'")]
    assert len(keys) == 21                              # every one a guess, and graded as one


def test_character_tells_and_it_lasts(fortnight):
    """The bars put to Gus on 4 December: one person's second week is more like their own first week than like
    a stranger's; and people differ for reasons that are theirs."""
    from lw.measures import character_bars
    store, world, eng = fortnight
    bars = character_bars(store, eng)
    assert bars["sameness"] and bars["difference"], bars
    # the least steady are late several times as often as the steadiest
    def late_per_head(level):
        grp = [a for a in eng.residents if a.leanings["steady"] == level]
        return sum(1 for a in grp for m in a.memory if m["kind"] == "late_for_work") / len(grp)
    assert late_per_head(0.0) > 2 * late_per_head(1.0)
    assert not eng.violations


def test_a_drink_has_its_reasons_and_a_friend_asking_is_one_of_them(fortnight):
    store, world, eng = fortnight
    rows = store.db.execute("SELECT t, actor, place, data FROM event WHERE kind='pub_visit' ORDER BY seq").fetchall()
    first = [(t, actor, place, json.loads(d)) for t, actor, place, d in rows if '"round"' not in d]
    assert all(d.get("why") for _, _, _, d in first)                               # every visit says why
    asked = [(t, actor, place, d) for t, actor, place, d in first if any(w.startswith("asked along by ") for w in d["why"])]
    assert len(asked) > 100
    by_name = {a.name: a for a in eng.residents}
    for t, actor, place, d in asked[::25]:                                         # the friend is real, known to them, and went there
        name = next(w for w in d["why"] if w.startswith("asked along by "))[len("asked along by "):]
        assert by_name[name]                       # two residents can share a name: the friend is the one they know
        friend = next(a for a in eng.residents if a.name == name and a.id in eng.knows[actor])
        assert store.db.execute("SELECT COUNT(*) FROM event WHERE kind='pub_visit' AND actor=? AND place=? AND t BETWEEN ? AND ?",
                                (friend.id, place, t - 90, t + 90)).fetchone()[0] >= 1
    # one more is only ever had in the pub a person is already in, and some nights run long
    rounds = [(t, actor, place) for t, actor, place, d in rows if '"round"' in d]
    assert rounds
    for t, actor, place in rounds[::200]:
        assert store.db.execute("SELECT COUNT(*) FROM event WHERE kind='pub_visit' AND actor=? AND place=? AND t<? AND t>?",
                                (actor, place, t, t - 6 * 60)).fetchone()[0] >= 1
    night = {}
    for t, actor, place, d in rows:
        night[(actor, (t - 360) // DAY)] = night.get((actor, (t - 360) // DAY), 0) + json.loads(d)["pints"]
    # heavy nights stay the exception. The bound was one in ten until the star signs made the district a little
    # fonder of drink, as Gus allowed (13 December, B): 10.1% of drinking nights on 17 December (docs/star_signs_built.md)
    assert max(night.values()) >= 6 and sum(1 for v in night.values() if v >= 5) < 0.12 * len(night)


def test_lateness_is_docked_from_the_weeks_wage(fortnight):
    store, world, eng = fortnight
    docked = store.db.execute("SELECT t, actor, data FROM event WHERE kind='docked' AND t < ? ORDER BY seq",
                              (tmin(1927, 1, 7, 18),)).fetchall()                   # before the first payday of the run
    assert docked
    lost = {}
    for t, actor, data in docked:
        lost[actor] = lost.get(actor, 0) + json.loads(data)["pay"]
        assert json.loads(data)["minutes"] % 15 == 0
    for actor, pay in list(lost.items())[:40]:
        a = eng.agents[actor]
        paid = store.db.execute("SELECT amount FROM ledger WHERE payee=? AND reason=? AND t=?",
                                (actor, "week's wages", tmin(1927, 1, 7, 18))).fetchone()[0]
        assert paid == a.wage - pay and 0 < pay < a.wage / 4
    assert sum(eng.bal.values()) == 0                                              # the employer keeps what was docked


def test_a_mind_is_told_its_own_character_and_wants(fortnight):
    from lw.brainslot import build_request
    store, world, eng = fortnight
    a = next(x for x in eng.residents if x.leanings["drink"] == 1.0 and x.leanings["steady"] == 0.0)
    you = build_request(eng, a, eng.t)["you"]
    assert you["character"]["fond of drink"] == "high" and you["character"]["steady"] == "low"
    assert set(you["wanting"]) == {"company", "amusement", "drink"}
    text = json.dumps(build_request(eng, a, eng.t))
    assert "leaning.shares" not in text and "choice." not in text                  # never the pack's figures


def test_character_works_both_ways_the_careful_put_by_and_the_neighbourly_help(fortnight):
    """Gus, 4 December 2026, 20:50: character should shape how people do in good ways too, not only when
    things go wrong: people who save, who help a neighbour, who get on at work."""
    store, world, eng = fortnight
    res = eng.residents
    # the careful have something put by after two paydays; those who are not careful have nothing
    def saved(level):
        return sorted(eng.saved(a) for a in res if a.leanings["thrift"] == level and a.employed)
    assert saved(0.0)[-1] == 0 and saved(1.0)[len(saved(1.0)) // 2] > saved(0.5)[len(saved(0.5)) // 2] > 0
    assert all(eng.bal[k] >= 0 for k in eng.bal if k.startswith("saved:")) and sum(eng.bal.values()) == 0
    # someone short of a meal was lent the price of one by a person who knows them, who could spare it
    helped = store.db.execute("SELECT t, actor, data FROM event WHERE kind='was_helped' ORDER BY seq").fetchall()
    assert len(helped) > 10
    by_name = {a.name: a for a in res}
    meal = world.amount("price.meal_home")
    for t, actor, data in helped[::5]:
        d = json.loads(data)
        lender = by_name[d["by"]]
        assert lender.id in eng.knows[actor] and d["amount"] == int(world.number("help.meals")) * meal
        assert store.db.execute("SELECT COUNT(*) FROM ledger WHERE t=? AND payer=? AND payee=? AND amount=?",
                                (t, lender.id, actor, d["amount"])).fetchone()[0] == 1
    lent = {r[0] for r in store.db.execute("SELECT DISTINCT actor FROM event WHERE kind='helped'")}
    assert sum(1 for i in lent if eng.agents[i].leanings["neighbourly"] == 1.0) > sum(1 for i in lent if eng.agents[i].leanings["neighbourly"] == 0.0)
    assert store.db.execute("SELECT COUNT(*) FROM event WHERE kind='repaid'").fetchone()[0] > 0      # and it is paid back


def test_a_run_of_good_weeks_can_earn_a_rise_and_a_late_week_cannot():
    store, world, eng = build()
    world.c["work.rise_chance"] = 1.0                   # forced: in the run the first rises come on 28 January
    eng.start()
    payday = tmin(1927, 1, 7, 18)
    eng.run_until(payday - 1)
    good, late = [a for a in eng.residents if a.employed and a.wage and not a.late_this_week][:2]
    good.good_weeks = late.good_weeks = 3
    late.late_this_week = True
    was = good.wage, late.wage
    eng.run_until(payday + 1)
    assert good.wage > was[0] and (good.wage - was[0]) % 4 == 0 and good.good_weeks == 0
    assert late.wage == was[1] and late.good_weeks == 0
    assert any(m["kind"] == "rise" for m in good.memory) and not any(m["kind"] == "rise" for m in late.memory)


# ------------------------------------------------- the character engine, stage three: households
def test_households_follow_the_census_and_are_marked_as_invented(fortnight):
    from lw.household import in_words
    store, world, eng = fortnight
    res = eng.residents
    assert all(a.household for a in res) and not any(a.household for a in eng.agents.values() if a.visit)
    def share(lo, hi):
        grp = [a for a in res if a.sex == "m" and lo <= a.age <= hi]
        return sum(a.household["status"] == "married" for a in grp) / len(grp)
    assert abs(share(30, 34) - 0.756) < 0.06 and abs(share(35, 44) - 0.827) < 0.05          # Table 39, as the pack holds it
    fathers = [a.household["children"] for a in res if a.sex == "m" and 35 <= a.age <= 44 and a.household["status"] == "married"]
    assert abs(sum(fathers) / len(fathers) - 2.05) < 0.3                                    # Table 71
    # what the directory prints before a real person's name is kept; the rest is invented and says so
    for a in res:
        if a.household["printed"] == "Miss":
            assert a.household["status"] == "single"
        if a.household["printed"] == "Mrs":
            assert a.household["status"] in ("married", "widowed")
    mrs = next(a for a in res if a.household["printed"] == "Mrs")
    plain = next(a for a in res if a.named_in and not a.household["printed"])
    card = lambda a: json.loads(store.db.execute("SELECT attrs FROM node WHERE id=?", (a.id,)).fetchone()[0])
    assert card(mrs)["household"] == in_words(mrs) and "directory prints 'Mrs'" in card(mrs)["household_is"]
    assert card(plain)["household_is"].startswith("invented")
    grades = dict((k, (g, s)) for k, g, s in store.db.execute("SELECT key, grade, source_id FROM const WHERE key LIKE 'household.%'"))
    assert grades["household.married_men"] == grades["household.children_mean"] == ("approximate", "census-1921")
    assert grades["household.married_working_women"] == ("unverified", "census-1921")
    assert all(v == ("synthetic", "character-engine") for k, v in grades.items()
               if k not in ("household.married_men", "household.children_mean", "household.married_working_women"))
    assert "census-1921" in store._sources


def test_family_first_and_families_that_go_short(fortnight):
    """Standing rule 10: at home, character works both ways. The home-loving give up pocket money so that the
    family has what it needs; those who are not keep theirs, and the family goes short."""
    from lw.household import hand_over, keeps_others
    store, world, eng = fortnight
    made = [(eng.agents[i], json.loads(d)) for i, d in store.db.execute("SELECT actor, data FROM event WHERE kind='made_up'")]
    short = [(eng.agents[i], json.loads(d)) for i, d in store.db.execute("SELECT actor, data FROM event WHERE kind='family_short'")]
    assert made and short
    assert all(a.leanings["home"] >= 0.5 and keeps_others(a) and d["gave_up"] > 0 for a, d in made)
    def short_weeks_per_head(level):
        grp = [a for a in eng.residents if keeps_others(a) and a.leanings["home"] == level]
        return sum(1 for a, _ in short if a.leanings["home"] == level) / len(grp)
    assert short_weeks_per_head(0.0) > 2 * short_weeks_per_head(1.0)
    payday = tmin(1927, 1, 7, 18)                        # what left the purse is what the household rule says
    for a in [a for a in eng.residents if keeps_others(a) and a.wage and not any(m["kind"] in ("rise", "docked") for m in a.memory)][:60]:
        paid = store.db.execute("SELECT amount FROM ledger WHERE payer=? AND payee='pool:household' AND t=?", (a.id, payday)).fetchone()
        assert paid and paid[0] == hand_over(a, eng)["handed"]
    # most families are kept in full, most weeks: on most days nothing much happens
    kept = sum(d["events"].get("families_kept_in_full", 0) for d in eng.daily)
    assert kept > 5 * sum(d["events"].get("families_short", 0) for d in eng.daily)
    assert sum(eng.bal.values()) == 0


def test_someone_at_home_gets_a_person_up_and_is_something_to_go_home_to(fortnight):
    from lw.measures import pub_nights
    store, world, eng = fortnight
    over = dict(store.db.execute("SELECT actor, COUNT(*) FROM event WHERE kind='overslept' GROUP BY actor").fetchall())
    def per_head(group):
        return sum(over.get(a.id, 0) for a in group) / len(group)
    res = eng.residents
    assert per_head([a for a in res if not a.household["someone_at_home"]]) > 1.3 * per_head([a for a in res if a.household["someone_at_home"]])
    nights = pub_nights(store, 2, 15)
    def evenings(group):
        return sum(nights[a.id] for a in group) / len(group)
    men = [a for a in res if a.sex == "m" and a.local_pub]
    family_men = [a for a in men if a.household["kind"] == "family"]
    assert evenings([a for a in family_men if a.leanings["home"] == 1.0]) < evenings([a for a in family_men if a.leanings["home"] == 0.0])
    assert evenings(family_men) < evenings([a for a in men if a.household["kind"] == "lodger"])


def test_a_mind_is_told_its_own_household(fortnight):
    from lw.brainslot import build_request
    from lw.household import in_words
    store, world, eng = fortnight
    a = next(x for x in eng.residents if x.household["kind"] == "family" and x.sex == "m")
    assert build_request(eng, a, eng.t)["you"]["household"] == in_words(a) and "at home" in in_words(a)


# ------------------------------------------------- the character engine, stage four: plans and promises
def test_promises_are_kept_or_broken_and_each_is_accounted_for(fortnight):
    """Standing rule 10 among friends: a word kept and a word broken both happen, both are logged, and the
    steadiest keep more of theirs."""
    from lw.measures import promise_bars
    store, world, eng = fortnight
    bars = promise_bars(store, eng)
    assert bars["accounted"] and bars["kept_by_character"], bars
    assert bars["met_as_arranged"] > 500 and bars["word_broken"] > 50 and bars["left_waiting"] > 30 and bars["arrangements_made"] > 100
    assert all(json.loads(d)["why"] for (d,) in store.db.execute("SELECT data FROM event WHERE kind='broke_word'"))
    # someone left waiting, who has never met that friend as arranged, thinks the less of them
    from collections import Counter
    seen = Counter(a.name for a in eng.residents)                                   # a few names are borne by two people
    by_name = {a.name: a for a in eng.residents if seen[a.name] == 1}
    met = {(actor, json.loads(d)["with"]) for actor, d in store.db.execute("SELECT actor, data FROM event WHERE kind='kept_word'")}
    checked = 0
    for actor, d in store.db.execute("SELECT actor, data FROM event WHERE kind='let_down'").fetchall():
        friend = json.loads(d)["by"]
        if friend in by_name and (actor, friend) not in met:
            assert eng.regard(actor, by_name[friend].id) < 50
            checked += 1
    assert checked > 10
    assert any(v > 50 for v in eng._regard.values())                               # and friends who met think the more
    # a weekly evening is for two people who know each other and are both free that evening
    with_one = [a for a in eng.residents if a.standing]
    assert 0.08 < len(with_one) / len(eng.residents) < 0.22
    for a in with_one[::20]:
        s = a.standing[0]
        b = eng.agents[s["with"]]
        assert b.id in eng.knows[a.id] and b.standing[0]["with"] == a.id and b.standing[0]["weekday"] == s["weekday"]
        t = ((s["weekday"] - 5) % 7) * DAY + s["minute"]
        assert not any(p.shift and world.shifts.is_open(p.shift, t) for p in (a, b))
    assert not eng.violations


def test_what_is_arranged_becomes_a_plan_the_engine_carries_out():
    """The bar set for the phone line on 2 December: anything agreed (to meet someone at six) becomes a plan
    the engine then carries out. An arrangement is an intent like any other, so an outside mind can make one."""
    from lw.brainslot import build_request
    store, world, eng = build()
    world.c["promise.accept"] = 5.0                                    # forced: the friend agrees, and means to come
    world.c["promise.keep"] = {**world.c["promise.keep"], "base": 500}
    eng.start()
    t, when = tmin(1927, 1, 4, 12), tmin(1927, 1, 6, 19, 30)           # asked on Tuesday, for Thursday evening
    eng.run_until(t)
    def free(p):
        return p.wage and not p.standing and not p.promises and not (p.shift and (world.shifts.is_open(p.shift, when) or world.shifts.is_open(p.shift, when - 120)))
    me = next(a for a in eng.residents if a.local_pub and free(a) and any(free(eng.agents[b]) for b in eng.knows[a.id]))
    friend = next(eng.agents[b] for b in sorted(eng.knows[me.id]) if free(eng.agents[b]))
    assert eng._apply(me, {"do": "arrange", "with": friend.id, "at": me.local_pub, "when": when}, t)
    assert [p["with"] for p in friend.promises] == [me.id] and [p["with"] for p in me.promises] == [friend.id]
    assert any(friend.name in line for line in build_request(eng, me, t)["you"]["promised"])
    eng.run_until(when + 30)
    assert friend.loc == me.local_pub and friend.act.get("kind") == "drink" and friend.act.get("promise") == friend.promises[0]["id"]
    eng.run_until(when + 6 * 60)
    assert friend.promises[0]["state"] == "kept"
    assert any(m["kind"] in ("kept_word", "let_down") for m in friend.memory)


def test_a_loan_that_could_be_paid_and_is_put_off_costs_regard():
    store, world, eng = build()
    world.c["promise.repay_chance"] = [0.0, 0.0, 0.0]                  # forced: nobody pays back
    eng.start()
    payday = tmin(1927, 1, 7, 18)
    eng.run_until(payday - 1)
    debtor = next(a for a in eng.residents if a.employed and a.wage and a.household.get("kind") == "lodger")
    lender = eng.agents[sorted(eng.knows[debtor.id])[0]]
    debtor.owes.append({"to": lender.id, "amount": 32})
    eng.run_until(payday + 1)
    assert debtor.owes and debtor.owes[0].get("put_off") and eng.regard(lender.id, debtor.id) < 50
    assert any(m["kind"] == "put_off" for m in debtor.memory)


def test_a_house_licensed_for_men_takes_only_men_and_nobody_with_family_under_its_roof(built):
    """Bruce House: 'licensed for 715 men' in Westminster's health report for 1926. Its lodgers are men, none
    has a wife or children at home, and making it so changed who sleeps where and nothing else."""
    store, world, eng = built
    house = next(pid for pid, p in world.premises.items() if p.name.startswith("Bruce House"))
    p = world.premises[house]
    assert (p.grade, p.source, p.attrs["lodgers"], p.attrs["licensed_for"]) == ("documented", "westminster-moh-1926", "men", 715)
    inside = [a for a in eng.residents if a.home == house]
    lodgers = [a for a in inside if a.employer != house]
    assert len(lodgers) == p.attrs["capacity"] and all(a.sex == "m" for a in inside)      # every bed still filled, by a man
    assert all(a.household["kind"] == "lodger" and not a.household["someone_at_home"] for a in lodgers)
    # the rule is general: no house that says who it is licensed for has anyone else as a lodger
    takes = {pid: {"men": "m", "women": "f"}[q.attrs["lodgers"]] for pid, q in world.premises.items() if q.attrs.get("lodgers")}
    assert not [a for a in eng.residents if a.home in takes and a.home != a.employer
                and (a.sex != takes[a.home] or a.household["kind"] != "lodger")]
    # those who changed places are housed in the district still: as many live here as before, and as many are married
    assert sum(1 for a in eng.residents if world.premises[a.home].type != "gateway") == 1210
    # (1,883 until 30 December 2026, job 76: Television Ltd became a place with six invented people, two of them married men, and
    # making six more people moved the dice for some of those made after them. Nobody was moved out of the district: 1,210 still.)
    assert sum(1 for a in eng.residents if a.sex == "m" and a.household["status"] == "married") == 1887


# ---- who is serving, and meals in working hours (docs/serving.md, 6 December 2026) ----

def test_an_open_shop_or_pub_always_has_someone_serving(week):
    """Gus, 6 December 2026: a bar that sees an open shop or pub with nobody serving. The engine writes every
    such spell to the log with its reason. The only reason allowed is that its people were late or absent."""
    from lw.measures import serving_bar
    store, world, eng, status = week
    bar = serving_bar(store, also=world.c["rota.cover"])
    assert "dining_rooms" in bar["held_for"] and "hotel" in bar["held_for"] and "tube_station" in bar["held_for"]
    assert bar["holds"] and bar["shops_and_pubs_left_with_nobody_serving"] == 0, bar
    assert bar["times_the_last_one_serving_was_refused_leave"] == 0      # the routine never asks to walk out
    # the count the engine keeps agrees with where people are: at the end of the run, and for every place
    for pid in world.premises:
        there = sum(1 for a in eng.residents if a.employer == pid and a.loc == pid and a.post == pid)
        assert eng._serving[pid] == there, pid
    # other kinds of place are seen too, and reported: a church can stand open with its verger away
    assert bar["other_kinds_of_place_open_with_nobody_serving_times_and_hours"].get("church")


def test_the_bar_sees_a_counter_left_empty():
    """A bar that cannot fail is no bar. Two people are made to stand idle in their open shop, which the
    routine never does: the log says the shop was left, for how long, and the bar does not hold."""
    from lw.measures import serving_bar
    store, world, eng = build()
    eng.run_until(2 * DAY + 10 * 60)                       # ten on Monday 3 January: the shops are open
    t = eng.t
    shop = next(pid for pid in world.of_type("small_shop") if eng._serving[pid] == 2)
    for a in eng._staff[shop]:
        eng._begin(a, t, "idle", shop, t + 40, why="made to stand idle by the test")
    eng.run_until(2 * DAY + 12 * 60)
    eng.flush()
    rows = [json.loads(d) for (d,) in store.db.execute("SELECT data FROM event WHERE kind='unattended' AND place=?", (shop,))]
    assert rows == [{"from": t, "minutes": 40, "why": "left their post", "kind": "small_shop"}]
    bar = serving_bar(store)
    assert not bar["holds"] and bar["shops_and_pubs_left_with_nobody_serving"] == 1


def test_the_last_one_serving_stays_and_eats_at_their_post():
    """The referee's rule, whatever mind asks: the last one serving at an open place may work on or eat at
    their post, and nothing else. And nobody is served where nobody is serving."""
    store, world, eng = build()
    eng.run_until(2 * DAY + 12 * 60)
    t = eng.t
    shop = next(pid for pid in world.of_type("small_shop") if eng._serving[pid] == 2)
    keeper, other = eng._staff[shop]
    other.loc = other.home                                 # the workmate is away, and not at a meal
    eng._begin(other, t, "idle", other.home, t + 300, why="kept away by the test")
    other.flags["break_at"] = t - 600
    keeper.act = {}
    eng._post(keeper, None, t)
    assert eng.last_one(keeper, t) and eng.cover(keeper, t) == "alone"
    assert not eng._apply(keeper, {"do": "move", "to": other.home}, t)
    assert not eng._apply(keeper, {"do": "eat", "at": shop, "meal": "price.meal_home", "carried": True}, t)
    assert eng._apply(keeper, {"do": "eat", "at": shop, "meal": "price.meal_home", "at_post": True}, t)
    assert keeper.post == shop and eng._serving[shop] == 1 and keeper.act["kind"] == "eat"
    # what the routine itself does when it is the only one there and dinner is due: it eats at the post
    keeper.act = {}
    eng._post(keeper, None, t + 20)
    keeper.flags["break_at"] = t - 600
    keeper.flags["dined"] = None
    keeper.flags["dinner_at"] = t
    plan = eng.brain.next_intents(keeper, eng, t + 20, eng._rng(keeper))
    assert plan[0]["do"] == "eat" and plan[0]["at_post"] and plan[0]["at"] == shop
    # a workmate out at their own dinner is waited for
    other.flags["break_at"] = t
    assert eng.cover(keeper, t + 20) == "wait"
    # a customer where nobody is serving is not served
    rooms = next(pid for pid in world.of_type("dining_rooms") if world.is_open(pid, t) and eng._serving[pid])
    for s_ in eng._staff[rooms]:
        if s_.post == rooms:
            eng._begin(s_, t, "idle", rooms, t + 30, why="made to stand idle by the test")
    assert not eng.someone_serving(rooms)
    guest = next(a for a in eng.residents if a.employer != rooms and a.home != rooms and a.act.get("kind") == "idle"
                 and eng.balance(a.id) >= world.amount("price.cafe_meal"))
    guest.act = {}
    guest.loc = rooms
    assert not eng._apply(guest, {"do": "eat", "at": rooms, "meal": "price.cafe_meal"}, t)
    eng.flush()
    kinds = dict(store.db.execute("SELECT kind, COUNT(*) FROM event WHERE t>=? GROUP BY kind", (t,)).fetchall())
    assert kinds["kept_at_post"] == 2 and kinds["ate_at_post"] == 1 and kinds["nobody_serving"] == 1


def test_shop_people_dine_and_take_tea_at_times_of_their_own_inside_the_hours_the_act_gives(week):
    """The Shops Act's hours (11.30 to 2.30 for dinner, 4 to 7 for tea) are the one sourced thing here. Each
    person in a shop has a time of their own inside them, so a shop does not all stop at once."""
    store, world, eng, status = week
    shops = set(world.of_type("small_shop", "shop"))
    staff = {a.id for a in eng.residents if a.employer in shops}
    dinners, teas, other, starts = 0, 0, 0, set()
    for t, actor in store.db.execute("SELECT t, actor FROM event WHERE kind='meal' AND t>=? AND t<?", (2 * DAY, 7 * DAY)):
        mod = t % DAY
        if actor not in staff or not 510 <= mod < 1140:                 # Monday to Friday, in shop hours
            continue
        if 690 <= mod < 885:
            dinners += 1
            starts.add(mod // 15)
        elif 960 <= mod < 1140:
            teas += 1
        else:
            other += 1
    days = 5 * len(staff)
    assert dinners > 0.9 * days and teas > 0.85 * days, (dinners, teas, days)
    assert other < 0.03 * days, other
    assert len(starts) >= 10                                            # spread over the hours, not one minute
    # and when dinner is: a rule read from the Act, graded as read at second hand
    row = store.db.execute("SELECT grade, source_id FROM const WHERE key='meal.dinner_hours'").fetchone()
    assert tuple(row) == ("approximate", "shops-act-meal-times")


def test_meals_in_working_hours_go_both_ways(week):
    """Standing rule 10. Wrong: a dinner that waits on a workmate, a place found full, a counter kept alone.
    Right: a dinner put up at home, a meal in company, custom for the real eating places, a shop never left."""
    store, world, eng, status = week
    kinds = dict(store.db.execute("SELECT kind, COUNT(*) FROM event GROUP BY kind").fetchall())
    for wrong in ("waited_for_cover", "found_full", "ate_at_post"):
        assert kinds.get(wrong, 0) > 0, wrong
    for right in ("carried_dinner", "tea_at_work", "ate_with"):
        assert kinds.get(right, 0) > 0, right
    # at home: the careful carry their dinner oftener than the careless, and it costs them less than eating out
    people = {a.id: a for a in eng.residents}
    carried = {}
    for (actor,) in store.db.execute("SELECT actor FROM event WHERE kind='carried_dinner'"):
        carried[actor] = carried.get(actor, 0) + 1
    def rate(level):
        grp = [a for a in people.values() if a.leanings and a.leanings["thrift"] == level
               and a.employer and world.premises[a.employer].type == "small_shop"]
        return sum(carried.get(a.id, 0) for a in grp) / len(grp)
    assert rate(1.0) > 1.5 * rate(0.0) > 0
    assert world.amount("price.meal_home") < world.amount("price.cafe_meal")
    # among friends and for the keepers: the directory's own dining rooms have customers now
    real = set(world.of_type("dining_rooms"))
    served = {place for place, actor in store.db.execute("SELECT place, actor FROM event WHERE kind='meal' AND t>=0")
              if place in real and people.get(actor) and people[actor].employer != place}
    assert len(served) > 100, len(served)
    # and the two invented stalls no longer feed the district: no place has more eating than it has room for
    seats = world.c["meal.seats"]
    assert all(eng._seated[pid] <= seats.get(world.premises[pid].type, 10 ** 9) for pid in world.premises)
    stall_meals = sum(1 for (place,) in store.db.execute("SELECT place FROM event WHERE kind='meal' AND t>=0")
                      if world.premises[place].type == "coffee_stall")
    assert stall_meals < 0.05 * kinds["meal"]


def test_the_meal_figures_are_graded_and_only_the_hours_rest_on_a_source(built):
    store, world, eng = built
    rows = store.db.execute("SELECT key, grade, source_id, note FROM const WHERE key LIKE 'meal.%'").fetchall()
    assert len(rows) == 11
    for key, grade, source, note in rows:
        if key in ("meal.dinner_hours", "meal.tea_hours"):
            assert (grade, source) == ("approximate", "shops-act-meal-times"), key
        else:
            assert (grade, source) == ("synthetic", "character-engine") and "guess" in note.lower(), key


# ---- rotas (lw/rota.py; ledger job 7, 6 December 2026) ----

def test_every_eating_place_hotel_and_station_has_someone_due_whenever_it_is_open(built):
    """Gus, 6 December: rotas first, "because he arrives on a Saturday and on Sunday there's almost nowhere to
    eat". By the rules alone, before anything is run: every open quarter-hour of the week at every place of the
    kinds in `rota.cover` falls in some person's turn; nobody works more than the pack's days a week; and
    everybody on a rota has the pack's rest between one day's turn and the next."""
    from lw.clock import DAY as D
    store, world, eng = built
    cover = set(world.c["rota.cover"])
    assert {"dining_rooms", "hotel", "station", "tube_station"} <= cover
    days, rest = int(world.number("rota.days_a_week")), int(world.number("rota.rest_hours_least") * 60)
    staff = {}
    for a in eng.residents:
        if a.employer:
            staff.setdefault(a.employer, []).append(a)
    checked = 0
    for pid, p in world.premises.items():
        if p.type not in cover or pid not in staff:
            continue
        for t in range(0, 7 * D, 15):
            if world.is_open(pid, t):
                assert any(world.shifts.is_open(a.shift, t) for a in staff[pid]), (p.name, t)
        checked += 1
    assert checked > 250
    for a in eng.residents:
        if a.shift and a.shift.startswith("rota:"):
            week = world.shifts.rules[a.shift]
            assert sum(1 for d in week if d) <= days, a.shift
            for wd in range(7):
                if week[wd] and week[(wd + 1) % 7]:
                    end = max(b for _a, b in week[wd])
                    assert (D + week[(wd + 1) % 7][0][0]) - end >= rest, a.shift
    # a dining room is open and staffed on a Sunday morning: the place 1927 Gus can find his breakfast
    sunday_9 = D + 9 * 60
    rooms = world.of_type("dining_rooms")
    assert all(world.is_open(r, sunday_9) and any(world.shifts.is_open(a.shift, sunday_9) for a in staff[r]) for r in rooms)


def test_rotas_throw_no_dice_and_every_figure_is_a_graded_guess(built):
    store, world, eng = built
    store2, world2, eng2 = build()
    assert {a.id: a.shift for a in eng.residents} == {a.id: a.shift for a in eng2.residents}
    assert all(world.shifts.rules[k] == world2.shifts.rules[k] for k in world.shifts.rules if k.startswith("rota:"))
    rows = store.db.execute("SELECT key, grade, source_id FROM const WHERE key LIKE 'rota.%'").fetchall()
    assert len(rows) == 7 and all(g == "synthetic" and s == "popsynth" for _k, g, s in rows)
    assert world.rota_report["short"] == []


# ---- one day at a time (lw/checkpoint.py; ledger job 10) ----

def test_a_day_picked_up_from_its_save_carries_on_exactly(tmp_path):
    """Gus, 6 December: "each day carries on from the saved end of the last, and a fix never rewrites a day
    I've read". Two days run straight through, and the same two days saved at midnight and picked up, give the
    same history to the last event; and a day already saved is never saved over."""
    from lw import checkpoint as cp
    s1, w1, e1 = build()
    e1.run_until(2 * DAY)
    e1.flush()
    s2, w2, e2 = build()
    e2.run_until(DAY)
    cp.save(w2, e2, str(tmp_path))
    cp.next_day(str(tmp_path))
    s3, w3, e3 = cp.load(str(tmp_path))
    assert e3.t == 2 * DAY and s3.log_hash() == s1.log_hash() and not e3.violations
    made = json.load(open(tmp_path / "day-02.json"))
    assert made["day"] == 2 and made["log_fingerprint"] == s1.log_hash()[:16] and len(made["made_with"]) == 16
    with pytest.raises(FileExistsError):
        cp.save(w3, e3, str(tmp_path))


def test_a_fix_reaches_the_next_day_and_never_the_saved_one(tmp_path):
    """Job 10. A day is saved; then the pack's price of a pint is corrected, and today's code keeps something the
    saved day did not (here the engine's record of talk and a person's bed, taken out of the save to stand for
    an older one). Picked up, the next day has the corrected price and the new things start empty; the saved day's
    files are untouched; and a pack with a place gone is refused, with nothing run."""
    import hashlib
    import pickle
    import shutil
    from lw import checkpoint as cp
    from lw.build import DEFAULT_PACK
    folder = tmp_path / "days"
    store, world, eng = build()
    eng.run_until(DAY)
    cp.save(world, eng, str(folder))
    with open(folder / "day-01.pkl", "rb") as f:            # make it look like a day saved by older code
        w, e = pickle.load(f)
    del e.talks
    someone = next(iter(e.agents.values()))
    del someone.__dict__["bed_until"]
    with open(folder / "day-01.pkl", "wb") as f:
        pickle.dump((w, e), f)
    before = {n: hashlib.sha256((folder / n).read_bytes()).hexdigest() for n in ("day-01.db", "day-01.pkl", "day-01.json")}
    pack = tmp_path / "pack"
    shutil.copytree(DEFAULT_PACK, pack)
    text = (pack / "consts.yaml").read_text()
    assert 'price.pint_mild:        ["6d"' in text
    (pack / "consts.yaml").write_text(text.replace('price.pint_mild:        ["6d"', 'price.pint_mild:        ["5d"'))
    s2, w2, e2 = cp.load(str(folder), pack=str(pack))
    assert w2.amount("price.pint_mild") == money.parse("5d") and e2.talks == {} and e2.agents[someone.id].bed_until is None
    assert {"engine.talks", "person.bed_until"} <= set(e2.carried_over["filled_in"])
    e2.run_until(2 * DAY)
    assert not e2.violations
    pints = [r[0] for r in s2.db.execute("SELECT amount FROM ledger WHERE reason LIKE '%pint(s) of mild' AND t >= ?", (DAY,))]
    assert pints and all(x % money.parse("5d") == 0 for x in pints) and any(x % money.parse("6d") for x in pints)
    assert before == {n: hashlib.sha256((folder / n).read_bytes()).hexdigest() for n in before}
    plain = cp.load(str(folder), today=False)[1]                # the day as it was saved: the old price
    assert plain.amount("price.pint_mild") == money.parse("6d")
    premises = (pack / "premises.yaml").read_text()
    rules = '- [Rules, restaurant, "35 Maiden Lane", documented, po-directory-1927-streets]\n'
    assert rules in premises
    (pack / "premises.yaml").write_text(premises.replace(rules, ""))
    with pytest.raises(cp.MapChanged, match="gone: restaurant-rules"):
        cp.load(str(folder), pack=str(pack))


def test_the_night_run_carries_his_days_on_one_after_another(tmp_path):
    """Job 10's tool, dry-run with the stand-ins (no key, no cost): the first night he arrives and 1 January is run
    and saved; the second night carries on from its end; each leaves an account of his day from the log, with his
    thinking, what he said and the answers marked invented."""
    import subprocess
    import sys
    folder = tmp_path / "runs"
    for n in (1, 2):
        r = subprocess.run([sys.executable, "tools/night.py", "stand-in", str(folder)], capture_output=True, text=True,
                           cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        assert r.returncode == 0, r.stdout + r.stderr
        assert f"saved {folder}/day-{n:02d}" in r.stdout
    one, two = (folder / "day-01.txt").read_text(), (folder / "day-02.txt").read_text()
    assert "Fri 31 Dec 1926 18:00" in one and "arrived at Charing Cross" in one and "Sun 2 Jan" not in one
    assert two.startswith("Sun 2 Jan 1927") and "(thinking)" in two
    assert "in his purse" in two
    # Gus, 13 December: what he reads marks what is genuine, not what is invented
    assert "invented" not in one + two and "(placeholder)" not in one + two


# ---- 1927 Gus's mind (lw/mind.py; ledger job 2) ----

def test_the_mind_is_given_mind_md_whole_and_never_the_notes(tmp_path):
    """Gus, 8 December: "give the mind `mind.md` only, the whole file, as the standing part of every call ...
    Never give it [mind-notes.md] to the mind." The file here is a stand-in: the real one stays private."""
    from lw import mind
    (tmp_path / "mind.md").write_text("STAND-IN STANDING PART\nsecond line\n")
    (tmp_path / "mind-notes.md").write_text("never for the mind")
    assert mind.standing_part(str(tmp_path / "mind.md")) == "STAND-IN STANDING PART\nsecond line\n"
    with pytest.raises(ValueError):
        mind.standing_part(str(tmp_path / "mind-notes.md"))


def test_his_twin_lab_examples_go_with_mind_md_when_there_and_the_notes_never(tmp_path):
    """Gus, 17 December 2026, 22:13 (job 44): the run's mind may use his Twin Lab answers. examples.md beside
    mind.md is added after it; without it the standing part is mind.md alone; mind-notes.md is never added."""
    from lw import mind
    (tmp_path / "mind.md").write_text("STAND-IN STANDING PART\n")
    (tmp_path / "mind-notes.md").write_text("never for the mind")
    assert mind.standing_part(str(tmp_path / "mind.md")) == "STAND-IN STANDING PART\n"
    (tmp_path / "examples.md").write_text("# How you would really handle moments like these\n- pictured\n")
    got = mind.standing_part(str(tmp_path / "mind.md"))
    assert got.startswith("STAND-IN STANDING PART\n") and "How you would really handle" in got
    assert "never for the mind" not in got


def test_a_person_with_an_outside_mind_lives_a_day_and_every_choice_is_logged(tmp_path):
    """A stand-in mind (no key, no cost) runs one person through New Year's Eve and 1 January. Every decision
    he owed was asked of the mind, logged as a `mind_choice` with its thought and cost, and handed to the referee;
    no rule is broken; and nothing but the request the slot builds reaches the mind (standing rule 4)."""
    from lw import mind
    store, world, eng = build()
    gus = next(a for a in eng.residents if a.employer is None and a.home)
    gus.mind = "external"
    seen = []

    class Watching(mind.StandInMind):
        def decide(self, standing, request):
            seen.append((standing, set(request)))
            return super().decide(standing, request)

    from lw.talk import StandInAuthor
    out = mind.run_with_mind(eng, DAY, Watching(), "STAND-IN", author=StandInAuthor())
    assert out["stopped"] is None and out["calls"] > 5 and out["cost_usd"] == 0 and not eng.violations
    rows = [json.loads(d) for (d,) in store.db.execute("SELECT data FROM event WHERE kind='mind_choice' AND actor=?", (gus.id,))]
    assert len(rows) == len(seen) and all(r["thought"] and r["intents"] for r in rows)
    assert all(s == "STAND-IN" for s, _ in seen)
    assert all(keys - {"heard", "weather"} == {"agent", "t", "clock", "dark", "you", "here", "people_here", "more_people_here", "nearby", "landmarks", "ways_out_of_the_district", "intents"}
               for _, keys in seen)


def test_with_no_key_the_run_stops_and_says_so_rather_than_deciding_for_him(monkeypatch):
    from lw import mind
    monkeypatch.delenv(mind.KEY_ENV, raising=False)
    store, world, eng = build()
    with pytest.raises(mind.MindUnavailable):
        mind.ClaudeMind("claude-sonnet-5-5", mind.prices_for(world, "claude-sonnet-5-5"))
    assert mind.cost({"in": 1_000_000, "out": 1_000_000, "cache_read": 0, "cache_write": 0},
                     mind.prices_for(world, "claude-opus-5-5")) == 24.0


# ---- 1927 Gus arrives (lw/arrival.py; ledger job 8) ----

def test_1927_gus_arrives_at_charing_cross_at_six_on_new_years_eve_with_five_shillings():
    """Gus, 8 December: "Charing Cross, 6pm New Year's Eve", "Five shillings". He is not in an ordinary run."""
    from lw.arrival import arrive
    from lw.brainslot import build_request
    store0, world0, eng0 = build()
    assert "gus-1927" not in eng0.agents
    store, world, eng = build()
    gus = arrive(eng)
    eng.run_until(eng.t0 + 1)
    assert gus.loc == "station-charing-cross-station" and eng.balance(gus.id) == world.amount("arrival.cash")
    req = eng.pending[gus.id]
    assert req["clock"].startswith("Fri 31 Dec 1926 18:0") and req["you"]["purse"] == "5s"
    assert req["you"]["bed"] == "none for tonight" and req["you"]["home"] is None and req["you"]["job"] is None
    assert any(n.get("meal") for n in req["nearby"]) and any(n.get("bed") for n in req["nearby"])
    row = store.db.execute("SELECT grade, source_id FROM const WHERE key='arrival.cash'").fetchone()
    assert tuple(row) == ("synthetic", "gus-decisions")


def test_he_sleeps_any_place_that_has_space_and_that_he_can_afford():
    """Gus, 8 December: "any place he finds that has space or he can afford". A bed is paid for by the night;
    full places and places he cannot pay are refused, and he remembers being turned away."""
    from lw.arrival import arrive
    store, world, eng = build()
    gus = arrive(eng)
    eng.run_until(eng.t0 + 1)
    t = eng.pending.pop(gus.id)["t"]
    gus.act = {}
    bruce = next(pid for pid in world.of_type("lodging_house") if world.premises[pid].attrs.get("licensed_for"))
    full = next(pid for pid in world.of_type("rooms"))
    gus.loc = full
    assert not eng._apply(gus, {"do": "take_bed", "at": full}, t)                       # no room
    gus.loc = "hotel-savoy-hotel" if "hotel-savoy-hotel" in world.premises else next(iter(world.of_type("hotel")))
    assert not eng._apply(gus, {"do": "take_bed", "at": gus.loc}, t)                  # 7s 6d: more than he has
    gus.loc = bruce
    assert not eng._apply(gus, {"do": "sleep", "until": t + 600}, t)                  # no bed yet
    assert eng._apply(gus, {"do": "take_bed", "at": bruce}, t)
    assert eng.balance(gus.id) == world.amount("arrival.cash") - world.amount("price.lodging_bed") and gus.home == bruce
    gus.act = {}
    assert eng._apply(gus, {"do": "sleep", "until": t + 600}, t + 1)
    gus.act = {}
    assert not eng._apply(gus, {"do": "sleep", "until": gus.bed_until + 600}, gus.bed_until)   # the night is over
    eng.flush()
    kinds = [k for (k,) in store.db.execute("SELECT kind FROM event WHERE actor='gus-1927' ORDER BY seq")]
    assert kinds[:1] == ["arrived"] and "no_room" in kinds and "could_not_pay" in kinds and "took_bed" in kinds
    assert any("no room" in m for m in __import__("lw.record", fromlist=["lately"]).lately(gus.memory, 10))


def test_with_a_stand_in_mind_he_lives_through_new_years_eve_and_1_january_breaking_no_rule():
    from lw.arrival import arrive
    from lw.mind import StandInMind, run_with_mind
    store, world, eng = build()
    gus = arrive(eng)
    out = run_with_mind(eng, DAY, StandInMind(), "STAND-IN", author=__import__("lw.talk", fromlist=["StandInAuthor"]).StandInAuthor())
    assert out["stopped"] is None and out["calls"] > 10 and not eng.violations
    assert sum(eng.bal.values()) == 0
    assert store.db.execute("SELECT COUNT(*) FROM event WHERE actor='gus-1927' AND kind='meal'").fetchone()[0] >= 1


def test_an_unreadable_reply_stops_the_run_rather_than_letting_the_rules_decide():
    """Found by Gus's test 1 of the mind (8 December): a reply cut off by its token limit could not be read and
    was passed over, leaving him to idle. Now the run stops and says why."""
    from lw import mind
    from lw.arrival import arrive
    store, world, eng = build()
    gus = arrive(eng)

    class CutOff(mind.StandInMind):
        def decide(self, standing, request):
            return {"thought": "", "intents": [], "model": "cut-off", "stop_reason": "max_tokens",
                    "unreadable": "the reply ran out of room before it was finished: {\"thou",
                    "usage": {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}, "cost_usd": 0.0}

    out = mind.run_with_mind(eng, DAY, CutOff(), "STAND-IN")
    assert out["calls"] == 1 and "could not be read" in out["stopped"] and gus.id in eng.pending
    assert mind.reply_room(world) >= 2000


# ---- talk (lw/talk.py; ledger job 9) ----

def test_he_talks_only_to_people_he_is_with_and_their_words_are_invented_and_fixed():
    """Gus, 6 December: he "talks only to the people he deals with"; "the model writes their words only when 1927 Gus
    meets them, marked invented, then fixed. Rule 2 holds." A stand-in author writes here (no key, no cost)."""
    from lw.arrival import arrive
    from lw.mind import StandInMind, run_with_mind
    from lw.talk import StandInAuthor
    store, world, eng = build()
    gus = arrive(eng)
    out = run_with_mind(eng, DAY, StandInMind(), "STAND-IN", author=StandInAuthor())
    assert out["stopped"] is None and not eng.violations
    said = [json.loads(d) for (d,) in store.db.execute("SELECT data FROM event WHERE kind='said' AND actor='gus-1927'")]
    replies = [(a, json.loads(d)) for a, d in store.db.execute("SELECT actor, data FROM event WHERE kind='replied'")]
    assert said and len(replies) == len(said)
    assert all(r["invented"] and r["to"] == "gus-1927" and r["words"] for _a, r in replies)
    # fixed: what passed between two people is kept in order and shown to the author next time
    pair = tuple(sorted((gus.id, said[0]["to"])))
    lines = eng.talks[pair]
    assert lines[0]["by"] == gus.id and lines[1]["by"] == said[0]["to"]
    assert any(r["words"] == "You again." for _a, r in replies) or len(said) == len({s["to"] for s in said})
    # talking makes them acquainted
    assert said[0]["to"] in eng.knows[gus.id] and gus.id in eng.knows[said[0]["to"]]


def test_talk_is_refused_with_nobody_there_and_rule_2_gives_no_words():
    from lw.arrival import arrive
    store, world, eng = build()
    gus = arrive(eng)
    eng.run_until(eng.t0 + 1)
    t = eng.pending.pop(gus.id)["t"]
    gus.act = {}
    away = next(a for a in eng.residents if a.loc != gus.loc and a.act.get("kind") not in ("sleep", "walk"))
    assert not eng._apply(gus, {"do": "talk", "to": away.id, "say": "Hello"}, t)
    here = next(a for a in eng.agents.values() if a is not gus and a.loc == gus.loc and a.act.get("kind") not in ("sleep", "walk"))
    here.public_figure = True                     # as a real public figure would be
    assert eng._apply(gus, {"do": "talk", "to": here.id, "say": "Good evening, sir."}, t)
    assert "author:" + gus.id not in eng.pending      # nobody is asked to write a public figure's words
    eng.flush()
    assert store.db.execute("SELECT COUNT(*) FROM event WHERE kind='no_words'").fetchone()[0] == 1


def test_talk_goes_both_ways_an_acquaintance_can_be_asked_to_meet_and_the_dice_decide():
    """Rule 10. Right: someone he has talked to knows him, and can be asked to meet. Wrong: they can turn him
    down. Either way the referee's dice decide (rule 3), never the author's words."""
    from lw.arrival import arrive
    store, world, eng = build()
    gus = arrive(eng)
    eng.run_until(eng.t0 + 1)
    t = eng.pending.pop(gus.id)["t"]
    pub = next(pid for pid in world.of_type("pub"))
    outcomes = set()
    for b in [a for a in eng.residents if a.mind != "external" and a.wage][:40]:
        gus.act, gus.flags = {}, {}
        b.loc = gus.loc
        b.act = {"kind": "idle", "t0": t, "t1": t + 60, "place": gus.loc}
        eng._apply(gus, {"do": "talk", "to": b.id, "say": "Fancy a drink one evening?"}, t)
        eng.pending.pop("author:" + gus.id, None)
        gus.act = {}
        eng._apply(gus, {"do": "arrange", "with": b.id, "at": pub, "when": t + DAY + 120}, t)
    eng.flush()
    kinds = {k for (k,) in store.db.execute("SELECT kind FROM event WHERE actor='gus-1927'")}
    assert "arranged" in kinds and "turned_down" in kinds



# ---- his diary (lw/diary.py; ledger job 11) ----

def _gus_day_with_stand_ins():
    from lw import mind
    from lw.arrival import arrive
    from lw.talk import StandInAuthor
    store, world, eng = build()
    gus = arrive(eng)
    mind.run_with_mind(eng, DAY, mind.StandInMind(), "STAND-IN", author=StandInAuthor())
    return store, world, eng, gus


def test_his_diary_is_the_story_with_what_is_genuine_marked_and_its_basis_beside_it(tmp_path):
    """Gus, 6 December: "I read his day as a diary the next morning". The diary is written from the log by his own
    mind, once. What Gus reads is the story only (Gus, 13 December: "Dont over explain or show me checks and
    balances"): the date, the entry, and what was genuine, marked with what says so (Gus, 13 December). What it rests
    on, line by line, and the check of its names are in the builder's file beside it. It names no model, so the
    blind test can be read blind; and a name in the entry that his days do not hold is shown to the builder."""
    from lw import diary
    store, world, eng, gus = _gus_day_with_stand_ins()
    path = tmp_path / "day-01-diary.md"
    got = diary.write_diary(store, world, eng, gus, eng.t0, DAY, str(path), diary.StandInDiarist(), "STAND-IN")
    text, basis = path.read_text(), (tmp_path / "day-01-diary-basis.md").read_text()
    assert got["basis"] == str(tmp_path / "day-01-diary-basis.md")
    assert text.startswith("# Saturday 1 January 1927\n")
    for builders in ("## ", "rests on", "The check", "the log", "grade", "invented", "his mind's", "(placeholder)", "simulation"):
        assert builders not in text.split("\n", 1)[1], builders
    pairs = diary.genuine_pairs(store, world, eng, gus, eng.t0, DAY)
    assert pairs and all(f"{diary.GENUINE} {n}: {diary.plain_why(w)}" in text for n, w in pairs)   # each once, under the entry
    assert all(diary.plain_why(w).startswith("a real ") for _, w in pairs)
    assert basis.startswith("# What his diary of Sat 1 Jan 1927 rests on") and "## What it rests on" in basis
    assert "## The check" in basis and "## What was genuine" in basis and "Fri 31 Dec 1926 18:00" in basis
    genuine = diary.genuine_today(store, world, eng, gus, eng.t0, DAY)
    assert all(f"- {x}" in basis for x in genuine) and all(": genuine " in x for x in genuine)
    rests = basis.split("## What it rests on")[1].split("## The check")[0]
    assert sum(diary.GENUINE in x for x in rests.splitlines()) >= len(genuine)   # and beside its lines in the log
    for t in (text, basis):
        assert "claude" not in t.lower() and "opus" not in t.lower() and "sonnet" not in t.lower()
    assert got["stray"] == [] and "Every name of a person or place in the entry is in his days so far." in basis
    with pytest.raises(FileExistsError):
        diary.write_diary(store, world, eng, gus, eng.t0, DAY, str(path), diary.StandInDiarist(), "STAND-IN")
    path.unlink()                                       # the basis alone also stops a second writing
    with pytest.raises(FileExistsError):
        diary.write_diary(store, world, eng, gus, eng.t0, DAY, str(path), diary.StandInDiarist(), "STAND-IN")
    lived = diary.as_lived(store, world, eng, gus, eng.t0, DAY)
    assert lived and not any("invented" in x or "[" in x or diary.GENUINE in x for x in lived)
    been = {world.premises[r[0]].name for r in store.db.execute("SELECT place FROM event WHERE actor = ?", (gus.id,)) if r[0] in world.premises}
    never = next(p.name for p in world.premises.values() if p.type == "theatre" and p.name not in been)
    assert diary.names_not_his(world, eng, gus, store, f"I went to the {never}, then to {sorted(been)[0]}.", DAY) == [never]


def test_his_diary_is_asked_of_his_own_mind_with_mind_md_and_his_day_only(monkeypatch):
    """Standing rule 4 and Gus's rule of 8 December: the diary's call carries mind.md whole as its standing part and,
    below the ask, his day as he lived it, and nothing else: no marks, no grades, no other person's day."""
    import io
    from lw import diary
    store, world, eng, gus = _gus_day_with_stand_ins()
    sent = {}

    def fake(req, timeout=0):
        sent.update(json.loads(req.data))
        return io.BytesIO(json.dumps({"content": [{"type": "text", "text": "Dear diary."}], "stop_reason": "end_turn",
                                      "usage": {"input_tokens": 10, "output_tokens": 5}}).encode())
    monkeypatch.setattr(diary.urllib.request, "urlopen", fake)
    d = diary.ClaudeDiarist("claude-opus-5-5", {"in": 4.0, "out": 20.0, "cache_read": 0.2, "cache_write": 5.0}, key="test")
    got = d.write("THE WHOLE OF MIND.MD", "Sat 1 Jan 1927", diary.as_lived(store, world, eng, gus, eng.t0, DAY))
    assert got["entry"] == "Dear diary." and got["cost_usd"] > 0 and "unfinished" not in got
    assert sent["system"][0]["text"] == "THE WHOLE OF MIND.MD" and len(sent["messages"]) == 1
    asked = sent["messages"][0]["content"]
    assert asked.startswith("It is the end of Sat 1 Jan 1927") and "(thinking)" in asked
    assert "invented" not in asked and "grade" not in asked and "synthetic" not in asked
    others = {a.name for a in eng.residents} - {eng.agents[r[0]].name for r in store.db.execute(
        "SELECT actor FROM event WHERE kind = 'replied' AND data LIKE ?", (f'%"to": "{gus.id}"%',))}
    assert not any(f"  {n} " in asked for n in list(others)[:200])
    assert world.number("diary.reply_tokens") >= 2000


# ---- the edges (ledger job 12; Gus, 8 December: "Yes, all four") ----

def test_his_diary_lists_who_he_spoke_to_and_what_each_does(tmp_path):
    """Ledger job 20; Gus, 12 December: "It should say what the job is of the person he's talking to." Under his entry,
    each person he spoke to or who answered him, once, with what they do as the world has it, marked genuine where they
    are; the builder's lines say it too; what his own mind writes the entry from does not (rule 4: he knows what
    someone does only as he would)."""
    from lw import diary
    store, world, eng, gus = _gus_day_with_stand_ins()
    spoke = diary.spoke_with(store, world, eng, gus, eng.t0, DAY)
    assert spoke, "the stand-in day has talk in it"
    assert len({n for n, _, _ in spoke}) == len(spoke)
    path = tmp_path / "day-01-diary.md"
    diary.write_diary(store, world, eng, gus, eng.t0, DAY, str(path), diary.StandInDiarist(), "STAND-IN")
    under = path.read_text().split("\n" + diary.SPOKE + "\n", 1)[1]
    for name, does, real in spoke:
        assert f"- {diary.GENUINE + ' ' if real else ''}{name}: {does}" in under
        assert does and "(placeholder)" not in does and "_" not in does
    basis = (tmp_path / "day-01-diary-basis.md").read_text()
    assert any(f"he says to {n} ({d}):" in basis for n, d, _ in spoke)
    lived = diary.as_lived(store, world, eng, gus, eng.t0, DAY)
    assert not any(f" ({d})" in x for x in lived for _, d, _ in spoke)


def test_a_time_his_mind_writes_as_the_clock_gives_it_is_read_as_that_minute():
    """Ledger job 20: steps of his were refused because his mind wrote "Sat 8 Jan 1927 11:00" or "11:00" where a minute
    was asked. The referee reads a time as the request's clock gives it, a bare time of day, or "t+30"; anything else is
    still refused, and a time gone by is still "that hour has passed"."""
    from lw.clock import fmt, minute_from, tmin
    t = tmin(1927, 1, 9, 9, 17)
    assert minute_from(600, t) == 600 and minute_from("600", t) == 600 and minute_from(600.0, t) == 600
    assert minute_from("Mon 10 Jan 1927 11:00", t) == minute_from("10 Jan 11:00", t) == tmin(1927, 1, 10, 11, 0)
    assert minute_from("T+30min (Sun 9 Jan 1927 09:47)", t) == minute_from("t+30", t) == t + 30
    assert minute_from("11:00", t) == tmin(1927, 1, 9, 11, 0) and minute_from(fmt(t + 90), t) == t + 90
    assert minute_from("23:30", tmin(1926, 12, 31, 18, 0)) == tmin(1926, 12, 31, 23, 30)      # before 1 January too
    for bad in ("soon", "", None, "25:00", "Mon 31 Feb 1927 11:00", True):
        assert minute_from(bad, t) is None, bad
    store, world, eng, gus = _gus_waiting()
    now = eng.pending[gus.id]["t"]
    eng.submit(gus.id, [{"do": "idle", "until": fmt(now + 40), "why": "waiting"}])
    eng.flush()
    assert gus.act["kind"] == "idle" and gus.act["t1"] == now + 40 and not eng.violations


def test_his_mind_and_the_author_never_see_the_word_placeholder():
    """Ledger job 25: ten places in the pack carry "(placeholder)" in their names, which nobody in 1927 could see
    (standing rule 4). Whatever his mind and the author are shown, and what his own mind writes his diary from, it is
    not there."""
    from lw import talk
    from lw.account import line
    from lw.brainslot import build_request
    store, world, eng, gus = _gus_waiting()
    ph = sorted(pid for pid, p in world.premises.items() if p.name.endswith(" (placeholder)"))
    assert ph
    t = eng.pending[gus.id]["t"]
    gus.loc = ph[0]
    req = build_request(eng, gus, t)
    assert "(placeholder)" not in json.dumps(req)
    assert req["here"]["name"] == world.premises[ph[0]].name.removesuffix(" (placeholder)")
    b = next(x for x in eng.agents.values() if x.employer in ph and x.id != gus.id)
    assert "(placeholder)" not in json.dumps(talk.request(eng, gus, b, "Evening.", t))
    assert "(placeholder)" not in line(world, eng, t, "arrive", gus.id, ph[0], {}, for_him=True)


def test_a_world_made_before_star_signs_takes_them_when_it_is_picked_up(tmp_path):
    """Ledger job 53; Gus, 20 December: "Star sign stuff should be running now". His running world was made before
    job 16, so its people had no birthday or sign. Picked up from a save made before them, everyone who lives or works
    here has the birthday, the sign and the leanings a world made today gives them, from their own dice; their wants
    stay as they were; and the load says so."""
    import random
    from lw import checkpoint
    from lw.character import LEANINGS
    store, world, eng = build()
    made = [a for a in eng.agents.values() if a.visit is None]
    today = {a.id: (a.birthday, a.sign, a.born_from, dict(a.leanings)) for a in made}
    r = random.Random(eng.seed * 71 + 13)                 # the same people as they were made before job 16
    shares, devout = world.c["leaning.shares"], world.c["leaning.devout"]
    for a in made:
        for name in LEANINGS:
            sh = devout["churchgoer" if a.churchgoer else "other"] if name == "devout" else shares[name]
            x = r.random()
            a.leanings[name] = 0.0 if x < sh[0] else (0.5 if x < sh[0] + sh[1] else 1.0)
        for f in ("birthday", "sign", "born_from"):
            del a.__dict__[f]
    assert sum(today[a.id][3] != a.leanings for a in made) > len(made) // 4      # the signs had moved many of them
    eng.run_until(0)                                      # a day is saved at midnight
    wants = {a.id: dict(a.wants) for a in made}
    checkpoint.save(world, eng, str(tmp_path / "a"))
    store2, world2, eng2 = checkpoint.load(str(tmp_path / "a"))
    again = [eng2.agents[a.id] for a in made]
    assert all((b.birthday, b.sign, b.born_from, b.leanings) == today[b.id] for b in again)
    assert all(b.wants == wants[b.id] for b in again)
    assert any("star signs" in x for x in eng2.carried_over["filled_in"])
    checkpoint.save(world2, eng2, str(tmp_path / "b"))   # once: a world that has them is left alone
    assert not any("star signs" in x for x in checkpoint.load(str(tmp_path / "b"))[2].carried_over["filled_in"])


def test_his_birthday_and_age_are_his_answers_in_the_pack_and_his_mind_knows_them():
    """Gus, 13 December: "His birthday is 23rd January and he goes into the simulation aged 33"; 20 December: "it
    literally doesnt matter if its public" (ledger job 63). In the pack; given on arrival and to a day saved before he
    had them; his mind is told them, never the year he was born (standing rule 4)."""
    from lw import person
    from lw.brainslot import build_request
    from lw.character import sign_of
    store, world, eng, gus = _gus_waiting()
    assert gus.birthday == [1, 23] and gus.age == 33 and gus.born_from == "gus-decisions"
    assert gus.sign == sign_of(1, 23, world.c["sign.dates"])
    assert not person.give(world, gus, eng.t)                              # once
    req = build_request(eng, gus, eng.pending[gus.id]["t"])
    assert req["you"]["birthday"] == "23 January" and req["you"]["age"] == 33
    assert "born" not in req["you"] and "sign" not in req["you"] and "1893" not in json.dumps(req)
    gus.birthday = gus.age = None                                          # a day saved before he had them
    assert person.give(world, gus, tmin(1927, 1, 22, 23, 0)) and gus.age == 33
    gus.birthday = gus.age = None
    assert person.give(world, gus, tmin(1927, 1, 23, 9, 0)) and gus.age == 34   # his birthday has come


def _gus_waiting(until_minute=None):
    """The world with 1927 Gus in it and the clock stopped at his first decision."""
    from lw.arrival import arrive
    store, world, eng = build()
    gus = arrive(eng)
    assert eng.run_until(until_minute if until_minute is not None else DAY) == "waiting" and gus.id in eng.pending
    return store, world, eng, gus


def _kinds(eng, gus):
    eng.flush()
    return [r[0] for r in eng.world.store.db.execute("SELECT kind FROM event WHERE actor = ? ORDER BY seq", (gus.id,))]


def test_what_a_constable_would_stop_is_refused_and_the_mind_asked_again():
    """The edge of arrest, option A: no arrest until there are police; the referee refuses anything a constable
    would stop and logs that he thought better of it. An intent the referee does not know, or one missing what it
    needs, or for an hour gone by, is refused with the reason, never a crash; and his own mind is asked again,
    never the routine rules."""
    store, world, eng, gus = _gus_waiting()
    t = eng.pending[gus.id]["t"]
    eng.submit(gus.id, [{"do": "pickpocket", "whom": "anyone"}])
    eng.flush()
    rows = [json.loads(r[0]) for r in store.db.execute("SELECT data FROM event WHERE actor = ? AND kind = 'thought_better'", (gus.id,))]
    assert rows == [{"wanted": "pickpocket", "why": "a constable would stop it"}]
    assert gus.act.get("kind") == "idle" and not gus.plan
    eng.run_until(gus.act["t1"])
    assert gus.id in eng.pending                         # his mind is asked again
    for bad, why in (({"do": "fly", "to": "anywhere"}, "not something that can be done here"),
                     ({"do": "move"}, "missing to"),
                     ({"do": "idle", "until": t - 5}, "that hour has passed"),
                     ({"do": "move", "to": "nowhere-at-all"}, "no such place: nowhere-at-all"),
                     ({"do": "idle", "until": "soon"}, "until is not a minute or a time")):
        eng.submit(gus.id, [bad])
        eng.flush()
        last = store.db.execute("SELECT data FROM event WHERE actor = ? AND kind = 'refused' ORDER BY seq DESC LIMIT 1", (gus.id,)).fetchone()
        assert json.loads(last[0])["why"] == why
        eng.run_until(gus.act["t1"])
        assert gus.id in eng.pending
    eng.submit(gus.id, [{"do": "idle", "until": str(eng.pending[gus.id]["t"] + 30), "why": "waiting"}])   # a number in words is read
    assert gus.act["kind"] == "idle" and not eng.violations


def test_a_step_refused_partway_is_put_back_to_his_mind_not_the_routine():
    """A plan of two steps whose second is refused when its turn comes: he decides again (job 12). Before, the
    routine rules chose for him."""
    store, world, eng, gus = _gus_waiting()
    t = eng.pending[gus.id]["t"]
    eng.submit(gus.id, [{"do": "idle", "until": t + 10, "why": "looking about"}, {"do": "fly"}])
    assert eng.run_until(t + 11) == "waiting" and gus.id in eng.pending and gus.act == {} and not gus.plan
    eng.flush()
    last = store.db.execute("SELECT t, data FROM event WHERE actor = ? AND kind = 'refused'", (gus.id,)).fetchall()
    assert [(r[0], json.loads(r[1])["intent"]) for r in last] == [(t + 10, "fly")]


def test_he_can_go_beyond_the_district_and_come_back_and_the_hours_tell_on_him():
    """The edge of the map, option A, and job 34 (Gus, 17 December: "it definitely shouldn't be free"): he goes beyond
    the district for the time he means to and comes back by the same way. A day trip on foot costs nothing, but the
    hours pass on his body: he comes back hungrier."""
    from lw.account import lines_of
    store, world, eng, gus = _gus_waiting()
    req = eng.pending[gus.id]
    ways = req["ways_out_of_the_district"]
    assert ways and all(w["name"].startswith(("Out of the district by", "Fleet Street")) for w in ways)
    assert all(w.get("fare_each_way") for w in ways)
    way = ways[0]["id"]
    t = req["t"]
    eng.submit(gus.id, [{"do": "move", "to": way}, {"do": "go_beyond", "by": way, "until": t + 6 * 60, "what": "to see a cousin in Camberwell"}])
    eng.run_until(t + 60)
    assert gus.act["kind"] == "away" and gus.loc == way
    hunger, purse = gus.hunger, eng.balance(gus.id)
    eng.run_until(t + 6 * 60 + 1)
    assert gus.id in eng.pending and "came_back" in _kinds(eng, gus) and "went_beyond" in _kinds(eng, gus)
    assert eng.balance(gus.id) == purse and gus.hunger > hunger
    eng.flush()
    text = "\n".join(lines_of(store, world, eng, gus, eng.t0, t + 6 * 60 + 1))
    assert "on foot" in text and "Out of the district by" in text and "not simulated" not in text
    assert eng.pending[gus.id]["people_here"] == []          # those at a way out are at home beyond it, out of sight


def test_a_drink_too_many_is_refused_as_drunk_and_disorderly_and_the_body_has_its_say():
    """Two edges at once. Drunk and disorderly: past the pack's pints he thinks better of another drink (only an
    outside mind is held to it). Falling ill, option A: the same body rules as everyone, so drink and short sleep
    can keep him in bed, by the same dice."""
    store, world, eng, gus = _gus_waiting()
    gus.drink = world.number("edges.drunk_pints") + 0.5
    pub = next(p for p in world.of_type("pub") if world.is_open(p, eng.pending[gus.id]["t"]))
    gus.loc = pub
    eng.submit(gus.id, [{"do": "drink", "at": pub, "minutes": 60}])
    eng.flush()
    assert "thought_better" in _kinds(eng, gus) and "pub_visit" not in _kinds(eng, gus)
    kept_in_bed = 0
    for n in range(40):
        gus.drink, gus.fatigue, gus.decisions = 6.0, 60.0, 1000 + n
        gus.act = {}
        if eng._getting_up(gus, eng.t):
            kept_in_bed += 1
    assert kept_in_bed > 0


def test_he_cannot_die_before_go_live_the_run_stops_and_asks_gus():
    """The last edge, option A: if the dice would kill him, the run stops and asks Gus. Nothing kills anyone yet, so
    a death is put into the log by hand here; the run stops at once, says why, and a night's run would save nothing."""
    from lw import mind
    from lw.talk import StandInAuthor
    store, world, eng, gus = _gus_waiting()
    eng.note(eng.pending[gus.id]["t"], "died", gus, {"cause": "a test"})
    out = mind.run_with_mind(eng, DAY, mind.StandInMind(), "STAND-IN", author=StandInAuthor())
    assert out["stopped"] and "Gus decides" in out["stopped"] and out["calls"] == 0
    resident = next(a for a in eng.residents if a.mind != "external")
    store2, world2, eng2 = build()
    eng2.note(0, "died", eng2.agents[resident.id], {})
    assert eng2.asks_gus is None                              # the guard is his alone


# ---- the nightly run with its store (tools/nightly.py; ledger job 13) ----

def test_the_nightly_run_keeps_every_days_history_and_only_the_last_whole_saves(tmp_path):
    """Gus, 11 December: "Keep every day's history and only the last few whole saves." Each night is a fresh session
    with nothing on its disk, so the days live in a store of their own. Three nights, each from a fresh clone of the
    store, with the stand-ins: every day's history is on main and never written again; the saves branch holds only
    the last two whole saves, in one commit with no history; and the third night carries on from the second."""
    import gzip
    import subprocess
    import sys
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    remote = tmp_path / "store.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    for night in (1, 2, 3):
        clone = tmp_path / f"night{night}"
        subprocess.run(["git", "clone", "-q", str(remote), str(clone)], check=True, env=env)
        r = subprocess.run([sys.executable, "tools/nightly.py", "stand-in", str(clone), "--keep", "2", "--push"],
                           capture_output=True, text=True, cwd=repo, env=env)
        assert r.returncode == 0, r.stdout + r.stderr
        assert f"the store has day {night}'s history" in r.stdout and "pushed" in r.stdout
    last = tmp_path / "look"
    subprocess.run(["git", "clone", "-q", str(remote), str(last)], check=True, env=env)
    for day in (1, 2, 3):
        folder = last / "days" / f"day-{day:02d}"
        assert {p.name for p in folder.iterdir()} == {"history.jsonl.gz", "diary.md", "diary-basis.md", "account.txt", "day.json"}
        rows = gzip.open(folder / "history.jsonl.gz", "rt").read().splitlines()
        events = [json.loads(x)["event"] for x in rows if '"event"' in x[:10]]
        low = (day - 1) * DAY if day > 1 else -DAY          # day 1 begins on New Year's Eve
        assert events and all(low <= e["t"] < day * DAY for e in events)
    saves = subprocess.run(["git", "-C", str(last), "ls-tree", "--name-only", "origin/saves"], capture_output=True, text=True).stdout.split()
    assert saves == [f"day-0{d}{p}.gz" for d in (2, 3) for p in (".db", ".json", ".pkl")]
    assert subprocess.run(["git", "-C", str(last), "rev-list", "--count", "origin/saves"], capture_output=True, text=True).stdout.strip() == "1"
    assert "Sun 2 Jan 1927" in (last / "days" / "day-02" / "account.txt").read_text()
    assert (last / "days" / "day-03" / "account.txt").read_text().startswith("Mon 3 Jan 1927")
    again = subprocess.run([sys.executable, "tools/nightly.py", "--seed", str(tmp_path), str(last)], capture_output=True, text=True, cwd=repo, env=env)
    assert again.returncode == 1 and "already has days" in again.stdout


def test_the_blind_tests_pick_can_be_day_one_of_the_store(tmp_path):
    """Job 14's first day, run by tools/gus_day.py, can become day 1 of the store once Gus has picked, and the next
    night carries on from it."""
    import subprocess
    import sys
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    picked = tmp_path / "picked"
    r = subprocess.run([sys.executable, "tools/gus_day.py", "stand-in", str(picked)], capture_output=True, text=True, cwd=repo)
    assert r.returncode == 0, r.stdout + r.stderr
    store = tmp_path / "store"
    subprocess.run(["git", "init", "-q", "-b", "main", str(store)], check=True)
    r = subprocess.run([sys.executable, "tools/nightly.py", "--seed", str(picked), str(store)], capture_output=True, text=True, cwd=repo, env=env)
    assert r.returncode == 0 and "the store has day 1" in r.stdout, r.stdout + r.stderr
    assert (store / "days" / "day-01" / "diary.md").read_text() == (picked / "diary.md").read_text()
    subprocess.run(["git", "-C", str(store), "remote", "add", "origin", str(store)], check=True)
    r = subprocess.run([sys.executable, "tools/nightly.py", "stand-in", str(store)], capture_output=True, text=True, cwd=repo, env=env)
    assert r.returncode == 0 and "the store has day 2's history" in r.stdout, r.stdout + r.stderr
