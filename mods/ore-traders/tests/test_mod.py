"""Static checks for the Ore Traders mod. They need no game files and no Git LFS content (the checks of
the island _gamedata files skip when those are LFS pointers). They prove the files are well-formed and
consistent with tests/fixtures/*.json (written by tools/islands.py and tools/templates.py from the game
files); they do NOT prove the game accepts them. README "Status" lists what was seen in game.
"""
import hashlib
import json
import os
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD = ROOT / "mod"
ASSETS = MOD / "data/base/config/export/assets.xml"
FIXTURES = ROOT / "tests/fixtures"
sys.path.insert(0, str(ROOT / "tools"))
import filedb  # noqa: E402
import package  # noqa: E402
import rda  # noqa: E402
import rda_pack  # noqa: E402
import spec  # noqa: E402
import templates  # noqa: E402

TEMPLATES = json.loads((FIXTURES / "templates.json").read_text(encoding="utf-8"))
ISLANDS = json.loads((FIXTURES / "islands.json").read_text(encoding="utf-8"))
NEW_RANGE = range(2002000100, 2002000200)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def lfs_pointer(path):
    return package.is_lfs_pointer(path)


def assets_root():
    return ET.parse(ASSETS).getroot()


def new_assets():
    return {a.findtext("Values/Standard/GUID"): a for a in assets_root().findall("Asset")}


class ModInfo(unittest.TestCase):
    def test_modinfo(self):
        m = json.loads((MOD / "modinfo.json").read_text(encoding="utf-8"))
        self.assertEqual(m["ModID"], spec.MOD_ID)
        self.assertEqual(m["Version"], spec.VERSION)
        self.assertEqual(m["Anno"], 8)
        self.assertTrue(m["GameSetup"]["RequiresNewGame"])
        self.assertIn("ows-aristarchus", m["Dependencies"]["Incompatible"])
        self.assertEqual(m["AssetsPath"], "data/base/config/export/assets.xml")
        for k in ("Require", "Optional"):
            self.assertLessEqual(set(m["Dependencies"][k]), set(m["Dependencies"]["LoadAfter"]))

    def test_changelog_has_version(self):
        self.assertIn(f"## {spec.VERSION}\n", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))


