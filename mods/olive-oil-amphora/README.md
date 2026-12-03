# Anno 117: Olive Oil in Amphorae

Compatibility mod for Anno 117: Pax Romana. Olive oil is pressed into amphorae and becomes the **Olive Oil Amphora**, so glass is only needed once, in the perfume chain.

**Status: tested in game on 0.1.2 and 0.1.3 with Unguentarium 1.7; batch recipe tested on 0.2.0; Aegyptus (0.3.0) not tested yet** (Roman Oil Lamp Maker not tested yet either). See [In-game test checklist](#in-game-test-checklist).

## Production chains

| Building | With this mod |
|---|---|
| Olive Press `4831` (Latium, Albion) and `152729` (Aegyptus) | 3 Olives + 1 **Amphorae** → 3 **Olive Oil Amphora** every 270 s (vanilla: 1 olive → 1 oil every 90 s) |
| **Potter (Aegyptus)** `2002000000`, new | Mud + Reeds → Amphorae every 60 s, needs fuel (coal or charcoal), like the Latium and Albion potters |
| Unguentarium `1556002101` | Olive Oil Amphora + Glass + Lavender → Perfume (recipe unchanged) |
| Oil Lamp Workshop `2100200101` | Clay + Olive Oil Amphora → Oil Lamp (recipe unchanged) |

The Olive Oil Amphora is the vanilla olive oil product (`2149`), renamed and given an amphora icon (transparent background, like vanilla goods). The Olive Press and the olive oil production chain tabs use the same icon. The GUID is kept on purpose:

- Roman, Albion and Egyptian residents keep their olive oil need (`2778`, `55961`, `151750`). Those needs get the amphora icon too.
- Perfume and oil lamps keep consuming `2149`; their recipes are not patched.
- Warehouses, trade and existing saves keep working.

The new name uses LineId `2002000002` and ships in all 12 game languages. French, English and German are proofread. The other languages are best-effort translations.

### Aegyptus (since 0.3.0)

Vanilla has no amphorae workshop in Aegyptus, so the mod adds one:

- **Potter** `2002000000`: built on the Roman Potter `3199` (`BaseAssetGUID`, Roman model and the vanilla "Potter" name). Inputs Mud `2102` (Mud Drier) + Reeds `2103` (Reed field), in place of clay and resin. Needs fuel like every potter. Costs Money, 2 Mud Bricks, 2 Tiles, Concrete, Mosaics, Limestone Bricks; 4 Scribes.
- **Amphorae chain** `2002000001` (built on `3300`): Potter ← Mud Drier `151998` + Reed field `151997`. Listed in the Scribes build menu (`152081`).
- Potter and chain join the olive oil unlock pool `153254`, so they unlock together with the Egyptian Olive Press (300 Scribes).
- The Egyptian olive oil chain view `152951` shows the Potter under the press.
- The amphora icon stays the same in every region: it is the same good (`31700`).

With Papyrus Stalks (`papyrus-stalks-khayi` 1.0, optional, loads before) the Egyptian reed field harvests Papyrus Stalks (`1556231000`) and Aegyptus has no reeds left, so the Potter takes Papyrus Stalks instead (ModOps in a `#papyrus-stalks-khayi` group). GUIDs read from its `papyrus.include.xml`.

## Compatibility

| Mod | ModID | Version checked | Relation |
|---|---|---|---|
| Unguentarium – Roman Perfumery (khayi) | `unguentarium-khayi` | 1.6, 1.7 | Optional, loads before |
| Roman Oil Lamp Maker (Koopas) | `roman-night-lamps-koopas` | 1.2.0 | Optional, loads before |
| Papyrus Stalks (Khayi) | `papyrus-stalks-khayi` | 1.0 | Optional, loads before: the Egyptian Potter uses Papyrus Stalks |
| Olive Oil Needs Glass (Taludas) | `taludas-oliveoilneedsglass` | 1.0.0 | **Incompatible** |

- Both mods are optional: without them the Olive Press, the rename and the olive oil chain views work on vanilla alone. Their recipes are not patched. The only upstream assets touched are Unguentarium's perfume chain views (`1556002102`, and `1556002103` from 1.7), which get the Amphorae Workshop under the Olive Press. Display only, skipped when Unguentarium is absent.
- This mod replaces Taludas' "Olive Oil Needs Glass". Together they would give olive oil both glass and amphorae. Disable Taludas' mod. It declares itself `SafeToRemove`.
- Any other mod that changes Olive Press `4831` / `152729` inputs or the olive oil product text may conflict.

## Installation

1. Download `olive-oil-amphora-compat-<version>.zip` from the GitHub Releases or mod.io.
2. Extract it into `<user>/Anno 117/mods/` (for example `Documents/Anno 117/mods/`), so you get `mods/[Gameplay] Olive Oil in Amphorae/modinfo.json`.
3. Optionally install Unguentarium and Roman Oil Lamp Maker. Disable "Olive Oil Needs Glass" (Taludas).
4. Start the game and enable the mod.

Existing saves: olive presses that are already built need amphorae from the moment the mod is enabled.

## In-game test checklist

Run with Unguentarium and Roman Oil Lamp Maker enabled and Taludas' mod disabled. Tested on 0.1.2 and 0.1.3 with Unguentarium 1.7; notes in brackets.

- [x] `<user documents>/Anno 117/mods/mod-loader.log` has no warnings or errors that mention `olive-oil-amphora-compat`, (0.1.3: loads after Unguentarium 1.7; its only line was the missing Roman Oil Lamp Maker, now Optional since 0.1.4)
- [x] Olive Press info panel shows two inputs: Olives and Amphorae. No glass.
- [x] An Olive Press with olives and amphorae in reach produces "Olive Oil Amphora".
- [x] An Olive Press without amphorae stops and reports a missing input.
- [x] Batch recipe (0.2.0): the press delivers 3 oil per cycle and uses 1 amphora per 3 oil. (0.2.0: new Latium game with `dev/test-unlock`, without Unguentarium; 30 olives + 10 amphorae ran out together)
- [x] The product is named "Amphore d'huile d'olive" / "Olive Oil Amphora", with the amphora icon, in the warehouse, the trade screen and the residence needs panel, in Latium and Albion.
- [x] Residences still consume amphorae and olive oil amphorae (both household needs work).
- [x] Latium olive oil production chain view lists the Amphorae Workshop (with Clay Pit and Resin).
- [x] Albion olive oil production chain view lists the Albion Amphorae Workshop (not buildable there, as in vanilla).
- [x] Olive oil build menu tab and the Olive Press show the amphora icon. (failed in 0.1.2, OK in 0.1.3)
- [x] Unguentarium perfume chain views (Latium and Albion) show the amphora icon on the Olive Press and the Amphorae Workshop under it. (failed in 0.1.2, OK in 0.1.3)
- [x] Unguentarium needs Olive Oil Amphora + Glass + Lavender and produces perfume.
- [ ] Oil Lamp Workshop needs Clay + Olive Oil Amphora and produces oil lamps. (not tested, mod not used)
- [x] An existing save loads, and its olive presses switch to the new recipe.
- [ ] With Taludas' mod also enabled, `mod-loader.log` reports the incompatibility.
- [ ] Aegyptus (0.3.0): at 300 Scribes the Potter appears in the Scribes build menu with the Olive Press, can be built, and makes amphorae from mud + reeds + fuel.
- [ ] Aegyptus: the Egyptian Olive Press needs olives + amphorae and makes 3 Olive Oil Amphorae per cycle; the chain view shows the Potter.
- [ ] Aegyptus: the Potter shows the Roman model, the "Potter" name and costs as listed.

## Unresolved issues

- **Partially tested in game.** See the checklist. Roman Oil Lamp Maker and the Taludas incompatibility warning are still unchecked.
- **Amphorae as a factory input.** Confirmed in game: the Olive Press consumes amphorae and stops without them.
- **Batch recipe.** The game data has no fractional Amount and no per-input cycle, so 1/3 amphora per oil is done as a batch of 3 (see `reference/verified.md`). No vanilla production building outputs more than 1 per cycle; confirmed in game on 0.2.0: 3 oil per cycle, 1 amphora per 3 oil.
- **Vanilla XML shape.** The Olive Press and Amphorae Workshop blocks were read from the vanilla `assets.xml` (see `reference/verified.md`). `ProductionChain/Tier1` follows Taludas' published patch; `Values/Text/OasisId` follows Unguentarium.
- **LineId / GUID range.** Since 0.3.2, `2002000000`–`2002000002`, inside 2.002.000.000 – 2.002.009.999, the range requested for Loïs Postula on [GuidRanges](https://github.com/anno-mods/GuidRanges) (this mod: `2002000000`–`2002000099`). Up to 0.3.1 the Potter was `2001004200` in the shared personal range, which Pharos of Dubris (antalj) 1.5.1 also uses for its "Celtic Infrastructure Harbor"; with both mods, the one loaded last replaced the other's asset. Egyptian Potters built with 0.3.0 or 0.3.1 disappear from saves on 0.3.2.
- **Input storage.** Vanilla stores 3 olives and 2 oil (3 / 2 cycles). The batched press stores 9 olives, 6 oil and 3 amphorae (3 / 2 / 3 batches).
- **New building from a base asset.** The Egyptian Potter is a child of `3199` (`BaseAssetGUID`). In 0.3.0 its blocks only held the changed fields; in game (player report) its chain view showed the placeholder icon, so the game replaces a child's property block as a whole instead of merging fields. Since 0.3.1 every block it overrides is complete (contents from vanilla `55962`/`3199`/`3300`). Needs an in-game recheck.
- **Perfume chain views.** Only the Amphorae Workshop is added under the Olive Press (no Clay Pit / Resin level below it).

## Development

Requires Python 3.10+ and nothing else.

```sh
python3 -m unittest discover -s tests -v       # static checks + patch simulation
UPSTREAM_DIR=~/Downloads python3 -m unittest discover -s tests   # + checks against the upstream mod ZIPs
python3 tools/package.py                       # reproducible ZIP in dist/
```

Upstream checks read the ZIPs in `UPSTREAM_DIR` (matched by the `ModID` in each `modinfo.json`). They verify that the perfume and lamp recipes match, that those mods patch none of our assets, and that no upstream text uses our LineId.

### What the tests prove

| Proven statically | Needs the game |
|---|---|
| XML well-formed, only GUID-scoped ModOps | The loader accepts every ModOp |
| Patch touches exactly 6 expected assets | Vanilla assets have these exact paths |
| Result is olives + amphorae, output stays `2149`, idempotent | The factory consumes amphorae |
| Name text in all 12 languages, LineId free upstream | The name shows in the UI |
| modinfo fields, Require + Optional ⊆ LoadAfter, Taludas incompatible | Load order in a real mod set |
| Icon files exist, PNG 256×256 | The icon renders |
| Reproducible ZIP | |

### In-game test mod

`dev/test-unlock/` is a separate cheat mod for testing, never packaged. In a new Latium game it unlocks the olive oil, amphorae and tiles chains at start, lets those buildings use Peasant workers, and gives 30 olives + 10 amphorae once per game launch (Lua, same API as the game's `infinite-material-ubi`). Copy or symlink it next to the mod in `<user documents>/Anno 117 - Pax Romana/mods/`; the Ubisoft cheat mods in `<game>/mods/.ubi` (infinite money / material, hot reload) are enabled in `mods/profiles/default.txt`.

### CI and releases

See the [hub README](../../README.md#ci-and-releases). Tag: `olive-oil-amphora/v<version>`.

## Layout

```
mod/                    installable mod (packaged into the ZIP)
  modinfo.json
  data/base/config/export/assets.xml
  data/base/config/gui/texts_*.xml      name "Olive Oil Amphora", 12 languages
  data/olive-oil-amphora/ui/icon_olive_oil_amphora.png
dev/test-unlock/        in-game test cheat mod (not packaged)
tests/test_mod.py       static checks, patch simulation, upstream checks
tools/package.py        reproducible ZIP builder
reference/verified.md   sources and evidence for every GUID and assumption
media/modio-logo.png    mod.io listing image, 1920×1080 (not in the ZIP)
media/modio-chains.png  mod.io gallery image: production chains
media/modio-description.html  mod.io description (paste with the editor's source code button)
```

## Licensing

[MIT](../../LICENSE), including the olive oil amphora icon. Third-party mod files are not redistributed. The mod.io images in `media/` show game goods icons and the Unguentarium and Oil Lamp icons; those belong to their owners and are not covered by the MIT license. Anno and its names belong to their respective owners.
