"""cols.py OUT.png PAGE:c1-c2[:y0-y1] ...: put column ranges of low-res pages side by side (pages rendered by lo.sh)."""
import sys
from PIL import Image
out, specs = sys.argv[1], sys.argv[2:]
parts = []
for sp in specs:
    bits = sp.split(":"); p = int(bits[0]); c1, c2 = [int(x) for x in bits[1].split("-")]
    y0, y1 = ([float(x) for x in bits[2].split("-")] if len(bits) > 2 else (0.05, 1.0))
    im = Image.open(f"/home/claude/cache/dir1927/lo-{p:04d}.png"); w, h = im.size
    parts.append(im.crop((int(w * (0.02 + 0.184 * (c1 - 1))), int(h * y0), int(w * (0.045 + 0.184 * c2)), int(h * y1))))
H = max(p.height for p in parts)
sheet = Image.new("L", (sum(p.width for p in parts) + 8 * (len(parts) - 1), H), 150); x = 0
for p in parts:
    sheet.paste(p, (x, 0)); x += p.width + 8
sheet.save(out); print(sheet.size)
