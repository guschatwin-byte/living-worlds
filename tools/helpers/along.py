"""along.py STREET XC.csv: for each cross-checked door on STREET, how far apart the printed and the known position are
ALONG the street (a deep modern block's centre can be far back from the kerb without the door being misplaced)."""
import sys, csv, yaml, re
sys.path.insert(0, "tools")
from pathlib import Path
from directory import Directory, norm, _xy, court_mouths
from place_premises import tokens
PACK = Path("packs/wc2_1927")
junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "junctions.csv"))}
segs = [(r["a"], r["b"], r["street"]) for r in csv.DictReader(open(PACK / "segments.csv"))]
cross = {norm(r["old"]): [norm(r["new"])] for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
for r in csv.DictReader(open(PACK / "cross_street_names.csv"), delimiter="|"):
    cross[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
recs = yaml.safe_load(open(PACK / "street_directory_1927.yaml"))
D = Directory(recs, junction, segs, cross, tokens, court_mouths(PACK))
street = sys.argv[1]
rec = D._record(street); pts, cum = D.path(rec)
pos = {(r["name"], r["address"]): r for r in csv.DictReader(open(PACK / "positions.csv"), delimiter="|")}
import osm
nodes, ways = osm.load("/home/claude/cache/osm")
def centre(ref):
    kind, i = ref.split()[1], ref.split()[2].rstrip(":")
    if kind == "node": return nodes[i][0], nodes[i][1]
    nds = [nodes[n] for n in ways[i][0] if n in nodes]
    return sum(p[0] for p in nds) / len(nds), sum(p[1] for p in nds) / len(nds)
out = []
for r in csv.DictReader(open(sys.argv[2]), delimiter="|"):
    if r["street"] != street: continue
    p = pos[(r["name"], r["address"])]
    num = re.match(r"\d+", r["address"])
    got = D.locate(p["type"], r["name"], int(num.group()) if num else None, street)
    if not got: continue
    la, lo = centre(r["known_from"])
    d1, s1 = D._project(pts, cum, *_xy(got[0], got[1], D.lat0))
    d2, s2 = D._project(pts, cum, *_xy(la, lo, D.lat0))
    out.append((round(s1 - s2), round(d2), int(r["metres"]), r["address"][:24], r["known_from"][:34]))
out.sort(key=lambda x: x[3].split()[0].zfill(4))
al = sorted(abs(o[0]) for o in out)
print(f"{street}: {len(out)} doors; along the street {sum(1 for a in al if a <= 25)} within 25 m, median {al[len(al)//2]} m, worst {al[-1]} m")
if "--list" in sys.argv:
    for o in out: print(f"  along {o[0]:+4d} m | known point {o[1]:3d} m off the centre line | straight {o[2]:3d} m | {o[3]:24s} | {o[4]}")
