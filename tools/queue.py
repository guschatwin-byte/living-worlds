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
owed = sorted((p for p in world.premises.values() if p.attrs.get("owed")), key=lambda p: (p.type, p.name))
if owed:
    out += ["", "## Places a source confirms, with something about them still owed", ""]
    for p in owed:
        out.append(f"- [ ] {p.name} ({p.type.replace('_', ' ')}): {p.attrs['owed']}")
out += ["", "## Placeholders to replace with real premises from the street directory", ""]
for p in sorted(by.get("synthetic", []), key=lambda p: (p.type, p.name)):
    if p.type not in ("gateway", "beyond"):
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
        "- [x] A second, independent reading of the transcription agrees with the pack on all 113 pubs taken from it "
        "(`python tools/audit_pubs.py`).",
        "- [ ] The source is a transcription, not the printed directory, and it has slips of its own: three "
        "entries had lost their district number and four had spelling mistakes. Check the list against a scan "
        "of the printed 1927 directory once one is bought.",
        "- [ ] Not in the transcription under these names: the Coal Hole (Strand), the Devereux (Devereux Court), "
        "the Ship & Shovell (Craven Passage) and the Round House (Garrick Street). From general knowledge "
        "they stood in 1927, perhaps under other names or another trade heading. Look for them in the printed directory.",
        ]

import csv  # noqa: E402
PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927"
all_pub_rows = list(csv.DictReader(open(PACK / "pubs_1927.csv"), delimiter="|"))
pub_rows = [r for r in all_pub_rows if not r.get("same_house_as")]
in_print = [r for r in csv.DictReader(open(PACK / "seen_in_print.csv"), delimiter="|")] if (PACK / "seen_in_print.csv").exists() else []
pubs_print = [r for r in in_print if r["type"] == "pub" and r["printed_page"]]
others_print = [r for r in in_print if r["type"] not in ("pub", "pub not in the pack", "pub beyond the map")]
strangers = [r for r in in_print if r["type"] == "pub not in the pack"]
out += ["", "## The pack against the printed 1927 street directory (`python tools/confirm.py`)", "",
        f"- [x] {len(pubs_print)} of {len(pub_rows)} pubs found on the pages read so far, "
        f"{sum(1 for r in pubs_print if r['reading'] == 'high zoom')} of them at high zoom. Sign and number agree for "
        f"{sum(1 for r in pubs_print if r['found'].startswith('sign and number'))}.",
        f"- [ ] {len(pub_rows) - len(pubs_print)} pubs are on streets not yet read, or not yet found on their street.",
        f"- [ ] {sum(1 for r in pubs_print if r['reading'] != 'high zoom')} pubs and "
        f"{sum(1 for r in others_print if r['reading'] != 'high zoom')} other premises were read at low zoom only. "
        "Re-read each at high zoom; nothing is raised to 'documented' on a low-zoom reading.",
        f"- [x] {sum(1 for r in others_print if r['reading'] == 'high zoom')} other premises found by name at high zoom "
        "and raised from 'not yet checked' to 'documented'."]
for r in pub_rows:
    if r.get("licensee_transcribed"):
        out.append(f"- [x] {r['name']}, {r['address']}: licensee corrected from the printed page to {r['licensee']} "
                   f"(the transcription has {r['licensee_transcribed']}).")
    if r.get("source"):
        out.append(f"- [x] {r['name']}, {r['address']}: added from the printed page; it is missing from the transcription.")
for r in in_print:
    if r["type"] == "pub" and (r["licensee_agrees"] == "no" or not r["found"].startswith("sign and number")):
        out.append(f"- [ ] {r['name']}, {r['address']}: {r['found']}. The list has '{r['licensee_listed']}', "
                   f"the page prints '{r['occupier_printed']}'." if r["printed_page"] else
                   f"- [ ] {r['name']}, {r['address']}: {r['found']}.")
