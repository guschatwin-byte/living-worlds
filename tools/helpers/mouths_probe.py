# how many printed corners that find no place on the network match a named way today's map has but the network dropped?
import sys, csv, yaml, math
sys.path.insert(0, "tools")
import osm, directory as D
from pathlib import Path
PACK = Path("packs/wc2_1927")
nodes, ways = osm.load("/home/claude/cache/osm")
in_net = {D.norm(r["street"]) for r in csv.DictReader(open(PACK / "segments.csv")) if r["street"]}
extra = {}
for wid, (nds, tags) in ways.items():
    n = tags.get("name")
    if n and tags.get("highway") and D.norm(n) not in in_net:
        extra.setdefault(D.norm(n), []).extend((nodes[x][0], nodes[x][1], wid) for x in nds if x in nodes)
print("named ways not in the network:", len(extra))
recs = yaml.safe_load(open(PACK / "street_directory_1927.yaml"))
tot = unresolved = could = 0
names = []
for rec in recs:
    for side in rec.get("sides", []):
        for r in side.get("runs", []):
            if r.startswith(">"):
                tot += 1
                k = D.norm(r[1:])
                if k not in in_net:
                    # crude: no rename lookup here
                    if k in extra:
                        could += 1; names.append((rec["street"], r[1:]))
print(tot, could); print(names)
