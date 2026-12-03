"""Turn what has been read from the printed 1927 street directory into premises for the pack.

    python tools/directory_premises.py           # writes packs/wc2_1927/premises_directory.yaml
    python tools/directory_premises.py --report  # says what it would write, and why the rest was left out

Reads packs/wc2_1927/street_directory_1927.yaml. An entry becomes a premises only if
  - its name was read at high zoom (its `checked` says "zoomed", and the number was not left at low zoom),
  - it has a house number, on a street whose sides are laid out, so the directory code can place it,
  - it is an eating place or a shop or street trade (offices, agents, clubs and the like wait), and
  - the pack does not already have it (public houses, and entries tied to a pack premises by `pack_name`).

Each premises is graded 'documented' from the street directory: its trade, number and street are as
printed. Where the occupier printed is a person, not a firm, that person keeps the place in the
simulation (Gus's decision of 1 December 2026). Only the name, trade and address are real; the
population synthesiser invents the rest and marks it so. Do not edit the output by hand: re-run this.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from directory import Directory, court_mouths, norm  # noqa: E402
from place_premises import tokens  # noqa: E402

PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"
EATING = {"dining_rooms", "coffee_rooms", "refreshment_rooms", "cafe", "tea_rooms", "restaurant", "eel_pie_house",
          "eel_pie_shop", "fried_fish_shop", "oyster_rooms"}
SHOPS = {"confectioner", "tobacconist", "grocer", "butcher", "baker", "dairy", "dairyman", "fruiterer", "fishmonger", "chemist",
         "bootmaker", "boot_repairer", "hairdresser", "tailor", "hosier", "milliner", "florist", "bookseller", "watchmaker",
         "jeweller", "haberdasher", "umbrella_maker", "shirtmaker", "furrier", "saddler", "cycle_maker", "bird_dealer", "china_dealer", "leather_seller", "linendraper",
         "draper", "gramophone_dealer", "wine_merchant", "wine_retailer", "provision_dealer", "provision_merchant",
         "corn_chandler", "furniture_dealer", "trunk_maker", "pawnbroker", "fruit_salesman", "fruit_broker", "fruit_importer",
         "potato_salesman", "banana_merchant", "laundress", "undertaker", "theatrical_costumier", "violin_dealer",
         "musical_instrument_maker", "wireless_supplies", "bridle_cutter", "embroiderer", "photographer", "perfumer",
         "newsagent", "greengrocer", "coffee_merchant", "chandlers_shop", "pastrycook", "ironmonger", "hatter", "optician",
         "costumier", "oilman", "stationer", "outfitter", "clothier", "poulterer", "antique_dealer", "silk_mercer",
         "musical_instrument_dealer", "cheesemonger", "lace_dealer", "silk_merchant", "optician", "fruit_merchant", "seedsman", "gun_maker"}
# The directory's abbreviations for forenames, as it printed them.
SHORT = {"thos": "Thomas", "wm": "William", "geo": "George", "hy": "Henry", "jsph": "Joseph", "jn": "John", "jno": "John",
         "fredk": "Frederick", "fdk": "Frederick", "saml": "Samuel", "alfd": "Alfred", "albt": "Albert", "edwd": "Edward",
         "arth": "Arthur", "chas": "Charles", "jas": "James", "rt": "Robert", "robt": "Robert", "rd": "Richard",
         "benj": "Benjamin", "danl": "Daniel", "herbt": "Herbert", "walt": "Walter", "dvd": "David", "richd": "Richard",
         "elizh": "Elizabeth", "mry": "Mary", "alex": "Alexander", "percvl": "Percival"}
SURNAME_PREFIX = {"van", "de", "da", "di", "du", "le", "la", "st.", "o'"}
FIRM = re.compile(r"&|\b(Ltd|Limited|Co|Company|Bros|Brothers|Sons?|Stores|Agency|Depot|Association)\b|\(|,", re.I)


def person(occupier: str) -> str:
    """'Scheggia Mrs. Stefanina' -> 'Mrs Stefanina Scheggia'. '' if the entry names a firm, or no forename."""
    if not occupier or FIRM.search(occupier):
        return ""
    words = occupier.split()
    take = 2 if words[0].lower() in SURNAME_PREFIX and len(words) > 2 else 1
    surname, rest = " ".join(words[:take]), words[take:]
    title = ""
    if rest and rest[0].rstrip(".") in ("Mrs", "Miss", "Madame", "Mdme"):
        title, rest = {"Mdme": "Madame"}.get(rest[0].rstrip("."), rest[0].rstrip(".")), rest[1:]
    fore = [SHORT.get(w.rstrip(".").lower(), w) for w in rest]
    if not fore:
        return ""
    return " ".join(([title] if title else []) + fore + [surname])


def premises_name(e: dict) -> str:
    """The name a directory entry's premises carries in the pack (tools/floors.py matches on it too)."""
    who = person(e.get("occupier", ""))
    trade = e.get("kind", "").replace("_", " ")
    return e.get("name") or (f"{who}, {trade}" if who else f"{e.get('occupier', 'Occupier not printed')}, {trade}")