class Assets(unittest.TestCase):
    def test_only_expected_toplevel(self):
        root = assets_root()
        self.assertEqual(root.tag, "ModOps")
        ops = root.findall("ModOp")
        self.assertEqual(ops[0].get("Add"), "/AssetList/Groups[last()]")
        targets = sorted({o.get("GUID") for o in ops[1:]})
        self.assertEqual(targets, sorted({spec.DIFFICULTY_SETTINGS, "154547", "30930"}))
        for o in ops[1:]:
            self.assertTrue(o.get("Condition", "").startswith("!"), "every list Add is idempotent")

    def test_new_guids(self):
        guids = list(new_assets())
        self.assertEqual(len(guids), len(set(guids)))
        for g in guids:
            self.assertIn(int(g), NEW_RANGE)
        self.assertEqual(len(guids), 4 * len(spec.TRADERS))

    def test_traders(self):
        A = new_assets()
        for key, t in spec.TRADERS.items():
            with self.subTest(key):
                a = A[t["trader"]]
                v = a.find("Values")
                self.assertEqual(a.findtext("BaseAssetGUID"), t["base_trader"])
                self.assertEqual(v.findtext("Text/OasisId"), t["lines"]["name"])
                self.assertEqual(v.findtext("Object/DefaultProfile"), t["trader"])
                self.assertEqual(v.findtext("Participant/QuestStarterObject"), t["lighthouse"])
                self.assertEqual(v.findtext("Participant/InfoCornerDescription"), t["lines"]["description"])
                self.assertEqual(v.findtext("Trader/KontorBuilding"), t["harbour"])
                tiers = v.findall("Trader/OfferedGoods/Item")
                self.assertEqual([i.findtext("UnlockCondition") or "" for i in tiers], t["base_tiers"])
                for tier in tiers:
                    goods = [(g.findtext("Good"), g.findtext("ProductionPerMinute"), g.findtext("Limit"))
                             for g in tier.findall("Goods/Item")]
                    self.assertEqual(goods, [(o, spec.PRODUCTION_PER_MINUTE, spec.LIMIT) for o in t["ores"]])
                preferred = {g.findtext("Good") for g in v.findall("Trader/PreferredGoods/Item")}
                self.assertFalse(preferred & set(t["ores"]), "a trader never offers a good it prefers")
                self.assertEqual(v.findtext("ThirdParty/AllowedRegions"), t["region"])
                self.assertEqual(v.findtext("ThirdParty/IslandPlacement"), "InFirstSessionUnique")
                self.assertEqual({e.text for e in v.iter("PredefinedCityName")}, {t["lines"]["city"]})

    def test_ores_are_known(self):
        for t in spec.TRADERS.values():
            self.assertLessEqual(set(t["ores"]), set(spec.ORES))
            self.assertEqual(len(t["ores"]), len(set(t["ores"])))

    def test_harbour_lighthouse_island(self):
        A = new_assets()
        for key, t in spec.TRADERS.items():
            with self.subTest(key):
                h, l, r = A[t["harbour"]], A[t["lighthouse"]], A[t["random_island"]]
                self.assertEqual(h.findtext("BaseAssetGUID"), t["base_harbour"])
                self.assertEqual(h.findtext("Values/Object/DefaultProfile"), t["trader"])
                self.assertEqual(h.findtext("Values/Object/AssignDefaultProfile"), "1")
                self.assertIsNotNone(h.find("Values/Object/Variations/Item/Filename"))
                self.assertEqual(h.findtext("Values/Text/OasisId"), t["lines"]["harbour"])
                self.assertEqual(l.findtext("BaseAssetGUID"), t["base_lighthouse"])
                self.assertEqual(l.findtext("Values/Object/DefaultProfile"), t["trader"])
                self.assertEqual(l.findtext("Values/Text/OasisId"), t["lines"]["lighthouse"])
                self.assertEqual(r.findtext("Template"), "RandomIsland")
                ri = r.find("Values/RandomIsland")
                self.assertEqual(ri.findtext("IslandType"), "ThirdParty")
                self.assertEqual(ri.findtext("IslandRegion"), t["region"])
                self.assertEqual(ri.findtext("IslandDifficulty"), "Normal;Hard")
                self.assertEqual(ri.findtext("ThirdPartyProfile"), t["trader"])
                self.assertTrue((MOD / ri.findtext("FilePath")).is_file())

    def test_difficulty_settings_and_pools(self):
        adds = {(o.get("GUID"), o.get("Add"), o.findtext("Item/Profile") or o.findtext("Item/Asset"))
                for o in assets_root().findall("ModOp")}
        for t in spec.TRADERS.values():
            for lst in ("AvailableThirdParties", "NormalAutoParticipants"):
                self.assertIn((spec.DIFFICULTY_SETTINGS, f"DifficultySettings/{lst}", t["trader"]), adds)
            self.assertIn(("154547", "AssetPool/AssetList", t["trader"]), adds)
            self.assertIn(("30930", "AssetPool/AssetList", t["harbour"]), adds)


class Texts(unittest.TestCase):
    def test_all_languages(self):
        used = {t["lines"][k] for t in spec.TRADERS.values() for k in t["lines"]}
        referenced = set(re.findall(r"<(?:OasisId|InfoCornerDescription|PredefinedCityName)>(\d+)<",
                                    ASSETS.read_text(encoding="utf-8")))
        self.assertEqual(referenced, used)
        for lang in spec.LANGS:
            with self.subTest(lang):
                root = ET.parse(MOD / f"data/base/config/gui/texts_{lang}.xml").getroot()
                lines = {t.findtext("LineId"): t.findtext("Text") for t in root.iter("Text") if t.findtext("LineId")}
                self.assertEqual(set(lines), used)
                self.assertTrue(all(v and v.strip() for v in lines.values()))
                for line in lines:
                    self.assertIn(int(line), NEW_RANGE)


class FileDB(unittest.TestCase):
    def test_round_trip_shipped(self):
        for p in list(TEMPLATES) + [f"{spec.DATA_DIR}/islands/{t['island']['name']}/{t['island']['name']}.a7minfo"
                                    for t in spec.TRADERS.values()]:
            with self.subTest(p):
                d = (MOD / p).read_bytes()
                self.assertEqual(filedb.write(filedb.parse(d), keep_count=False), d)


