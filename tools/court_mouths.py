"""Courts and passages today's map names but the street network leaves out, kept as points.

tools/build_streets.py keeps only streets that join the main network, and a court that reaches its
street across a pavement does not join. The 1927 directory still prints such a court as a corner
("here is Hand court"), and knowing where its mouth is places the doors either side of it better.
This writes every point of each such named way inside the district to
packs/wc2_1927/court_mouths.csv. tools/directory.py uses them only to find corners: nobody walks them.

    python tools/court_mouths.py OSM_CACHE
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osm  # noqa: E402
from directory import norm  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    nodes, ways = osm.load(sys.argv[1])
    in_network = {norm(r["street"]) for r in csv.DictReader(open(PACK / "segments.csv")) if r["street"]}
    rows = []
    for wid, (nds, tags) in sorted(ways.items()):
        name = tags.get("name")
        if not name or not tags.get("highway") or norm(name) in in_network:
            continue
        for n in nds:
            if n in nodes and osm.inside(nodes[n][0], nodes[n][1]):
                rows.append((name, f"{nodes[n][0]:.6f}", f"{nodes[n][1]:.6f}", f"OSM way {wid}"))
    rows = sorted(set(rows))
    with open(PACK / "court_mouths.csv", "w", newline="") as f:
        w = csv.writer(f, delimiter="|", lineterminator="\n")
        w.writerow(["name", "lat", "lon", "evidence"])
        w.writerows(rows)
    print(f"court mouths: {len(rows)} points on {len({r[0] for r in rows})} named ways the network leaves out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
