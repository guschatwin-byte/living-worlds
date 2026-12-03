"""Give every shop and eating place read from the 1927 directory a floor, by a rule of thumb.

    python tools/floors.py            # writes packs/wc2_1927/floors.csv and prints a summary
    python tools/floors.py --report   # the summary only, nothing written

Gus asked on 3 December 2026 whether every building was only its ground floor. It was: where the
printed page lists a tailor and a tobacconist at one number, both stood side by side at the kerb.
The directory almost never prints the floor, so this is a rule of thumb, graded `unverified` and
sourced to `floor-rule-of-thumb` (my inference, not a record). It works house by house, using every
entry written down at that number, not only the ones that became premises:

  1. A pub, an eating place, or a trade that needed a shop window (tobacconist, dairy, butcher,
     chemist, draper and the like, plus banks, post offices, cinemas) holds the ground floor.
  2. A trade that often worked upstairs (UPSTAIRS below: tailors, costumiers, furriers, photographers,
     milliners, hairdressers, watchmakers, jewellers, embroiderers) goes upstairs when it shares its
     house with a ground-floor holder.
  3. Where only upstairs trades share a house, the one likeliest to keep a shop front (RANK below)
     keeps the ground floor and the rest go upstairs; equal ranks go by order on the page.
  4. An upstairs trade printed across three numbers or more ('19 to 23') is taken to have its own shop
     front: a firm that size had frontage.
  5. Anything else keeps the ground floor: a place alone at its number, or sharing it only with
     offices, clubs and agents (which are not in the simulation).

"Upstairs" says no more than "not at street level": which floor is not known.

The check: `goad_1888.csv` holds what Goad's fire insurance plan of 1888-89 shows at a house (storeys,
the use of the ground floor, anything it says about upstairs), read by eye. For every house where the
rule puts someone upstairs and Goad has been read, the tool asks two things: did the building have
enough floors above the ground for everyone the rule puts there, and did it have a shop at street level
in 1888? Goad is 38 years early, so a pass says the rule is possible, not that it is right.

What a failed check does (Gus's decision of 3 December 2026): where the building had too few floors,
the business likeliest to have had the shop front comes back to street level until the rest fit; where
it had no shop at street level in 1888-89, nobody moves but everyone upstairs there is marked doubtful
(the `doubt` column), because a shop front could be put into a house later.
"""
from __future__ import annotations

import csv
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from directory_premises import EATING, SHOPS, premises_name, premises_type  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"

# Trades that often worked above a shop. The list Gus was given on 3 December 2026; my judgement.
UPSTAIRS = {"tailor", "hairdresser", "costumier", "theatrical_costumier", "furrier", "photographer", "milliner",
            "watchmaker", "jeweller", "embroiderer"}
# Among those, the likeliest to have the shop front when no other shop is in the house, first to last.
# Photographers last because a studio wanted the light at the top of a house. My judgement.
RANK = ["hairdresser", "jeweller", "watchmaker", "milliner", "furrier", "tailor", "theatrical_costumier",
        "costumier", "embroiderer", "photographer"]
# Kinds that hold the ground floor besides pubs, eating places and window shops.
GROUND_OTHER = {"bank", "post_office", "hotel", "private_hotel", "cinema", "theatre", "garage", "stores", "shop",
                "corner_house", "refreshment_bar", "amusement_arcade", "laundry", "cutler", "artists_colourman",
                "fancy_goods_dealer", "fine_art_dealer", "house_furnisher", "locksmith", "wine_merchants",
                "comestible_importer", "sausage_maker", "horticultural_sundriesman", "station", "tube_station",
                "fire_station", "police", "church", "chapel"}
GROUND = {"pub"} | EATING | (SHOPS - UPSTAIRS) | GROUND_OTHER
# Goad's signs for a ground floor open to the street as a shop, eating house, public house or bank.
FRONT = re.compile(r"\bS\.|\bshop|\bRest|\bP\.\s?H\.|\bBank|\bCoffee|\bDining|\bCaf", re.I)


def houses(number, by_side: bool = False) -> list[str]:
    """'17 & 18' -> ['17', '18']; '37 to 39' -> ['37', '38', '39']; '4A' -> ['4A'].
    On a street numbered odd on one side and even on the other (by_side), '2 to 18' is the even numbers only."""
    out = []
    for part in re.split(r"\s*(?:&|,)\s*", str(number or "").strip()):
        m = re.fullmatch(r"(\d+)\s*(?:to|-)\s*(\d+)[A-Z]?", part)
        if m:
            a, b = int(m[1]), int(m[2])
            out += [str(i) for i in range(a, b + 1, 2 if by_side and a % 2 == b % 2 else 1)]
        elif re.fullmatch(r"\d+[A-Z]?", part):
            out.append(part)
    return out