for r in all_pub_rows:
    if r.get("same_house_as"):
        out.append(f"- [ ] {r['name']}, {r['address']}: taken to be the same house as the {r['name']}, {r['same_house_as']} "
                   "(same sign, same licensees, where the two streets meet). An inference; a period map would settle it.")
for r in strangers:
    out.append(f"- [ ] On the printed page (p.{r['printed_page']}, {r['reading']}) but not in the pack: {r['name']}, {r['address']}, "
               f"{r['occupier_printed'] or 'no occupier printed'}.")
if strangers:
    out.append("- [ ] Why some are missing: the pub list was taken from the transcription by postal district WC2. The printed page says "
               "Shaftesbury avenue's low numbers are in W.1, so its public houses there were never in the list, though the map "
               "of the district covers them. Gus decided on 1 December that pubs inside the map go in.")
other = list(csv.DictReader(open(PACK / "pubs_other_districts.csv"), delimiter="|")) if (PACK / "pubs_other_districts.csv").exists() else []
if other:
    inside = [r for r in other if r["result"].startswith("inside")]
    waiting = [r for r in other if r["result"].startswith("on a street") or r["result"].startswith("placed, but")]
    out += ["", "## Pubs inside the map but outside postal district WC2 (`python tools/map_pubs.py`)", "",
            "Gus's decision of 1 December 2026: a pub located within the current map goes in, whatever its postal district.",
            "",
            f"- [x] {len(inside)} pubs filed under W1, WC1, SW1 or EC4 are placed inside the map by today's map or the printed "
            "directory, and are now in the pack.",
            f"- [ ] Those {len(inside)} were taken from the transcription by one mechanical reading; each has still to be seen "
            "on the printed page unless the section above counts it as found.",
            "- [ ] A house found by its name on today's map is taken to stand where it stood in 1927; one found by its house "
            "number is taken to keep that number. Either can be wrong.",
            f"- [ ] {len(waiting)} more are on streets the map covers, but nothing yet shows whether they stand inside it. "
            "Long streets (Oxford street, Tottenham Court road, Gray's inn road, Fleet street) run far beyond the map, so "
            "many of these will prove to be outside. Each waits for its street to be read:"]
    for r in waiting:
        out.append(f"  - [ ] {r['name']}, {r['address']}")
    past = [r for r in other if r["result"].startswith("beyond")]
    if past:
        out.append(f"- [x] {len(past)} are left out because the printed page shows them standing past the map's edge "
                   "(`pubs_beyond_the_map.csv`). Where the edge falls between two houses is judged from the order of the "
                   "houses on the page, which is inference:")
        for r in past:
            out.append(f"  - [x] {r['name']}, {r['address']}: {r['result'].split(': ', 1)[1]}")
out += ["- [ ] A transcription entry can also carry the wrong postal district: the Prince Albert, 5 Upper St Martin's lane, is "
        "under EC2 there. A scan of the whole transcription for this district's street names found no other such case on a "
        "street with a distinctive name; streets with common names (High street, King street) cannot be checked that way.",
        "- [ ] The Horse & Groom finding shows the transcription can run two houses of one sign together. Every sign "
        "that occurs more than once in London is at risk; the only cure is the printed page.",
        "- [ ] Morley's Hotel was in the pack from memory. The 1927 page prints 'Union of South Africa' at the head of the "
        "east side of Trafalgar square and no hotel, so the pack now follows the page. When the hotel closed is not known here."]
memory = sorted((p for p in prem if p.attrs.get("position_method", "").startswith("hand") and p.type not in ("gateway", "beyond", "square")),
                key=lambda p: (p.type, p.name))
