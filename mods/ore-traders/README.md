# Anno 117: Ore Traders

Mod for Anno 117: Pax Romana. Adds one new NPC trader in Latium and one in Albion, each on his own island, selling the raw ores and stone of his region.

**Status: 0.2.0, early release.** 0.2.0 only moves the GUIDs to a reserved range and gives each trader his own portrait; it is not yet seen in game. Seen in game with 0.1.0 (game 3.0.1, new Latium and Albion games; a tester also saw both traders on a new game with Prophecies of Ash): the mod loads with no warning, Metallarius (Fodinae) and Gobannix (Dun Gobann) get their own island with a working harbour, the terrain renders, and the vanilla traders and the pirate keep their islands. Not yet seen in game: the ore offers and their refill, which only show once the player's city has unlocked them. The asset patch also runs through the mod loader's own patch engine (`xmltest`) on the vanilla `assets.xml` of game 3.0 with no warning. The island and map files are byte-level copies of vanilla files with the changes listed in [Evidence](#evidence).

## What it adds

| | Latium | Albion |
|---|---|---|
| Trader | **Metallarius** `2002000100` (child of Diana `32777`) | **Gobannix** `2002000110` (child of Procurator Corvinus `27124`) |
| City name | Fodinae | Dun Gobann |
| Sells | Coal `2085`, Iron Ore `2080`, Limestone `2078`, Uncut Marble `2084`, Minerals `8563`, Gold Ore `31697`, Silica `2091`, Salt `2090` | Coal `2085`, Iron Ore `2080`, Limestone `2078`, Silver Ore `2079`, Tin Ore `2100`, Copper Ore `2099`, Granite Block `2101`, Silica `2091` |
| Harbour | `2002000101` (child of Diana's harbour `33047`, same model) | `2002000111` (child of the Procurator's harbour `37203`, same model) |
| Quest lighthouse | `2002000102` (child of `39476`) | `2002000112` (child of `39478`) |
| Island | `data/ore-traders/islands/ore_traders_latium/`: copy of Diana's island `roman_island_3rdparty_trader_01` | `data/ore-traders/islands/ore_traders_albion/`: copy of the Procurator's island `celtic_island_3rdparty_trader_01` |
| RandomIsland | `2002000103` (ThirdParty, Roman, Normal;Hard) | `2002000113` (ThirdParty, Celtic, Normal;Hard) |

- Each good refills **1 per minute up to 50**, in every stock level of the trader (the base trader's levels and unlock conditions are kept: 4 in Latium, 7 in Albion).
- Own portrait: Metallarius uses Portrait `38942` (Roman Equites resident; the equites leased the Roman mines), Gobannix Portrait `38959` (Celtic Smith resident). No vanilla trader, pirate or rival uses either.
- Buying, prices, items, ships, contracts, voice lines and colour are the base trader's (Diana, Procurator). Name, description, city name, harbour and lighthouse names are new (LineIds `2002000105`–`2002000109`, `2002000115`–`2002000119`, 12 languages; English, French, German proofread, others best effort).
- Both traders join DifficultySettings `2002450` `AvailableThirdParties` and `NormalAutoParticipants` (new games), the trader pool `154547` and the NPC kontor pool `30930`, like the vanilla traders.
- **Map templates:** in each of the 15 Latium, 15 Latium enlarged (Prophecies of Ash, `dlc01`) and 15 Albion pool templates, one Normal small island slot becomes a third-party slot, so a map has room for three traders (vanilla: two traders and one pirate). The slot is the Normal small one farthest from the starter, trader and pirate slots, and inside the initial playable area on the enlarged maps.

Not changed: the campaign maps, Aegyptus (see [Unresolved issues](#unresolved-issues)), the vanilla traders and islands.

## Compatibility

| Mod | ModID | Relation |
|---|---|---|
| Aristarchus - Trader of Specialists | `ows-aristarchus` | **Incompatible**: ships the same 15 Latium `.a7tinfo` files |
| NPC Traders Sell All Finished Goods (hub) | `traders-sell-all-goods-postula` | Compatible: it patches the nine vanilla traders only |
| Pharos of Dubris (antalj) | `pharos-of-dubris-antalj` | Compatible since 0.2.0. With 0.1.0 the traders never appeared: both mods used GUIDs `2001004300` and `2001004310` |

Any mod that replaces the same map template files (`data/base/provinces/{roman,celtic}/templates/pool/*.a7tinfo`, `data/dlc01/provinces/roman/templates/pool/*.a7tinfo`) conflicts: the last loaded wins.

## Installation

1. Download `ore-traders-postula-<version>.zip` from the GitHub Releases.
2. Extract it into `<user documents>/Anno 117 - Pax Romana/mods/`, so you get `mods/[Gameplay] Ore Traders/modinfo.json`.
3. Enable the mod and start a **new** game (Endless / sandbox) with a Latium or Albion start. Existing saves keep their map: the traders will not appear there.

## mod.io

Listing image `media/modio-logo.png` (1920×1080, goods icons from the game via anno-117-calculator) and description `media/modio-description.html` (paste with the editor's source code button). Neither is in the ZIP. Summary (max 250 characters):

> Two new NPC traders on islands of their own: Metallarius in Latium and Gobannix in Albion sell the ores and minerals of their region (coal, iron, gold, silver, tin, copper, marble, granite...). New game required.

Page: [mod.io/g/anno-117-pax-romana/m/ore-traders](https://mod.io/g/anno-117-pax-romana/m/ore-traders) (mod ID `6564726`, in `modio.json`, so tag releases upload there). 0.1.0 was uploaded by hand.

## Unresolved issues

- **Partly tested in game.** Not yet seen: the ore offers and their refill, contracts at the new lighthouses, the 0.2.0 portraits, and the conflict report with Aristarchus.
- **Child assets.** Trader, harbour and lighthouse are children (`BaseAssetGUID`) of the vanilla ones, like the vanilla campaign trader Julia (`41986`, child of Diana). Each overridden block is copied whole from the base, and the stock levels keep the base's count, so the result does not depend on how the game merges child blocks or lists. Untested: whether a child trader keeps the base trader's quests, voice lines and contracts working for the new profile.
- **Island ownership.** The island copies keep the base islands' prebuilt objects. Every `OwnerProfile` of the base trader was changed to the new trader, the harbour and lighthouse objects to the new GUIDs (see Evidence). The game is assumed to bind the prebuilt harbour to the trader through `Trader/KontorBuilding` and the object's `OwnerProfile`, as in the vanilla islands and in Aristarchus.
- **Leftover base-island objects.** The copies keep inert scenery owned by the trader (Latium: campaign quest objects Julia's Temple `52643`, Imperial Villa Sick Wing `87314`, 16 auxilia units; Albion: deprecated Geirr story objects such as the Castrum `55003` and prison cells, soldiers), campaign position markers owned by nobody (`34`), and the Prophecies of Ash markers "Ash Spawnpoint Diana 3/4" (`147683`, `147684`), which may make volcanic ash fall on Metallarius' island too. Only Diana's hidden campaign lighthouse `69186` was removed.
- **Third trader slot.** Third-party slots are filled from the RandomIsland pool of the region; with three slots and three trader islands (two vanilla, one new) each slot should get one. Not verified which trader gets which slot, or what happens if a fourth third-party mod adds an island.
- **Aegyptus: not implemented.** The Egyptian map is a single fixed template (`149712`, `egypt_province_default_01`). 39 of its 40 elements are fixed island files (`MapFilePath`) that tile a continuous river valley, and its `.a7t` (30 MB, 119 MB unpacked) holds the terrain of the whole map (`TerrainManager` 105 MB, `AreaIDs` 9.5 MB). There is no free water slot: a new trader island needs new terrain in the `.a7t`, or a valley piece with a new prebuilt harbour object. Both are binary map editing, not done. A child of Heron (`153067`) would be the base, with an Egyptian ore list Coal, Iron Ore, Limestone, Minerals, Gold Ore, Tin Ore, Copper Ore, Granite Block, Silica.
- **Campaign.** The campaign maps are fixed templates and are not patched; the traders do not appear there.
- **GUID range.** Since 0.2.0, `2002000100`–`2002000199`, inside 2.002.000.000 – 2.002.009.999, the range requested for Loïs Postula on [GuidRanges](https://github.com/anno-mods/GuidRanges). 0.1.0 used `2001004300`–`2001004319` in the shared personal range, and Pharos of Dubris (antalj) 1.5.1 defines `2001004300` and `2001004310` there: loaded after Ore Traders, it replaced both traders, which then never appeared. Games started with 0.1.0 lose the traders on 0.2.0.
- **Size.** The two islands ship their terrain (`_gamedata`, 817 files, 125 MB; the mod ZIP is 48 MB), as every island file needs its own `_gamedata` folder next to it.

## Evidence

All read from game update 3.0 (Steam build 26783132), `maindata/*.rda`, newest copy of each file in archive name order.

- **Island types** (`config/game/datasets.xml`, DataSet `IslandType` 431): 0 Normal, 1 Starter, 2 Decoration, 3 ThirdParty, 4 PirateIsland, 5 CliffIsland, 6 ReservedForPlayer, 7 VolcanicIsland. In the templates, `Element/Config/Type/id` uses these ids (empty = Normal), `Element/Size` the IslandSize ids (none = Small).
- **Every vanilla `.a7m` (146) has `_gamedata/<its name>/` next to it**, and none names that folder inside, so a copied island needs its copied `_gamedata` (Aristarchus does the same).
- **Island patch** (`tools/islands.py`, log in `tests/fixtures/islands.json`). The `.a7m` is an RDA v2.2 archive with `gamedata.data` and `rd3d.data` (FileDB). Per area, `GameSessionManager/AreaManagerData/<area>/Data` is a nested FileDB whose `AreaObjectManager/{GameObject,EditorObject}/objects` hold the prebuilt objects (`guid`, `ID`, `OwnerProfile`…):
  - Latium (area 0): harbour object `guid` `33047` → `2002000101`, lighthouse `39476` → `2002000102`, object `69186` removed (its `ID` appears nowhere else), `OwnerProfile` `32777` → `2002000100` ×20. `rd3d.data` unchanged.
  - Albion: area 0 `OwnerProfile` `27124` → `2002000110` ×167 (GameObject and EditorObject), area 1 harbour `37203` → `2002000111`, lighthouse `39478` → `2002000112`, `OwnerProfile` ×18.
  - No base trader, harbour or lighthouse id is left anywhere in the file (nested search). `ByteCount` follows the new `Data` length. `.a7minfo` `MapSource/SourceMap` points to the copied `.a7me`; `.a7me` is unchanged.
  - The lighthouses are kept and retargeted, not removed: the vanilla traders' `Participant/QuestStarterObject` is their lighthouse (`39476`, `39478`), so each new trader gets its own lighthouse child.
- **Templates** (`tools/templates.py`, `tests/fixtures/templates.json`): the shipped `.a7tinfo` differ from vanilla by exactly one added `id` attribute; the tests remove it again and get the vanilla SHA-256. Latium `default_01_easy` gets slot (928, 1760), the same slot Aristarchus 1.1.0 changes. The `.a7t` files hold only sea floor and world data (`TerrainManager`, `WorldManager`, empty `IslandManager`), no template elements, so they are not shipped.
- **Writers proven on the game files** (`ANNO117_GAME=… python3 -m unittest`): `tools/filedb.py` rewrites all 51 vanilla `.a7tinfo`, the trader islands' `gamedata.data`/`rd3d.data` and their nested area blobs byte for byte; `tools/rda_pack.py` rewrites the six vanilla third-party `.a7m` byte for byte.
- **Patch engine**: `xmltest` (anno-mod-loader GU17.1) applies `assets.xml` to the vanilla `assets.xml` with no warning; the list ModOps are idempotent.

## Development

Requires Python 3.10+ and **Git LFS** (the island `_gamedata` folders are LFS objects; `git lfs install` once, then clone or `git lfs pull`). Without LFS content the tests that read `_gamedata` skip, and `tools/package.py` refuses to build.

```sh
python3 -m unittest discover -s tests -v                       # static checks (no game files needed)
ANNO117_GAME="<steam>/steamapps/common/Anno 117 - Pax Romana" \
  python3 -m unittest discover -s tests -v                     # + byte-identical round trips on the game files
python3 tools/package.py                                       # reproducible ZIP in dist/
```

Regenerate everything from the game files (after a game patch, or to change `tools/spec.py`):

```sh
G="<steam>/steamapps/common/Anno 117 - Pax Romana"
python3 tools/generate.py "$G"    # assets.xml and texts_*.xml
python3 tools/islands.py "$G"     # islands: _gamedata copy, patched .a7m, .a7me, .a7minfo
python3 tools/templates.py "$G"   # 45 map templates
```

### CI and releases

See the [hub README](../../README.md#ci-and-releases). Tag: `ore-traders/v<version>`. The CI job of this mod checks out LFS content.

## Layout

```
mod/                                    installable mod (packaged into the ZIP)
  modinfo.json
  data/base/config/export/assets.xml    traders, harbours, lighthouses, RandomIslands, 2002450 (generated)
  data/base/config/gui/texts_*.xml      names and descriptions, 12 languages (generated)
  data/ore-traders/islands/<name>/      island copies; _gamedata/ in Git LFS (generated)
  data/{base,dlc01}/provinces/.../templates/pool/*/*.a7tinfo   45 map templates (generated)
tests/test_mod.py                       static checks; game-file checks with ANNO117_GAME
tests/fixtures/                         recorded expectations written by the tools
tools/spec.py                           GUIDs, names, ore lists, choices
tools/generate.py, islands.py, templates.py   generators
tools/filedb.py, rda_pack.py            FileDB reader/writer, RDA v2.2 writer
tools/rda.py, gamefiles.py              RDA reader, newest-copy lookup in the game archives
tools/package.py                        reproducible ZIP builder
```

## Licensing

[MIT](../../LICENSE) for the code and texts. The island files and map templates under `mod/data/` are modified copies of Anno 117 game files and belong to Ubisoft; they are redistributed only as part of this mod, as other Anno island mods do. Anno and its names belong to their respective owners.
