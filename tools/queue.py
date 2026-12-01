"""Write the verification queue: every fact that is not yet checked against a source.

    python tools/queue.py > docs/verification_queue.md

This is the work list for the next loop. The bar: this file gets shorter until
nothing a visitor to the district would notice is left on it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lw.build import build  # noqa: E402

store, world, eng = build()
out = ["# Verification queue", "",
       "Generated from the world database by `tools/queue.py`. Do not edit by hand.", ""]
grades = store.grade_counts("node")
prem = [p for p in world.premises.values()]
by = {}
for p in prem:
    by.setdefault(p.grade, []).append(p)
total = len(prem)
out += [f"Premises: {total}. Documented {len(by.get('documented', []))}, not yet checked "
        f"{len(by.get('unverified', []))}, placeholder {len(by.get('synthetic', []))}.", ""]
consts = store.db.execute("SELECT key, value, grade, note FROM const ORDER BY key").fetchall()
cg = {}
for r in consts:
    cg.setdefault(r["grade"], []).append(r)
out += [f"Rule constants: {len(consts)}. Documented {len(cg.get('documented', []))}, not yet checked "
        f"{len(cg.get('unverified', []))}, stand-in {len(cg.get('synthetic', []))}.", ""]

out += ["## Premises to check: did it exist at this address in January 1927?", ""]
for p in sorted(by.get("unverified", []), key=lambda p: (p.type, p.name)):
    out.append(f"- [ ] {p.name} ({p.type.replace('_', ' ')}), {p.address or 'address unknown'}")
out += ["", "## Placeholders to replace with real premises from the street directory", ""]
for p in sorted(by.get("synthetic", []), key=lambda p: (p.type, p.name)):
    if p.type != "gateway":
        out.append(f"- [ ] {p.name} ({p.type.replace('_', ' ')})")
out += ["", "## Prices, wages and chances to check", ""]
for r in cg.get("unverified", []):
    if r["key"].startswith(("price.", "wage.", "chance.", "pop.", "casual.")):
        out.append(f"- [ ] `{r['key']}` = {r['value']}" + (f"  ({r['note']})" if r["note"] else ""))
out += ["", "## Opening hours and working shifts to check", ""]
for r in cg.get("unverified", []):
    if r["key"].startswith(("hours.", "shift.")):
        out.append(f"- [ ] `{r['key']}`" + (f"  ({r['note']})" if r["note"] else ""))
out += ["", "## Job and premises templates to replace with sourced figures", ""]
for r in cg.get("unverified", []):
    if r["key"].startswith(("job.", "type.")):
        out.append(f"- [ ] `{r['key']}`" + (f"  ({r['note']})" if r["note"] else ""))
out += ["", "## Stand-ins to retire once the real thing is modelled", ""]
for r in cg.get("synthetic", []):
    out.append(f"- [ ] `{r['key']}`" + (f"  ({r['note']})" if r["note"] else ""))
out += ["", "## The 1927 pub list after the audit of 1 December 2026", "",
        "- [x] Letter D and letter P page tails read in full. Five pubs added.",
        "- [x] A second, independent reading agrees with the pack on all 113 pubs (`python tools/audit_pubs.py`).",
        "- [ ] The source is a transcription, not the printed directory, and it has slips of its own: three "
        "entries had lost their district number and four had spelling mistakes. Check the list against a scan "
        "of the printed 1927 directory once one is bought.",
        "- [ ] Not in the transcription under these names: the Coal Hole (Strand), the Devereux (Devereux Court), "
        "the Ship & Shovell (Craven Passage) and the Round House (Garrick Street). From general knowledge "
        "they stood in 1927, perhaps under other names or another trade heading. Look for them in the printed directory.",
        "- [ ] Street positions: every pub is pinned to its nearest junction by hand; replace with positions "
        "from a period map."]
print("\n".join(out))
