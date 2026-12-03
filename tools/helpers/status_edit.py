"""Replace whole lines of docs/STATUS.md chosen by their opening words. Usage: status_edit.py EDITS.py (defines LINES and SPANS)."""
import sys, runpy
from pathlib import Path
ns = runpy.run_path(sys.argv[1])
p = Path("docs/STATUS.md"); text = p.read_text().split("\n")
for start, new in ns.get("LINES", {}).items():
    hits = [i for i, l in enumerate(text) if l.startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    text[hits[0]] = new
s = "\n".join(text)
for old, new in ns.get("SPANS", []):
    assert s.count(old) == 1, (old[:70], s.count(old)); s = s.replace(old, new)
p.write_text(s)
print("ok")
