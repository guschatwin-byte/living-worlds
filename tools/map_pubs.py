"""Find the public houses that stand inside the district's map but outside postal district WC2.

Gus's decision of 1 December 2026: a pub located within the current map goes in, whatever its
postal district. The pub list was first taken from the transcription by WC2 alone.

    python tools/map_pubs.py PUBWIKI_CACHE OSM_CACHE

Reads every entry of the transcribed 1927 pub list in another district whose street name is on
the map, drops those whose printed locality puts them elsewhere (King street, St James'), and
asks tools/place_premises.py whether today's map or the printed street directory can place each.
A pub goes forward only if it is placed, and placed inside the map. Writes
packs/wc2_1927/pubs_other_districts.csv: every candidate and what became of it.
"""
from __future__ import annotations

import csv
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_pubs  # noqa: E402
from directory import norm  # noqa: E402
from place_premises import parse_address  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"
# A locality printed after the street that puts the house somewhere else in London.
# Words after the street that put an entry elsewhere in London. "st james" and "oxford street" were in this list
# until the map's west edge moved to Regent Street on 3 December 2026: Duke street, St James's, and Poland, Ramillies
# and Wells streets, Oxford street, are now inside it.
ELSEWHERE = ("portman", "manchester sq", "grosvenor", "marylebone", "fitzroy", "smithfield", "pimlico",
             "snow hill", "clerkenwell", "pall mall", "islington", "camden", "regents park", "hackney", "lambeth")


def district_fits(district: str, lat: float, lon: float) -> bool:
    """Is a placed point on the right side of the postal-district lines for the district its entry gives?

    Streets of one name stand in more than one district: Princes street W1 is by Hanover square and Princes street
    SW1 was in Westminster; James street W1 is off Oxford street and James street WC2 is in Covent Garden. Only a
    point clearly on the wrong side fails. The lines are rough and from general knowledge, not from a boundary map:
    SW1 lies south of Piccadilly and Coventry street; W1 lies north of them and west of Charing Cross road."""
    piccadilly = 51.50995 + 0.394 * (lon + 0.13455) if lon < -0.13455 else 51.5100
    if district == "SW1":
        return lat < piccadilly + 0.0005
    if district == "W1":
        return lat > piccadilly - 0.0005 and lon < -0.1270
    return True
STRONG = ("same place today", "same site today", "house number", "1927 directory")
# The postal districts the map reaches into. An entry filed under a district further off is looked at only by hand.
NEIGHBOURS = ("W1", "WC1", "SW1", "EC4")


