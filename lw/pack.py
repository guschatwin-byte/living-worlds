"""Load a district pack into the world database.

A pack is a folder of plain files that describe one district at one
date: its streets, its premises, its prices and hours. The simulator
itself knows nothing about London; swap the pack and you have a
different place.
"""
from __future__ import annotations

import csv
import math
import re
from pathlib import Path

import yaml

from .store import Store


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def load_pack(folder: str | Path, store: Store) -> dict:
    folder = Path(folder)
    meta = yaml.safe_load((folder / "pack.yaml").read_text())

    for s in yaml.safe_load((folder / "sources.yaml").read_text()):
        store.add_source(s["id"], s["title"], s.get("url", ""), s.get("kind", ""), s.get("note", ""))

    junctions: dict[str, tuple[float, float]] = {}
    with open(folder / "junctions.csv", newline="") as f:
        for row in csv.DictReader(f):
            lat, lon = float(row["lat"]), float(row["lon"])
            junctions[row["id"]] = (lat, lon)
            store.add_node(row["id"], "junction", row["name"], "approximate", "osm-survey-2026",
                           {"lat": lat, "lon": lon})
    with open(folder / "segments.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["a"] not in junctions or row["b"] not in junctions:
                raise ValueError(f"segment joins an unknown junction: {row}")
            store.add_edge(row["a"], row["b"], "street", "approximate", "osm-survey-2026",
                           {"street": row["street"]})

    for key, spec in yaml.safe_load((folder / "consts.yaml").read_text()).items():
        value, grade, source = spec[0], spec[1], spec[2]
        note = spec[3] if len(spec) > 3 else ""
        store.set_const(key, value, grade, source, note=note)

    # January 1927 day by day: the weather, what the papers carried, the football (lw/spine.py). Graded lines, as above.
    if (folder / "spine.yaml").exists():
        for key, spec in (yaml.safe_load((folder / "spine.yaml").read_text()) or {}).items():
            store.set_const(key, spec[0], spec[1], spec[2], note=spec[3] if len(spec) > 3 else "")

    # Things to find: true places and events, each with what says it is real (lw/finds.py, job 76). Graded lines, as above.
    if (folder / "finds.yaml").exists():
        for key, spec in (yaml.safe_load((folder / "finds.yaml").read_text()) or {}).items():
            store.set_const(key, spec[0], spec[1], spec[2], note=spec[3] if len(spec) > 3 else "")

    # How tall each house was and which floor each place was on: a rule of thumb, written by tools/buildings.py.
    buildings = {}
    if (folder / "buildings.csv").exists():
        with open(folder / "buildings.csv", newline="") as f:
            buildings = {(r["type"], r["name"], r["address"]): r for r in csv.DictReader(f, delimiter="|")}

    seen: set[str] = set()

    # Where each door stood: worked out by tools/place_premises.py, with its method.
    with open(folder / "positions.csv", newline="") as f:
        positions = {(r["type"], r["name"], r["address"]): r for r in csv.DictReader(f, delimiter="|")}
    points = list(junctions.items())

    # What tools/confirm.py found of each premises on the printed pages of the 1927 street directory.
    seen_in_print = {}
    if (folder / "seen_in_print.csv").exists():
        with open(folder / "seen_in_print.csv", newline="") as f:
            seen_in_print = {(r["type"], r["name"], r["address"]): r for r in csv.DictReader(f, delimiter="|")
                             if r["printed_page"]}

    # Which floor each shop or eating place was on: a rule of thumb, written by tools/floors.py.
    floors = {}
    if (folder / "floors.csv").exists():
        with open(folder / "floors.csv", newline="") as f:
            floors = {(r["type"], r["name"], r["address"]): r for r in csv.DictReader(f, delimiter="|")}

    def nearest_point(lat: float, lon: float) -> str:
        kx = math.cos(math.radians(lat))
        return min(points, key=lambda j: (j[1][0] - lat) ** 2 + ((j[1][1] - lon) * kx) ** 2)[0]

    def add_premises(name, ptype, address, grade, source, extra=None):
        where = positions.get((ptype, name, address))
        if where is None:
            raise ValueError(f"{name}: no position; run tools/place_premises.py")
        base = slug(f"{ptype}-{name}")
        pid, n = base, 2
        if pid in seen:
            pid = slug(f"{base}-{address}")
        while pid in seen:
            pid, n = f"{base}-{n}", n + 1
        seen.add(pid)
        lat, lon = float(where["lat"]), float(where["lon"])
        from_memory = where["method"].startswith("hand")
        attrs = {"type": ptype, "address": address, "junction": nearest_point(lat, lon),
                 "lat": lat, "lon": lon,
                 "position_grade": "unverified" if from_memory else "approximate",
                 "position_source": ("estimate-geometry" if from_memory else
                                     "po-directory-1927-streets" if where["method"] == "1927 directory"
                                     else "osm-survey-2026"),
                 "position_method": where["method"]}
        for k in ("evidence", "note"):
            if where[k]:
                attrs[f"position_{k}"] = where[k]
        printed = seen_in_print.get((ptype, name, address))
        if printed:
            attrs["seen_in_print"] = (f"1927 street directory p.{printed['printed_page']}, under {printed['printed_under']}, "
                                      f"read at {printed['reading']}: {printed['found']}")
        fl = floors.get((ptype, name, address))
        attrs["floor"] = fl["floor"] if fl else "ground"
        attrs["floor_rule"] = fl["rule"] if fl else "not a shop or eating place sharing its house: its own door at street level"
        attrs["floor_grade"], attrs["floor_source"] = "unverified", "floor-rule-of-thumb"
        if fl and fl["goad_1888"]:
            attrs["floor_goad_1888"] = fl["goad_1888"] + (f" ({fl['goad_check']})" if fl["goad_check"] else "")
        if fl and fl.get("doubt"):
            attrs["floor_doubt"] = fl["doubt"]      # Goad's plan fails the rule here: kept upstairs, but marked
        b = buildings.get((ptype, name, address))
        if b:
            attrs["storeys"] = b["storeys"]
            attrs["storeys_basis"], attrs["storeys_grade"], attrs["storeys_source"] = b["storeys_basis"], b["storeys_grade"], b["storeys_source"]
            attrs["floor_level"] = int(b["level"])
            attrs["floors_above"], attrs["floors_above_grade"], attrs["floors_above_source"] = b["above"], b["above_grade"], b["above_source"]
        attrs.update(extra or {})
        store.add_node(pid, "premises", name, grade, source, attrs, valid_from=meta.get("start"))

    rows = yaml.safe_load((folder / "premises.yaml").read_text())
    # Premises generated from the street directory reading by tools/directory_premises.py.
    if (folder / "premises_directory.yaml").exists():
        rows = rows + (yaml.safe_load((folder / "premises_directory.yaml").read_text()) or [])
    for row in rows:
        name, ptype, address, grade, source = row[:5]
        add_premises(name, ptype, address, grade, source, row[5] if len(row) > 5 else None)

    with open(folder / "pubs_1927.csv", newline="") as f:
        pub_rows = list(csv.DictReader(f, delimiter="|"))
        # A corner house listed under two addresses is one house: the second listing adds an address, not a pub.
        also_at = {}
        for row in pub_rows:
            if row.get("same_house_as"):
                also_at.setdefault((row["name"], row["same_house_as"]), []).append(row["address"])
        for row in pub_rows:
            if row.get("same_house_as"):
                continue
            # Where the cleaned name or address differs from the transcription,
            # keep what the transcription says beside it, and why.
            extra = {k: row[k] for k in ("licensee", "transcribed_as", "note", "licensee_transcribed") if row.get(k)}
            if (row["name"], row["address"]) in also_at:
                extra["also_at"] = "; ".join(also_at[(row["name"], row["address"])])
            add_premises(row["name"], "pub", row["address"],
                         "documented", row.get("source") or "po-directory-1927-pubs", extra or None)

    store.set_meta("pack", meta)
    store.set_meta("names", yaml.safe_load((folder / "names.yaml").read_text()))
    store.commit()
    return meta
