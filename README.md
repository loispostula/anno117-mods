# Anno 117 mods

My mods for Anno 117: Pax Romana. One folder per mod under `mods/`, each self-contained (mod files, tests, tools, docs).

| Mod | Folder | ModID | Version | mod.io |
|---|---|---|---|---|
| Olive Oil in Amphorae | [`mods/olive-oil-amphora`](mods/olive-oil-amphora) | `olive-oil-amphora-compat` | 0.3.2 | ID `6446381` |
| NPC Traders Sell All Finished Goods | [`mods/traders-all-goods`](mods/traders-all-goods) | `traders-sell-all-goods-postula` | 0.4.0 | [page](https://mod.io/g/anno-117-pax-romana/m/npc-traders-sell-all-finished-goods) |
| Ore Traders | [`mods/ore-traders`](mods/ore-traders) | `ore-traders-postula` | 0.2.0 | [page](https://mod.io/g/anno-117-pax-romana/m/ore-traders) |

New GUIDs and LineIds come from 2.002.000.000 – 2.002.009.999, the range requested for Loïs Postula on [GuidRanges](https://github.com/anno-mods/GuidRanges): `olive-oil-amphora` 2002000000–2002000099, `ore-traders` 2002000100–2002000199. Never use the shared personal range (2.001.000.000 – 2.001.009.999) in a published mod: other published mods use it too.

## Development

Python 3.10+, no dependencies. Contributors also need [Git LFS](https://git-lfs.com) (`git lfs install` once before cloning): `mods/ore-traders` stores its island terrain in LFS (see `.gitattributes`). Run everything from the mod's folder:

```sh
cd mods/<mod>
python3 -m unittest discover -s tests -v
python3 tools/package.py                   # reproducible ZIP in dist/
```

New mod: copy an existing folder, replace `mod/`, `tests/`, `modio.json`. CI picks up every folder in `mods/`.

## CI and releases

`.github/workflows/ci.yml`:

- Push / PR: for every mod, run its tests, build the ZIP, upload it as an artifact named after the folder.
- Tag `<folder>/vX.Y.Z` (for example `olive-oil-amphora/v0.2.0`, must equal `Version` in that mod's `mod/modinfo.json`): build only that mod, create a GitHub Release with the ZIP, then upload it to mod.io.

mod.io upload runs when `MODIO_GAME_ID` is set and the mod has a `modio.json` with `mod_id`:

| Kind | Name | Value |
|---|---|---|
| File | `mods/<mod>/modio.json` | `{ "mod_id": <numeric ID of a mod page you own> }` |
| Variable | `MODIO_GAME_ID` | numeric Anno 117 game ID on mod.io |
| Secret | `MODIO_TOKEN` | mod.io OAuth token with write scope |
| Secret | `MODIO_DOMAIN` | API subdomain from mod.io/me/access, `<this>.modapi.io` (`api.mod.io` is deprecated) |

Create the mod.io page manually first. `MODIO_TOKEN` must be an OAuth 2 access token with read+write scope from mod.io/me/access: an API key is read-only and cannot upload.

Release flow: bump `Version` in `mods/<mod>/mod/modinfo.json`, add a `## <version>` section to `mods/<mod>/CHANGELOG.md` (CI fails without it; it becomes the GitHub release notes and the mod.io file changelog), commit, tag `<mod>/v<version>`, push the tag.

Releases before the hub (`v*` tags) stay where they were: olive oil in this repository, traders in `loispostula/anno117-traders-all-goods`.

## License

[MIT](LICENSE). Per-mod notes on third-party assets are in each mod's README.
