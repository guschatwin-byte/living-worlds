"""Build the district's walking network from surveyed street centre-lines.

    python tools/build_streets.py CACHE_DIR

Reads the saved OpenStreetMap tiles and writes junctions.csv and segments.csv
into the pack. This replaces the 53 junctions that were placed from memory.

What is kept: streets, lanes, courts, alleys and steps that carry a name, plus
unnamed paths across open squares where they join named streets together.
What is left out: pavements and crossings drawn as separate lines, cycle
tracks, indoor corridors, tunnels, private ways, and a few streets known to
have been laid out after 1927.

This is a modern survey. Streets that have moved, vanished or appeared since
1927 are not yet reconciled, so everything it produces is graded 'approximate'.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osm  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"

ROADS = {"primary", "secondary", "tertiary", "unclassified", "residential", "living_street",
         "pedestrian", "primary_link", "secondary_link", "tertiary_link"}
NAMED_ONLY = {"service", "footway", "steps", "path"}
NOT_WALKWAYS = {"sidewalk", "crossing", "traffic_island", "link"}
# Laid out after 1927 (general knowledge, listed in the verification queue).
AFTER_1927 = {"Golden Jubilee Bridge", "Golden Jubilee Bridges", "Andrew Borde Street",
              "Christine Schwarzman Square"}
TOLERANCE_M = 2.5       # a bend is dropped if removing it moves the line less than this


def wanted(tags: dict) -> bool:
    kind = tags.get("highway")
    if not kind or tags.get("name") in AFTER_1927:
        return False
    if tags.get("tunnel") == "yes":        # underpasses; archways into courts are kept
        return False
    if tags.get("indoor") == "yes" or tags.get("access") in ("private", "no"):
        return False
    if tags.get("footway") in NOT_WALKWAYS:
        return False
    if kind in ROADS:
        return True
    if kind in NAMED_ONLY:
        return bool(tags.get("name"))
    return False


def joins_named(tags: dict) -> bool:
    """Unnamed paths across squares and gardens, used only to join named streets."""
    return (tags.get("highway") in ("footway", "path", "steps", "pedestrian") and not tags.get("name")
            and tags.get("footway") not in NOT_WALKWAYS and tags.get("indoor") != "yes"
            and tags.get("access") not in ("private", "no") and tags.get("tunnel") != "yes")


def simplify(points: list[tuple[str, float, float]], keep: set[str]) -> list[str]:
    """Drop bends that barely move the line. Points in `keep` always stay."""
    if len(points) <= 2:
        return [p[0] for p in points]
    out = [points[0][0]]
    start = 0
    for i in range(1, len(points)):
        if points[i][0] in keep or i == len(points) - 1:
            out += _douglas_peucker(points[start:i + 1])[1:]
            start = i
    return out


def _douglas_peucker(pts: list[tuple[str, float, float]]) -> list[str]:
    if len(pts) <= 2:
        return [p[0] for p in pts]
    (_, la1, lo1), (_, la2, lo2) = pts[0], pts[-1]
    worst, where = 0.0, 0
    for i in range(1, len(pts) - 1):
        d = _off_line(pts[i][1], pts[i][2], la1, lo1, la2, lo2)
        if d > worst:
            worst, where = d, i
    if worst < TOLERANCE_M:
        return [pts[0][0], pts[-1][0]]
    return _douglas_peucker(pts[:where + 1])[:-1] + _douglas_peucker(pts[where:])


def _off_line(la: float, lo: float, la1: float, lo1: float, la2: float, lo2: float) -> float:
    import math
    kx = 111_320 * math.cos(math.radians(la1))
    x, y = (lo - lo1) * kx, (la - la1) * 111_320
    x2, y2 = (lo2 - lo1) * kx, (la2 - la1) * 111_320
    length2 = x2 * x2 + y2 * y2
    if length2 == 0:
        return math.hypot(x, y)
    t = max(0.0, min(1.0, (x * x2 + y * y2) / length2))
    return math.hypot(x - t * x2, y - t * y2)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    nodes, ways = osm.load(sys.argv[1])

    def clipped(node_ids):
        """Runs of consecutive nodes that fall inside the district box."""
        run = []
        for n in node_ids:
            if n in nodes and osm.inside(nodes[n][0], nodes[n][1]):
                run.append(n)
            else:
                if len(run) > 1:
                    yield run
                run = []
        if len(run) > 1:
            yield run

    named = [(wid, run, tags) for wid, (nds, tags) in sorted(ways.items()) if wanted(tags) for run in clipped(nds)]
    joiners = [(wid, run, tags) for wid, (nds, tags) in sorted(ways.items()) if joins_named(tags) for run in clipped(nds)]

    def components(lines):
        adj = defaultdict(set)
        for _w, run, _t in lines:
            for a, b in zip(run, run[1:]):
                adj[a].add(b)
                adj[b].add(a)
        seen, comps = set(), []
        for start in sorted(adj):
            if start in seen:
                continue
            comp, stack = set(), [start]
            while stack:
                u = stack.pop()
                if u in comp:
                    continue
                comp.add(u)
                stack.extend(adj[u] - comp)
            seen |= comp
            comps.append(comp)
        return sorted(comps, key=len, reverse=True)

    # Named streets first. Unnamed paths are added only where they touch the
    # named network at two or more points, so they join things up without clutter.
    named_nodes = {n for _w, run, _t in named for n in run}
    useful = [j for j in joiners if sum(1 for n in j[1] if n in named_nodes) >= 2]
    lines = named + useful
    comps = components(lines)
    main_comp = comps[0]
    lines = [(w, run, t) for w, run, t in lines if run[0] in main_comp]
    dropped_names = sorted({t.get("name") for w, run, t in named if run[0] not in main_comp and t.get("name")})

    use = defaultdict(int)
    for _w, run, _t in lines:
        for i, n in enumerate(run):
            use[n] += 2 if i in (0, len(run) - 1) else 1
    corners = {n for n, k in use.items() if k >= 2}

    streets_at = defaultdict(set)
    segments, seen_pairs = [], set()
    for _w, run, tags in lines:
        pts = [(n, nodes[n][0], nodes[n][1]) for n in run]
        kept = simplify(pts, corners)
        name = tags.get("name", "")
        for a, b in zip(kept, kept[1:]):
            if a == b or (a, b) in seen_pairs or (b, a) in seen_pairs:
                continue
            seen_pairs.add((a, b))
            segments.append((a, b, name))
            if name:
                streets_at[a].add(name)
                streets_at[b].add(name)
    used = sorted({n for a, b, _ in segments for n in (a, b)}, key=int)

    with open(PACK / "junctions.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "name", "lat", "lon"])
        for n in used:
            names = sorted(streets_at[n])
            label = " / ".join(names[:3]) if names else "open ground"
            w.writerow([f"n{n}", label, f"{nodes[n][0]:.6f}", f"{nodes[n][1]:.6f}"])
    with open(PACK / "segments.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["a", "b", "street"])
        for a, b, name in segments:
            w.writerow([f"n{a}", f"n{b}", name])

    street_names = sorted({s for _a, _b, s in segments if s})
    length = sum(osm.metres(*nodes[a][:2], *nodes[b][:2]) for a, b, _ in segments)
    print(f"points {len(used)}, segments {len(segments)}, named streets {len(street_names)}, "
          f"total length {length / 1000:.1f} km")
    print(f"unnamed joining paths used: {len(useful)} of {len(joiners)}")
    print(f"separate pieces left out: {len(comps) - 1}; named streets lost with them: {dropped_names}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