class Templates(unittest.TestCase):
    def test_all_45(self):
        self.assertEqual(sorted(TEMPLATES), sorted(spec.template_paths()))
        self.assertEqual(len(TEMPLATES), 45)

    def test_one_element_changed(self):
        for p, f in TEMPLATES.items():
            with self.subTest(p):
                data = (MOD / p).read_bytes()
                self.assertEqual(sha(data), f["shipped_sha256"])
                doc = filedb.parse(data)
                elems = templates.elements(doc)
                self.assertEqual(len(elems), f["elements"])
                third = [e for e in elems if e["type_id"] == spec.ISLAND_TYPE_THIRD_PARTY]
                self.assertEqual(len(third), f["third_party_before"] + 1)
                e = elems[f["index"]]
                self.assertEqual(list(e["position"]), f["position"])
                self.assertEqual(e["element_type"], 1)
                self.assertFalse(e["has_size"] or e["fixed"])
                self.assertTrue(templates.inside(e["position"], templates.initial_area(doc)))
                # Undo the one change: the result is the vanilla file, byte for byte.
                self.assertEqual(len(e["type_node"].kids), 1)
                e["type_node"].kids.clear()
                self.assertEqual(sha(filedb.write(doc, keep_count=False)), f["vanilla_sha256"])


class Islands(unittest.TestCase):
    def a7m(self, t):
        n = t["island"]["name"]
        return MOD / f"{spec.DATA_DIR}/islands/{n}/{n}.a7m"

    def test_a7m(self):
        for key, t in spec.TRADERS.items():
            with self.subTest(key):
                fx = ISLANDS[key]
                p = self.a7m(t)
                data = p.read_bytes()
                rel = p.relative_to(MOD).as_posix()
                self.assertEqual(sha(data), fx["files"][rel]["sha256"])
                inner = rda_pack.unpack(data)
                self.assertEqual([n for n, _ in inner], ["gamedata.data", "rd3d.data"])
                self.assertEqual(rda_pack.pack(inner), data)
                self.assertEqual(sha(inner[0][1]), fx["gamedata_sha256"])
                self.assertEqual(sha(inner[1][1]), fx["rd3d_sha256"])
                with open(p, "rb") as fh:  # the reader used by the other hub tools agrees
                    read = [(n, rda.read(fh, o, c, s, fl, mr)) for n, o, c, s, ts, fl, mr in rda.entries(fh)]
                self.assertEqual(read, inner)

    def test_ids_in_island(self):
        for key, t in spec.TRADERS.items():
            with self.subTest(key):
                gd = rda_pack.unpack(self.a7m(t).read_bytes())[0][1]
                doc = filedb.parse(gd)
                amd = doc.first(doc.root, "GameSessionManager", "AreaManagerData")
                guids, owners = [], []
                for area in (k for k in amd.kids if not k.is_attr()):
                    raw = doc.first(area, "Data").value
                    self.assertEqual(filedb.ints(doc.first(area, "ByteCount"))[0], len(raw))
                    sub = filedb.parse(raw)

                    def walk(n):
                        for k in n.kids:
                            if k.is_attr():
                                if sub.name(k) == "guid" and len(k.value) == 4:
                                    guids.append(filedb.ints(k)[0])
                                if sub.name(k) == "OwnerProfile" and len(k.value) == 4:
                                    owners.append(filedb.ints(k)[0])
                            else:
                                walk(k)
                    walk(sub.root)
                for base in ("base_harbour", "base_lighthouse"):
                    self.assertNotIn(int(t[base]), guids)
                for new in ("harbour", "lighthouse"):
                    self.assertEqual(guids.count(int(t[new])), 1)
                for g in t["island"]["remove"]:
                    self.assertNotIn(int(g), guids)
                self.assertNotIn(int(t["base_trader"]), owners)
                self.assertEqual(owners.count(int(t["trader"])), ISLANDS[key]["our_id_counts"][t["trader"]])

    def test_a7minfo_and_a7me(self):
        for key, t in spec.TRADERS.items():
            with self.subTest(key):
                n = t["island"]["name"]
                base = MOD / f"{spec.DATA_DIR}/islands/{n}"
                self.assertTrue((base / f"{n}.a7me").is_file())
                doc = filedb.parse((base / f"{n}.a7minfo").read_bytes())
                src = doc.first(doc.root, "MapSource", "SourceMap").value.decode("utf-16-le")
                self.assertEqual(src, f"{spec.DATA_DIR}/islands/{n}/{n}.a7me".replace("/", "\\"))

    def test_gamedata_files(self):
        for key, t in spec.TRADERS.items():
            n = t["island"]["name"]
            prefix = f"{spec.DATA_DIR}/islands/{n}/_gamedata/{n}/"
            want = {p: f for p, f in ISLANDS[key]["files"].items() if p.startswith(prefix)}
            have = {p.relative_to(MOD).as_posix() for p in (MOD / prefix).rglob("*") if p.is_file()}
            self.assertEqual(have, set(want), key)
            self.assertGreater(len(want), 300)
            pointers = 0
            for p, f in want.items():
                path = MOD / p
                if lfs_pointer(path):
                    pointers += 1
                    continue
                self.assertEqual(path.stat().st_size, f["size"], p)
                self.assertEqual(sha(path.read_bytes()), f["sha256"], p)
            if pointers:
                self.skipTest(f"{pointers} _gamedata files are Git LFS pointers (run `git lfs pull`)")

    def test_gitattributes_tracks_gamedata(self):
        attrs = (ROOT.parent.parent / ".gitattributes").read_text(encoding="utf-8")
        self.assertIn("mods/ore-traders/mod/data/ore-traders/islands/**/_gamedata/** filter=lfs", attrs)