def premises_type(e: dict) -> str:
    return "dining_rooms" if e.get("kind", "") in EATING else "small_shop"


def main() -> int:
    records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
    junction = {r["id"]: (float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(PACK / "junctions.csv"))}
    segs = [(r["a"], r["b"], r["street"]) for r in csv.DictReader(open(PACK / "segments.csv"))]
    cross = {norm(r["old"]): [norm(r["new"])] for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|")}
    for r in csv.DictReader(open(PACK / "cross_street_names.csv"), delimiter="|"):
        cross[norm(r["old"])] = [norm(x) for x in r["today"].split(";")]
    D = Directory(records, junction, segs, cross, tokens, court_mouths(PACK))

    rows, why = [], {}
    def skip(reason):
        why[reason] = why.get(reason, 0) + 1
    for rec in records:
        for e in rec.get("premises", []):
            kind = e.get("kind", "")
            if kind == "pub":
                continue
            if kind not in EATING and kind not in SHOPS:
                skip("not an eating place, shop or street trade (left for later)")
                continue
            if e.get("pack_name"):
                skip("already in the pack under another name")
                continue
            if e.get("same_as"):
                skip("the same house, printed again under its other street")
                continue
            checked = str(e.get("checked", ""))
            if "zoomed" not in checked or "number at low zoom" in checked:
                skip("read at low zoom only")
                continue
            if "number" not in e or rec.get("placing") is False or not rec.get("sides"):
                skip("no number, or the street is not laid out")
                continue
            number = int(re.match(r"\d+", str(e["number"])).group(0))
            if not D.locate("small_shop", "", number, rec["street"]):
                skip("the directory code cannot place this number")
                continue
            who = person(e.get("occupier", ""))
            trade = kind.replace("_", " ")
            name = premises_name(e)
            extras = {"trade": trade, "printed_page": rec["printed_page"]}
            if e.get("occupier"):
                extras["occupier_printed"] = e["occupier"]
            if who:
                extras["licensee"] = who
            rows.append([name, "dining_rooms" if kind in EATING else "small_shop", f"{e['number']} {rec['street']}",
                         "documented", "po-directory-1927-streets", extras])
    seen, unique = set(), []
    for r in rows:                                   # two entries can share a door; the name and address must not
        key = (r[1], r[0], r[2])
        if key in seen:
            skip("a second entry of the same name at the same address")
            continue
        seen.add(key)
        unique.append(r)
    from place_premises import parse_address
    rows = sorted(unique, key=lambda r: (parse_address(r[2])[1].lower(), parse_address(r[2])[0], r[0]))
    eating = sum(1 for r in rows if r[1] == "dining_rooms")
    people = sum(1 for r in rows if "licensee" in r[5])
    print(f"premises from the directory: {len(rows)} ({eating} eating places, {len(rows) - eating} shops and trades); "
          f"{people} kept by a named person")
    for reason, n in sorted(why.items(), key=lambda kv: -kv[1]):
        print(f"  left out, {reason}: {n}")
    from place_premises import parse_address
    streets = sorted({parse_address(r[2])[1].lower() for r in rows if r[1] == "dining_rooms"})
    print("  streets with a real eating place:", ", ".join(s for s in streets))
    if "--report" in sys.argv:
        return 0
    head = ("# Premises read from the printed 1927 street directory. GENERATED by tools/directory_premises.py from\n"
            "# street_directory_1927.yaml: do not edit by hand. Format as premises.yaml.\n")
    (PACK / "premises_directory.yaml").write_text(head + yaml.safe_dump(rows, allow_unicode=True, width=1000, default_flow_style=None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
