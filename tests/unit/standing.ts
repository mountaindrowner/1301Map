import { expect } from 'vitest';
import { stable } from '../../src/sim/orders';
import { type Policy, run } from '../../src/sim/policies';
import { RESOURCES } from '../../src/sim/types';
import { balance, households, sum } from '../../src/sim/world';
import { conserved, nav } from './helpers';

export const standing = (p: Policy) => {
    let bad = 0, total = 0;
    const s = run(nav, p, 9 * 1440, (s) => {
      if (s.tick % 7 === 0) conserved(s);
      for (const u of s.units) expect(sum(u.carry)).toBeLessThanOrEqual(balance.capacity[u.vehicle]);
      for (const x of Object.values(s.sites)) for (const r of RESOURCES) expect(x.stock[r] ?? 0).toBeGreaterThanOrEqual(0);
      if (s.settlement?.tick === s.tick) for (const r of s.settlement.rows) { total++; if (sum(r.got) < sum(r.need) * 0.5) bad++; }
    });
    expect(s.flags.party).toBeDefined(); expect(s.flags.party).toBeLessThanOrEqual(720);
    expect(bad / total).toBeLessThan(0.02); expect(s.trust).toBeGreaterThan(50); expect(households(s)).toBe(24);
    expect(Object.values(s.sites).some((x) => x.steward)).toBe(true); expect(stable(s, 'bluedoor')).toBe(true);
};
