"""Place a door from what the 1927 street directory prints: its side of the street and the
cross streets either side of it.

The directory lists each side of a street in order and marks every turning ("here is Bedford
street"). A numbered door therefore lies between two known corners. This module finds those
corners on the surveyed street lines and puts the door between them in proportion to its place
in the printed run of numbers, then steps it a few metres to its own side of the road.

Used by tools/place_premises.py. Reads packs/wc2_1927/street_directory_1927.yaml.
"""
from __future__ import annotations

import heapq
import math
import re
from collections import defaultdict

SIDE_OFFSET_M = 9          # from the centre-line to the building line
ANCHOR_SLOTS = 4           # an unnumbered building counts as this many house numbers of frontage
NAMESAKE_GAP_M = 250       # points of one street name further than this from the rest are another street of that name
BRIDGE_M = 60              # a break this short between two pieces of one street is joined by a straight line
CORNER_REACH_M = 35        # a cross street must come this close to the street to count as meeting it
COMPASS = {"north": (0.0, 1.0), "south": (0.0, -1.0), "east": (1.0, 0.0), "west": (-1.0, 0.0)}
KIND_OF = {"pub": {"pub"}, "hotel": {"hotel"}, "theatre": {"theatre", "cinema"}, "tube_station": {"tube_station"},
           "station": {"station"}, "corner_house": {"corner_house"}, "restaurant": {"restaurant"},
           "church": {"church"}, "court": {"court"}, "broadcaster": {"broadcaster"}, "dwelling": {"dwelling"},
           "office": {"office", "offices", "college", "press"}, "press": {"press"}, "police_station": {"police"},
           "market": {"market"}, "museum": {"museum"}, "hospital": {"hospital", "institution"}, "shop": {"shop"},
           "lodging_house": {"lodging_house"}}


# Kinds whose entry may be printed under a different street from the one the pack gives them
# (the Savoy Hotel under Savoy court, a theatre under the street its doors open on).
ANYWHERE = {"hotel", "theatre", "station", "tube_station", "broadcaster", "church", "court"}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower().replace("&", "and"))


def _xy(lat, lon, lat0):
    return (lon * 111_320 * math.cos(math.radians(lat0)), lat * 111_320)


def court_mouths(pack) -> dict:
    """Courts today's map names but the street network leaves out (tools/court_mouths.py): name -> points."""
    import csv
    out = defaultdict(list)
    path = pack / "court_mouths.csv"
    if path.exists():
        for r in csv.DictReader(open(path), delimiter="|"):
            out[norm(r["name"])].append((float(r["lat"]), float(r["lon"])))
    return out


