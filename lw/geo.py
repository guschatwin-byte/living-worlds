"""Streets, distances and walking.

Junctions are points; street segments join them. Every premises has a
door at a junction. Walking time between two places is the shortest
route along the streets at an ordinary walking pace.
"""
from __future__ import annotations

import heapq
import math


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distance in metres between two points on the Earth."""
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


class StreetMap:
    def __init__(self, junctions: dict[str, tuple[float, float]],
                 segments: list[tuple[str, str, str]]):
        """junctions: id -> (lat, lon). segments: (junction a, junction b, street name)."""
        self.junctions = dict(junctions)
        self.segments = list(segments)
        self.adj: dict[str, list[tuple[str, float]]] = {j: [] for j in junctions}
        for a, b, _name in segments:
            d = haversine_m(*junctions[a], *junctions[b])
            self.adj[a].append((b, d))
            self.adj[b].append((a, d))
        self._dist: dict[str, dict[str, float]] = {}
        self._prev: dict[str, dict[str, str | None]] = {}

    def _dijkstra(self, start: str) -> None:
        dist = {start: 0.0}
        prev: dict[str, str | None] = {start: None}
        heap = [(0.0, start)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist.get(u, math.inf):
                continue
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist.get(v, math.inf) - 1e-9:
                    dist[v], prev[v] = nd, u
                    heapq.heappush(heap, (nd, v))
        self._dist[start], self._prev[start] = dist, prev

    def distance_m(self, a: str, b: str) -> float:
        if a not in self._dist:
            self._dijkstra(a)
        return self._dist[a].get(b, math.inf)

    def route(self, a: str, b: str) -> list[str]:
        """Junctions passed on the shortest walk from a to b, both included."""
        if a not in self._dist:
            self._dijkstra(a)
        if b not in self._dist[a]:
            raise ValueError(f"no street route from {a} to {b}")
        path, cur = [], b
        while cur is not None:
            path.append(cur)
            cur = self._prev[a][cur]
        return path[::-1]

    def is_connected(self) -> bool:
        if not self.junctions:
            return True
        start = next(iter(self.junctions))
        self._dijkstra(start)
        return len(self._dist[start]) == len(self.junctions)

    def point_on_route(self, path: list[str], fraction: float) -> tuple[float, float]:
        """Where someone is after walking a fraction (0..1) of a route."""
        if len(path) == 1:
            return self.junctions[path[0]]
        lengths = [haversine_m(*self.junctions[path[i]], *self.junctions[path[i + 1]])
                   for i in range(len(path) - 1)]
        total = sum(lengths) or 1.0
        target = max(0.0, min(1.0, fraction)) * total
        for i, seg in enumerate(lengths):
            if target <= seg or i == len(lengths) - 1:
                f = 0.0 if seg == 0 else min(1.0, target / seg)
                (la1, lo1), (la2, lo2) = self.junctions[path[i]], self.junctions[path[i + 1]]
                return la1 + (la2 - la1) * f, lo1 + (lo2 - lo1) * f
            target -= seg
        return self.junctions[path[-1]]