_floors = list(csv.DictReader(open(PACK / "floors.csv"), delimiter="|")) if (PACK / "floors.csv").exists() else []
_up = [r for r in _floors if r["floor"] == "upstairs"]
_up_addr = {r["address"] for r in _up}
_read = {r["address"] for r in _up if r["goad_1888"]}
_room = {r["address"] for r in _up if r["goad_check"].startswith("room")}
_noshop = {r["address"] for r in _up if "no shop" in r["goad_check"]}
_doubt = [r for r in _up if r.get("doubt")]
_down = [r for r in _floors if r["rule"].startswith("put upstairs by the rule of thumb, but")]
out += ["", "## Where things stand: doors still placed from memory", "",
        f"{len(memory)} premises could not be placed from the map. In the check of 1 December 2026 "
        "(`docs/position_check.md`) such doors were 16 to 162 metres out. Each needs its street read "
        "in the printed directory, or a period map.", ""]
for p in memory:
    out.append(f"- [ ] {p.name} ({p.type.replace('_', ' ')}), {p.address or 'address unknown'}")
import yaml  # noqa: E402
records = yaml.safe_load((PACK / "street_directory_1927.yaml").read_text())
read = sorted(r["street"] for r in records)
def _street(address):
    first = address.split(" WC")[0].split(",")[0].strip()
    return " ".join(w for w in first.split() if not w[0].isdigit() and w not in ("&", "to")).lower()
