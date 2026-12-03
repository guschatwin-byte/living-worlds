"""Work out where each premises' door stood, from its address.

    python tools/place_premises.py CACHE_DIR [LEGACY_JUNCTIONS_CSV]

Writes packs/wc2_1927/positions.csv, one row per premises, with the method
used and the evidence for it. Methods, strongest first:

  same place today      a place of the same name and kind stands on that street now
  house number          that number on that street is on the modern map
  1927 directory        the printed street directory gives its side of the street and the
                        cross streets either side; it is placed between those corners
  numbered neighbour    a number within four of it on that street is on the map
  between numbered neighbours   it lies between two mapped numbers on that street, each within ten
  hand estimate, on its street   the old estimate from memory, moved onto the right street
  hand estimate         the old estimate from memory, nothing better found

All of this rests on a modern survey and on the assumption that a building
keeps its number. Every position is therefore graded 'approximate'.

A building is placed at the middle of its outline, not at a mapped entrance:
today's main entrance is not always the 1927 one (the National Gallery's is not),
and using entrances made the independent check of December 2026 slightly worse.
"""
from __future__ import annotations

import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osm  # noqa: E402
from directory import Directory, court_mouths  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"
NEAR_STREET_M = 45        # a same-named place counts only if it is this close to the premises' street
NEAR_STREET_BIG_M = 120   # ...or this close, for theatres, hotels, churches and the like, which stand back
FAR_FROM_HAND_M = 300     # anything this far from the old estimate is printed for a second look
NEIGHBOUR_SPAN = 4        # how far away a house number may be and still stand in for ours
BRACKET_SPAN = 10         # how far each of two bracketing numbers may be
NAMESAKE_M = 120          # a house number this far from the line of the street it should be on is on a namesake
OTHER_HOUSE_M = 150       # a namesake on today's map this far from where the number puts a pub is another house
WIDE_RANGE = 5            # today's map gives one point for a block numbered "100-110": a block this many numbers wide
                          # or wider does not say where one house in it stood, so the printed page is preferred

DROP_WORDS = {"the", "hotel", "tavern", "public", "house", "ph", "inn", "ye", "olde", "old", "restaurant",
              "station", "theatre", "london", "underground", "church", "pub", "bar"}
KINDS = {
    "pub": lambda t: t.get("amenity") in ("pub", "bar"),
    "theatre": lambda t: t.get("amenity") in ("theatre", "cinema", "arts_centre") or t.get("building") == "theatre",
    "hotel": lambda t: t.get("tourism") == "hotel",
    "church": lambda t: t.get("amenity") == "place_of_worship",
    "station": lambda t: t.get("railway") == "station" and t.get("station") != "subway",
    "tube_station": lambda t: t.get("railway") == "station" or t.get("public_transport") == "station",
    "museum": lambda t: t.get("tourism") in ("museum", "gallery"),
    "hospital": lambda t: t.get("amenity") == "hospital",
    "restaurant": lambda t: t.get("amenity") in ("restaurant", "cafe", "pub", "bar"),
    "cafe": lambda t: t.get("amenity") in ("restaurant", "cafe"),
    "court": lambda t: t.get("amenity") == "courthouse",
    "police_station": lambda t: t.get("amenity") == "police",
}
# Kinds whose names are distinctive enough to match without knowing the street.
# Premises generated from the street directory reading: placed by the page they were read from.
FROM_THE_DIRECTORY = {"small_shop", "dining_rooms"}
DISTINCTIVE = {"theatre", "hotel", "station", "tube_station", "museum", "church", "hospital", "court"}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower().replace("&", "and"))


def tokens(name: str) -> frozenset[str]:
    words = re.sub(r"[^a-z0-9 ]+", "", name.lower().replace("&", " and ").replace("-", " ")).split()
    words = [{"whyte": "white", "harte": "hart", "st": "saint"}.get(w, w) for w in words]
    core = [w for w in words if w not in DROP_WORDS]
    return frozenset(core or words)


def parse_address(address: str) -> tuple[int | None, str]:
    """'33 Rose street, Covent garden WC2' -> (33, 'Rose street'). First address only."""
    first = re.split(r"\s+(?:WC|EC|NW|SE|SW|W|E|N)\s?\d", address)[0].split(",")[0].strip()
    m = re.match(r"^(\d+)\s?[A-Za-z]?(?:\s*(?:&|and|to|-)\s*\d+\s?[A-Za-z]?)*\s+(.*)$", first)
    return (int(m.group(1)), m.group(2).strip()) if m else (None, first)


