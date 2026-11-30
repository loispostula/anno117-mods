#!/usr/bin/env python3
"""Regenerate the two trader islands of the mod from the game files.

    python3 tools/islands.py "<steam>/steamapps/common/Anno 117 - Pax Romana"

For each island in spec.TRADERS (copy of Diana's island for Latium, of the Procurator's for Albion):

- _gamedata/<vanilla name>/** (terrain meshes, material/normal/tint maps, map images) is copied unchanged
  to mod/data/ore-traders/islands/<name>/_gamedata/<name>/**. Every vanilla .a7m has its _gamedata folder
  next to it under its own name, and the .a7m does not name it, so the copy moves with it.
- <name>.a7me is copied unchanged.
- <name>.a7minfo: MapSource/SourceMap (UTF-16 path of the .a7me) points to the copy; nothing else changes.
- <name>.a7m (RDA v2.2: gamedata.data + rd3d.data): rd3d.data unchanged. gamedata.data holds one nested
  FileDB per area in GameSessionManager/AreaManagerData/<area>/Data (byte length in ByteCount). In it,
  AreaObjectManager/{GameObject,EditorObject,...}/objects/<object>:
    * guid == base harbour   -> our harbour; guid == base quest lighthouse -> our lighthouse
    * guid in island["remove"] -> object dropped (only objects whose ID appears nowhere else in the area)
    * every OwnerProfile == base trader -> our trader
  ByteCount is updated. The repacked archive is checked by reading it back.

Writes the files under mod/ and tests/fixtures/islands.json (hashes, file list and the change log the
tests compare against).
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import filedb  # noqa: E402
import rda_pack  # noqa: E402
import spec  # noqa: E402


def sha(b):
    return hashlib.sha256(b).hexdigest()


def object_lists(sub):
    aom = sub.first(sub.root, "AreaObjectManager")
    for kind in aom.kids:
        if kind.is_attr():
            continue
        objs = sub.first(kind, "objects")
        if objs is not None:
            yield sub.name(kind), objs


def int_of(sub, obj, name):
    a = sub.first(obj, name)
    return filedb.ints(a)[0] if a is not None and filedb.ints(a) else None


def patch_area(raw, owner_map, guid_map, remove, log, area_no):
    sub = filedb.parse(raw)
    for kind, objs in object_lists(sub):
        keep = []
        for obj in objs.kids:
            g = int_of(sub, obj, "guid")
            if g is not None and g in remove:
                idb = sub.first(obj, "ID").value
                if raw.count(idb) != 1:
                    raise SystemExit(f"object {g} is referenced elsewhere, not removed")
                log.append(f"area {area_no} {kind}: removed object guid {g}")
                continue
            if g in guid_map:
                filedb.set_int(sub.first(obj, "guid"), guid_map[g])
                log.append(f"area {area_no} {kind}: guid {g} -> {guid_map[g]}")
            keep.append(obj)
        objs.kids = keep

    counts = {}

    def walk(node):
        for k in node.kids:
            if k.is_attr():
                if sub.name(k) == "OwnerProfile" and len(k.value) == 4 and filedb.ints(k)[0] in owner_map:
                    old = filedb.ints(k)[0]
                    filedb.set_int(k, owner_map[old])
                    counts[old] = counts.get(old, 0) + 1
            else:
                walk(k)
    walk(sub.root)
    for old, n in sorted(counts.items()):
        log.append(f"area {area_no}: OwnerProfile {old} -> {owner_map[old]} x{n}")
    return filedb.write(sub, keep_count=False)


def patch_gamedata(data, owner_map, guid_map, remove, log):
    doc = filedb.parse(data)
    amd = doc.first(doc.root, "GameSessionManager", "AreaManagerData")
    for area_no, area in enumerate(k for k in amd.kids if not k.is_attr()):
        d = doc.first(area, "Data")
        d.value = patch_area(d.value, owner_map, guid_map, remove, log, area_no)
        filedb.set_int(doc.first(area, "ByteCount"), len(d.value))
    return filedb.write(doc, keep_count=False)


def remaining_ids(data, ids):
    """Count int32 attribute values equal to one of ids, including inside nested FileDB blobs."""
    hits = {}

    def walk(doc, node):
        for k in node.kids:
            if k.is_attr():
                if len(k.value) > 1000 and filedb.is_filedb(k.value):
                    sub = filedb.parse(k.value)
                    walk(sub, sub.root)
                elif len(k.value) == 4 and filedb.ints(k)[0] in ids:
                    hits[filedb.ints(k)[0]] = hits.get(filedb.ints(k)[0], 0) + 1
            else:
                walk(doc, k)
    doc = filedb.parse(data)
    walk(doc, doc.root)
    return hits


def build(game, key, t, out_root=ROOT / "mod"):
    isl = t["island"]
    src, src_name, name = isl["src"], isl["src"].rsplit("/", 1)[1], isl["name"]
    dest_rel = f"{spec.DATA_DIR}/islands/{name}"
    dest = out_root / dest_rel
    paths = game.paths("^" + src.replace(".", r"\.") + "/")
    blobs = game.read_many(paths)
    owner_map = {int(t["base_trader"]): int(t["trader"])}
    guid_map = {int(t["base_harbour"]): int(t["harbour"]), int(t["base_lighthouse"]): int(t["lighthouse"])}
    remove = {int(g) for g in isl["remove"]}
    log, files = [], {}

    def put(rel, data):
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        files[f"{dest_rel}/{rel}"] = {"size": len(data), "sha256": sha(data)}

    gd_prefix = f"{src}/_gamedata/{src_name}/"
    for p in paths:
        if p.startswith(gd_prefix):
            put(f"_gamedata/{name}/{p[len(gd_prefix):]}", blobs[p])
        elif p.startswith(f"{src}/_gamedata/"):
            raise SystemExit(f"unexpected _gamedata entry {p}")
    put(f"{name}.a7me", blobs[f"{src}/{src_name}.a7me"])

    info = filedb.parse(blobs[f"{src}/{src_name}.a7minfo"])
    sm = info.first(info.root, "MapSource", "SourceMap")
    if sm is not None:
        old = sm.value.decode("utf-16-le")
        sm.value = (dest_rel.replace("/", "\\") + f"\\{name}.a7me").encode("utf-16-le")
        log.append(f"a7minfo SourceMap {old} -> {sm.value.decode('utf-16-le')}")
    put(f"{name}.a7minfo", filedb.write(info, keep_count=False))

    a7m = blobs[f"{src}/{src_name}.a7m"]
    inner = rda_pack.unpack(a7m)
    if rda_pack.pack(inner) != a7m:
        raise SystemExit("vanilla .a7m does not round-trip through rda_pack")
    names = [n for n, _ in inner]
    if names != ["gamedata.data", "rd3d.data"]:
        raise SystemExit(f"unexpected .a7m content {names}")
    gd = patch_gamedata(inner[0][1], owner_map, guid_map, remove, log)
    left = remaining_ids(gd, set(owner_map) | set(guid_map) | remove)
    if left:
        raise SystemExit(f"base ids left in {name}: {left}")
    new = rda_pack.pack([("gamedata.data", gd), ("rd3d.data", inner[1][1])])
    if rda_pack.unpack(new) != [("gamedata.data", gd), ("rd3d.data", inner[1][1])]:
        raise SystemExit("repacked .a7m does not read back")
    put(f"{name}.a7m", new)
    ours = remaining_ids(gd, set(owner_map.values()) | set(guid_map.values()))
    return {
        "source": src, "source_a7m_archive": game.newest[f"{src}/{src_name}.a7m"].name,
        "source_a7m_sha256": sha(a7m), "gamedata_sha256": sha(gd), "rd3d_sha256": sha(inner[1][1]),
        "changes": log, "our_id_counts": {str(k): v for k, v in sorted(ours.items())},
        "files": dict(sorted(files.items())),
    }


def main(game_dir):
    import gamefiles
    game = gamefiles.Game(game_dir)
    out = {}
    for key, t in spec.TRADERS.items():
        out[key] = build(game, key, t)
        print(key, len(out[key]["files"]), "files")
        for line in out[key]["changes"]:
            print("  ", line)
    (ROOT / "tests/fixtures").mkdir(parents=True, exist_ok=True)
    (ROOT / "tests/fixtures/islands.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
