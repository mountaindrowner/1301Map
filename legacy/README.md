# Crossroads • Laredo, Texas

Open Preview.html directly in a WebGL2 browser. For development use Node 22.12+ or 24, npm ci, then npm run dev. Use npm run build for deployment and node pack.mjs to regenerate the offline preview. No runtime map requests. Open this folder in Claude Code and ask it to follow CLAUDE.md.

## Map decisions

The orange outline represents the likely church at 1301 International Blvd, near 27.592071, -99.469283. The OSM building is unnamed. The Microsoft polygon covers a larger area. Compare it with your knowledge of the campus before placing entrances. Buildings are simplified solid extrusions on level ground. Road widths are visual estimates. Rooflines, parking layouts, terrain, doors and interiors need separate work. This is a viewer and starting map, with no player or physics yet.

The included district.json is ready to use. Regeneration is optional. With Python 3 and Shapely 2 installed, run python bake.py in this folder. It fetches a local OSM extract and Microsoft US tile 023130232. Keep the bundled JSON as a snapshot because live data can change. Check the church ID and intersecting height record before accepting a refresh.

## Sources and reuse

Map database including district.json under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Keep visible attribution and make the corresponding derivative database available under ODbL when sharing publicly. Retain these notices and Three.js license.

- [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) for street geometry and [church footprint](https://www.openstreetmap.org/way/739703075).
- [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints) for surrounding buildings and estimated heights. Clipped selection, projection and fallback heights documented in bake.py.
- [Reference workflow](https://www.jogamedev.com/zar-map-data.html) and [Odin game listing](https://odin-lang.org/games/). Independent implementation. No game assets needed.
