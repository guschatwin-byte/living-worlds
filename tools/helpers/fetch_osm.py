"""Fetch the district from OpenStreetMap in small tiles. Usage: fetch_osm.py CACHE_DIR"""
import subprocess, sys, time, os
cache = sys.argv[1]
W, E, S, N = -0.1360, -0.1110, 51.5062, 51.5186
COLS, ROWS = 4, 2
dx, dy = (E - W) / COLS, (N - S) / ROWS
for r in range(ROWS):
    for c in range(COLS):
        box = f"{W + c*dx:.5f},{S + r*dy:.5f},{W + (c+1)*dx:.5f},{S + (r+1)*dy:.5f}"
        path = os.path.join(cache, f"tile_{r}_{c}.osm")
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            print("have", path); continue
        res = subprocess.run(["curl", "-sS", "-m", "180", "-o", path, "-w", "%{http_code} %{size_download}",
                              f"https://api.openstreetmap.org/api/0.6/map?bbox={box}"], capture_output=True, text=True)
        print(box, res.stdout.strip(), res.stderr.strip()[:100])
        time.sleep(2)
