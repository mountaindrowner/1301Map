import { SITE_IDS, type SiteId } from '../geo/geo';
import {
  FACILITIES, INTERVAL, add, allFacilities, balance, drawsGrid, fit, fits, flag, has, households, isHeat, made, minuteOfDay, need,
  nextSettlement, note, restedAt, safeBerths, space, sum, trust, use, visual,
} from './world';
import type { Inv, Settlement, State } from './types';
import { incoming } from './world';

/** Hand out labour and power in the player's priority order, then record who went without and why. */
export function allocate(s: State, stops: string[]) {
  const church = s.sites.church;
  if (s.tank <= 0 && (church.stock.fuel ?? 0) >= 1) { use(s, 'church', { fuel: 1 }); s.tank = INTERVAL; note(s, 'refuel', 'church', { n: church.stock.fuel ?? 0 }); }
  const m = minuteOfDay(s.tick), sun = m >= 420 && m < 1140;
  let watts = 0, demand = 0;
  for (const { f } of allFacilities(s)) {
    const d = FACILITIES[f.kind];
    if (s.tick < f.readyAt) continue;
    if (f.on && drawsGrid(s, f)) demand += d.power;
    if (d.solar) { if (sun) watts += d.solar; f.status = sun ? 'running' : 'night'; }
  }
  // Fuel only burns while sunlight cannot carry what is switched on. Before any panels, that is always.
  const solar = watts;
  if (s.tank > 0) {
    watts += balance.start.powerW;
    if (!solar || demand > solar) { s.tank--; if (s.tank === 0 && !(church.stock.fuel ?? 0)) { note(s, 'dark', 'church'); stops.push('power'); } }
  }
  for (const { f } of allFacilities(s)) {
    const d = FACILITIES[f.kind];
    if (!d.supply || s.tick < f.readyAt) continue;
    const wanted = f.on && demand > watts;
    if (wanted && f.tank <= 0 && (church.stock.fuel ?? 0) >= 1) { use(s, 'church', { fuel: 1 }); f.tank = INTERVAL; }
    f.status = !f.on ? 'off' : f.tank > 0 || !wanted ? 'running' : 'fuel';
    if (f.on && f.tank > 0) { watts += d.supply; if (wanted) f.tank--; }
  }
  let hands = labour(s) - 2;
  const all = new Map(allFacilities(s).map((x) => [x.f.id, x]));
  for (const id of s.priority) {
    const v = s.services.find((x) => x.id === id);
    if (v) {
      // A steward's own neighbours push the cart.
      const cost = s.sites[v.to].steward ? 0 : 1;
      if (hands >= cost) { hands -= cost; if (v.state === 'staff') v.state = 'waiting'; } else v.state = 'staff';
      continue;
    }
    const x = all.get(id);
    if (!x) continue;
    const { f, site } = x, d = FACILITIES[f.kind], before = f.status;
    if (d.supply || d.solar) continue;
    if (s.tick < f.readyAt) { f.status = 'starting'; continue; }
    f.manual = false;
    if (!f.on) f.status = 'off';
    else if (hands < d.shifts) f.status = 'staff';
    else {
      const grid = drawsGrid(s, f);
      if (grid && watts < d.power && !d.unpowered) f.status = 'power';
      else if (d.batch && !ready(site.stock, d.in ?? {})) f.status = 'input';
      else if (d.batch && !fits(space(s, site.id, true, d.in), d.out ?? {})) f.status = 'full';
      else {
        f.status = 'running'; hands -= d.shifts;
        if (grid) { if (watts >= d.power) watts -= d.power; else f.manual = true; }
      }
    }
    if (before === 'running' && f.status !== 'running') { note(s, `idle-${f.status}`, site.id, { facility: f.kind }); if (f.status === 'power') { stops.push('power'); visual(s, 'dark', site.id); } }
    if (before !== 'running' && f.status === 'running' && d.power) visual(s, 'power', site.id);
  }
}
const ready = (a: Inv, b: Inv) => Object.entries(b).every(([r, n]) => (a[r as keyof Inv] ?? 0) >= n!);

export function labour(s: State): number {
  let rested = s.units.reduce((a, u) => a + u.people, 0);
  for (const id of SITE_IDS) rested += restedAt(s, id);
  let n = Math.floor(rested / 2);
  // A group that settled its own terms keeps one shift for itself. A sharing steward lends one out.
  if (s.flags.groupOwn !== undefined) n--;
  for (const id of SITE_IDS) if (s.sites[id].steward === 'share') n++;
  return Math.max(2, n);
}

/** Who is working right now, in the order they were assigned. */
export function staffed(s: State): { total: number; used: number } {
  let used = 2;
  for (const v of s.services) if (v.active && v.state !== 'staff' && !s.sites[v.to].steward) used++;
  for (const { f } of allFacilities(s)) if (f.status === 'running') used += FACILITIES[f.kind].shifts;
  return { total: labour(s), used };
}

export function produce(s: State) {
  for (const { f, site } of allFacilities(s)) {
    const d = FACILITIES[f.kind];
    if (f.status !== 'running' || !d.batch) continue;
    f.progress += f.manual ? (d.unpowered ?? 0) * 2 : 2;
    if (f.progress >= d.batch * 2) {
      f.progress = 0; f.made += sum(d.out!);
      if (sum(d.in ?? {})) use(s, site.id, d.in!);
      made(s, site.id, d.out!);
      visual(s, 'made', site.id);
    }
  }
}

