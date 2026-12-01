"""Second, independent reading of the 1927 directory's pub list, checked against the pack.

The first reading (30 November 2026) was made by an AI page reader. This one is
a plain parser over the saved pages, so the two cannot share a mistake of
reading. The bar: every pub the directory places in the district is in the
pack, and every pub in the pack is in the directory.

    python tools/audit_pubs.py CACHE_DIR            compare and report
    python tools/audit_pubs.py CACHE_DIR --fetch    download the pages first

    python tools/audit_pubs.py CACHE_DIR --licensees   also write each pub's licensee into the pack

The saved pages stay outside the repo. Since Gus's decision of 1 December 2026 the
licensee the directory names is kept (standing rule 2).
"""
from __future__ import annotations

import csv
import glob
import html
import os
import re
import subprocess
import sys
import time
from pathlib import Path

BASE = "https://pubwiki.co.uk/LondonPubs1927/"
PACK = Path(__file__).resolve().parent.parent / "packs" / "wc2_1927" / "pubs_1927.csv"
DISTRICT = "WC2"

# A line ends with a postal district: "... Strand WC2", "... Holborn WC 1".
ENDS_WITH_DISTRICT = re.compile(r"\b((?:EC|E|NW|N|SE|SW|WC|W)\s?\.?\s?\d{1,2})\s*\.?\s*$", re.I)
# The district we want, anywhere in the line.
MENTIONS_OURS = re.compile(r"\bW\s?\.?C\s?\.?\s?2\b", re.I)
# "WC" with the number missing. "WCl" is WC1 with a letter l for the 1, so it is excluded.
BARE_WC = re.compile(r"\bWC\b(?!\s?\.?\s?[0-9l])")
PAGE_LINK = re.compile(r'href\s*=\s*["\']?((?:/LondonPubs1927/)?London1927[A-Za-z0-9]*\.shtml)', re.I)


def fetch(cache: Path) -> int:
    """Follow every page link from the index, one request a second."""
    cache.mkdir(parents=True, exist_ok=True)
    todo, done = ["index.shtml"], []
    while todo:
        name = todo.pop(0)
        if name in done:
            continue
        done.append(name)
        path = cache / name
        if not path.exists() or path.stat().st_size == 0:
            r = subprocess.run(["curl", "-sS", "-m", "60", "-o", str(path), "-w", "%{http_code}", BASE + name],
                               capture_output=True, text=True)
            time.sleep(1.0)
            if r.stdout.strip() != "200":
                path.unlink(missing_ok=True)
                print(f"could not fetch {name}: {r.stdout.strip()} {r.stderr.strip()[:80]}")
                continue
        for link in PAGE_LINK.findall(path.read_text(encoding="latin-1")):
            link = link.split("/")[-1]
            if link not in done and link not in todo:
                todo.append(link)
    return len(list(cache.glob("London1927*.shtml")))


def lines(path: str):
    text = open(path, encoding="latin-1").read()
    text = re.sub(r"<(script|style).*?</\1>", " ", text, flags=re.S | re.I)
    for raw in re.split(r"<br\s*/?>|</p>|<p[^>]*>", text, flags=re.I):
        s = html.unescape(re.sub(r"<[^>]+>", " ", raw))
        s = re.sub(r"\s+", " ", s).strip()
        if "," in s:
            yield s


def name_and_address(line: str) -> tuple[str, str, str]:
    """'Name, licensee, address' -> (name, address, licensee)."""
    fields = [x.strip() for x in line.split(",")]
    first_numbered = next((i for i in range(1, len(fields)) if re.match(r"\d", fields[i])), None)
    start = first_numbered if first_numbered is not None else (2 if len(fields) >= 3 else 1)
    return fields[0], ", ".join(fields[start:]), ", ".join(fields[1:start])


def read_directory(cache: Path):
    """Every entry the directory places in the district, with how it was recognised."""
    found, total, pages = [], 0, sorted(glob.glob(str(cache / "London1927*.shtml")))
    for page in pages:
        for s in lines(page):
            m = ENDS_WITH_DISTRICT.search(s)
            if m:
                total += 1
            name, address, licensee = name_and_address(s)
            ends_ours = bool(m) and re.sub(r"[\s.]", "", m.group(1)).upper() == DISTRICT
            if ends_ours:
                kind = "plain"
            elif MENTIONS_OURS.search(address):
                kind = "several addresses"
            elif BARE_WC.search(address):
                kind = "district number missing"
            else:
                continue
            found.append({"name": name, "address": address, "kind": kind, "page": os.path.basename(page),
                          "licensee": licensee if kind != "several addresses" and not re.search(r"\d", licensee) else ""})
    return found, total, len(pages)


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower().replace("&", " and ")).strip()


def pack_rows():
    rows = list(csv.DictReader(open(PACK, newline=""), delimiter="|"))
    for r in rows:
        # What the transcription says for this pub: its own words where they were kept.
        said = r.get("transcribed_as") or f'{r["name"]}, {r["address"]}'
        r["said_name"], _, r["said_address"] = said.partition(", ")
    return rows


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    cache = Path(args[0])
    if "--fetch" in sys.argv:
        print("pages saved:", fetch(cache))
    directory, total, pages = read_directory(cache)
    if not pages:
        print(f"no saved pages in {cache}; run with --fetch")
        return 2
    rows = pack_rows()
    # A pub read from the printed street section, which the transcription lacks, is outside this audit.
    from_print = [r for r in rows if r.get("source")]
    # Pubs of other postal districts that stand inside the map are in the pack by a single reading; this audit is of WC2.
    elsewhere = [r for r in rows if not r.get("source") and "WC2" not in r["address"].upper().replace(" ", "")]

    unmatched_pack = [r for r in rows if not r.get("source") and r not in elsewhere]
    missing = []
    for d in directory:
        hit = next((r for r in unmatched_pack
                    if norm(r["said_name"]) == norm(d["name"])
                    and norm(r["said_address"]) in norm(d["address"])), None)
        if hit:
            unmatched_pack.remove(hit)
            if hit.get("licensee_transcribed"):          # licensee corrected from the printed page: keep it
                hit["licensee_transcribed"] = d["licensee"]
            else:
                hit["licensee"] = d["licensee"]
        else:
            missing.append(d)

    kinds = {}
    for d in directory:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    print(f"pages read: {pages}; entries with a postal district: {total}")
    print(f"directory entries in {DISTRICT}: {len(directory)}  {kinds}")
    print(f"pubs in the pack: {len(rows)}, of which {len(from_print)} read from the printed street section and not in the transcription, "
          f"and {len(elsewhere)} in other postal districts (inside the map; outside this audit)")
    print(f"in the directory but not the pack: {len(missing)}")
    for d in missing:
        print(f'   {d["name"]} | {d["address"]} | {d["kind"]} | {d["page"]}')
    print(f"in the pack but not the directory: {len(unmatched_pack)}")
    for r in unmatched_pack:
        print(f'   {r["name"]} | {r["address"]}')
    if "--licensees" in sys.argv and not missing and not unmatched_pack:
        with open(PACK, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["name", "address", "licensee", "transcribed_as", "note", "licensee_transcribed", "source", "same_house_as"],
                               delimiter="|", lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"licensees written: {sum(1 for r in rows if r.get('licensee'))} of {len(rows)}")
    ok = not missing and not unmatched_pack
    print("AUDIT", "PASSED: the two readings agree on every pub" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
