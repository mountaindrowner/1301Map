# Map provenance

| Layer | Source | Release | Licence |
|---|---|---|---|
| Streets, church outline (way 739703075) | OpenStreetMap contributors, regional API extract | Bundled with the starter archive, 2026-12-24 | ODbL 1.0 |
| Other building outlines, estimated heights | Microsoft Global ML Building Footprints, quadkey 023130232 | 2026-02-03 | ODbL 1.0 |

`src/content/district.json` is a byte-for-byte copy of `legacy/district.json`
(SHA-256 `dd1a27768e277cf17ff7d2e3caaaabd57eef8f9e986ab53c836070f9049d53ea`). It is a derivative database under
[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/): keep the attribution and make the database available when sharing the game.

- 858 footprints. 840 have Microsoft height estimates; 18 use a 4.5 m fallback.
- 106 road records. An OSM way clipped by the square appears as several records with the same id.
- The square is 1,100 m on a side, about 3.7% of the two-mile disk in the story. Nothing outside it is drawn as streets or buildings.
- Local coordinates are metres east and north of the church centroid. In the scene, north is -Z.

## Audit of scenario sites

Checked by `tests/unit/geo.test.ts` on every run. Roles are fiction; outlines are not modified.

| Role | Key | Centroid (E, N) | Area m² | Walk from church |
|---|---|---|---:|---:|
| Crossroads | crossroads | 0, 0 | 1,080 | |
| Blue Door | ms-608 | -33, -100 | 295 | 88 m |
| The Neighbors | ms-709 | 85, -46 | 251 | 136 m |
| Signal House | ms-213 | 17, 85 | 398 | 139 m |
| The Big Hall | ms-211 | -71, 221 | 6,352 | see note |
| West Yard | ms-32 | -323, 148 | 799 | 375 m |
| South Market | ms-63 | 120, -367 | 885 | 359 m |
| North Exchange | ms-167 | 332, 351 | 1,240 | 605 m |
| Service point | ms-189 | -11, 54 | 98 | 74 m |

The guide leaves the service point's location open. ms-189 was chosen because it is a real, reachable outbuilding just north of the church.
Entrances are generated beside a wall near a mapped road; they are not real doors. The hall's was moved to a church-facing side.
Roof shapes, windows, parking bays, drives, trees and cars are decoration, not data.
