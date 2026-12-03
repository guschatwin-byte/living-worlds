"""zoom.py PAGE col,y0,y1[,ncols] [col,y0,y1 ...] -> one stacked image of zoomed regions (250 dpi).
Fractions are of the page height; columns are 1-5. Views the page; copies no text."""
import subprocess, sys, os
from PIL import Image
page = int(sys.argv[1]); DPI = int(os.environ.get("ZDPI", 250))
W, H = int(601.2 / 72 * DPI), int(842.64 / 72 * DPI)
out_dir = "/home/claude/cache/dir1927"
tiles = []
for k, spec in enumerate(sys.argv[2:]):
    parts = spec.split(",")
    c, y0, y1 = int(parts[0]), float(parts[1]), float(parts[2]); n = int(parts[3]) if len(parts) > 3 else 1
    x, cw = int(W * (0.031 + 0.184 * (c - 1))), int(W * 0.212 * n)
    y, ch = int(H * y0), int(H * (y1 - y0))
    base = os.path.join(out_dir, f"zt_{page}_{k}")
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-f", str(page), "-l", str(page), "-x", str(x), "-y", str(y),
                    "-W", str(cw), "-H", str(ch), "-png", "/mnt/user-data/uploads/Dir_LND_1927_V1.pdf", base], check=True)
    f = [p for p in os.listdir(out_dir) if p.startswith(f"zt_{page}_{k}-")][0]
    tiles.append(Image.open(os.path.join(out_dir, f)))
sheet = Image.new("L", (max(t.width for t in tiles), sum(t.height for t in tiles) + 6 * (len(tiles) - 1)), 160)
y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height + 6
name = os.path.join(out_dir, f"zoom_{page}.png"); sheet.save(name); print(name, sheet.size)
