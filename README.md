# 1301Map

**Two Miles Left**, a post-apocalyptic city builder played on the real streets and building outlines around the Church of the Crossroads in Laredo, Texas.

Every night the white closes in. What you keep lit, you keep.

| Mode | What it is |
|---|---|
| **Seven Nights** | The story, voiced and scored. **Search** houses by day, **build** lights and homes, **hold** them through the night, **draw** a card at sunrise. Three difficulties, and more nights after the ending. |
| **Build freely** | No white and no costs. Light, paint and name real houses on real streets. |
| **Dispatch** | The first version of the game: two crews, supply routes and power over one evening, about 35 minutes. |

The streets, building outlines and heights come from map data. The people, the uses given to buildings, the supplies and the events are invented.

## Play

```sh
npm install        # Node 22.12 or newer
npm run dev        # development server
npm run pack       # writes dist/offline/TwoMilesLeft.html, one file that runs with no server or network
```

In Seven Nights, click a house to send a crew. Pick something from the bar at the bottom and click open ground to build it. At night, click a flickering light to feed it.

| Control | Action |
|---|---|
| Drag, WASD or arrows | Move the camera |
| Wheel or pinch | Zoom |
| Right-drag, Q and E | Turn the camera |
| Space | Pause and resume |
| 1 to 9 | Pick something to build |
| F | Feed the weakest light |
| B | Ring the church bell, once a night |
| G | Light the way for somebody at the edge |
| Escape | Close, cancel, or skip a scene |

Dispatch uses 1, 2 and 3 for speed, and Shift-click to add a waypoint. Every mode saves itself in the browser.

## Check it

```sh
npm run typecheck
npm test                 # simulation, map and save tests
npm run pack && npm run test:e2e     # plays the packaged file in Chromium (needs Playwright)
npm run nights -- normal   # scripted players for Seven Nights
npm run simulate 10      # the same for Dispatch, ten game days
```

## Where things are

- `docs/direction.md`: what Seven Nights is, its loop, story, scenes and music, and why (spoilers)
- `docs/GAME.md`: the original design guide (contains spoilers for the whole campaign)
- `PROGRESS.md`: what is built, the evidence, and what comes next
- `docs/decisions.md`: where the build departs from the guide, and why
- `docs/map-provenance.md`: map sources and licences
- `legacy/`: the original viewer and its map data, unchanged. Open `legacy/Preview.html`

Map data © OpenStreetMap contributors and Microsoft Global ML Building Footprints, under ODbL. Three.js is MIT licensed. Barlow and Barlow Condensed are under the SIL Open Font License. Music, voices and four sound effects were generated with ElevenLabs; the voices are synthetic.