class Directory:
    def __init__(self, records, junction, segments, renames, tokens, mouths=None):
        self.records = records
        self.j = junction
        self.tokens = tokens
        self.renames = renames                      # normalised old name -> list of normalised modern names
        self.lat0 = sum(p[0] for p in junction.values()) / len(junction)
        self.street_nodes = defaultdict(set)
        self.street_adj = defaultdict(lambda: defaultdict(set))
        self.adj = defaultdict(set)
        self.on_street = defaultdict(set)           # (a, b) -> the street names that segment carries
        for a, b, name in segments:
            self.adj[a].add(b)
            self.adj[b].add(a)
            if name:
                k = norm(name)
                self.on_street[(a, b)].add(k)
                self.on_street[(b, a)].add(k)
                self.street_nodes[k] |= {a, b}
                self.street_adj[k][a].add(b)
                self.street_adj[k][b].add(a)
        self.mouths = mouths or {}                  # normalised name -> points of a court the network leaves out
        self._paths = {}

    # ---- geometry -------------------------------------------------------------
    def _m(self, a, b):
        (x1, y1), (x2, y2) = _xy(*self.j[a], self.lat0), _xy(*self.j[b], self.lat0)
        return math.hypot(x2 - x1, y2 - y1)

    def modern(self, name: str) -> list[str]:
        k = norm(name)
        return [m for m in self.renames.get(k, [k]) if m in self.street_nodes]

    def _shortest(self, adj, a, b, prefer=None):
        """Shortest way from a to b. With `prefer`, any stretch off that street costs four times its length,
        so a gap in the street is bridged without wandering off along a parallel one."""
        dist, prev, heap = {a: 0.0}, {}, [(0.0, a)]
        while heap:
            d, u = heapq.heappop(heap)
            if u == b:
                break
            if d > dist.get(u, math.inf):
                continue
            for v in adj[u]:
                nd = d + self._m(u, v) * (1 if prefer is None or prefer in self.on_street[(u, v)] else 4)
                if nd < dist.get(v, math.inf):
                    dist[v], prev[v] = nd, u
                    heapq.heappush(heap, (nd, v))
        if b not in dist:
            return None
        path = [b]
        while path[-1] != a:
            path.append(prev[path[-1]])
        return path[::-1]

    def _bridged(self, k):
        """The street's own segments, with any short break between two pieces of it joined by a straight line.
        Today's map sometimes leaves a few metres of a street out of the network (a paved-over stretch of Museum
        Street); without this the line went round the block to get past it."""
        adj = defaultdict(set)
        for u, vs in self.street_adj[k].items():
            adj[u] |= vs
        seen, pieces = set(), []
        for start in sorted(adj):
            if start in seen:
                continue
            piece, stack = set(), [start]
            while stack:
                u = stack.pop()
                if u not in piece:
                    piece.add(u)
                    stack.extend(adj[u] - piece)
            seen |= piece
            pieces.append(piece)
        for i, p in enumerate(pieces):
            for q in pieces[i + 1:]:
                d, u, v = min((self._m(u, v), u, v) for u in p for v in q)
                if d <= BRIDGE_M:
                    adj[u].add(v)
                    adj[v].add(u)
        return adj

    def _this_street(self, k, rec):
        """The points of the street the record means, where today's map has two streets of one name.

        King Street, Covent Garden, and King Street, St James's, are both 'King Street' on the map. Points of one
        name that lie more than NAMESAKE_GAP_M from the rest are another street; the one kept is the one nearest
        the cross streets the record names as its ends, or failing that the one with most points."""
        left = set(self.street_nodes[k])
        groups = []
        while left:
            group, stack = set(), [left.pop()]
            while stack:
                u = stack.pop()
                group.add(u)
                near = {v for v in left if self._m(u, v) <= NAMESAKE_GAP_M}
                left -= near
                stack.extend(near)
            groups.append(group)
        if len(groups) == 1:
            return groups[0]
        ends = [n for name in (rec.get("from"), rec.get("to"), rec.get("begins_at"), rec.get("ends_at")) if name
                for kk in self.modern(name) if kk != k for n in self.street_nodes[kk]]
        if ends:
            return min(groups, key=lambda g: min(self._m(u, v) for u in g for v in ends))
        return max(groups, key=len)

    def off_line(self, street, lat, lon):
        """How far a point is from the line of a street that has been read, in metres; None if the street has no line."""
        rec = self._record(street) if street else None
        got = self.path(rec) if rec and rec.get("placing") is not False else None
        if not got:
            return None
        return self._project(got[0], got[1], *_xy(lat, lon, self.lat0))[0]

    def path(self, rec):
        """The street as one line of points, running from its printed 'from' end to its 'to' end."""
        key = rec["street"]
        if key in self._paths:
            return self._paths[key]
        result = None
        names = self.modern(rec["street"])
        if names:
            k = names[0]
            nodes = sorted(self._this_street(k, rec))
            a, b = max(((p, q) for p in nodes for q in nodes), key=lambda pq: self._m(*pq))
            line = (self._shortest(self.street_adj[k], a, b) or self._shortest(self._bridged(k), a, b)
                    or self._shortest(self.adj, a, b, prefer=k))
            if line:
                def gap(node, other):
                    ks = self.modern(other) if other else []
                    pts = [n for kk in ks for n in self.street_nodes[kk]]
                    return min((self._m(node, n) for n in pts), default=None)
                # 'away_from' only says which way the line runs, for a street whose printed ends are both off the
                # map or inside a longer modern street (1927's Brewer street ran west, away from Wardour street).
                for end_name, want_first in ((rec.get("from"), True), (rec.get("to"), False), (rec.get("away_from"), True)):
                    ga, gb = gap(line[0], end_name), gap(line[-1], end_name)
                    if ga is not None and gb is not None and abs(ga - gb) > 20:
                        if (ga < gb) != want_first:
                            line = line[::-1]
                        break
                pts = [_xy(*self.j[n], self.lat0) for n in line]
                pts, cum = self._measure(pts)
                # A 1927 street that is only part of today's (Great St Andrew street is the northern arm of
                # Monmouth Street): cut the line at the cross streets where it began and ended.
                s0, s1 = 0.0, cum[-1]
                if rec.get("begins_at"):
                    c = self._corners(pts, cum, rec["begins_at"])
                    s0 = c[0] if c else s0
                if rec.get("ends_at"):
                    c = self._corners(pts, cum, rec["ends_at"])
                    s1 = c[-1] if c else s1
                if (s0, s1) != (0.0, cum[-1]) and s1 > s0:
                    pts, cum = self._measure(self._cut(pts, cum, s0, s1))
                result = (pts, cum)
        self._paths[key] = result
        return result

    @staticmethod
    def _measure(pts):
        cum = [0.0]
        for p, q in zip(pts, pts[1:]):
            cum.append(cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        return pts, cum

    @staticmethod
    def _cut(pts, cum, s0, s1):
        def at(s):
            i = max(0, min(len(pts) - 2, next((k for k in range(len(cum) - 1) if cum[k + 1] >= s), len(pts) - 2)))
            t = (s - cum[i]) / ((cum[i + 1] - cum[i]) or 1.0)
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)
        return [at(s0)] + [p for p, c in zip(pts, cum) if s0 < c < s1] + [at(s1)]

    def _project(self, pts, cum, x, y):
        best = (math.inf, 0.0)
        for i in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            dx, dy = x2 - x1, y2 - y1
            l2 = dx * dx + dy * dy
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / l2))
            d = math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))
            if d < best[0]:
                best = (d, cum[i] + t * math.sqrt(l2))
        return best

    def _corners(self, pts, cum, marker: str) -> list[float]:
        """Where a cross street meets the street, as distances along it (there may be more than one)."""
        found = []
        for k in self.modern(marker):
            for n in self.street_nodes[k]:
                d, s = self._project(pts, cum, *_xy(*self.j[n], self.lat0))
                if d <= CORNER_REACH_M:
                    found.append(s)
        key = norm(marker)
        for k in self.renames.get(key, [key]):          # a court the network leaves out, known only as points
            for la, lo in self.mouths.get(k, ()):
                d, s = self._project(pts, cum, *_xy(la, lo, self.lat0))
                if d <= CORNER_REACH_M:
                    found.append(s)
        found.sort()
        merged = []
        for s in found:
            if not merged or s - merged[-1][-1] > 60:
                merged.append([s])
            else:
                merged[-1].append(s)
        return [sum(g) / len(g) for g in merged]

    def _point(self, pts, cum, s, side):
        s = max(0.0, min(cum[-1], s))
        i = max(0, min(len(pts) - 2, next((k for k in range(len(cum) - 1) if cum[k + 1] >= s), len(pts) - 2)))
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        seg = cum[i + 1] - cum[i] or 1.0
        t = (s - cum[i]) / seg
        x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        if side in COMPASS:
            nx, ny = -(y2 - y1) / seg, (x2 - x1) / seg
            cx, cy = COMPASS[side]
            if nx * cx + ny * cy < 0:
                nx, ny = -nx, -ny
            x, y = x + nx * SIDE_OFFSET_M, y + ny * SIDE_OFFSET_M
        return y / 111_320, x / (111_320 * math.cos(math.radians(self.lat0)))

    # ---- reading the printed runs ---------------------------------------------
    @staticmethod
    def _num(text):
        m = re.match(r"\s*(\d+)", str(text))
        return int(m.group(1)) if m else None

    def _side_layout(self, rec, side):
        """Each item of the side with its distance along the street where known (cross streets and ends)."""
        got = self.path(rec)
        if not got:
            return None
        pts, cum = got
        start = side.get("starts_at", "from")
        if start == "unknown":
            # Work the direction out from the first two cross streets that can be found, if there are two.
            seen = [c[0] for c in (self._corners(pts, cum, r[1:]) for r in side["runs"] if r.startswith(">")) if len(c) == 1]
            if len(seen) < 2 or seen[0] == seen[1]:
                return None
            start = "from" if seen[0] < seen[1] else "to"
        forward = start == "from"
        items, last = [], (0.0 if forward else cum[-1])
        for raw in side["runs"]:
            if raw.startswith(">"):
                options = self._corners(pts, cum, raw[1:])
                ahead = [s for s in options if (s >= last - 25 if forward else s <= last + 25)]
                s = (min(ahead) if forward else max(ahead)) if ahead else None
                if s is not None:
                    last = s
                items.append(("corner", raw[1:], s))
            elif raw.startswith("@"):
                items.append(("anchor", raw[1:], ANCHOR_SLOTS))
            else:
                a, _, b = raw.partition("-")
                lo, hi = self._num(a), self._num(b or a)
                items.append(("run", (lo, hi), abs(hi - lo) + 1))
        return pts, cum, forward, items

    def _between(self, rec, side, pick):
        """Place whatever `pick` selects. pick(kind, value) -> None, or how far through the item it is (0..1)."""
        lay = self._side_layout(rec, side)
        if not lay:
            return None
        pts, cum, forward, items = lay
        hit = next(((i, f) for i, (kind, value, _w) in enumerate(items)
                    if kind != "corner" and (f := pick(kind, value)) is not None), None)
        if hit is None:
            return None
        i, f = hit
        lo = next((k for k in range(i - 1, -1, -1) if items[k][0] == "corner" and items[k][2] is not None), None)
        hi = next((k for k in range(i + 1, len(items)) if items[k][0] == "corner" and items[k][2] is not None), None)
        # A street that runs on past the map's edge to its printed end: the record may say how far ('runs_on_to' or
        # 'runs_on_from', metres measured on today's map). The last stretch is then laid out to that end, and a door
        # that falls past the edge is left out.
        runs_on = rec.get("runs_on_to" if forward else "runs_on_from") if hi is None else None
        if not side.get("complete", True) and hi is None and not runs_on:
            return None                       # the far end of this side has not been read yet
        s_lo = items[lo][2] if lo is not None else (0.0 if forward else cum[-1])
        s_hi = items[hi][2] if hi is not None else (cum[-1] if forward else 0.0)
        if runs_on:
            s_hi = s_hi + runs_on if forward else s_hi - runs_on
        block = [k for k in range((lo if lo is not None else -1) + 1, hi if hi is not None else len(items))
                 if items[k][0] != "corner"]
        total = sum(items[k][2] for k in block)
        before = sum(items[k][2] for k in block if k < i) + f * items[i][2]
        s = s_lo + (s_hi - s_lo) * (before / total if total else 0.5)
        if runs_on and not 0.0 <= s <= cum[-1]:
            return None                       # past the map's edge
        lat, lon = self._point(pts, cum, s, side.get("side"))
        ends = (items[lo][1] if lo is not None else "the street's end",
                items[hi][1] if hi is not None else "the street's end" + (f", {runs_on} m past the map's edge" if runs_on else ""))
        where = f"{side['side']} side, " if side.get("side") in COMPASS else ""
        rough = "; no cross street is printed on this side, so this is rough" if lo is None and hi is None and cum[-1] > 100 else ""
        if not rough and total and abs(s_hi - s_lo) / total > 30:
            # Chancery lane's west side has five numbers in the 280 metres that Lincoln's Inn fronts: spreading them
            # evenly puts no. 76 a hundred metres from its door.
            rough = "; few numbers are printed over this long stretch, so this is rough"
        return lat, lon, f"1927 directory p.{rec['printed_page']}: {where}between {ends[0]} and {ends[1]}{rough}"

    def _by_number(self, rec, number, only_side=None):
        for side in rec.get("sides", []):
            if only_side and side.get("side") != only_side:
                continue
            if side.get("parity") and (number % 2 == 0) != (side["parity"] == "even"):
                continue
            def pick(kind, value, n=number):
                if kind != "run":
                    return None
                lo, hi = value
                if not min(lo, hi) <= n <= max(lo, hi):
                    return None
                return 0.5 if lo == hi else (abs(n - lo) + 0.5) / (abs(hi - lo) + 1)
            got = self._between(rec, side, pick)
            if got:
                return got
        style = rec.get("numbering", {})
        if style.get("style") == "consecutive" and self.path(rec):
            # No sides printed: numbers run up one side from the 'from' end and back down the other.
            pts, cum = self.path(rec)
            half = style["highest"] / 2
            f = number / half if number <= half else (style["highest"] - number) / half
            lat, lon = self._point(pts, cum, cum[-1] * max(0.0, min(1.0, f)), None)
            return lat, lon, (f"1927 directory p.{rec['printed_page']}: no. {number} of {style['highest']}, "
                              "taking the numbers to run up one side and back down the other")
        return None

    def _record(self, street):
        k = norm(street)
        return next((r for r in self.records if norm(r["street"]) == k), None)

    # ---- the public question --------------------------------------------------
    def locate(self, ptype, name, number, street):
        """(lat, lon, evidence) for a premises, or None if the directory read so far cannot place it."""
        rec = self._record(street) if street else None
        if rec and rec.get("placing") is False:
            rec = None
        if rec and number is not None:
            got = self._by_number(rec, number)
            if got:
                return got
        want, kinds = self.tokens(name), KIND_OF.get(ptype)
        if kinds is None:
            return None                      # stalls, lodgings and ways out are never matched by name
        for rec in self.records:
            if rec.get("placing") is False:
                continue                     # a square or market: read for who was there, not for where a door stood
            if ptype not in ANYWHERE and (not street or norm(rec["street"]) != norm(street)):
                continue                     # names repeat: most premises are matched by name only on their own street
            for e in rec.get("premises", []):
                if not e.get("name") or e["kind"] not in kinds:
                    continue
                have = self.tokens(e.get("pack_name") or e["name"])   # pack_name: what the pack calls this entry
                same = have == want or (len(have & want) >= 2 and (have <= want or want <= have))
                if not same:
                    continue
                side_name = e.get("side")
                if "number" in e:
                    nums = [int(x) for x in re.findall(r"\d+", str(e["number"]))]
                    return self._by_number(rec, round((min(nums) + max(nums)) / 2), side_name)
                ref = e.get("after") or e.get("before")
                for side in rec.get("sides", []):
                    if side_name and side.get("side") != side_name:
                        continue
                    if ref is None or ref.startswith(">"):
                        # an unnumbered building printed in the run, or one tied to a cross street
                        def pick(kind, value, e=e):
                            return 0.5 if kind == "anchor" and self.tokens(value) == self.tokens(e["name"]) else None
                        got = self._between(rec, side, pick)
                    else:
                        n = self._num(ref)
                        def pick(kind, value, n=n, after="after" in e):
                            if kind != "run" or not min(value) <= n <= max(value):
                                return None
                            lo, hi = value
                            step = 1.0 if after else 0.0
                            return min(1.0, (abs(n - lo) + step) / (abs(hi - lo) + 1))
                        got = self._between(rec, side, pick)
                    if got:
                        return got
                if not rec.get("sides") and self.path(rec):
                    pts, cum = self.path(rec)
                    lat, lon = self._point(pts, cum, cum[-1] / 2, None)
                    return lat, lon, (f"1927 directory p.{rec['printed_page']}: listed under {rec['street']}, "
                                      "no number printed; placed at the middle of that street")
        return None
