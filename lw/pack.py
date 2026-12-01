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
import zlib
from pathlib import Path

import yaml

from .store import Store


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _door(pid: str, lat: float, lon: float) -> tuple[float, float]:
    """A spot 15 to 40 metres from the junction, fixed for each premises, so
    that doors on the same corner do not sit on top of one another."""
    h = zlib.crc32(pid.encode())
    angle = (h % 3600) / 3600 * 2 * math.pi
    radius = 15 + (h >> 12) % 26
    dlat = radius * math.cos(angle) / 111_320
    dlon = radius * math.sin(angle) / (111_320 * math.cos(math.radians(lat)))
    return round(lat + dlat, 6), round(lon + dlon, 6)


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
            store.add_node(row["id"], "junction", row["name"], "approximate", "estimate-geometry",
                           {"lat": lat, "lon": lon})
    with open(folder / "segments.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["a"] not in junctions or row["b"] not in junctions:
                raise ValueError(f"segment joins an unknown junction: {row}")
            store.add_edge(row["a"], row["b"], "street", "approximate", "estimate-geometry",
                           {"street": row["street"]})

    for key, spec in yaml.safe_load((folder / "consts.yaml").read_text()).items():
        value, grade, source = spec[0], spec[1], spec[2]
        note = spec[3] if len(spec) > 3 else ""
        store.set_const(key, value, grade, source, note=note)

    seen: set[str] = set()

    def add_premises(name, ptype, address, junction, grade, source, extra=None):
        if junction not in junctions:
            raise ValueError(f"{name}: unknown junction {junction}")
        base = slug(f"{ptype}-{name}")
        pid, n = base, 2
        if pid in seen:
            pid = slug(f"{base}-{address}")
        while pid in seen:
            pid, n = f"{base}-{n}", n + 1
        seen.add(pid)
        lat, lon = _door(pid, *junctions[junction])
        attrs = {"type": ptype, "address": address, "junction": junction,
                 "lat": lat, "lon": lon, "position_grade": "approximate"}
        attrs.update(extra or {})
        store.add_node(pid, "premises", name, grade, source, attrs, valid_from=meta.get("start"))

    for row in yaml.safe_load((folder / "premises.yaml").read_text()):
        name, ptype, address, junction, grade, source = row[:6]
        add_premises(name, ptype, address, junction, grade, source, row[6] if len(row) > 6 else None)

    with open(folder / "pubs_1927.csv", newline="") as f:
        for row in csv.DictReader(f, delimiter="|"):
            # Where the cleaned name or address differs from the transcription,
            # keep what the transcription says beside it, and why.
            extra = {k: row[k] for k in ("transcribed_as", "note") if row.get(k)}
            add_premises(row["name"], "pub", row["address"], row["junction"],
                         "documented", "po-directory-1927-pubs", extra or None)

    store.set_meta("pack", meta)
    store.set_meta("names", yaml.safe_load((folder / "names.yaml").read_text()))
    store.commit()
    return meta
