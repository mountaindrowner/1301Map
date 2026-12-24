# Two Miles Left

Read `PROGRESS.md` first, then the part of `docs/GAME.md` for the current gate. Record departures from the guide in `docs/decisions.md`.

## Commands

- `npm run dev`, `npm run typecheck`, `npm test`
- `npm run pack && npm run test:e2e` plays the packaged file. Pass part of a scenario name to run one: `node tests/e2e/run.cjs portrait`
- `npm run simulate 10` runs three strategies for ten days. Read it after any balance change; the tests allow small shortages

## Layout

- `src/sim/` is the whole game: plain JSON state, no DOM or Three.js imports, no `Math.random` or `Date`
- `src/content/` holds numbers and every player-facing string that is data. Tune here before changing code
- `src/render/` and `src/ui/` read state and never change it. Player actions go through `command()` in `src/sim/step.ts`
- `src/geo/` loads the map and finds paths

## Rules

- `legacy/` stays byte for byte as supplied, and so does `src/content/district.json`
- Never show invented geography as Laredo. Beyond the baked map is the white wall
- One step is one game minute. Same seed and commands must give the same state hash
- Reservations are worked out from units' remaining steps. Do not store them separately
- Anything that adds stock goes through `made`, `add` with the ledger, or a unit's unload, so the ledger test keeps balancing
- Check shelf room with `space` and `fits`. When a job uses up stock first, pass it as `freed`, or the building can jam
- Changing the shape of saved state means a new `schema` number and a migration
- Targets are at least 44 px, and nothing depends on colour or sound alone