wanted = sorted({_street(p.address) for p in prem if p.address} - {s.lower() for s in read} - {""})
made = yaml.safe_load((PACK / "premises_directory.yaml").read_text()) if (PACK / "premises_directory.yaml").exists() else []
entries = [e for r in records for e in r.get("premises", []) if e.get("kind") != "pub"]
low = sum(1 for e in entries if "zoomed" not in str(e.get("checked", "")) or "number at low zoom" in str(e.get("checked", "")))
made_lines = [
    f"- [x] {len(made)} shops, trades and eating places read at high zoom are now premises on the map "
    f"(`python tools/directory_premises.py`); {sum(1 for r in made if 'licensee' in r[5])} are kept by the person the page names.",
    "- [ ] Each was read once. A second reading of every name and number is still owed.",
    "- [ ] A keeper's forenames are written out from the directory's abbreviations (Thos. as Thomas, Hy. as Henry). "
    "That is a reading of the page's shorthand, not something it prints in full.",
    "- [ ] That a named occupier kept the place in person, with one assistant (or a cook and a waitress), is a guess, as "
    "are their hours and wages. A person named at two addresses keeps only one of them here.",
    "- [ ] Every costumier, tailor, furrier and the like that the page lists is made a shop with a door on the street. Where "
    "several are printed at one number (Wardour street, Gerrard street) many will have been workrooms upstairs. The page "
    "does not say which.",
    "- [ ] Sides the page does not print, taken from where the courts or a known building lie today (inference): "
    "Macclesfield street, Floral street, Gate street, Essex street, Houghton street (unsure which side is which) and "
    "King William street. Each street's own note says what the inference rests on.",
    "- [ ] Chinese Restaurants Ltd, printed at 30 Wardour street and at 26 Gerrard street, is taken to be one corner house.",
    f"- [ ] {low} entries read only at low zoom, and {len(entries) - len(made) - low} of other kinds (offices, agents, clubs, "
    "dentists, makers without a shop front) or without a usable number, are recorded but are not yet places or people.",
    "- [ ] Four invented dining rooms (Drury Lane, Seven Dials, Covent Garden, St Giles) were retired because real eating "
    "places now stand on those streets. Four invented ones remain (Strand, Bedfordbury, Kingsway, Old Compton Street).",
    "- [ ] The Irish House is printed on High Holborn as '19 & 57' and again as '57 & 19' (J. G. Mooney & Co. Ltd). The two "
    "numbers are thirty-eight apart on the same side, so the pack has two houses. An inference: the page does not say so.",
    "- [ ] High Holborn is cut at Museum street, where the 1927 page ends its north side; today's street of that name runs "
    "on west over what was Broad street. Chambers and upstairs offices were read there but not written down.",
    "- [ ] Two placing rules rest on a chosen figure: a block on today's map five numbers wide or more gives way to the "
    "printed page, and a same-named pub more than 150 metres from where the number puts ours is another house.",
    "- [ ] The map's west edge was moved from -0.1360 to -0.1440 on 3 December to take in Regent Street (Gus's decision). "
    "117 more named streets came with it, none read yet; 28 pubs in the strip are placed from today's map alone.",
    "- [ ] The pub tool checks that a placed pub lies in the postal district its entry gives, by rough lines from general "
    "knowledge: SW1 south of Piccadilly and Coventry street; W1 north of them and west of Charing Cross road. A boundary "
    "map would settle them. Three pubs are set aside by it (two in Princes street SW1; the Three Crowns, Wells street, "
    "Jermyn street SW1, which may be today's Babmaes Street and so inside the map).",
    "- [ ] Two streets of one name on today's map are told apart by distance: points more than 250 metres from the rest "
    "are another street, and a house number more than 120 metres from its street's line is not used. Chosen figures.",
    f"- [ ] Floors are a rule of thumb (tools/floors.py, Gus's go-ahead of 3 December): {len(_up)} shops are upstairs, every other "
    "place is at street level, all graded unverified. The directory almost never prints a floor. Which trades count as "
    "'upstairs trades', which as shop fronts, and which upstairs trade keeps the shop front when only they share a "
    "house, are my judgement. 'Upstairs' does not say which floor.",
    f"- [ ] Goad's plan of 1888-89 has been read at {len(_read)} of the {len(_up_addr)} addresses with someone upstairs "
    f"(docs/floors.md). {len(_room)} had room above the ground floor for everyone the rule puts there. {len(_noshop)} had no "
    f"shop, eating house or pub at street level in 1888-89 ({'; '.join(sorted(_noshop))}): either the house was given a "
    f"shop front later or the rule is wrong there. The other {len(_up_addr - _read)} are not read. Goad is 38 years "
    "before 1927: a pass says the rule is possible, not that it is right. The 1923-57 set (The London Archives, "
    "LCC/VA/GOAD) is not online.",
    f"- [ ] A failed check against Goad now acts (Gus, 3 December). Too few floors: the likeliest shop front comes back "
    f"to street level ({len(_down)} so far). No shop at street level in 1888-89: the business stays upstairs but is marked "
    f"doubtful ({len(_doubt)} businesses at {len({r['address'] for r in _doubt})} addresses). That a shop front could be "
    "put into a house after 1889 is general knowledge, not checked; so is which business should come down.",
    "- [ ] Storeys and floor levels are a rule of thumb (tools/buildings.py, docs/buildings.md; Gus's steer of 4 December). "
    "Nearly every house is given four storeys, the middle of the 66 read on Goad's plan. Untested on the main streets "
    "(Strand, Oxford street, High Holborn, New Oxford street): read about twenty houses there. The order in which upstairs "
    "trades take the floors, photographers at the top, and the label for the other upper floors ('rooms let as lodgings, or "
    "workrooms') are my judgement. The Survey of London chapters behind the figures were read through a summary.",
    "- [ ] The character engine, stage one (docs/character_engine.md, section 0; built 4 December). Thirteen figures "
    "for the body are chosen, not found: drink wears off at 0.4 of a pint an hour; a rested, sober person sleeps "
    "through one waking in 200; each pint still telling adds 8 in 100 and each point of tiredness 1.2 in 100; "
    "sleeping on lasts 15 to 150 minutes; two and a half pints still telling may keep someone in bed four to seven "
    "hours. Wanted: any source for how often people were late or absent in 1927, what it cost them, and how strong "
    "a pint of mild was. The rates at which hunger and tiredness build are still in the code, not the pack.",
    "- [ ] The character engine, stage two (docs/character_engine.md, section 0; built 4 December). Twenty-two "
    "figures of character are chosen, not found: the shares of people low, middling and high in each of seven "
    "leanings (the same for men and women, every age and every trade, which cannot be right); how fast the wants of "
    "company, a change and a drink build; every weight in the choice between the pub and home; lateness docked by "
    "the quarter-hour; a rise of 4 in 100 after four good weeks at a chance of 1 in 100 a week; the careful putting "
    "by a fifth or two-fifths of what is spare; a neighbour lending the price of two meals. Wanted: the New Survey "
    "of London Life and Labour, volume 9 (1935), for how people spent their evenings and how often; any source for "
    "saving, lending between neighbours, wage rises and the treatment of lateness. Not built: the sack; turning up "
    "early or working harder; saving by those without a payday.",
    "- [ ] Households (docs/character_engine.md, section 0; built 4 December). Marriage and children follow the 1921 "
    "census of England and Wales, Tables 39 and 71, read through a page reader on A Vision of Britain: to be read by "
    "eye, and replaced by figures for London or for these trades if any can be had. The share of working women who "
    "were married rests on my guess of how many married women worked (9 in 100). Ten figures about money are "
    "guesses: a household's need (10s a wife, 4s 6d a child, 12s rent and 5s food beyond the district), the share "
    "handed over and how home-lovingness moves it, board at six-tenths of what is spare. Wanted: a real family "
    "budget of 1926. Not built: wives, children and parents as people; births, illness and death; kin.",
    "- [ ] Plans and promises (docs/character_engine.md, section 0; built 4 December). Ten figures are guesses: one "
    "person in seven with a weekly evening at a pub with a friend; a fifth of sociable leave-takings fixing another "
    "evening; seven in ten friends agreeing; the weights that hold a person to their word; regard rising 5 for a "
    "kept word and falling 15 for a broken one; a loan repaid by half, 85 in 100 or all, by steadiness. Wanted: any "
    "source for how people of 1927 arranged to meet and where besides a pub (clubs, chapels, each other's houses). "
    "Not built: longer aims; promises to family; two outside minds arranging with each other.",
    "- [ ] New Year's Eve, 31 December 1926 (docs/new_year_1927.md; built 4 December on Gus's 'run them'). Every number "
    "is a guess, because no report gives one: 150 guests at each of four hotels, 400 visitors in each of Trafalgar Square "
    "and Piccadilly Circus, 300 passing through to St Paul's, 15 in 100 of the district's own people to the squares, 5 in "
    "100 to St Paul's, half of resident churchgoers to a watch-night service, and every clock time. To check in the London "
    "papers of 1 and 3 January 1927: whether Piccadilly Circus and Trafalgar Square filled that night (reported for 1929 "
    "and 1936, not for 1926); which hotels had late leave (the Hotel Victoria is my addition; the Piccadilly Hotel is "
    "left out); whether any ordinary pub had extra time; whether each of the six churches held a watch-night service; "
    "the weather.",
    "- [ ] The 1,700 visitors for New Year's Eve are invented people with no money, no home in the pack and no life "
    "beyond the one outing. That the hotels' waiters and late kitchen and hall staff stayed until 2.15 is an inference, "
    "and their extra hours are unpaid here.",
    "- [ ] The run begins at six in the evening of 31 December 1926 (sim.start), with everyone moderately hungry and "
    "tired (45 on a scale of 100): modelling choices. Friday 31 December was a payday; the cash people start with stands "
    "for it. Two reports found on 4 December are known only at second hand and want reading in full: the Evening Post "
    "(New Zealand) of 2 January 1937 on Papers Past, and the article behind the Trove summary of 31 December 1926.",
    "- [ ] Old Compton street was renumbered between 1889 and 1927 (the Swiss hotel is no. 21 on Goad's sheet, no. 53 in "
    "1927). Its two Goad readings are matched to 1927 numbers by counting houses from a corner: an inference.",
    "- [ ] Before a second district: the pack's folder (packs/wc2_1927) is written into eleven of the twelve tools, six "
    "helpers, the engine's default and the tests, and must become a setting. See docs/BUILD_LOG.md.",
    "- [ ] Five hotels are printed the way the page prints licensed houses but are not in the transcribed pub list, so "
    "none is counted as a pub: Swiss hotel (53 Old Compton street), Crown hotel (51 New Oxford street), Horse Shoe hotel "
    "(264 to 267 Tottenham Court road), Bedford Head hotel (235 & 236 Tottenham Court road), Stone's hotel (32 to 34 "
    "Panton street). Whether each held a licence in 1927 wants a source; Gus confirmed on 3 December that they stay "
    "hotels until one is found.",
    "- [ ] Percy street is laid out as running 50 metres past the map's north edge to Tottenham Court road; the 50 metres "
    "was measured on today's map.",
    "- [ ] Soho street, Ingestre place and Gresse street are printed without sides, so their doors are placed along the "
    "middle of the street in the printed order.",
    "- [ ] Courts the street network leaves out are used as corners from today's map (packs/wc2_1927/court_mouths.csv): "
    "Hand court, Warwick court, Fulwood place, Great Turnstile, Bloomsbury court, St Anne's court, Hunt's court, Neal's "
    "yard, Bream's buildings. That each stands where it did in 1927 is assumed.",
]
out += ["", "## The 1927 street directory", "",
        f"- [ ] Second reading at high zoom of the {len(read)} streets read so far ({', '.join(read)}). They were "
        "read once at low zoom, and a zoomed check of one line found two slips in it.",
        f"- [ ] Streets with premises in the pack still to read: {len(wanted)}.",
        "- [ ] The publicans are now the licensees the transcribed pub list names, where it names a person. Their "
        "names are as transcribed, slips included (one reads 'Mary Eklizh'); check each against the printed page.",
        "- [ ] A person named at more than one house is taken to be one person if first name and surname match "
        "(William H. and William Henry Hislop). That is an assumption.",
        *made_lines,
        "- [ ] Very large buildings without a number (Somerset House, the churches, Charing Cross Station) are "
        "placed only roughly by the directory; the method was 13 to 160 metres out for them.",
        "- [ ] Whetstone Park: the courts it marks are gone, so the direction of its listing is unknown."]
