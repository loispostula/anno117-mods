#!/usr/bin/env python3
"""Regenerate mod/data/base/config/export/assets.xml and the 12 texts files from the game files.

    python3 tools/generate.py "<steam>/steamapps/common/Anno 117 - Pax Romana"

New assets are children (BaseAssetGUID) of the vanilla trader, harbour and quest lighthouse, like the
vanilla campaign trader Julia (41986, child of Diana 32777). Every property block a child overrides is
copied whole from the vanilla base and then changed, so the result is the same whether the game merges a
child block field by field or replaces it. Lists the child overrides (Trader/OfferedGoods) keep the base
list's length per level, so they also read the same if the game patches lists item by item.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import spec  # noqa: E402

ASSETS = ROOT / "mod/data/base/config/export/assets.xml"
GUI = ROOT / "mod/data/base/config/gui"
TRADER_POOL = "154547"   # Asset Pool All Traders (vanilla holds every trader)
KONTOR_POOL = "30930"    # AP All Kontors Player + NPC (vanilla holds every NPC harbour)


def vanilla_values(xml, guid):
    """<Values> element of a vanilla asset, from the raw assets.xml text."""
    m = re.search(r"<Standard>\s*<GUID>%s</GUID>" % guid, xml)
    start = xml.rfind("<Asset>", 0, m.start())
    depth = 0
    for mm in re.compile(r"<(/?)Asset>").finditer(xml, start):
        depth += -1 if mm.group(1) else 1
        if depth == 0:
            asset = ET.fromstring(xml[start:mm.end()])
            break
    if asset.find("BaseAssetGUID") is not None:
        raise SystemExit(f"{guid} is itself a child asset")
    return asset.find("Values")


def block(values, name):
    b = values.find(name)
    if b is None:
        raise SystemExit(f"vanilla block {name} missing")
    return b


def sub(parent, tag, text=None):
    e = ET.SubElement(parent, tag)
    if text is not None:
        e.text = text
    return e


def set_text(parent, path, text):
    e = parent.find(path)
    if e is None:
        raise SystemExit(f"{path} missing")
    e.text = text


def child_asset(base, values_blocks):
    a = ET.Element("Asset")
    sub(a, "BaseAssetGUID", base)
    v = sub(a, "Values")
    for b in values_blocks:
        v.append(b)
    return a


def standard(values, guid, name):
    s = block(values, "Standard")
    set_text(s, "GUID", guid)
    set_text(s, "Name", name)
    return s


def text_block(line):
    t = ET.Element("Text")
    sub(t, "OasisId", line)
    return t


def offered_goods(t):
    og = ET.Element("OfferedGoods")
    for cond in t["base_tiers"]:
        item = sub(og, "Item")
        if cond:
            sub(item, "UnlockCondition", cond)
        goods = sub(item, "Goods")
        for g in t["ores"]:
            gi = sub(goods, "Item")
            sub(gi, "Good", g)
            sub(gi, "ProductionPerMinute", spec.PRODUCTION_PER_MINUTE)
            sub(gi, "Limit", spec.LIMIT)
    return og


def trader_assets(xml, key, t):
    name = spec.NAMES[key]["name"]
    base = vanilla_values(xml, t["base_trader"])
    tiers = [it.findtext("UnlockCondition") or "" for it in base.findall("Trader/OfferedGoods/Item")]
    if tiers != t["base_tiers"]:
        raise SystemExit(f"{t['base_trader']} tiers changed: {tiers}")
    if max(len(it.findall("Goods/Item")) for it in base.findall("Trader/OfferedGoods/Item")) > len(t["ores"]):
        raise SystemExit("a vanilla tier has more goods than the ore list")
    if set(t["ores"]) & {g.findtext("Good") for g in base.findall("Trader/PreferredGoods/Item")}:
        raise SystemExit("an ore is a preferred good of the base trader (never offered)")

    participant = block(base, "Participant")
    set_text(participant, "Portrait", t["portrait"])
    set_text(participant, "InfoCornerDescription", t["lines"]["description"])
    set_text(participant, "QuestStarterObject", t["lighthouse"])
    obj = block(base, "Object")
    set_text(obj, "DefaultProfile", t["trader"])
    trader = block(base, "Trader")
    old = trader.find("OfferedGoods")
    trader.insert(list(trader).index(old), offered_goods(t))
    trader.remove(old)
    set_text(trader, "KontorBuilding", t["harbour"])
    third = block(base, "ThirdParty")
    for e in third.iter("PredefinedCityName"):
        e.text = t["lines"]["city"]
    if third.findtext("AllowedRegions") != t["region"] or third.findtext("IslandPlacement") != "InFirstSessionUnique":
        raise SystemExit("unexpected ThirdParty block")
    st = standard(base, t["trader"], f"Ore Trader {t['region']} ({name}) (ore-traders)")
    set_text(st, "IconFilename", t["portrait_icon"])
    trader_a = child_asset(t["base_trader"], [
        st,
        text_block(t["lines"]["name"]), participant, obj, trader, third])

    hb = vanilla_values(xml, t["base_harbour"])
    hobj = block(hb, "Object")
    set_text(hobj, "DefaultProfile", t["trader"])
    harbour_a = child_asset(t["base_harbour"], [
        standard(hb, t["harbour"], f"Harbor Ore Trader {t['region']} ({name}) (ore-traders)"),
        text_block(t["lines"]["harbour"]), hobj])

    lb = vanilla_values(xml, t["base_lighthouse"])
    lobj = block(lb, "Object")
    set_text(lobj, "DefaultProfile", t["trader"])
    light_a = child_asset(t["base_lighthouse"], [
        standard(lb, t["lighthouse"], f"Harbor Ore Trader {t['region']} QuestObject Lighthouse ({name}) (ore-traders)"),
        text_block(t["lines"]["lighthouse"]), lobj])

    isl = t["island"]
    ri = ET.Element("Asset")
    sub(ri, "Template", "RandomIsland")
    v = sub(ri, "Values")
    st = sub(v, "Standard")
    sub(st, "GUID", t["random_island"])
    sub(st, "Name", f"{isl['name']}_random_island_3rdparty (ore-traders)")
    r = sub(v, "RandomIsland")
    sub(r, "FilePath", f"{spec.DATA_DIR}/islands/{isl['name']}/{isl['name']}.a7m")
    sub(r, "IslandRegion", t["region"])
    sub(r, "IslandDifficulty", "Normal;Hard")
    sub(r, "IslandType", "ThirdParty")
    sub(r, "ThirdPartyProfile", t["trader"])
    return [trader_a, harbour_a, light_a, ri]


def add_op(guid, path, cond_path, item_tag, value):
    op = ET.Element("ModOp", {"GUID": guid, "Add": path, "Condition": f"!{path}/Item[{cond_path}='{value}']"})
    it = sub(op, "Item")
    sub(it, item_tag, value)
    return op


def indent(e):
    ET.indent(e, space="  ")
    return ET.tostring(e, encoding="unicode")


def assets_xml(xml):
    parts = ['<ModOps>',
             '  <!-- Ore Traders (ore-traders-postula). Generated by tools/generate.py from the game files; do not edit. -->',
             '  <ModOp Add="/AssetList/Groups[last()]"><Group><Assets /></Group></ModOp>  '
             '<!-- loader workaround: needed once before Asset ModOps -->']
    for key, t in spec.TRADERS.items():
        parts.append(f"  <!-- {spec.NAMES[key]['name']} ({t['region']}): trader, harbour, quest lighthouse, island -->")
        for a in trader_assets(xml, key, t):
            parts.append("\n".join("  " + line for line in indent(a).splitlines()))
    def emit(ops):
        parts.extend("\n".join("  " + line for line in indent(o).splitlines()) for o in ops)

    parts.append("  <!-- New game setup: the traders exist and can get an island (DifficultySettings 2002450). -->")
    emit([add_op(spec.DIFFICULTY_SETTINGS, f"DifficultySettings/{lst}", "Profile", "Profile", t["trader"])
          for t in spec.TRADERS.values() for lst in ("AvailableThirdParties", "NormalAutoParticipants")])
    parts.append("  <!-- Same pools as the vanilla traders and harbours (quests: meet a trader, deliver to a kontor). -->")
    emit([add_op(pool, "AssetPool/AssetList", "Asset", "Asset", t[k])
          for t in spec.TRADERS.values() for pool, k in ((TRADER_POOL, "trader"), (KONTOR_POOL, "harbour"))])
    parts.append("</ModOps>")
    return "\n".join(parts) + "\n"


def texts_xml(lang):
    root = ET.Element("ModOps")
    op = sub(root, "ModOp", None)
    op.set("Add", "/TextExport/Texts[1]")
    for line, text in spec.texts(lang):
        t = sub(op, "Text")
        sub(t, "LineId", line)
        sub(t, "Text", text)
    return indent(root) + "\n"


def main(game):
    import gamefiles
    g = gamefiles.Game(game)
    xml = g.read("data/base/config/export/assets.xml").decode("utf-8")
    ASSETS.parent.mkdir(parents=True, exist_ok=True)
    ASSETS.write_text(assets_xml(xml), encoding="utf-8")
    GUI.mkdir(parents=True, exist_ok=True)
    for lang in spec.LANGS:
        (GUI / f"texts_{lang}.xml").write_text(texts_xml(lang), encoding="utf-8")
    print(ASSETS)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
