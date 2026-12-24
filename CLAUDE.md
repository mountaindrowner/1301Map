# Two Miles Left

Read `PROGRESS.md` first. For Seven Nights read `docs/direction.md`; for Dispatch, the part of `docs/GAME.md` for the current gate. Record departures from the guide in `docs/decisions.md`.

The game opens on Seven Nights (`src/hold/`). The original game, Dispatch, is `src/sim/`, `src/ui/`, `src/content/` and `src/game.ts`, reached with `#dispatch`.

## Commands

- `npm run dev`, `npm run typecheck`, `npm test`
- `npm run pack && npm run test:e2e` plays the packaged file. Pass part of a scenario name to run one: `node tests/e2e/run.cjs portrait`
- `npm run nights -- normal` runs scripted players through Seven Nights. Read it after changing `src/hold/rules.json`
- `npm run simulate 10` runs three strategies for ten days. Read it after any balance change; the tests allow small shortages

## Layout

- `src/sim/` is the whole game: plain JSON state, no DOM or Three.js imports, no `Math.random` or `Date`
- `src/content/` holds numbers and every player-facing string that is data. Tune here before changing code
- `src/render/` and `src/ui/` read state and never change it. Player actions go through `command()` in `src/sim/step.ts`
- `src/hold/`: `sim.ts` is all the rules (plain state, no DOM), `rules.json` the numbers, `words.json` every line of text, `view.ts` draws, `game.ts` runs the screen and input, `cinema.ts` the scenes, `score.ts` recorded music and voices (`audio/`)
- `src/geo/` loads the map and finds paths

## Rules

- `legacy/` stays byte for byte as supplied, and so does `src/content/district.json`
- Never show invented geography as Laredo. Beyond the baked map is the white wall
- One step is one game minute. Same seed and commands must give the same state hash
- In `src/hold/`, lit and paint changes need `city.flush()`, and panels update through `morph` so a click is never lost to a redraw
- Every spoken line is a key in `words.json` `lines`, a file in `audio/voice/` and a length in `audio/lengths.json`. Captions match the recording word for word, so changing a line means recording it again
- New depth in Seven Nights goes inside Search, Build, Hold or Draw, never beside them
- Reservations are worked out from units' remaining steps. Do not store them separately
- Anything that adds stock goes through `made`, `add` with the ledger, or a unit's unload, so the ledger test keeps balancing
- Check shelf room with `space` and `fits`. When a job uses up stock first, pass it as `freed`, or the building can jam
- Changing the shape of saved state means a new `schema` number and a migration
- Targets are at least 44 px, and nothing depends on colour or sound alone
