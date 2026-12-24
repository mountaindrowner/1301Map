import { expect } from 'vitest';
import { district } from '../../src/geo/geo';
import { Nav } from '../../src/geo/nav';
import { create } from '../../src/sim/step';
import { RESOURCES, type State } from '../../src/sim/types';
import { census } from '../../src/sim/world';

export const nav = new Nav(district);
/** Opening stock + production - consumption must equal everything on shelves, in hands and on job sites. */
export function conserved(s: State) {
  const c = census(s), start = census(create(nav));
  for (const r of RESOURCES) if ((c[r] ?? 0) !== (start[r] ?? 0) + (s.ledger.made[r] ?? 0) - (s.ledger.used[r] ?? 0)) expect.fail(`${r} does not balance at tick ${s.tick}`);
}
