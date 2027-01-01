# mod-seamless-sea

The open sea between the continents of Azeroth, with ships you can buy, steer and walk on, for a Conquest of
Azeroth server built with [AFK Realm](https://github.com/aspollon/AFK-Realm).

**Credit:** this is Zach's (Kalibros, STRHercules) Seamless Ocean from
[EsteriaWoW](https://github.com/STRHercules/EsteriaWoW) (`modules/mod-seamless-ocean`), carried over to the CoA core
with his permission. The sea, the ships, the decks and the tools are his work.

> Work in progress. The server part builds; the sea maps for the CoA client and the client side are still to come.

## What it does

- Sea maps (1461 Western Sea, 1462 Eastern Sea, 1463 Northern Sea, 1464/1465 open-ocean corners and the seas
  1466-1471) that join the continents at their coasts. Crossing from a continent onto the sea and from one sea to
  the next is a map change.
- Ships: hulls bought at a Shipwright (account-wide), steered from the helm, with a crew, a hold and achievements.
  Players walk on deck while the ship sails.
- `.seamless` GM commands for testing.

## Parts

| Part | Where | State |
| --- | --- | --- |
| Server module | `src/` | builds against the CoA core |
| Core patch | `patches/core-seamless-sea.patch` | `Map::SeamlessTransfer` (a crew changes map without leaving the world), walking on a ship's deck (`Vehicle`), rules for scripted vessels (`VehicleRules.h`), deck moves and the sea handoff in `MovementHandler`, the raised sea floor and its kill height (`GridTerrainData`, `OceanFloor.h`), fishing from a deck on the open sea (`Spell`, `GameObject`) |
| World and character SQL | `data/sql/` | from Esteria, with its later updates (`seamless_zz_*`, run after the base files); IDs still to be checked against CoA (see below) |
| Sea maps for the client | `tools/afk_sea.py` (Zach's `make_test_map.py` / `make_ocean_maps.py` without Docker) | `python afk_sea.py install <client>\\Data`: the sea patches (`Patch-ZZZ…Seamless*.MPQ`, about 840 MB) from the client's own continent tiles, plus `data/sea_grids.txt` and the handoff rules |
| World map and minimap at sea | `tools/afk_mapui.py` (Zach's `make_sea_map_ui.py`) | `python afk_mapui.py install <client>\\Data`: `Patch-ZZZ…SeamlessMapUI.MPQ` (WorldMapTransforms, so the map shows where you are at sea, and minimap tiles for the seas) |
| Sea maps for the server | `src/SeaGrids.inc` | the server copies its own continent grids into the sea maps at start-up |
| Client | the CoA64 exe | the seamless handoff, kept objects, horizon water, barrier and ocean floor are ported (Dec 2026); ship controls and deck customization (Esteria's Extensions) are still to come |

From Stormwind to Kalimdor sail due west. With `SeamlessSea.ShortCrossing = 1` (`mod_seamless_sea.conf`, the default)
that is about 24,000 yards of water; with 0 the way also leads through the Central Sea, about 49,000 yards.

Left out for now: the Great Sea islands (`tools/islands/`, they need Esteria's island maps), and Esteria's digital
inventory (the ship's hold takes items from bags only).

## Still to check

- Esteria's core is AzerothCore with its own changes; the SQL may name a column the CoA database lacks. The first
  server start tells.

- Checked against the CoA client (Dec 2026): map IDs 1460-1471, items, vehicles and displays are free. Esteria's ship
  spells 962001-962021 and achievements 9700-9739 are CoA's own there (item set bonuses, Realm First!), so here they are
  963001-963021 and 9900-9939. Creatures 9610000-9610100 and the spawn GUIDs still to be checked against the CoA world
  database.

## Following Esteria

Carried over at EsteriaWoW `a3fba2e4` (2026-12-22), including "stop deep water killing players and keep ships afloat" and
"show the sun and moon over the northern sea".
