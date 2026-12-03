"""Read saved OpenStreetMap tiles. Shared by the street and placement tools.

The tiles are fetched with `python tools/osm.py CACHE_DIR --fetch` and are kept
outside the repo. Data (c) OpenStreetMap contributors, Open Database Licence.
"""
from __future__ import annotations

import glob
import math
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

# The district box. Its west edge stood at -0.1360 until 3 December 2026, when Gus decided the map should take in
# Regent Street: -0.1440 has both sides of it from Waterloo Place to Langham Place, and with it the rest of Soho,
# Golden Square and the streets north of Oxford Street as far as Great Portland Street.
WEST, EAST, SOUTH, NORTH = -0.1440, -0.1110, 51.5062, 51.5186

# The tiles are fetched in blocks, so that a block already saved is not fetched again when the box grows.
# (file prefix, west, east, columns, rows): small tiles keep each request far below the API's 50,000-node limit.
BLOCKS = [("tile", -0.1360, -0.1110, 4, 2),        # the first box, fetched 1 December: tile_0_0 to tile_1_3
          ("tile_w", -0.1440, -0.1360, 2, 2)]      # the strip out to Regent Street, fetched 3 December


def fetch(cache: str) -> None:
    os.makedirs(cache, exist_ok=True)
    for prefix, west, east, cols, rows in BLOCKS:
        dx, dy = (east - west) / cols, (NORTH - SOUTH) / rows
        for r in range(rows):
            for c in range(cols):
                box = f"{west + c * dx:.5f},{SOUTH + r * dy:.5f},{west + (c + 1) * dx:.5f},{SOUTH + (r + 1) * dy:.5f}"
                path = os.path.join(cache, f"{prefix}_{r}_{c}.osm")
                if os.path.exists(path) and os.path.getsize(path) > 1000:
                    continue
                res = subprocess.run(["curl", "-sS", "-m", "180", "-o", path, "-w", "%{http_code}",
                                      f"https://api.openstreetmap.org/api/0.6/map?bbox={box}"],
                                     capture_output=True, text=True)
                print(box, res.stdout.strip(), res.stderr.strip()[:100])
                time.sleep(2)          # one request at a time, with a pause


def load(cache: str):
    """nodes: id -> (lat, lon, tags). ways: id -> (node ids, tags)."""
    nodes, ways = {}, {}
    paths = sorted(glob.glob(os.path.join(cache, "tile_*.osm")))
    if not paths:
        raise SystemExit(f"no saved tiles in {cache}; run: python tools/osm.py {cache} --fetch")
    for path in paths:
        for _ev, el in ET.iterparse(path, events=("end",)):
            if el.tag == "node":
                tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
                nodes[el.get("id")] = (float(el.get("lat")), float(el.get("lon")), tags)
                el.clear()
            elif el.tag == "way":
                tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
                ways[el.get("id")] = ([n.get("ref") for n in el.findall("nd")], tags)
                el.clear()
            elif el.tag == "relation":
                el.clear()
    return nodes, ways


def metres(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def centre(way_nodes: list[str], nodes: dict) -> tuple[float, float] | None:
    pts = [nodes[n][:2] for n in way_nodes if n in nodes]
    if not pts:
        return None
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def inside(lat: float, lon: float, pad: float = 0.0) -> bool:
    return SOUTH - pad <= lat <= NORTH + pad and WEST - pad <= lon <= EAST + pad


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[2] == "--fetch":
        fetch(sys.argv[1])
    else:
        print(__doc__)