class RdaPack(unittest.TestCase):
    def test_round_trip(self):
        files = [("a.data", b"x" * 1000), ("b.data", bytes(range(256)) * 10), ("empty.data", b"")]
        self.assertEqual(rda_pack.unpack(rda_pack.pack(files)), files)


@unittest.skipUnless(os.environ.get("ANNO117_GAME"), "set ANNO117_GAME to the game folder to run against the game files")
class AgainstGameFiles(unittest.TestCase):
    """The writers reproduce every vanilla file byte for byte, and the tools regenerate the shipped files."""

    @classmethod
    def setUpClass(cls):
        import gamefiles
        cls.game = gamefiles.Game(os.environ["ANNO117_GAME"])

    def test_filedb_round_trip_all_a7tinfo(self):
        paths = self.game.paths(r"provinces/.*\.a7tinfo$")
        self.assertGreaterEqual(len(paths), 51)
        for p, d in self.game.read_many(paths).items():
            with self.subTest(p):
                self.assertEqual(filedb.write(filedb.parse(d), keep_count=False), d)

    def test_rda_pack_round_trip_trader_islands(self):
        paths = self.game.paths(r"islands/3rdparty/[^/]+/[^/]+\.a7m$")
        self.assertGreaterEqual(len(paths), 6)
        for p, d in self.game.read_many(paths).items():
            with self.subTest(p):
                files = rda_pack.unpack(d)
                self.assertEqual(rda_pack.pack(files), d)
                for n, b in files:
                    self.assertEqual(filedb.write(filedb.parse(b), keep_count=False), b)

    def test_templates_regenerate(self):
        blobs = self.game.read_many(list(TEMPLATES))
        for p, f in TEMPLATES.items():
            with self.subTest(p):
                self.assertEqual(sha(blobs[p]), f["vanilla_sha256"])
                out, info = templates.patch(blobs[p])
                self.assertEqual(sha(out), f["shipped_sha256"])
                self.assertEqual(info["index"], f["index"])

    def test_islands_regenerate(self):
        import islands
        with tempfile.TemporaryDirectory() as d:
            for key, t in spec.TRADERS.items():
                with self.subTest(key):
                    got = islands.build(self.game, key, t, Path(d))
                    self.assertEqual(got, ISLANDS[key])


class Package(unittest.TestCase):
    def test_reproducible_zip(self):
        if any(lfs_pointer(p) for p in MOD.rglob("*") if p.is_file()):
            self.skipTest("Git LFS pointers present")
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            a, b = package.build(Path(d1)), package.build(Path(d2))
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(a) as z:
                names = z.namelist()
            self.assertIn("[Gameplay] Ore Traders/modinfo.json", names)
            self.assertIn("[Gameplay] Ore Traders/data/base/config/export/assets.xml", names)


if __name__ == "__main__":
    unittest.main()
