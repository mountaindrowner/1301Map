import { expect, it } from 'vitest';
import { pack, verify } from '../../src/save';
import { create, step } from '../../src/sim/step';
import { nav } from './helpers';

it('round-trips, and refuses damaged, foreign and unrelated files', () => {
  const s = create(nav); for (let i = 0; i < 50; i++) step(s, nav);
  const f = JSON.parse(JSON.stringify(pack(s, 'x')));
  expect(verify(f).state).toEqual(s);
  expect(() => verify({ ...f, state: { ...f.state, trust: 100 } })).toThrow(/damaged/);
  expect(() => verify({ ...f, header: { ...f.header, map: 'other' } })).toThrow(/different map/);
  expect(() => verify({ hello: 1 })).toThrow(/not a Two Miles Left save/);
});
