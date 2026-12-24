# Progress

**Version** 0.5.0. The game opens on **Seven Nights** (`src/hold/`). `docs/direction.md` says what it is and why. The original one-evening game is **Dispatch**, behind `#dispatch`.

## Seven Nights

| Part | State |
|---|---|
| Search, build, hold, draw; three difficulties | Done, played by scripted players and browser tests |
| Strings of lights, four kinds of night, bell, rescues at the edge, crew leads, lotería board | Done |
| Name, past, and house chosen from the town as it was | Done |
| Opening and seven other scenes, captioned and skippable, with a still version | Done |
| Seven music tracks, 67 spoken lines, four recorded effects, separate volumes | Done, inside the one file. Measured, never listened to |
| Story so far, who's who, how it works, the church wall | Done |
| Nights after the ending, and an easier retry | Done |
| Build freely, paint, name a house, street finder | Done |
| Phone portrait and landscape | Done in emulated Chromium |

**Save version** 2. Version 1 games open and carry on.

Scripted players on Tense: doing nothing loses on night 4. Building toward the road with a few batteries kept back won on night 7 or 8 over six seeds. Spending every battery usually takes ten nights or more. On Cruel the careful player won on nights 7 and 9.

**Not verified:** no person has played it or heard it. Fun, pace, voices and music are unjudged. No real graphics card, real phone or Safari has been tried. The file is about 10 MB, so the first load on a slow phone may take a while.

**Next:** listen to all of it once, with someone from Laredo. Then watch three people play the first two nights and fix whatever they misread.

# Dispatch

**Playable now:** Gates 0 to 3 of `docs/GAME.md` §15. One evening in the supplied 1.1 km square, from the first radio call to the street celebration at 00:17, about 35 real minutes at normal speed. Play can continue after that, but no new story follows.

**Save schema** 1 · **map** `legacy/district.json`, unchanged (checksum tested)

## Gates

| Gate | State | Evidence |
|---|---|---|
| 0. Preserve | Done | `legacy/` is an untouched copy and its viewer opens. A test pins the map checksum and all scenario footprints. |
| 1. One trip | Done | Eight water leaves Blue Door and arrives once, through a double click, a pause and a reload mid-trip (unit and browser tests). |
| 2. Two needs | Done | Water first and cart first are both played through the real interface. Replays match through reloads. |
| 3. One self-running block | Built, not playtested | Three automated strategies each reach the celebration by 00:17. |
| 4. First horizon | Not started | Needs the two-mile map bake. |
| 5 to 9 | Not started | |

## Commands

`npm run dev` · `npm run typecheck` · `npm test` · `npm run pack` · `npm run test:e2e` (after `pack`) · `npm run simulate 10`

## Ten-day simulation

Settlements where some block was short by at least one unit, out of 40:

| Strategy | Before the shelf fix | After |
|---|---|---|
| Compact utilities | 17 | 3 |
| Neighborhood agreements | 19 | 10 |
| Mobile recovery | 23 | 7 |

The cause was a dead end: garden produce filled the hall, so the kitchen had no room to cook. Sorting scrap was refused for the same reason. Both have regression tests. What remains is mostly one unit short at the hall, and no run spirals.

## Not verified

- **Fun and pacing.** No person has played it. The timings come from scripted strategies.
- **Frame rate.** Measured only on a software renderer. Medium quality draws about 577,000 triangles in 29 calls; check it on a real laptop and phone.
- **Real phones and Safari.** Phone layouts were tested in emulated Chromium only, landscape at 150% text and portrait at 100%.

## Known gaps

- No sound in Dispatch. English only. No Story or Hard modes. The seed is saved but does not vary the scenario.
- See `docs/decisions.md` for every departure from the guide.

## Next playable task

Gate 4. Bake the two-mile map with `legacy/bake.py` as the starting point, keep existing building ids and saves valid, then make the first boundary return a place the player can walk a crew into. Before that, watch a few people play the first evening.
