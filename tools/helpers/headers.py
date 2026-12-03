"""Render the running head of each street-directory page and tile them into contact sheets.
Usage: headers.py PDF OUT_DIR FIRST LAST   (views pages; does not copy the text layer)"""
import subprocess, sys, os
from PIL import Image, ImageDraw
pdf, out, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
DPI = 120
X, Y, CW, CH = 30, 55, 340, 140
SCALE = 0.6
subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-f", str(first), "-l", str(last), "-x", str(X), "-y", str(Y),
                "-W", str(CW), "-H", str(CH), "-png", pdf, os.path.join(out, "hdr", "h")], check=True)
files = sorted(f for f in os.listdir(os.path.join(out, "hdr")) if f.startswith("h-"))
cw, ch = int(CW * SCALE), int(CH * SCALE)
COLS, ROWS = 6, 18
per = COLS * ROWS
for s in range(0, len(files), per):
    sheet = Image.new("L", (COLS * (cw + 44), ROWS * (ch + 3)), 255)
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files[s:s + per]):
        c, r = i // ROWS, i % ROWS
        im = Image.open(os.path.join(out, "hdr", f)).resize((cw, ch), Image.LANCZOS)
        x0, y0 = c * (cw + 44), r * (ch + 3)
        d.text((x0 + 2, y0 + 30), f[2:6].lstrip("0"), fill=0)
        d.line((x0, y0 + ch + 1, x0 + cw + 44, y0 + ch + 1), fill=200)
        sheet.paste(im, (x0 + 40, y0))
    name = os.path.join(out, "mont", f"sheet_{files[s][2:6]}.png")
    sheet.save(name); print(name, sheet.size)
