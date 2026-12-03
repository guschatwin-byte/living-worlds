"""Load cached OSM tiles into plain dicts. Shared by the scratch explorers."""
import glob, os
import xml.etree.ElementTree as ET
def load(cache):
    nodes, ways = {}, {}
    for path in sorted(glob.glob(os.path.join(cache, "tile_*.osm"))):
        for ev, el in ET.iterparse(path, events=("end",)):
            if el.tag == "node":
                tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
                nodes[el.get("id")] = (float(el.get("lat")), float(el.get("lon")), tags)
                el.clear()
            elif el.tag == "way":
                tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
                ways[el.get("id")] = ([n.get("ref") for n in el.findall("nd")], tags)
                el.clear()
            elif el.tag == "relation":
                el.clear()
    return nodes, ways
