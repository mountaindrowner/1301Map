/** Headless pacing report: npm run simulate [days] */
import { district } from '../src/geo/geo';
import { Nav } from '../src/geo/nav';
import { POLICIES, run } from '../src/sim/policies';
import { labour } from '../src/sim/economy';
import { balance, households, total } from '../src/sim/world';

const days = Number(process.argv[2] ?? 3), nav = new Nav(district);
const clock = (t: number) => { const m = (balance.clock.startMinute + t) % 1440; return `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
const real = (t: number) => { const c = balance.clock; return (Math.min(t, c.slowMinutes) / c.slowRate + Math.max(0, t - c.slowMinutes) / c.rate).toFixed(1); };
for (const p of POLICIES) {
  console.log(`\n=== ${p.name}`);
  const t0 = performance.now();
  let worst = 0, last = performance.now();
  const s = run(nav, p, days * 1440, (s) => {
    const n = performance.now(); worst = Math.max(worst, n - last); last = n;
    if (s.settlement?.tick === s.tick) console.log(`  ${clock(s.tick)} day ${Math.floor(s.tick / 1440)} hh ${households(s)} shifts ${labour(s)} trust ${s.trust} ${s.settlement.ok ? 'ok   ' : 'SHORT'} | ${s.settlement.rows.map((r) => `${r.site}:${r.covered ? 'covered' : `${r.got.food}/${r.need.food}f ${r.got.water}/${r.need.water}w`}`).join('  ')} | food ${total(s, 'food')} water ${total(s, 'water')} mat ${total(s, 'material')} parts ${total(s, 'parts')} fuel ${total(s, 'fuel')} scrap ${total(s, 'scrap')}`);
  });
  for (const r of s.reports) console.log(`  report ${r.id.padEnd(8)} opened ${clock(r.tick)} (${real(r.tick)} real min) ${r.state}`);
  const f = s.flags;
  console.log(`  party: ${f.party === undefined ? 'never' : `${clock(f.party)} at ${real(f.party)} real min`}; group ${f.groupJoined} late ${f.groupLate}; orders ${s.commands.length}`);
  console.log(`  facilities: ${Object.values(s.sites).flatMap((x) => x.facilities.map((q) => `${q.id} ${q.status} made ${q.made}`)).join(', ')}`);
  console.log(`  ${(performance.now() - t0).toFixed(0)} ms total, worst tick ${worst.toFixed(1)} ms`);
}