def storeys_value(text: str) -> float | None:
    """'4½' or '4.5' -> 4.5; '' -> None."""
    t = (text or "").strip().replace("½", ".5")
    return float(t) if t else None


def floors_above(storeys: float) -> int:
    """Whole floors above the ground floor, counting a half storey (an attic, my inference) as one room up."""
    return math.ceil(storeys) - 1


def label(e: dict) -> str:
    return e.get("name") or e.get("occupier") or e.get("kind", "").replace("_", " ")


def by_side(rec: dict) -> bool:
    """Is the street numbered odd on one side and even on the other?"""
    return any(s.get("parity") in ("odd", "even") for s in rec.get("sides", []))


def assign(records: list[dict]) -> dict:
    """{id(entry): (floor, rule, shares_with)} for every entry that has a number."""
    by_house = defaultdict(list)
    order = {}
    for rec in records:
        for i, e in enumerate(rec.get("premises", [])):
            if e.get("same_as"):
                continue
            order[id(e)] = i
            for h in houses(e.get("number"), by_side(rec)):
                by_house[(rec["street"], h)].append(e)
    out = {}
    for rec in records:
        for e in rec.get("premises", []):
            if e.get("same_as") or not houses(e.get("number")):
                continue
            mates = []
            for h in houses(e["number"], by_side(rec)):
                mates += [m for m in by_house[(rec["street"], h)] if m is not e and m not in mates]
            kind = e.get("kind", "")
            grounders = [m for m in mates if m.get("kind") in GROUND]
            ups = [m for m in mates if m.get("kind") in UPSTAIRS]
            shares = "; ".join(f"{label(m)} ({m.get('kind', '').replace('_', ' ')})" for m in mates)
            if kind not in UPSTAIRS:
                rule = "a shop front, eating place or pub: ground floor" if mates else "alone at its number: ground floor"
                out[id(e)] = ("ground", rule, shares)
            elif len(houses(e["number"], by_side(rec))) >= 3 and (grounders or ups):
                out[id(e)] = ("ground", "an upstairs trade printed across three numbers or more: its own shop front", shares)
            elif grounders:
                out[id(e)] = ("upstairs", "an upstairs trade sharing its house with a shop, eating place or pub", shares)
            elif ups:
                key = lambda m: (RANK.index(m.get("kind")), order[id(m)])  # noqa: E731
                first = min(ups + [e], key=key)
                if first is e:
                    out[id(e)] = ("ground", "upstairs trades sharing a house: the likeliest shop front keeps the ground floor", shares)
                else:
                    out[id(e)] = ("upstairs", "upstairs trades sharing a house: a likelier shop front has the ground floor", shares)
            else:
                rule = ("sharing its number only with offices, clubs or agents: ground floor" if mates
                        else "alone at its number: ground floor")
                out[id(e)] = ("ground", rule, shares)
    return out


# What a failed check does: Gus's decision of 3 December 2026 (23:24). My suggestion, his go-ahead.
SENT_DOWN = ("put upstairs by the rule of thumb, but Goad's plan of 1888-89 shows too few floors above the "
             "ground: back at street level")
DOUBT = "Goad's plan of 1888-89 shows no shop, eating house or pub at street level in this house"


