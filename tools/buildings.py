"""Give every house with a numbered address its storeys, and every place in it a floor, by a rule of thumb.

    python tools/buildings.py            # writes packs/wc2_1927/buildings.csv and prints a summary
    python tools/buildings.py --report   # the summary only, nothing written

Run it after tools/floors.py. Gus's steer of 4 December 2026: research what the buildings were like and
apply a rule of thumb, in place of reading Goad's plan house by house. docs/buildings.md has the sources
and how the rule fared. Nothing here is a record of 1927; every figure carries a grade and a source.

How many storeys a house had, first that applies:
  1. Goad's plan has been read for the house: that figure. Graded `approximate`: it is the building of
     1888-89, and holds for 1927 only where the building stood.
  2. The house is on a street named in the pack figure `building.storeys.new_streets`: that figure.
  3. Three or more houses (`building.storeys.sample_min`) have been read on Goad for the same street: the
     middle value of those.
  4. Otherwise the middle value of every house read on Goad.
The rule is for shops, eating places and public houses with a house number. A theatre, a station, a
church, an office or a hotel gets nothing.

Which floor a place was on. tools/floors.py has already said street level or upstairs. Here the upstairs
places of a house take the first floor upward, in the order of the likeliest shop front (floors.RANK), so
the trade likeliest to want callers is lowest. A photographer goes to the top floor, for the light. Where
there are more of them than floors, the last ones share the top floor.

What else was above. Goad's own note where there is one ("D. over", "Offs. over"); otherwise the pack
figures `building.above.*` by the kind of street; for a public house, the house's own rooms.
"""
from __future__ import annotations

import csv
import math
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floors import RANK, by_side, floors_above, houses, storeys_value  # noqa: E402

PACK = ROOT / "packs" / "wc2_1927"
ADDRESS = re.compile(r"^(\d+[A-Z]?(?:\s*(?:&|to|,)\s*\d+[A-Z]?)*)\s+(.+)$")
DISTRICT = re.compile(r"\s+(?:WC1|WC2|W1|SW1|EC4|EC1)\s*$")
FIELDS = ["type", "name", "address", "storeys", "storeys_basis", "storeys_grade", "storeys_source",
          "level", "above", "above_grade", "above_source"]
# The kinds of place the rule is for: a shop, an eating place or a public house in an ordinary house.
HOUSE_TYPES = {"small_shop", "dining_rooms", "restaurant", "cafe", "pub"}
LEVEL_NAME = ["street level", "first floor", "second floor", "third floor", "fourth floor", "fifth floor", "sixth floor"]


def split_address(address: str) -> tuple[str, str] | None:
    """'33 Rose street, Covent garden WC2' -> ('33', 'Rose street'); 'Strand' -> None."""
    m = ADDRESS.match(DISTRICT.sub("", address or "").split(",")[0].strip())
    return (m[1], m[2].strip()) if m else None


def half(x: float) -> float:
    """To the nearest half storey, as Goad counts them; a quarter goes up."""
    return math.floor(x * 2 + 0.5) / 2


def show(storeys: float) -> str:
    return (str(int(storeys)) if storeys == int(storeys) else f"{int(storeys)}½")


class Rule:
    """The storeys rule, built from the Goad readings and the pack's figures."""

    def __init__(self, goad: dict, consts: dict):
        self.goad = goad
        new = consts["building.storeys.new_streets"]
        self.new_streets = {s.lower(): float(new[0]["storeys"]) for s in new[0]["streets"]}
        self.new_grade, self.new_source = new[1], new[2]
        self.sample_min = int(consts["building.storeys.sample_min"][0])
        self.above = {k: consts[f"building.above.{k}"] for k in ("new_streets", "older_streets", "pub")}
        self.by_street = defaultdict(list)
        for (street, _), g in goad.items():
            if storeys_value(g["storeys"]) is not None:
                self.by_street[street.lower()].append(storeys_value(g["storeys"]))
        self.all = [v for vs in self.by_street.values() for v in vs]

    def storeys(self, street: str, number: str, without_reading: bool = False) -> tuple[float, str, str, str]:
        """(storeys, basis, grade, source) for one house. without_reading: what the rule would say had this
        house not been read, which is how the rule is tested against the readings."""
        g = self.goad.get((street, number)) or next((v for (s, n), v in self.goad.items()
                                                     if s.lower() == street.lower() and n == number), None)
        mine = storeys_value(g["storeys"]) if g else None
        if mine is not None and not without_reading:
            return mine, f"read on Goad's plan of {g['year']}, sheet {g['sheet']}", "approximate", "goad-1888-89"
        if street.lower() in self.new_streets:
            return (self.new_streets[street.lower()], "rule: a street laid out in 1886-7, where most buildings were four to six storeys",
                    self.new_grade, self.new_source)
        sample = list(self.by_street.get(street.lower(), []))
        if mine is not None and without_reading:
            sample.remove(mine)
        if len(sample) >= self.sample_min:
            return (half(statistics.median(sample)), f"rule: the middle of the {len(sample)} houses read on this street on Goad's plan of 1888-89",
                    "unverified", "building-rule-of-thumb")
        everything = list(self.all)
        if mine is not None and without_reading:
            everything.remove(mine)
        return (half(statistics.median(everything)), f"rule: the middle of all {len(everything)} houses read on Goad's plan of 1888-89",
                "unverified", "building-rule-of-thumb")

    def above_text(self, street: str, number: str, is_pub: bool) -> tuple[str, str, str]:
        g = next((v for (s, n), v in self.goad.items() if s.lower() == street.lower() and n == number), None)
        if g and g["upstairs"]:
            return f"Goad's plan of {g['year']} marks: {g['upstairs']}", "approximate", "goad-1888-89"
        key = "pub" if is_pub else ("new_streets" if street.lower() in self.new_streets else "older_streets")
        value, grade, source = self.above[key][:3]
        return value, grade, source