out += ["", "## Where things stand: assumptions to check against a period map", "",
        "- [ ] The street network is a modern survey. Reconcile it with the Ordnance Survey 25-inch map of the "
        "period: streets since moved, closed or cut through.",
        "- [ ] Left out as laid out after 1927 (general knowledge): the Golden Jubilee Bridges, Andrew Borde Street, "
        "Christine Schwarzman Square. Others may remain.",
        "- [ ] A door is placed on the assumption that a building keeps its house number. Renumbered streets will be wrong.",
        "- [ ] Large buildings are placed at the middle of their outline, not at their 1927 door."]
out += ["", "### Streets renamed since 1927 (from general knowledge)", ""]
for r in csv.DictReader(open(PACK / "street_renames.csv"), delimiter="|"):
    out.append(f"- [ ] {r['old']} is taken to be today's {r['new']}"
               + ("" if r["numbers_kept"] == "yes" else "; house numbers assumed changed, so not used"))
out += ["", "### Corner streets the 1927 page names, matched to a street on today's map", ""]
for r in csv.DictReader(open(PACK / "cross_street_names.csv"), delimiter="|"):
    out.append(f"- [ ] {r['old']} is taken to be today's {r['today'].replace(';', ' and ')} ({r['basis']})")
out += ["", "### Places matched to a different name today (from general knowledge)", ""]
for r in csv.DictReader(open(PACK / "place_aliases.csv"), delimiter="|"):
    if r["today"] == "-":
        out.append(f"- [ ] {r['name']}: deliberately not matched to today's place of that name")
    else:
        out.append(f"- [ ] {r['name']}: taken to be the {r['relation']} as today's {r['today']}")
print("\n".join(out))