def main() -> int:
    cache, osm_cache = Path(sys.argv[1]), sys.argv[2]
    on_map = {norm(r["street"]) for r in csv.DictReader(open(PACK / "segments.csv")) if r["street"]}
    renames = {norm(r["old"]): norm(r["new"]) for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
    J = [(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "junctions.csv"))]
    box = (min(a for a, _ in J), max(a for a, _ in J), min(b for _, b in J), max(b for _, b in J))
    def house(address):
        number, street = parse_address(address)
        return number, norm(street)
    have = {(norm(r["name"]), house(r["address"])) for r in csv.DictReader(open(PACK / "pubs_1927.csv"), delimiter="|")}
    # A pub whose sign was corrected from the printed page is still the transcription's entry: "Sign, address" as transcribed.
    for r in csv.DictReader(open(PACK / "pubs_1927.csv"), delimiter="|"):
        sign, _, address = r["transcribed_as"].partition(", ")
        if address:
            have.add((norm(sign), house(address)))
    # A place on today's map that already stands for a premises in the pack cannot also be a candidate of the same name.
    taken = {m.group(0) for r in csv.DictReader(open(PACK / "positions.csv"), delimiter="|")
             for m in [re.match(r"OSM (?:way|node|relation) \d+", r["evidence"])] if m}

    cands, seen = [], set()
    for page in sorted(cache.glob("London1927*.shtml")):
        for s in audit_pubs.lines(str(page)):
            m = audit_pubs.ENDS_WITH_DISTRICT.search(s)
            if not m:
                continue
            district = re.sub(r"[\s.]", "", m.group(1)).upper()
            name, address, licensee = audit_pubs.name_and_address(s)
            if district not in NEIGHBOURS or audit_pubs.MENTIONS_OURS.search(address):
                continue
            number, street = parse_address(address)
            key = renames.get(norm(street), norm(street))
            as_transcribed = ""
            if number is not None and key not in on_map:
                # "22 Berwick street Soho W1": a locality run on without its comma. Try the street name without its last words.
                words = street.split()
                for cut in range(len(words) - 1, 1, -1):
                    shorter = " ".join(words[:cut])
                    if renames.get(norm(shorter), norm(shorter)) in on_map and f"{shorter} " in address:
                        as_transcribed = f"{name}, {address}"
                        address = address.replace(f"{shorter} ", f"{shorter}, ", 1)
                        number, street = parse_address(address)
                        key = renames.get(norm(street), norm(street))
                        break
            if number is None or key not in on_map:
                continue
            in_pack = (norm(name), (number, norm(street))) in have
            if (name, address) in seen:
                continue
            seen.add((name, address))
            locality = address.split(",", 1)[1].lower() if "," in address else ""
            cands.append({"name": name, "address": address, "licensee": licensee if not re.search(r"\d", licensee) else "",
                          "district": district, "elsewhere": next((w for w in ELSEWHERE if w in locality), ""),
                          "in_pack": in_pack, "as_transcribed": as_transcribed})
    tried = [c for c in cands if not c["elsewhere"] and not c["in_pack"]]
    work = Path("/tmp/map_pub_candidates.csv")
    with open(work, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["name", "address", "licensee", "district", "elsewhere"], delimiter="|", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(tried)
    subprocess.run([sys.executable, str(Path(__file__).with_name("place_premises.py")), osm_cache, "--candidates", str(work)],
                   check=True, stdout=subprocess.DEVNULL)
    placed = {(r["name"], r["address"]): r for r in csv.DictReader(open(str(work) + ".placed"), delimiter="|")}
    beyond = {}
    if (PACK / "pubs_beyond_the_map.csv").exists():     # read on the printed page and found to lie past the map's edge
        beyond = {(norm(r["name"]), house(r["address"])): r["basis"]
                  for r in csv.DictReader(open(PACK / "pubs_beyond_the_map.csv"), delimiter="|")}
    rows = []
    for c in cands:
        r = placed.get((c["name"], c["address"]))
        if c["in_pack"]:
            result = "inside the map: in the pack"
        elif (norm(c["name"]), house(c["address"])) in beyond:
            result = "beyond the map's edge, by the printed page: " + beyond[(norm(c["name"]), house(c["address"]))]
        elif c["elsewhere"]:
            result = f"elsewhere in London: the entry adds '{c['elsewhere']}'"
        elif r and r["method"].startswith("same") and re.match(r"OSM (?:way|node|relation) \d+", r["evidence"]).group(0) in taken:
            result = "on a street the map covers; today's place of that name is already another house in the pack"
        elif not r or r["method"] not in STRONG:
            result = "on a street the map covers, but neither today's map nor the directory read so far can place it"
        elif not district_fits(c["district"], float(r["lat"]), float(r["lon"])):
            result = (f"another street of the same name: today's map places it outside {c['district']}, "
                      "the postal district its entry gives")
        else:
            la, lo = float(r["lat"]), float(r["lon"])
            inside = box[0] <= la <= box[1] and box[2] <= lo <= box[3]
            result = (f"inside the map: {r['method']} ({r['evidence']})" if inside else "placed, but outside the map")
        rows.append({**c, "result": result})
    rows.sort(key=lambda r: (not r["result"].startswith("inside"), r["district"], parse_address(r["address"])[1].lower(), r["name"]))
    with open(PACK / "pubs_other_districts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["name", "address", "licensee", "district", "result"], delimiter="|", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    inside = [r for r in rows if r["result"].startswith("inside")]
    fresh = [r for r in inside if not r["in_pack"]]
    if "--add" in sys.argv and fresh:               # put the newly placed ones into the pub list, each with its note
        P = PACK / "pubs_1927.csv"
        pubs = list(csv.DictReader(open(P, newline=""), delimiter="|"))
        fields = list(pubs[0])
        for r in fresh:
            pubs.append({**{k: "" for k in fields}, "name": r["name"], "address": r["address"], "licensee": r["licensee"],
                         "transcribed_as": r.get("as_transcribed", ""),
                         "note": f"Postal district {r['district']}. In the pack because it stands inside the district's map (Gus's decision "
                                 "of 1 December 2026: pubs inside the map go in, whatever their postal district). Taken from the transcribed "
                                 "pub list by one mechanical reading."})
        pubs.sort(key=lambda r: (r["name"].lower(), r["address"].lower()))
        with open(P, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, delimiter="|", lineterminator="\n")
            w.writeheader()
            w.writerows(pubs)
        for r in fresh:
            r["result"] = "inside the map: in the pack"
        with open(PACK / "pubs_other_districts.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["name", "address", "licensee", "district", "result"], delimiter="|",
                               lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
    print(f"newly placed inside the map: {len(fresh)}" + (" (added to the pub list)" if "--add" in sys.argv and fresh else ""))
    for r in fresh:
        print(f"    {r['name']}, {r['address']}, {r['licensee']}")
    print(f"entries in other districts on a street the map covers: {len(cands)}")
    print(f"  set aside as elsewhere in London: {sum(1 for r in rows if r['result'].startswith('elsewhere'))}")
    print(f"  inside the map: {len(inside)}")
    print(f"  beyond the map's edge, by the printed page: {sum(1 for r in rows if r['result'].startswith('beyond'))}")
    print(f"  not placed yet: {sum(1 for r in rows if r['result'].startswith('on a street'))}")
    if "--list" in sys.argv:
        for r in rows:
            if not r["result"].startswith("elsewhere"):
                print(f"    {'IN ' if r['result'].startswith('inside') else '-- '}{r['district']:4} {r['name'][:24]:24} | {r['address'][:38]:38} | {r['result'][:16] if not r['result'].startswith('inside') else r['result'][16:34]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
