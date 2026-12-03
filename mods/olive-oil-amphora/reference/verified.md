# Evidence

Status legend: **confirmed** = read in a primary source; **hypothesis** = inferred, needs an in-game test.

## Vanilla GUIDs

Source: [anno-mods/anno-117-calculator](https://github.com/anno-mods/anno-117-calculator) `js/params-base.js`, generated from game assets.

| GUID | Asset | Fact | Status |
|---|---|---|---|
| `31700` | Good Amphorae | producers `3199` (Roman), `55962` (Albion) | confirmed |
| `4831` | Production Household Roman Olive Oil (Olive Press) | input `2072` olives, output `2149`, cycle 90 | confirmed |
| `2149` | Good Olive Oil | producer `4831` only, icon `data/ui/fhd/base/icon_content/production_goods/icon_3d_olive_oil_goods.png` | confirmed |
| `2778` / `55961` | Need Roman / Roman Celtic Household Olive Oil | same icon as `2149` | confirmed |
| `2777` / `55960` | Need Roman / Roman Celtic Household Amphorae | needProduct `31700` | confirmed |
| `3199` | Roman Amphorae workshop | inputs clay `2086` + resin `31695` | confirmed |
| `55962` | Roman Celtic Amphorae workshop | inputs mud `2102` + resin `31695` | confirmed |
| `2970` / `31752` | Roman Clay Pit / Roman Resin | producers of `2086` / `31695` | confirmed |
| `5848` / `31761` | Mud producer / Roman Celtic Resin | producers of `2102` / `31695` | confirmed |
| `3074` | Production Heavy Roman Glass (Glass Smelter) | input silica `2091`, output `2117` | confirmed |
| `31806` / `55972` | Olive oil production chains (Latium / Albion) | have `ProductionChain/Tier1` | confirmed via Taludas' patch |

Vanilla references to `2149`: producer `4831`, needs `2778` and `55961`, product filter `37670`. Nothing else in the calculator data, which covers production only (not quests, items or costs).

No vanilla factory consumes a product that is also a household need (scanned all `factories[].inputs` against `needs[].needProduct`).

## Upstream mods (local ZIPs)

| Mod | File | Fact |
|---|---|---|
| `unguentarium-khayi` 1.6 | `unguentarium.include.xml` | factory `1556002101` inputs `2149`, `2117`, `2071`; output `1556002100`; chain `1556002102` Tier1 `4831`, `3074`, `2698` |
| `unguentarium-khayi` 1.7 | `unguentarium.include.xml` | same factory inputs and output as 1.6; perfume chain Tier1 reordered; new Albion perfume chain `1556002103` (Tier1 `4831`, `2698`, `3074`), trigger `1556002104`, construction menu `41327`, pool `50606`; new text `1556002204`. No asset or LineId shared with this mod |
| `roman-night-lamps-koopas` 1.2.0 | `assets.xml` | factory `2100200101` inputs `2086`, `2149`; output `2100200100`; chain `2100200202` Tier1 `4831`, `2970` |
| `taludas-oliveoilneedsglass` 1.0.0 (declared Incompatible) | `assets.xml` | `Add="@4831/FactoryBase/FactoryInputs"` glass `2117` (StorageAmount 3); adds `3074` to `31806` and `55972` Tier1; Glass Smelter rebalance; trigger `1999100012` |

Upstream LineIds in use: `2001000010`, `2001000011` (lamps), `2001000020`–`2001000022` (perfume). This mod used `2001004149` up to 0.3.1, `2002000002` since 0.3.2.

Neither supported mod patches `4831`, `31806`, `55972`, `2149`, `2778` or `55961` (checked by `UpstreamTests`).

## Mod loader

Source: [jakobharder/anno-mod-loader docs](https://jakobharder.github.io/anno-mod-loader/) (`docs/modinfo.md`, `loading-order.md`, `modops/*.md`, `changes-117.md`).

- `"Anno": 8` required for Anno 117; `Difficulty` mandatory (`cheat|easier|unchanged|harder`).
- `Dependencies.Require`: missing mod → log line (`[error] <ModID>: is missing a dependency <dep>` in game, mod still loads). `Dependencies.LoadAfter`: listed mods load first, no warning if absent. `Dependencies.Incompatible`: active listed mod → log warning.
- Asset names use `Values/Text/OasisId` → LineId. Texts are added with `<ModOp Add="/TextExport/Texts[1]">` in `data/base/config/gui/texts_<language>.xml`. Personal LineId range: 2.001.000.000 – 2.001.009.999.
- Short ModOps: `GUID="x" Add="Path"` where the path skips `/Values/`. `Condition` is relative to the GUID, `!` negates.
- `Merge` adds or replaces child nodes, never removes.
- Assets path: `data/base/config/export/assets.xml`. Mods folder: `<user>/Anno 117/mods/`. Log: `<user documents>/Anno 117/mods/mod-loader.log`.

## Confirmed in game (0.1.2 and 0.1.3, Unguentarium 1.7)

- Amphorae work as a factory input without extra config.
- A loose 256×256 PNG under `data/<mod>/ui/` renders as a product icon.
- Renaming via `Values/Text/OasisId` on `2149` also renames it in the residence needs panel.
- Production chain views and the build menu show building / chain `IconFilename`, not the product icon: `4831`, `31806` and `55972` need their own icon patch.
- Unguentarium patches its own chain `1556002102` (`<Locked />`), which does not touch `ProductionChain/Tier1`.
- `LoadAfter` works: `mod-loader.log` loads `unguentarium-khayi@1.7` right before `olive-oil-amphora-compat@0.1.3`, and no ModOp of ours logs a warning.
- `IconFilename` on `4831`, `31806` and `55972` changes the build menu and chain view icons; the Tier2 additions on `1556002102` / `1556002103` show the Amphorae Workshop in the perfume chains (0.1.3).

## Vanilla assets.xml (read directly)

Source: `data/base/config/export/assets.xml` (35,065,668 bytes, 40,460 assets) extracted from `maindata/config.rda`, game install of 2026-10-13. No `zz_patchfiles_*.rda` contains a newer copy.

- `4831` FactoryBase: olives `2072` Amount 1 StorageAmount 3; output `2149` Amount 1 StorageAmount 2; CycleTime 90; IsMainFactory 1; MaxTransporterRange 30. **confirmed**
- `3199` FactoryBase: clay `2086` + resin `31695` (Amount 1, StorageAmount 4 each); output `31700` Amount 1 StorageAmount 3; NeedsFuelInput 1; CycleTime 60. `55962` is the same with mud `2102` and no IsMainFactory. **confirmed**
- All 144 `FactoryOutputs` Amounts are 1. `FactoryInputs` Amount > 1 (2–10) appears only in `Monument` assets (Colosseum, Hippodrome phases). No `<Amount>` anywhere has a decimal. **confirmed**
- Tags under `FactoryBase`: CycleTime, IsMainFactory, MaxTransporterRange, NeedsFuelInput, OverrideMaxTransporterRange, FactoryInputs/FactoryOutputs `Item/{Product, Amount, StorageAmount}`. No per-input cycle or chance. `AdditionalOutputCycle` exists only in buffs (`FactoryUpgrade/AdditionalOutput`). **confirmed**
- No vanilla factory consumes `31700`; residents do (`NeedProduct`). **confirmed**
- Batched press (3 olives + 1 amphora → 3 oil, CycleTime 270): input Amount > 1 has a vanilla precedent (monuments), output Amount > 1 has none. In-game test 2026-10-13 (0.2.0, new Latium game with `dev/test-unlock`): one completed cycle put 3 Olive Oil Amphorae in the warehouse. **confirmed** for output Amount 3. Before the first cycle ended, the warehouse had given the press 7 olives and 3 amphorae, which fits the press filling its input storage (9 / 3). Run-out check: the 30 olives / 10 amphorae gift (10 batches) was left to run until the press stopped; the user reported the result as matching (1 amphora per 3 oil). **confirmed** (user report).

## Aegyptus (0.3.0)

Source: vanilla `assets.xml` of game 3.0 (Steam build 26783132, `config.rda` entry 2026-11-18), read on the game machine.

- `152729` Production Household Greco Roman Olive Oil: same FactoryBase as `4831` without `MaxTransporterRange`; Egyptian costs (Mud Bricks `151704` instead of Timber, no Marble); 5 Scribes `150545`. **confirmed**
- `152951` Egyptian olive oil chain: `Building 152729`, `Tier1` Greco Roman Olives field `152153`. Listed in menu `152081` (Greco-Roman T2 Scribes). Pool `153254` (chain, olives, field, oil, press) is unlocked by trigger `153931` (300 Scribes). **confirmed**
- No amphorae producer in Aegyptus: only `3199` (Roman) and `55962` (Celtic) output `31700`. **confirmed**
- `3199` / `55962`: same block list; `55962` uses Mud `2102` + Resin, 4 workers `2198`, population `1503`. Chains `3300` / `55971`. **confirmed**
- Egyptian Mud Drier `151998` (Mud `2102`) and Reed field `151997` (Reeds `2103`, embankment module owner). **confirmed**
- 13 Egyptian `Production` assets have `NeedsFuelInput 1` (Tiles, Mosaics, Bread, Weapons…), so fuel works in Aegyptus. **confirmed**
- `151750` Need Greco-Roman Household Olive Oil (calculator data). **confirmed** (calculator)
- `BaseAssetGUID`: 962 vanilla assets use it; none is a production building. Child lists either patch the parent's items by index (`VectorElement/InheritedIndex`) or give a complete list (e.g. Costs of `153386`, `153326`). **Confirmed in game (player screenshot, 0.3.0):** a child `Standard` block with only GUID and Name loses the base's `IconFilename` (placeholder icon in the chain view), so a property block given by the child replaces the base's block as a whole. 0.3.1 writes complete blocks.
- Mod loader: an `<Asset>` can sit directly in `<ModOps>` (Anno 117), after the `Add="/AssetList/Groups[last()]"` workaround ModOp (`docs/changes-117.md`). **confirmed** (docs)
- GUIDs `2001004200`–`2001004209` unused in vanilla. **confirmed** (but `2001004200` is used by Pharos of Dubris; since 0.3.2 the mod uses `2002000000`–`2002000001`, unused in vanilla, **confirmed**)