def check_against_goad(up_by_house: dict, goad: dict) -> dict:
    """The check against Goad, house by house, and what a failed check does.

    up_by_house: {(street, house number): [rows the rule put upstairs there]}; a row is a dict with floor,
    rule, goad_1888, goad_check, doubt, and _kind and _order (its trade and its place on the page).
    goad: {(street, house number): a row of goad_1888.csv}.

    No room (more businesses upstairs than the building had floors above the ground): the business likeliest
    to have had the shop front (RANK, then its order on the page) is sent back to street level, one at a
    time, until the rest fit. No shop, eating house or pub at street level in 1888-89: nobody moves, since a
    shop front could be put into a house later, but everyone the rule has upstairs there is marked doubtful.
    Goad is 38 years early: a pass still says only that the rule is possible."""
    n = {"read": 0, "not read": 0, "room": 0, "no room": 0, "no shop": 0, "sent down": 0, "doubtful": 0}
    for (street, h), ups in sorted(up_by_house.items()):
        g = goad.get((street, h))
        if not g:
            n["not read"] += 1
            continue
        n["read"] += 1
        said = (f"Goad {g['year']}, sheet {g['sheet']}: {g['storeys'] or '?'} storeys, ground floor {g['ground'] or '?'}"
                + (f", upstairs {g['upstairs']}" if g["upstairs"] else "") + (f" ({g['note']})" if g["note"] else ""))
        still = [r for r in ups if r["floor"] == "upstairs"]      # a row spanning two houses may already be down
        verdict = []
        st = storeys_value(g["storeys"])
        if st is not None:
            room, put = floors_above(st), len(still)
            if put <= room:
                n["room"] += 1
                verdict.append(f"room for {put} upstairs")
            else:
                n["no room"] += 1
                down = sorted(still, key=lambda r: (RANK.index(r["_kind"]), r["_order"]))[: put - room]
                for r in down:
                    r["floor"], r["rule"], r["doubt"] = "ground", SENT_DOWN, ""
                    r["goad_1888"] = said
                    r["goad_check"] = f"NO ROOM: the rule put {put} upstairs, {room} floors above the ground; sent back to street level"
                    n["sent down"] += 1
                still = [r for r in still if r["floor"] == "upstairs"]
                verdict.append(f"room for {len(still)} upstairs once {len(down)} sent back to street level "
                               f"(the rule put {put} there, {room} floors above the ground)")
        if g["ground"] and not FRONT.search(g["ground"]):
            n["no shop"] += 1
            verdict.append("no shop, eating house or pub at street level in 1888-89")
            for r in still:
                n["doubtful"] += 0 if r["doubt"] else 1
                r["doubt"] = DOUBT
        for r in still:
            r["goad_1888"] = r["goad_1888"] or said
            r["goad_check"] = "; ".join(verdict)
    return n


def main() -> int:
    records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
    decided = assign(records)
    goad = {}
    if (PACK / "goad_1888.csv").exists():
        for r in csv.DictReader(open(PACK / "goad_1888.csv"), delimiter="|"):
            goad[(r["street"], r["number"])] = r

    pack_rows = yaml.safe_load((PACK / "premises_directory.yaml").read_text()) or []
    in_pack = {(r[1], r[0], r[2]) for r in pack_rows}
    rows, seen = [], set()
    for rec in records:
        for i, e in enumerate(rec.get("premises", [])):
            key = (premises_type(e), premises_name(e), f"{e.get('number', '')} {rec['street']}")
            if key not in in_pack or id(e) not in decided or key in seen:
                continue
            seen.add(key)
            floor, rule, shares = decided[id(e)]
            rows.append({"type": key[0], "name": key[1], "address": key[2], "floor": floor, "rule": rule,
                         "shares_with": shares, "goad_1888": "", "goad_check": "", "doubt": "",
                         "_kind": e.get("kind", ""), "_order": i,
                         "_houses": [(rec["street"], h) for h in houses(e["number"], by_side(rec))]})
    up_by_house = defaultdict(list)
    for r in rows:
        if r["floor"] == "upstairs":
            for house in r["_houses"]:
                up_by_house[house].append(r)
    put_up = sum(1 for r in rows if r["floor"] == "upstairs")

    checks = check_against_goad(up_by_house, goad)

    up = [r for r in rows if r["floor"] == "upstairs"]
    down = [r for r in rows if r["rule"] == SENT_DOWN]
    doubted = [r for r in up if r["doubt"]]
    by_rule = defaultdict(int)
    for r in rows:
        by_rule[(r["floor"], r["rule"])] += 1
    up_addr = {r["address"] for r in up}
    read = {r["address"] for r in up if r["goad_1888"]}
    print(f"floors for {len(rows)} shops and eating places read from the directory: "
          f"{len(rows) - len(up)} ground, {len(up)} upstairs, at {len(up_addr)} addresses")
    for (floor, rule), k in sorted(by_rule.items(), key=lambda kv: -kv[1]):
        print(f"  {floor:9} {k:4}  {rule}")
    print(f"  check against Goad 1888-89, addresses with someone upstairs: {len(read)} read, "
          f"{len({r['address'] for r in up if r['goad_check'].startswith('room')})} with room, "
          f"{len({r['address'] for r in up if 'no shop' in r['goad_check']})} with no shop at street level, "
          f"{len(up_addr - read)} not yet read")
    print(f"  what the failed checks did: {len(down)} of the {put_up} the rule put upstairs sent back to street level "
          f"for want of room; {len(doubted)} left upstairs but marked doubtful, at {len({r['address'] for r in doubted})} addresses")
    for r in down + doubted:
        print(f"    {r['address']}: {r['name']}: {'sent back to street level' if r in down else 'marked doubtful'} "
              f"[{r['goad_1888']}]")
    if "--report" in sys.argv:
        return 0
    fields = ["type", "name", "address", "floor", "rule", "shares_with", "goad_1888", "goad_check", "doubt"]
    with open(PACK / "floors.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="|", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
