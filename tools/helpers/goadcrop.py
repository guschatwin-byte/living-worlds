"""Cut a piece out of a Goad sheet picture and enlarge it for reading by eye.
usage: python3 -I goadcrop.py SHEET.jpg x0,y0,x1,y1 OUT.png [scale]"""
import sys
from PIL import Image
src, box, out = sys.argv[1], [int(v) for v in sys.argv[2].split(",")], sys.argv[3]
scale = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
im = Image.open(src).convert("RGB").crop(box)
im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
im.save(out)
print(out, im.size)
