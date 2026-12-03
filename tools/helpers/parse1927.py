"""Second reading of pubwiki's 1927 directory pages. Usage: parse1927.py CACHE_DIR [district]
Prints name|address for the district. Licensee names are dropped and never printed."""
import re, sys, os, html, glob
cache = sys.argv[1]; want = (sys.argv[2] if len(sys.argv) > 2 else "WC2").upper()
DIST = re.compile(r'\b((?:E|EC|N|NW|SE|SW|W|WC)\s?\.?\s?\d{1,2})\s*\.?\s*$', re.I)
def entries(path):
    t = open(path, encoding="latin-1").read()
    t = re.sub(r'<(script|style).*?</\1>', ' ', t, flags=re.S | re.I)
    for raw in re.split(r'<br\s*/?>|</p>|<p[^>]*>', t, flags=re.I):
        s = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
        s = re.sub(r'\s+', ' ', s).strip()
        if s.count(',') < 1: continue
        m = DIST.search(s)
        if not m: continue
        yield s, re.sub(r'[\s.]', '', m.group(1)).upper()
def split(s):
    f = [x.strip() for x in s.split(',')]
    name = f[0]
    k = next((i for i in range(1, len(f)) if re.match(r'\d', f[i])), None)
    if k is None: k = 2 if len(f) >= 3 else 1
    return name, ', '.join(f[k:]), k
tot = 0; rows = []; odd = []
for p in sorted(glob.glob(os.path.join(cache, 'London1927*.shtml'))):
    for s, d in entries(p):
        tot += 1
        if d != want: continue
        name, addr, k = split(s)
        rows.append((name, addr, os.path.basename(p)))
        if k != 2: odd.append((name, addr, k, os.path.basename(p)))
print("all entries with a district:", tot, file=sys.stderr)
print(want, "entries:", len(rows), "| unusual field layout:", len(odd), file=sys.stderr)
for o in odd: print("ODD", o, file=sys.stderr)
for r in rows: print('|'.join(r))
