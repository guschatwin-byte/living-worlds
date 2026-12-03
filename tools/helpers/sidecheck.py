"""Flag sides whose compass label runs nearly along the street, so the code cannot tell which side is meant."""
import sys, csv, yaml, math
sys.path.insert(0, "tools")
from pathlib import Path
from directory import Directory, norm, _xy, court_mouths, COMPASS
from place_premises import tokens
PACK = Path("packs/wc2_1927")
junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "junctions.csv"))}
segs = [(r["a"], r["b"], r["street"]) for r in csv.DictReader(open(PACK / "segments.csv"))]
cross = {norm(r["old"]): [norm(r["new"])] for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
for r in csv.DictReader(open(PACK / "cross_street_names.csv"), delimiter="|"):
    cross[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
recs = yaml.safe_load(open(PACK / "street_directory_1927.yaml"))
D = Directory(recs, junction, segs, cross, tokens, court_mouths(PACK))
for rec in recs:
    if rec.get("placing") is False: continue
    got = D.path(rec)
    if not got: continue
    pts, cum = got
    for side in rec.get("sides", []):
        c = COMPASS.get(side.get("side"))
        if not c: continue
        tot = weak = 0.0
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            L = math.hypot(x2 - x1, y2 - y1)
            if not L: continue
            nx, ny = -(y2 - y1) / L, (x2 - x1) / L
            tot += L
            if abs(nx * c[0] + ny * c[1]) < 0.34: weak += L
        if tot and weak / tot > 0.15:
            print(f"{rec['street']:28s} {side['side']:6s} {round(weak)} of {round(tot)} m runs within 20 degrees of '{side['side']}'")
