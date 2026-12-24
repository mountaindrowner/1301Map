import { expect, it } from 'vitest';
import { POLICIES, run } from '../../src/sim/policies';
import { command, create, replay, step } from '../../src/sim/step';
import { hash } from '../../src/sim/world';
import { nav } from './helpers';

it('same commands give the same world, through save and reload mid-trip', () => {
  const a = run(nav, POLICIES[2], 900);
  expect(hash(replay(nav, a.seed, a.commands, 900))).toBe(hash(a));
  let b = create(nav);
  for (let i = 0; b.tick < 900;) {
    while (i < a.commands.length && a.commands[i].tick === b.tick) { command(b, nav, a.commands[i].cmd, a.commands[i].id); i++; }
    step(b, nav);
    if (b.tick % 37 === 0) b = JSON.parse(JSON.stringify(b));
  }
  expect(hash(b)).toBe(hash(a));
});
it('does not grow without bound', () => {
  const s = run(nav, POLICIES[0], 2000);
  expect(s.log.length).toBeLessThanOrEqual(160); expect(s.events.length).toBeLessThanOrEqual(40);
});
