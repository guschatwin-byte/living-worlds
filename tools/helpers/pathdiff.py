"""Compare every recorded street's line on two street networks (old junctions/segments in /tmp, new in the pack)."""
import sys, csv, yaml
sys.path.insert(0, "tools")
from pathlib import Path
from directory import Directory, norm, court_mouths
PACK = Path("packs/wc2_1927")
def build(jf, sf):
    junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(jf))}
    segs = [(r["a"], r["b"], r["street"]) for r in csv.DictReader(open(sf))]
    cross = {norm(r["old"]): [norm(r["new"])] for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
    for r in csv.DictReader(open(PACK / "cross_street_names.csv"), delimiter="|"):
        cross[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
    recs = yaml.safe_load(open(PACK / "street_directory_1927.yaml"))
    return recs, Directory(recs, junction, segs, cross, lambda n: frozenset(), court_mouths(PACK))
recs, A = build("/tmp/junctions_before.csv", "/tmp/segments_before.csv")
_, B = build(PACK / "junctions.csv", PACK / "segments.csv")
for rec in recs:
    if rec.get("placing") is False: continue
    pa, pb = A.path(rec), B.path(rec)
    la = round(pa[1][-1]) if pa else None; lb = round(pb[1][-1]) if pb else None
    if la != lb:
        print(f"{rec['street']:28s} {la} m -> {lb} m")
