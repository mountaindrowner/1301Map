# Decisions

Where the build departs from `GAME.md`, or fills a gap it leaves open.

## Simulation

| Decision | Why |
|---|---|
| Facilities make small batches through the interval, not one lump every six hours. Totals per interval match the guide. | Something visible happens between settlements. |
| Building inputs are set aside at Crossroads when a crew is sent, not carried to the site by hand. | It removed a second trip that added no choice. |
| Paths use one 2 m grid with road preference, not a street graph. | Doors, lots and alleys work with one system at this size. The larger map will need a graph. |
| Without parts, the truck can still be towed, at double time. | Running out of parts otherwise blocked it for good. |
| Extra jobs: gather scrap, and sort 3 scrap into 2 material. Settlements bring in 1 scrap per 6 households served. | The guide has no lasting source of building material inside the first square. |
| Shelf limits: building stock 60%, raw produce 25%, and 15% kept open for food and again for water. | Without them one good could fill a building and stop everything else there. |
| A hungry block loses at most half its volunteers. | A late cart started a collapse nobody could climb out of. |
| The generator rests while solar covers demand. | Fuel is finite inside the square. |
| Stewards have two policies. "Prioritize frontier" waits for a frontier. | It would do nothing yet. |
| Crew fatigue is left out. | It added upkeep with no decision in a single evening. |

## Map

| Decision | Why |
|---|---|
| The service point is building `ms-189`. | The guide names no footprint for it. |
| The Big Hall's entrance was moved to the side facing the church. | Generated entrances are not real doors, and the first choice faced away. See `map-provenance.md`. |

## Interface

- Not built: an alternate safer-route toggle (waypoints cover it), diagnostic map layers, photo mode, before and after view, audio.
- On portrait phones the opening camera pulls back so both first leads are in view, and hints move under the top bar.
- Export to a file is hidden when the game runs inside another page, where browsers block downloads.

## Playtest evidence

None yet. Add dated notes here, using the table in guide §16.
