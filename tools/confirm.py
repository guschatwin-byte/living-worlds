"""Check the pack against what has been read from the printed 1927 street directory.

For every pub and every other real premises in the pack, look for its entry among the streets read
so far (packs/wc2_1927/street_directory_1927.yaml). Write what was found to
packs/wc2_1927/seen_in_print.csv, and raise a premises from 'unverified' to 'documented' in
premises.yaml when its name was read on the page at high zoom.

    python tools/confirm.py            # report, write seen_in_print.csv, update premises.yaml
    python tools/confirm.py --report   # report only

Nothing is raised on a low-zoom reading: those found slips, so they wait for the second reading.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from directory import ANYWHERE, KIND_OF, norm  # noqa: E402
from place_premises import parse_address, tokens  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"
SHORT = {"fdk": "frederick", "mry": "mary", "elizh": "elizabeth", "jn": "john", "jno": "john", "hy": "henry", "wm": "william", "jas": "james", "thos": "thomas",
         "chas": "charles", "geo": "george", "fredk": "frederick", "alfd": "alfred", "rd": "richard",
         "robt": "robert", "edwd": "edward", "saml": "samuel", "benj": "benjamin", "danl": "daniel",
         "bros": "brothers", "arth": "arthur", "herbt": "herbert", "walt": "walter", "alex": "alexander", "albt": "albert"}
NOISE = {"mrs", "miss", "mr", "ltd", "limited", "co", "and", "the"}


def people(text: str) -> list[str]:
    words = re.sub(r"[^a-z ]+", " ", text.lower().replace("&", " and ")).split()
    return [SHORT.get(w, w) for w in words if w not in NOISE]


def licensee_agrees(listed: str, printed: str) -> str:
    a, b = people(listed), people(printed)
    if not a or not b:
        return ""
    if a == b:
        return "yes"
    full = lambda ws: [w for w in ws if len(w) > 1]            # initials say little either way
    if set(full(a)) <= set(b) or set(full(b)) <= set(a):
        return "yes, one gives more of the name"
    if a[-1] == b[-1] or set(full(a)) & set(full(b)):
        return "partly"
    return "no"


def numbers(text) -> set[int]:
    got = [int(x) for x in re.findall(r"\d+", str(text))]
    if " to " in str(text) and len(got) == 2 and 0 < got[1] - got[0] <= 40:
        return set(range(got[0], got[1] + 1))
    return set(got)


def reading(entry) -> str:
    return "high zoom" if "zoomed" in str(entry.get("checked", "")) else "low zoom"


def main() -> int:
    records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
    by_street = {norm(r["street"]): r for r in records}
    renames = {norm(r["new"]): norm(r["old"]) for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
    rows = []

    def record_for(street, direct_only=False):
        # The record of that name, or, for an address given under today's name (Chandos Place), the record of
        # the 1927 street it was. The second is only good for finding an entry: High Holborn is not Broad street,
        # though Broad street is part of High Holborn today, so it never shows that a street "has been read".
        k = norm(street)
        return by_street.get(k) or (None if direct_only else by_street.get(renames.get(k, "")))

    # ---- pubs: the sign, the number and the licensee
    every = list(csv.DictReader(open(PACK / "pubs_1927.csv"), delimiter="|"))
    pubs = [dict(r) for r in every if not r.get("same_house_as")]
    for r in every:                                  # a second listing of the same house is one more address to look under
        if r.get("same_house_as"):
            for p in pubs:
                if p["name"] == r["name"] and p["address"] == r["same_house_as"]:
                    p["look_under"] = p.get("look_under", p["address"]) + " & " + r["address"]
    on_read_streets = 0
    for p in pubs:
        found = None
        for part in re.split(r"WC\s?2\s*&", p.get("look_under", p["address"])):          # a house on a corner has two addresses
            number, street = parse_address(part.strip())
            rec = record_for(street)
            if not rec:
                continue
            on_read_streets += found is None
            want = tokens(p["name"])
            for e in rec.get("premises", []):
                if e.get("kind") != "pub" and not e.get("pack_name"):
                    continue
                have = tokens(e.get("pack_name") or e.get("name", ""))
                same_number = number is not None and number in numbers(e.get("number", ""))
                loose = bool(have & want) and (have <= want or want <= have)
                same_sign = have == want or (loose and same_number)      # "Crown" is not "Rose & Crown" down the road
                if e.get("kind") != "pub" and not same_number:
                    continue                 # Holborn station is not the Holborn tavern: another kind of place needs the number too
                if same_sign and e.get("kind") != "pub":
                    found = (rec, e, f"number agrees; the street section prints it as {e.get('name')}, not under its sign")
                elif same_sign and (same_number or number is None):
                    found = (rec, e, "sign and number agree" if same_number else "sign agrees; no number in the pack")
                elif same_sign and found is None:
                    found = (rec, e, f"sign agrees, number differs: the page prints {e.get('number', 'no number')}")
                elif same_number and found is None:
                    found = (rec, e, f"number agrees, sign differs: the page prints {e.get('name')}")
            if found and found[2].startswith("sign and number"):
                break
        if found:
            rec, e, how = found
            rows.append({"type": "pub", "name": p["name"], "address": p["address"], "printed_page": rec["printed_page"],
                         "printed_under": rec["street"], "printed_as": e.get("name", ""), "found": how,
                         "reading": reading(e), "licensee_listed": p["licensee"], "occupier_printed": e.get("occupier", ""),
                         "licensee_agrees": licensee_agrees(p["licensee"], e.get("occupier", ""))})
        elif any(record_for(parse_address(part.strip())[1], True) and record_for(parse_address(part.strip())[1], True).get("sides")
                 and all(s.get("complete", True) for s in record_for(parse_address(part.strip())[1], True)["sides"])
                 for part in re.split(r"WC\s?2\s*&", p.get("look_under", p["address"]))):
            rows.append({"type": "pub", "name": p["name"], "address": p["address"], "printed_page": "", "printed_under": "",
                         "printed_as": "", "found": "NOT RECORDED from its street, though the street has been read",
                         "reading": "", "licensee_listed": p["licensee"], "occupier_printed": "", "licensee_agrees": ""})

    # ---- public houses on the page that the pack does not have
    matched = {(r["printed_under"], r["printed_as"]) for r in rows if r["printed_page"]}
    for p in pubs:                                   # a corner house is printed under both its streets
        for part in re.split(r"WC\s?2\s*&", p.get("look_under", p["address"])):
            number, street = parse_address(part.strip())
            rec = record_for(street)
            for e in (rec or {}).get("premises", []):
                if e.get("kind") == "pub" and number in numbers(e.get("number", "")) and tokens(e.get("name", "")) & tokens(p["name"]):
                    matched.add((rec["street"], e.get("name", "")))
    strangers = [(rec, e) for rec in records for e in rec.get("premises", [])
                 if e.get("kind") == "pub" and (rec["street"], e.get("name", "")) not in matched]
    # A house the page shows to stand past the map's edge is left out of the pack on purpose.
    beyond = set()
    if (PACK / "pubs_beyond_the_map.csv").exists():
        for r in csv.DictReader(open(PACK / "pubs_beyond_the_map.csv"), delimiter="|"):
            n, street = parse_address(r["address"])
            beyond.add((norm(r["name"]), n, norm(street)))
    def is_beyond(rec, e):
        return any((norm(e.get("name", "")), n, norm(rec["street"])) in beyond for n in numbers(e.get("number", "")))
    outside = [(rec, e) for rec, e in strangers if is_beyond(rec, e)]
    strangers = [(rec, e) for rec, e in strangers if not is_beyond(rec, e)]

    # ---- other premises: is the name on the page?
    premises = [r for r in yaml.safe_load((PACK / "premises.yaml").read_text()) if r[4] not in ("placeholder",) and r[1] not in ("gateway", "beyond", "square")]
    raise_these = []
    for row in premises:
        name, ptype, address, grade, source = row[:5]
        kinds = KIND_OF.get(ptype) or {ptype}
        _n, street = parse_address(address)
        want = tokens(name)
        hits = []
        for rec in records:
            own = norm(rec["street"]) in (norm(street), renames.get(norm(street)))
            if ptype not in ANYWHERE and not own:
                continue
            # Under another street a namesake of a looser kind is not the same place: the Gaiety cinematograph theatre
            # in Tottenham court road is not the Gaiety Theatre in the Strand. There the kind must be the pack's own.
            e = next((e for e in rec.get("premises", []) if e.get("kind") in (kinds if own or e.get("pack_name") else {ptype})
                      and e.get("name") and (
                (have := tokens(e.get("pack_name") or e["name"])) == want
                or (len(have & want) >= 2 and (have <= want or want <= have)))), None)
            if e:
                hits.append((rec, e))
        # A name can be printed under two streets (the Grand Hotel under Strand and under Northumberland avenue):
        # the reading made at high zoom is the one that counts.
        hits.sort(key=lambda h: reading(h[1]) != "high zoom")
        for rec, e in hits[:1]:
            if e:
                rows.append({"type": ptype, "name": name, "address": address, "printed_page": rec["printed_page"],
                             "printed_under": rec["street"], "printed_as": e["name"], "found": "name on the page",
                             "reading": reading(e), "licensee_listed": "", "occupier_printed": e.get("occupier", ""),
                             "licensee_agrees": ""})
                if reading(e) == "high zoom" and grade == "unverified":
                    raise_these.append(name)
                break

    pub_rows = [r for r in rows if r["type"] == "pub"]
    seen = [r for r in pub_rows if r["printed_page"]]
    print(f"pubs: {len(pubs)} in the pack; {len(seen)} found on the pages read; "
          f"{sum(1 for r in seen if r['found'].startswith('sign and number'))} with sign and number agreeing; "
          f"{sum(1 for r in seen if r['reading'] == 'high zoom')} read at high zoom")
    tally = {}
    for r in seen:
        tally[r["licensee_agrees"] or "nothing to compare"] = tally.get(r["licensee_agrees"] or "nothing to compare", 0) + 1
    print(f"  licensee against the printed occupier: {tally}")
    for r in pub_rows:
        if not r["found"].startswith("sign and number") or r["licensee_agrees"] in ("partly", "no"):
            print(f"  LOOK: {r['name']}, {r['address']}: {r['found']}; licensee listed '{r['licensee_listed']}', "
                  f"printed '{r['occupier_printed']}' ({r['licensee_agrees'] or 'nothing to compare'})")
    for rec, e in strangers:
        rows.append({"type": "pub not in the pack", "name": e.get("name", ""), "address": f"{e.get('number', '')} {rec['street']}".strip(),
                     "printed_page": rec["printed_page"], "printed_under": rec["street"], "printed_as": e.get("name", ""),
                     "found": "on the page; not in the pack", "reading": reading(e), "licensee_listed": "",
                     "occupier_printed": e.get("occupier", ""), "licensee_agrees": ""})
    for rec, e in outside:
        rows.append({"type": "pub beyond the map", "name": e.get("name", ""), "address": f"{e.get('number', '')} {rec['street']}".strip(),
                     "printed_page": rec["printed_page"], "printed_under": rec["street"], "printed_as": e.get("name", ""),
                     "found": "on the page; stands past the map's edge", "reading": reading(e), "licensee_listed": "",
                     "occupier_printed": e.get("occupier", ""), "licensee_agrees": ""})
    print(f"public houses on the pages read that stand past the map's edge, so are left out: {len(outside)}"
          + "".join(f"\n  BEYOND THE MAP: {e.get('name')}, {e.get('number')} {rec['street']} (p.{rec['printed_page']})" for rec, e in outside))
    print(f"public houses on the pages read that the pack does not have: {len(strangers)}")
    for rec, e in strangers:
        print(f"  NOT IN THE PACK: {e.get('name')}, {e.get('number', 'no number')} {rec['street']} (p.{rec['printed_page']}), "
              f"{e.get('occupier', 'no occupier printed')}; read at {reading(e)}")
    others = [r for r in rows if r["type"] not in ("pub", "pub not in the pack", "pub beyond the map")]
    print(f"other premises: {len(premises)} real ones in the pack; {len(others)} found by name on the pages read; "
          f"{sum(1 for r in others if r['reading'] == 'high zoom')} of those at high zoom")
    if "--report" in sys.argv:
        return 0

    with open(PACK / "seen_in_print.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="|", lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["type"] != "pub", r["type"], r["name"], r["address"])))
    text = (PACK / "premises.yaml").read_text().splitlines()
    raised = 0
    for i, line in enumerate(text):
        for name in raise_these:
            if (line.startswith(f"- [{name}, ") or line.startswith(f'- ["{name}", ')) and "unverified, general-knowledge" in line:
                text[i] = line.replace("unverified, general-knowledge", "documented, po-directory-1927-streets", 1)
                raised += 1
    (PACK / "premises.yaml").write_text("\n".join(text) + "\n")
    print(f"raised to 'documented' in premises.yaml: {raised}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
