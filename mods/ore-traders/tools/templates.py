#!/usr/bin/env python3
"""Regenerate the map templates (.a7tinfo) of the mod from the game files.

    python3 tools/templates.py "<steam>/steamapps/common/Anno 117 - Pax Romana"

For each of the 45 pool templates in spec.template_paths() (Latium, Latium enlarged by Prophecies of Ash
(dlc01), Albion), one Normal small island slot becomes a third-party slot: TemplateElement with
ElementType 1, an empty Element/Config/Type (IslandType Normal) and no Element/Size (Small) gets
Config/Type/id = 3 (IslandType ThirdParty, config/game/datasets.xml DataSet 431). The slot chosen is the
one farthest (Euclidean, Element/Position) from every island slot that already has Type 1, 3 or 4
(Starter, ThirdParty, PirateIsland); ties keep the first in file order. In the enlarged dlc01 templates
only slots inside MapTemplate/InitialPlayableArea count, so the trader is reachable before the map grows.
The new id value copies the byte form of an existing third-party id of the same file (8 bytes in Latium,
2 bytes in Albion). Nothing else changes.

The .a7t files are not touched: they hold the sea floor (TerrainManager, WorldManager) and no
TemplateElement (checked on every pool template).

Writes mod/<path> for each template and tests/fixtures/templates.json (what the tests check).
"""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import filedb  # noqa: E402
import spec  # noqa: E402

ANCHOR_TYPES = (1, 3, 4)


def elements(doc):
    mt = doc.first(doc.root, "MapTemplate")
    out = []
    for idx, te in enumerate(doc.find(mt, "TemplateElement")):
        el = doc.first(te, "Element")
        et = doc.first(te, "ElementType")
        typ = doc.first(el, "Config", "Type") if el is not None else None
        tid = doc.first(typ, "id") if typ is not None else None
        out.append({
            "index": idx,
            "element_type": filedb.ints(et)[0] if et is not None else None,
            "type_node": typ,
            "type_id": (filedb.ints(tid) or [None])[0] if tid is not None else None,
            "has_size": el is not None and doc.first(el, "Size") is not None,
            "fixed": el is not None and doc.first(el, "MapFilePath") is not None,
            "position": tuple(filedb.ints(doc.first(el, "Position"))) if el is not None else None,
        })
    return out


def initial_area(doc):
    a = doc.first(doc.root, "MapTemplate", "InitialPlayableArea")
    r = filedb.ints(a) if a is not None else []
    return r if len(r) == 4 and any(r) else None


def inside(pos, rect):
    return rect is None or (rect[0] <= pos[0] <= rect[2] and rect[1] <= pos[1] <= rect[3])


def choose(elems, rect=None):
    anchors = [e["position"] for e in elems if e["element_type"] == 1 and e["type_id"] in ANCHOR_TYPES]
    cands = [e for e in elems if e["element_type"] == 1 and e["type_node"] is not None and e["type_id"] is None
             and not e["has_size"] and not e["fixed"] and inside(e["position"], rect)]
    if not cands:
        raise SystemExit("no Normal small slot")
    return max(cands, key=lambda e: (min(math.dist(e["position"], a) for a in anchors), -e["index"]))


def patch(data):
    doc = filedb.parse(data)
    elems = elements(doc)
    before = sum(1 for e in elems if e["type_id"] == spec.ISLAND_TYPE_THIRD_PARTY)
    target = choose(elems, initial_area(doc))
    same = [doc.first(e["type_node"], "id") for e in elems if e["type_id"] == spec.ISLAND_TYPE_THIRD_PARTY]
    if not same:
        raise SystemExit("no third-party slot to copy the id form from")
    target["type_node"].kids.append(filedb.Node(same[0].id, value=same[0].value))
    out = filedb.write(doc, keep_count=False)
    return out, {"index": target["index"], "position": list(target["position"]), "third_party_before": before,
                 "elements": len(elems)}


def main(game):
    import gamefiles
    g = gamefiles.Game(game)
    paths = spec.template_paths()
    blobs = g.read_many(paths)
    fixture = {}
    for p in paths:
        data = blobs[p]
        if filedb.write(filedb.parse(data), keep_count=False) != data:
            raise SystemExit(f"round trip differs for {p}")
        out, info = patch(data)
        dest = ROOT / "mod" / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(out)
        info.update(archive=g.newest[p].name, vanilla_sha256=hashlib.sha256(data).hexdigest(),
                    shipped_sha256=hashlib.sha256(out).hexdigest())
        fixture[p] = info
        print(p, "slot", info["index"], info["position"])
    (ROOT / "tests/fixtures").mkdir(parents=True, exist_ok=True)
    (ROOT / "tests/fixtures/templates.json").write_text(json.dumps(fixture, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