def house_numbers(text: str) -> dict[int, int]:
    """Each house number the tag covers, with how many numbers wide the range it came from is (0 for a single number)."""
    out: dict[int, int] = {}
    for part in re.split(r"[;,/]", text):
        m = re.match(r"^\s*(\d+)\s*[A-Za-z]?\s*(?:-\s*(\d+))?", part)
        if not m:
            continue
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        # "76-78" on a street numbered odd on one side and even on the other is 76 and 78: no. 77 is across the road and
        # may be a hundred metres away. So a range whose ends are both odd or both even gives only numbers of that kind;
        # a range from an odd to an even number (or the reverse) is a run of consecutive houses.
        for n in (range(a, b + 1, 2 if (b - a) % 2 == 0 else 1) if 0 <= b - a <= 20 else (a,)):
            out[n] = min(out.get(n, 99), b - a if 0 <= b - a <= 20 else 0)
    return out


def off_segment(la, lo, la1, lo1, la2, lo2):
    """Distance in metres from a point to a segment, and the nearest point on it."""
    kx = 111_320 * math.cos(math.radians(la1))
    x, y = (lo - lo1) * kx, (la - la1) * 111_320
    x2, y2 = (lo2 - lo1) * kx, (la2 - la1) * 111_320
    l2 = x2 * x2 + y2 * y2
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, (x * x2 + y * y2) / l2))
    return math.hypot(x - t * x2, y - t * y2), (la1 + (la2 - la1) * t, lo1 + (lo2 - lo1) * t)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    nodes, ways = osm.load(sys.argv[1])
    # --candidates FILE: try pubs that are not in the pack (name|address|...) and write FILE.placed; positions.csv is untouched.
    cand_file = sys.argv[sys.argv.index("--candidates") + 1] if "--candidates" in sys.argv else None

    # The network just built: street name -> its segments.
    junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "junctions.csv"))}
    street_segments = defaultdict(list)
    all_segments = []
    named_segments = []
    for r in csv.DictReader(open(PACK / "segments.csv")):
        named_segments.append((r["a"], r["b"], r["street"]))
        seg = (*junction[r["a"]], *junction[r["b"]])
        all_segments.append(seg)
        if r["street"]:
            street_segments[norm(r["street"])].append(seg)

    def to_street(la, lo, key):
        best = (math.inf, None)
        for seg in (street_segments.get(key, []) if key else all_segments):
            d, pt = off_segment(la, lo, *seg)
            if d < best[0]:
                best = (d, pt)
        return best

    renames = {norm(r["old"]): r for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
    aliases = {(r["type"], r["name"]): r for r in csv.DictReader(open(PACK / "place_aliases.csv"), delimiter="|")}
    crossings = {norm(old): [norm(r["new"])] for old, r in ((r["old"], r) for r in renames.values())}
    for r in csv.DictReader(open(PACK / "cross_street_names.csv"), delimiter="|"):
        crossings[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
    records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
    directory = Directory(records, junction, named_segments, crossings, tokens, court_mouths(PACK))

    # Everything on the modern map with a name or a house number.
    named, numbered = [], defaultdict(list)
    def consider(ref, la, lo, tags):
        if not osm.inside(la, lo, 0.001):
            return
        if tags.get("name") and not tags.get("highway"):
            named.append((tokens(tags["name"]), la, lo, tags, ref))
        if tags.get("addr:housenumber") and tags.get("addr:street"):
            for n, span in house_numbers(tags["addr:housenumber"]).items():
                numbered[norm(tags["addr:street"])].append((n, la, lo, ref, span))
    for nid, (la, lo, tags) in nodes.items():
        if tags:
            consider(f"node {nid}", la, lo, tags)
    for wid, (nds, tags) in ways.items():
        if tags and (tags.get("name") or tags.get("addr:housenumber")) and not tags.get("highway"):
            c = osm.centre(nds, nodes)
            if c:
                consider(f"way {wid}", c[0], c[1], tags)

    # The premises, and the old estimates from memory for any that need them.
    premises = []
    rows_yaml = yaml.safe_load((PACK / "premises.yaml").read_text())
    if (PACK / "premises_directory.yaml").exists():
        rows_yaml = rows_yaml + (yaml.safe_load((PACK / "premises_directory.yaml").read_text()) or [])
    pubs = [r for r in csv.DictReader(open(PACK / "pubs_1927.csv"), delimiter="|") if not r.get("same_house_as")]
    if cand_file:
        rows_yaml, pubs = [], list(csv.DictReader(open(cand_file), delimiter="|"))
    legacy = {}
    if len(sys.argv) > 2 and not sys.argv[2].startswith("--") and not cand_file:
        legacy = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(sys.argv[2]))}
    hand = {}
    existing = PACK / "positions.csv"
    if existing.exists():
        for r in csv.DictReader(open(existing), delimiter="|"):
            if r["hand_lat"]:
                hand[(r["type"], r["name"], r["address"])] = (float(r["hand_lat"]), float(r["hand_lon"]))
    for row in rows_yaml:
        key = (row[1], row[0], row[2])
        premises.append(key)
        if legacy and len(row) > 3 and row[3] in legacy:
            hand[key] = legacy[row[3]]
    for r in pubs:
        key = ("pub", r["name"], r["address"])
        premises.append(key)
        if legacy and r.get("junction") in legacy:
            hand[key] = legacy[r["junction"]]

    out, methods, agree, agree_dir, agree_rows = [], Counter(), [], [], []
    for ptype, name, address in premises:
        key = (ptype, name, address)
        number, street = parse_address(address) if address else (None, "")
        skey = norm(street)
        note = []
        numbers_ok = True
        if skey in renames:
            r = renames[skey]
            note.append(f"street renumbered since 1927: {r['old']}" if norm(r["old"]) == norm(r["new"])
                        else f"street renamed: {r['old']} is now {r['new']}")
            numbers_ok = r["numbers_kept"] == "yes"
            skey = norm(r["new"])
        on_map = skey in street_segments
        h = hand.get(key)

        def pick(hits):
            """Of several candidates, the one nearest the old estimate."""
            if h:
                hits = sorted(hits, key=lambda c: osm.metres(c[1], c[2], *h))
            if len(hits) > 1 and osm.metres(hits[0][1], hits[0][2], hits[-1][1], hits[-1][2]) > 30:
                note.append("more than one candidate on the map; nearest to the old estimate taken")
            return hits[0]

        # 1. the same place today
        same = None
        same_method = "same place today"
        want = tokens(name)
        kind_ok = KINDS.get(ptype)
        alias = aliases.get((ptype, name))
        if alias and alias["today"] != "-":
            hits = [(0, la, lo, ref, tags) for toks, la, lo, tags, ref in named
                    if norm(tags["name"]) == norm(alias["today"])
                    and (not h or osm.metres(la, lo, *h) <= FAR_FROM_HAND_M)]
            if hits:
                c = pick(hits)
                same = (c[1], c[2], f"OSM {c[3]}: {c[4]['name']}")
                same_method = "same place today" if alias["relation"] in ("same building", "same place") else "same site today"
                note.append(f"{alias['relation']} as today's {alias['today']} ({alias['basis']})")
        elif alias:
            note.append(alias["basis"])
        elif kind_ok and ptype not in ("restaurant", "cafe") or (kind_ok and len(want) >= 2):
            reach = NEAR_STREET_BIG_M if ptype in DISTINCTIVE else NEAR_STREET_M
            for toks, la, lo, tags, ref in named:
                if toks != want or not kind_ok(tags):
                    continue
                if on_map:
                    d, _ = to_street(la, lo, skey)
                    close = d <= reach or norm(tags.get("addr:street", "")) == skey
                else:
                    close = ptype in DISTINCTIVE
                if close and (same is None or (h and osm.metres(la, lo, *h) < osm.metres(same[0], same[1], *h))):
                    same = (la, lo, f"OSM {ref}: {tags['name']}")
        # 2. the house number, 3. a numbered neighbour
        exact = near = None
        block = False
        if number is not None and on_map and numbers_ok:
            cands = numbered.get(skey, [])
            hits = [c for c in cands if c[0] == number]
            # Two streets of one name (King Street, Covent Garden, and King Street, St James's): where the street
            # has been read, a house number far from its line belongs to the other street.
            near_line = [c for c in hits if (directory.off_line(street, c[1], c[2]) or 0) <= NAMESAKE_M]
            if len(near_line) < len(hits):
                hits = near_line
            if hits:
                c = pick(sorted(hits, key=lambda c: c[4]))      # a point for this house before a point for its whole block
                exact = (c[1], c[2], f"OSM {c[3]}: no. {number}")
                block = c[4] >= WIDE_RANGE
            elif cands:
                gap = min(abs(c[0] - number) for c in cands)
                if gap <= NEIGHBOUR_SPAN:
                    c = pick([c for c in cands if abs(c[0] - number) == gap])
                    near = (c[1], c[2], f"OSM {c[3]}: no. {c[0]}, standing in for no. {number}")
        between = None
        if number is not None and on_map and numbers_ok and not exact and not near:
            cands = numbered.get(skey, [])
            below = [c for c in cands if 0 < number - c[0] <= BRACKET_SPAN]
            above = [c for c in cands if 0 < c[0] - number <= BRACKET_SPAN]
            if below and above:
                a = pick([c for c in below if c[0] == max(x[0] for x in below)])
                b = pick([c for c in above if c[0] == min(x[0] for x in above)])
                f = (number - a[0]) / (b[0] - a[0])
                between = (a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, f"OSM no. {a[0]} and no. {b[0]}")
        printed = directory.locate(ptype, name, number, street)
        rough = bool(printed) and "so this is rough" in printed[2]
        # A house of the same sign is not the same house: today's White Hart on Drury lane is not the White Hart that
        # stood at 39 High Holborn. Where the house number or the printed page puts a pub far from today's namesake,
        # the namesake is set aside. A name tied to a place by hand (place_aliases.csv) is left alone.
        where = exact or (printed if printed and not rough else None)
        if same and where and ptype == "pub" and not alias and osm.metres(same[0], same[1], where[0], where[1]) > OTHER_HOUSE_M:
            note.append(f"today's {same[2].split(': ', 1)[-1]} is {round(osm.metres(same[0], same[1], where[0], where[1]))} m from where "
                        "the number puts this house, so it is taken as another house of the same sign")
            same = None
        if same and exact:
            agree.append((name, round(osm.metres(same[0], same[1], exact[0], exact[1]))))
        if printed and (same_method == "same place today" and same or exact):
            known = exact or same
            agree_dir.append((name, round(osm.metres(known[0], known[1], printed[0], printed[1])), known[2]))
            agree_rows.append((street or "", name, address, agree_dir[-1][1], known[2], printed[2]))

        if printed and ptype in FROM_THE_DIRECTORY and not (rough and exact):
            la, lo, ev, method = *printed, "1927 directory"       # read from the page: today's house numbers are not consulted
        elif ptype in FROM_THE_DIRECTORY and exact:
            # the page can only place this door roughly, and today's map has the same number on a street that kept its numbers
            la, lo, ev, method = exact[0], exact[1], exact[2] + "; the printed page is rough here", "house number"
        elif same:
            la, lo, ev, method = *same, same_method
        elif exact and not (block and printed and not rough):
            la, lo, ev, method = *exact, "house number"
        elif printed:
            la, lo, ev, method = *printed, "1927 directory"
            if exact:
                note.append("today's map has this number only as one point for a whole block, so the printed page places it")
        elif near:
            la, lo, ev, method = *near, "numbered neighbour"
        elif between:
            la, lo, ev, method = *between, "between numbered neighbours"
        elif h and on_map:
            d, pt = to_street(h[0], h[1], skey)
            la, lo, ev, method = pt[0], pt[1], f"moved {round(d)} m onto the street", "hand estimate, on its street"
        elif h:
            d, pt = to_street(h[0], h[1], None)
            la, lo, ev, method = pt[0], pt[1], "", "hand estimate"
            if street and not on_map:
                note.append(f"street not on the modern map: {street}")
        elif cand_file:
            la, lo, ev, method = 0.0, 0.0, "", "not placed"
        else:
            raise SystemExit(f"nothing to place {key} with")
        if h and not method.startswith("hand") and osm.metres(la, lo, *h) > FAR_FROM_HAND_M:
            print(f"  LOOK AGAIN: {name} [{address}] placed {round(osm.metres(la, lo, *h))} m from the old estimate by '{method}'")
        methods[method] += 1
        out.append({"type": ptype, "name": name, "address": address, "lat": f"{la:.6f}", "lon": f"{lo:.6f}",
                    "method": method, "evidence": ev, "note": "; ".join(note),
                    "hand_lat": f"{h[0]:.6f}" if h else "", "hand_lon": f"{h[1]:.6f}" if h else ""})

    with open(cand_file + ".placed" if cand_file else PACK / "positions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), delimiter="|", lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    if cand_file:
        print(f"candidates tried: {len(out)}; {dict(methods)}")
        return 0
    print(f"premises placed: {len(out)}")
    for m, n in methods.most_common():
        print(f"  {n:4d}  {m}")
    if agree:
        within = sum(1 for _n, d in agree if d <= 25)
        print(f"where both a same-named place and its house number were found ({len(agree)}): "
              f"{within} agree within 25 m; worst: {sorted(agree, key=lambda x: -x[1])[:5]}")
    if "--cross-check" in sys.argv:
        # the whole comparison, one line a door, for looking at one street at a time; give a file outside the repo
        with open(sys.argv[sys.argv.index("--cross-check") + 1], "w", newline="") as f:
            w = csv.writer(f, delimiter="|", lineterminator="\n")
            w.writerow(["street", "name", "address", "metres", "known_from", "printed"])
            w.writerows(sorted(agree_rows))
    if agree_dir:
        ds = sorted(d for _n, d, _e in agree_dir)
        print(f"directory placement against a door already known from the map ({len(ds)}): "
              f"{sum(1 for d in ds if d <= 25)} within 25 m; median {ds[len(ds) // 2]} m; "
              f"worst: {sorted(agree_dir, key=lambda x: -x[1])[:6]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
