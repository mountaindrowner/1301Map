# 1301Map

**Two Miles Left**, a city recovery strategy game played on real streets and building outlines around the Church of the Crossroads in Laredo, Texas. This is the first playable slice: one evening, about 35 minutes at normal speed, inside a 1.1 km square.

The streets, building outlines and heights come from map data. The people, the uses given to buildings, the supplies and the events are invented.

## Play

```sh
npm install        # Node 22.12 or newer
npm run dev        # development server
npm run pack       # writes dist/offline/TwoMilesLeft.html, one file that runs with no server or network
```

Click a place on the map or a radio report, choose what to do, then **Send**. You can also drag a crew card onto a building.

| Control | Action |
|---|---|
| Drag, WASD or arrows | Move the camera |
| Wheel or pinch | Zoom |
| Space | Pause and resume |
| Q and E | Turn the camera |
| 1, 2, 3 | Speed 1×, 3×, 8× |
| Shift-click the map | Add a waypoint to a planned trip |
| Escape | Close or cancel |

The game saves itself in the browser. The Menu has manual saves, export and import, text size, contrast, motion and quality.

## Check it

```sh
npm run typecheck
npm test                 # simulation, map and save tests
npm run pack && npm run test:e2e     # plays the packaged file in Chromium (needs Playwright)
npm run simulate 10      # three automated strategies for ten game days
```

## Where things are

- `docs/GAME.md`: the design guide (contains spoilers for the whole campaign)
- `PROGRESS.md`: what is built, the evidence, and what comes next
- `docs/decisions.md`: where the build departs from the guide, and why
- `docs/map-provenance.md`: map sources and licences
- `legacy/`: the original viewer and its map data, unchanged. Open `legacy/Preview.html`

Map data © OpenStreetMap contributors and Microsoft Global ML Building Footprints, under ODbL. Three.js is MIT licensed.
