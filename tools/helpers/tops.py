"""tops.py OUT.png P1 P2 ...: the top strip of each low-res page (head and first lines), stacked. Pages must be rendered (lo.sh)."""
import sys
from PIL import Image, ImageDraw
out, pages = sys.argv[1], [int(x) for x in sys.argv[2:]]
strips = []
for p in pages:
    im = Image.open(f"/home/claude/cache/dir1927/lo-{p:04d}.png"); w, h = im.size
    strips.append((p, im.crop((0, int(h * 0.055), w, int(h * 0.20)))))
sheet = Image.new("L", (max(s.width for _, s in strips), sum(s.height for _, s in strips) + 4 * len(strips)), 150)
d = ImageDraw.Draw(sheet); y = 0
for p, s in strips:
    sheet.paste(s, (0, y)); d.text((3, y + 2), str(p), fill=0); y += s.height + 4
sheet.save(out); print(sheet.size)