def main() -> int:
    records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
    sided = {r["street"].lower(): by_side(r) for r in records}
    consts = yaml.safe_load((PACK / "consts.yaml").read_text())
    goad = {(r["street"], r["number"]): r for r in csv.DictReader(open(PACK / "goad_1888.csv"), delimiter="|")}
    floors = {(r["type"], r["name"], r["address"]): r for r in csv.DictReader(open(PACK / "floors.csv"), delimiter="|")}
    rule = Rule(goad, consts)

    from lw.build import build
    _, world, _ = build()
    rows, in_house = [], defaultdict(list)
    for p in sorted(world.premises.values(), key=lambda p: (p.type, p.name, p.address)):
        parts = split_address(p.address) if p.type in HOUSE_TYPES else None
        if not parts:
            continue
        number, street = parts
        hs = houses(number, sided.get(street.lower(), False))
        if not hs:
            continue
        fl = floors.get((p.type, p.name, p.address))
        row = {"type": p.type, "name": p.name, "address": p.address, "level": "",
               "_street": street, "_houses": hs, "_up": bool(fl and fl["floor"] == "upstairs"),
               "_kind": (p.attrs.get("trade") or "").replace(" ", "_"), "_pub": p.type == "pub"}
        # a place across several houses takes the tallest of them
        best = max((rule.storeys(street, h) for h in hs), key=lambda s: s[0])
        row["_st"] = best[0]
        row["storeys"], row["storeys_basis"], row["storeys_grade"], row["storeys_source"] = show(best[0]), best[1], best[2], best[3]
        row["above"], row["above_grade"], row["above_source"] = rule.above_text(street, hs[0], row["_pub"])
        rows.append(row)
        for h in hs:
            in_house[(street.lower(), h)].append(row)

    # Floors: the upstairs places of each house, lowest first.
    for (street, h), group in sorted(in_house.items()):
        ups = [r for r in group if r["_up"] and r["level"] == ""]
        ups.sort(key=lambda r: (RANK.index(r["_kind"]) if r["_kind"] in RANK else len(RANK), r["name"]))
        nxt = 1 + max([int(r["level"]) for r in group if r["_up"] and r["level"] != ""] or [0])
        for r in ups:
            top = max(1, floors_above(r["_st"]))
            if r["_kind"] == "photographer":
                r["level"] = str(top)
            else:
                r["level"] = str(min(nxt, top))
                nxt += 1
    for r in rows:
        if r["level"] == "":
            r["level"] = "0"

    # How the rule fares against the houses that have been read: what would it have said without the reading?
    diffs = []
    for (street, number), g in goad.items():
        actual = storeys_value(g["storeys"])
        if actual is not None:
            diffs.append((abs(rule.storeys(street, number, without_reading=True)[0] - actual), street, number, actual))
    within_half = sum(1 for d in diffs if d[0] <= 0.5)
    within_one = sum(1 for d in diffs if d[0] <= 1.0)

    by_basis = defaultdict(int)
    for r in rows:
        by_basis[r["storeys_basis"].split(",")[0] if r["storeys_basis"].startswith("read") else r["storeys_basis"]] += 1
    up = [r for r in rows if int(r["level"]) > 0]
    print(f"storeys for {len(rows)} places with a house number, in {len(in_house)} houses")
    for basis, n in sorted(by_basis.items(), key=lambda kv: -kv[1]):
        print(f"  {n:5}  {basis}")
    print("  by storeys: " + ", ".join(f"{k}: {v}" for k, v in sorted(
        {s: sum(1 for r in rows if r["storeys"] == s) for s in {r["storeys"] for r in rows}}.items())))
    print(f"  upstairs places by floor: " + ", ".join(
        f"{LEVEL_NAME[lv]}: {sum(1 for r in up if int(r['level']) == lv)}" for lv in sorted({int(r['level']) for r in up})))
    print(f"  the rule against the {len(diffs)} houses read on Goad, each as if it had not been read: "
          f"{within_half} within half a storey, {within_one} within one storey; furthest out: "
          + "; ".join(f"{n} {s} ({show(a)} storeys, the rule {d:g} out)" for d, s, n, a in sorted(diffs, reverse=True)[:3]))
    if "--report" in sys.argv:
        return 0
    with open(PACK / "buildings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter="|", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
