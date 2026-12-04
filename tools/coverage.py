"""How much of the map has something on it, counted two ways, so the figure can be re-run.

    python tools/coverage.py

A street "has a door" if it is the street nearest to at least one placed premises.
A street "has something beside it" if any placed premises is within 25 metres of its centre line;
this counts a corner house for both its streets, so it is the more generous figure.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"


def xy(lat: float, lon: float) -> tuple[float, float]:
    return lon * 111320 * math.cos(math.radians(51.512)), lat * 110540


def dist(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def main() -> int:
    at = {r["id"]: xy(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "junctions.csv"))}
    segs = [(at[s["a"]], at[s["b"]], s["street"]) for s in csv.DictReader(open(PACK / "segments.csv")) if s["street"]]
    names = {s[2] for s in segs}
    doors = [xy(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "positions.csv"), delimiter="|")
             if r["type"] not in ("gateway", "beyond", "square")]      # doors only: not ways out or open places
    nearest = {min((dist(p, a, b), name) for a, b, name in segs)[1] for p in doors}
    beside = {name for a, b, name in segs if any(dist(p, a, b) <= 25 for p in doors)}
    print(f"places on the map: {len(doors)}; named streets: {len(names)}")
    print(f"streets that are the nearest street to at least one door: {len(nearest)}")
    print(f"streets with a door within 25 metres of the centre line: {len(beside)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