export function settle(s: State, stops: string[]) {
  if (!s.tick || s.tick % INTERVAL) return;
  const rows: Settlement['rows'] = [];
  let hit = 0, served = 0;
  for (const id of SITE_IDS) {
    const x = s.sites[id];
    if (!x.households) { x.relief = {}; continue; }
    const n = need(x.households);
    if (s.tick <= x.coveredUntil) { rows.push({ site: id, households: x.households, need: n, got: n, covered: true }); x.relief = {}; served += x.households; continue; }
    const got: Inv = {};
    let short = 0;
    for (const r of ['food', 'water'] as const) {
      const shelf = Math.min(n[r]!, x.stock[r] ?? 0), extra = Math.min(n[r]! - shelf, x.relief[r] ?? 0);
      if (shelf) use(s, id, { [r]: shelf });
      got[r] = shelf + extra; short += n[r]! - got[r]!;
    }
    x.relief = {}; x.fill = Math.round((100 * sum(got)) / sum(n));
    rows.push({ site: id, households: x.households, need: n, got, covered: false });
    if (short) {
      x.misses++; x.supplied = 0;
      const d = Math.min(4, Math.max(1, Math.ceil((4 * short) / sum(n)))); hit += d;
      note(s, x.misses >= 3 ? 'short3' : x.misses === 2 ? 'short2' : 'short1', id, { food: n.food! - got.food!, water: n.water! - got.water! });
      stops.push('missed');
    } else { x.misses = 0; x.supplied++; served += x.households; }
  }
  const ok = rows.every((r) => sum(r.got) === sum(r.need));
  if (hit) trust(s, -Math.min(6, hit), 'short'); else trust(s, 1, 'served');
  s.settlement = { tick: s.tick, rows, ok };
  note(s, ok ? 'settled' : 'settled-short', null, { n: households(s) });
  visual(s, ok ? 'served' : 'missed', 'church');
  const scrap = fit(space(s, 'church'), 'scrap', Math.floor(served / balance.scrapPerHouseholds));
  if (scrap > 0) made(s, 'church', { scrap });
  market(s);
}

function market(s: State) {
  if (s.flags.contract === undefined || s.flags.contractOff !== undefined) return;
  const m = s.sites.market;
  if ((m.stock.food ?? 0) > 8) { note(s, 'market-wait', 'market'); return; }
  if (s.flags.waived > 0) s.flags.waived--;
  else if ((s.sites.church.stock.material ?? 0) >= 2) use(s, 'church', { material: 2 });
  else { note(s, 'market-unpaid', 'market'); return; }
  made(s, 'market', { food: 8 });
  if (has(s, 'kitchen')) { const n = fit(space(s, 'market'), 'produce', 4); if (n > 0) made(s, 'market', { produce: n }); }
}

/** Heat costs exposed households water once, at the end of the pulse. */
export function heat(s: State, stops: string[]) {
  if (s.tick === s.heat.start - balance.heat.warn && s.tick > 300) { note(s, 'heat-warning', null, {}); stops.push('report'); }
  if (s.tick === s.heat.start) { note(s, 'heat-start'); visual(s, 'heat'); }
  if (s.tick >= s.heat.end && !s.heat.settled) {
    s.heat.settled = true;
    let any = 0;
    for (const id of SITE_IDS) {
      const ex = exposed(s, id);
      if (!ex) continue;
      any += ex;
      const want = Math.ceil(ex / 4), got = Math.min(want, s.sites[id].stock.water ?? 0);
      if (got) use(s, id, { water: got });
      if (got < want) {
        if ((s.sites.church.stock.care ?? 0) > 0) { use(s, 'church', { care: 1 }); note(s, 'heat-care', id); }
        else trust(s, -3, 'heat');
      }
      note(s, 'heat-cost', id, { n: ex, water: got });
    }
    if (!any && flag(s, 'heatSafe')) trust(s, 2, 'heat-safe');
    note(s, 'heat-end');
    let next = s.heat.start - (s.heat.start % 1440) + balance.heat.dailyStart;
    while (next <= s.tick) next += 1440;
    s.heat = { start: next, end: next + balance.heat.dailyLength, settled: false };
  }
}
export const exposed = (s: State, id: SiteId) => Math.max(0, s.sites[id].households - safeBerths(s, id));

export interface Forecast { at: number; rows: { site: SiteId; need: Inv; have: Inv; coming: Inv; short: Inv; covered: boolean }[]; short: boolean }
export function forecast(s: State): Forecast {
  const at = nextSettlement(s.tick), rows: Forecast['rows'] = [];
  for (const id of SITE_IDS) {
    const x = s.sites[id];
    if (!x.households) continue;
    const n = need(x.households), covered = at <= x.coveredUntil, coming = incoming(s, id), short: Inv = {};
    if (!covered) for (const r of ['food', 'water'] as const) { const d = n[r]! - (x.stock[r] ?? 0) - (coming[r] ?? 0) - (x.relief[r] ?? 0); if (d > 0) short[r] = d; }
    rows.push({ site: id, need: n, have: { food: x.stock.food ?? 0, water: x.stock.water ?? 0 }, coming, short, covered });
  }
  return { at, rows, short: rows.some((r) => sum(r.short) > 0) };
}
export { isHeat, add };
