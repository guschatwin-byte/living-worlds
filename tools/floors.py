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


def main() -> int:
    records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
    decided = assign(records)
    goad = {}
    if (PACK / "goad_1888.csv").exists():
        for r in csv.DictReader(open(PACK / "goad_1888.csv"), delimiter="|"):
            goad[(r["street"], r["number"])] = r

    pack_rows = yaml.safe_load((PACK / "premises_directory.yaml").read_text()) or []
    in_pack = {(r[1], r[0], r[2]) for r in pack_rows}
    rows, up_by_house = [], defaultdict(list)
    for rec in records:
        for e in rec.get("premises", []):
            key = (premises_type(e), premises_name(e), f"{e.get('number', '')} {rec['street']}")
            if key not in in_pack or id(e) not in decided:
                continue
            floor, rule, shares = decided[id(e)]
            rows.append({"type": key[0], "name": key[1], "address": key[2], "floor": floor, "rule": rule,
                         "shares_with": shares, "goad_1888": "", "goad_check": ""})
            if floor == "upstairs":
                for h in houses(e["number"], by_side(rec)):
                    up_by_house[(rec["street"], h)].append(rows[-1])
    seen, unique = set(), []
    for r in rows:
        if (r["type"], r["name"], r["address"]) not in seen:
            seen.add((r["type"], r["name"], r["address"]))
            unique.append(r)
    rows = unique

    # The check against Goad, house by house.
    checks = {"room": 0, "no room": 0, "no shop in 1888": 0, "not read": 0}
    for (street, h), ups in sorted(up_by_house.items()):
        g = goad.get((street, h))
        if not g:
            checks["not read"] += 1
            continue
        st = storeys_value(g["storeys"])
        said = (f"Goad {g['year']}, sheet {g['sheet']}: {g['storeys'] or '?'} storeys, ground floor {g['ground'] or '?'}"
                + (f", upstairs {g['upstairs']}" if g["upstairs"] else "") + (f" ({g['note']})" if g["note"] else ""))
        verdict = []
        n_up = len({id(r) for r in ups})
        if st is not None:
            if n_up <= floors_above(st):
                checks["room"] += 1
                verdict.append(f"room for {n_up} upstairs")
            else:
                checks["no room"] += 1
                verdict.append(f"NO ROOM: {n_up} upstairs, {floors_above(st)} floors above the ground")
        if g["ground"] and not FRONT.search(g["ground"]):
            checks["no shop in 1888"] += 1
            verdict.append("no shop, eating house or pub at street level in 1888-89")
        for r in ups:
            r["goad_1888"] = said if not r["goad_1888"] else r["goad_1888"]
            r["goad_check"] = "; ".join(verdict)

    up = [r for r in rows if r["floor"] == "upstairs"]
    by_rule = defaultdict(int)
    for r in rows:
        by_rule[(r["floor"], r["rule"])] += 1
    up_addr = {r["address"] for r in up}
    read = {r["address"] for r in up if r["goad_1888"]}
    print(f"floors for {len(rows)} shops and eating places read from the directory: "
          f"{len(rows) - len(up)} ground, {len(up)} upstairs, at {len(up_addr)} addresses")
    for (floor, rule), n in sorted(by_rule.items(), key=lambda kv: -kv[1]):
        print(f"  {floor:9} {n:4}  {rule}")
    print(f"  check against Goad 1888-89, addresses with someone upstairs: {len(read)} read, "
          f"{len({r['address'] for r in up if r['goad_check'].startswith('room')})} with room, "
          f"{len({r['address'] for r in up if 'NO ROOM' in r['goad_check']})} without, "
          f"{len({r['address'] for r in up if 'no shop' in r['goad_check']})} with no shop at street level, "
          f"{len(up_addr - read)} not yet read")
    for (street, h), ups in sorted(up_by_house.items()):
        if ups[0]["goad_check"] and ("NO ROOM" in ups[0]["goad_check"] or "no shop" in ups[0]["goad_check"]):
            print(f"    {h} {street}: {ups[0]['goad_check']} [{ups[0]['goad_1888']}]")
    if "--report" in sys.argv:
        return 0
    with open(PACK / "floors.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="|", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
