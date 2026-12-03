"""How many named streets have at least one placed premises nearest to them. Run from the repo root."""
import csv, math
J = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open("packs/wc2_1927/junctions.csv"))}
S = list(csv.DictReader(open("packs/wc2_1927/segments.csv")))
names = {s["street"] for s in S if s.get("street")}
def xy(lat, lon): return (lon * 111320 * math.cos(math.radians(51.512)), lat * 110540)
segs = [(xy(*J[s["a"]]), xy(*J[s["b"]]), s["street"]) for s in S if s.get("street")]
def dist(p, a, b):
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)
have = set(); n = 0
for r in csv.DictReader(open("packs/wc2_1927/positions.csv"), delimiter="|"):
    if r["type"] == "gateway": continue
    n += 1
    p = xy(float(r["lat"]), float(r["lon"]))
    d, name = min((dist(p, a, b), nm) for a, b, nm in segs)
    if d <= 40: have.add(name)
print(f"places on the map: {n}; named streets: {len(names)}; with something on them: {len(have)}")
