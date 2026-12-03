"""heads2.py OUT.png P1 P2 ...: the left end of each page's running head (printed page number and letter range), four to a row.
Views the page; copies no text."""
import os, subprocess, sys
from PIL import Image, ImageDraw
PDF = "/mnt/user-data/uploads/Dir_LND_1927_V1.pdf"
out, pages = sys.argv[1], [int(x) for x in sys.argv[2:]]
D = "/home/claude/cache/dir1927/heads2"
SW, SH, LAB, COLS = 300, 64, 44, 4
cells = []
for p in pages:
    f = f"{D}/h-{p:04d}.png"
    if not os.path.exists(f):
        subprocess.run(["pdftoppm", "-r", "90", "-gray", "-f", str(p), "-l", str(p), "-x", "20", "-y", "55", "-W", str(SW), "-H", str(SH),
                        "-singlefile", "-png", PDF, f[:-4]], check=True)
    cells.append((p, Image.open(f)))
rows = (len(cells) + COLS - 1) // COLS
im = Image.new("L", (COLS * (SW + LAB), rows * (SH + 2)), 255); d = ImageDraw.Draw(im)
for i, (p, s) in enumerate(cells):
    x, y = (i % COLS) * (SW + LAB), (i // COLS) * (SH + 2)
    d.text((x + 2, y + 24), str(p), fill=0); im.paste(s, (x + LAB, y))
im.save(out); print(im.size)
