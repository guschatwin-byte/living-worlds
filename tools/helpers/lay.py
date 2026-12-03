"""lay.py STREET [STREET ...]: show where the directory code finds each cross street along a recorded street."""
import sys, csv, yaml
sys.path.insert(0, "tools")
import osm
from directory import Directory, norm, _xy
from place_premises import tokens
PACK = "packs/wc2_1927/"
junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK + "junctions.csv"))}
segs = [(r["a"], r["b"], r["street"]) for r in csv.DictReader(open(PACK + "segments.csv"))]
cross = {norm(r["old"]): [norm(r["new"])] for r in csv.DictReader(open(PACK + "street_renames.csv"), delimiter="|")}
for r in csv.DictReader(open(PACK + "cross_street_names.csv"), delimiter="|"):
    cross[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
recs = yaml.safe_load(open(PACK + "street_directory_1927.yaml"))
from directory import court_mouths
from pathlib import Path
D = Directory(recs, junction, segs, cross, tokens, court_mouths(Path('packs/wc2_1927')))
for st in [a for a in sys.argv[1:] if not a.startswith('--')]:
    rec = D._record(st)
    got = D.path(rec)
    if not got:
        print(st, "NO PATH (today's name:", D.modern(st), ")"); continue
    pts, cum = got
    a, b = D._point(pts, cum, 0, None), D._point(pts, cum, cum[-1], None)
    print(f"{st}: {round(cum[-1])} m, from end {a[0]:.5f},{a[1]:.5f} to end {b[0]:.5f},{b[1]:.5f}")
    for side in rec.get("sides", []):
        lay = D._side_layout(rec, side)
        print("  ", side.get("side"), "NO LAYOUT" if not lay else [(v, None if s is None else round(s)) for k, v, s in lay[3] if k == "corner"])
    if "--debug" in sys.argv:
        for mk in ("Hand court", "Warwick court", "Great Turnstile", "Bloomsbury court", "Fulwood's place"):
            print(mk, D.modern(mk), [round(D._project(pts, cum, *_xy(la, lo, D.lat0))[0]) for k in D.modern(mk) for la, lo in D.mouths.get(k, ())], D._corners(pts, cum, mk))
