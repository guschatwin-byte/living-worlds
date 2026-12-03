"""heads.py OUT.png P1 P2 ...: stack the running heads of PDF pages (the top strip only) to find which page a street is on."""
import os, subprocess, sys
from PIL import Image, ImageDraw
PDF = "/mnt/user-data/uploads/Dir_LND_1927_V1.pdf"
out, pages = sys.argv[1], [int(x) for x in sys.argv[2:]]
D = "/home/claude/cache/dir1927/heads"
strips = []
for p in pages:
    f = f"{D}/h-{p:04d}.png"
    if not os.path.exists(f):
        subprocess.run(["pdftoppm", "-r", "80", "-gray", "-f", str(p), "-l", str(p), "-x", "0", "-y", "70", "-W", "668", "-H", "40",
                        "-singlefile", "-png", PDF, f[:-4]], check=True)
    strips.append((p, Image.open(f)))
W = max(s.width for _, s in strips) + 60
im = Image.new("L", (W, sum(s.height for _, s in strips) + 2 * len(strips)), 255)
d = ImageDraw.Draw(im); y = 0
for p, s in strips:
    d.text((2, y + 10), str(p), fill=0); im.paste(s, (60, y)); y += s.height + 2
im.save(out); print(im.size)
