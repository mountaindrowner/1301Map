import type { Nav } from '../geo/nav';
import type { SiteId } from '../geo/geo';
import { FACILITIES, add, available, balance, capacityOf, fit, flag, incoming, need, nextSettlement, note, space, sum, use, visual } from './world';
import { finishJob, loadMinutes, planFor, start, travel, workMinutes } from './orders';
import { type Inv, RESOURCES, type Resource, type Service, type State, type Unit } from './types';

export function moveUnits(s: State, nav: Nav, stops: string[]) {
  for (const v of s.services) runService(s, v);
  for (const u of [...s.units]) tickUnit(s, nav, u, stops);
  work(s, stops);
  const gone = s.units.filter((u) => u.kind === 'porter' && !u.steps.length && !s.services.find((v) => v.id === u.id)?.active).map((u) => u.id);
  if (gone.length) { s.units = s.units.filter((u) => !gone.includes(u.id)); s.services = s.services.filter((v) => !gone.includes(v.id)); }
}

function tickUnit(s: State, nav: Nav, u: Unit, stops: string[]) {
  if (!u.steps.length && u.queue.length) {
    const next = u.queue.shift()!, why = planFor(s, nav, next).error ?? start(s, nav, next);
    if (why) { note(s, 'queue-dropped', null, { crew: u.id, why }); stops.push('idle'); }
  }
  const had = u.steps.length > 0;
  for (let guard = 0; guard < 8 && u.steps.length; guard++) {
    const st = u.steps[0];
    const next = () => { u.steps.shift(); u.t = 0; u.blocked = null; };
    if (st.k === 'go') {
      if (!u.path) {
        const r = travel(nav, u.pos, st.site, u.vehicle, st.via);
        if (!r) { u.blocked = 'route'; return; }
        u.path = r.points; u.pathCm = Math.round(r.length * 100); u.doneCm = 0;
        if (u.pathCm < 50) { u.path = null; u.site = st.site; next(); continue; }
        u.site = null;
      }
      const d = Math.min(balance.speedCmPerMin[u.vehicle], u.pathCm - u.doneCm);
      u.doneCm += d;
      if (u.vehicle === 'truck') {
        s.truckCm += d;
        if (s.truckCm >= balance.truckMetersPerFuel * 100 && (s.sites.church.stock.fuel ?? 0) >= 1) { use(s, 'church', { fuel: 1 }); s.truckCm -= balance.truckMetersPerFuel * 100; }
      }
      if (u.doneCm >= u.pathCm) { u.pos = nav.access[st.site]; u.site = st.site; u.path = null; next(); }
      return;
    }
    if (st.k === 'take') { u.vehicle = st.vehicle; next(); continue; }
    if (st.k === 'release') { u.vehicle = 'foot'; next(); continue; }
    if (st.k === 'load' || st.k === 'loadall') {
      if (++u.t < loadMinutes(u)) return;
      const shelf = s.sites[st.site].stock, take: Inv = {};
      let left = capacityOf(u.vehicle) - sum(u.carry);
      for (const r of RESOURCES) {
        const n = Math.min(st.k === 'load' ? (st.cargo[r] ?? 0) : (shelf[r] ?? 0), shelf[r] ?? 0, left);
        if (n > 0) { add(take, { [r]: n }); left -= n; }
      }
      add(shelf, take, -1); add(u.carry, take); u.from = st.site; next();
      return;
    }
    if (st.k === 'board') {
      if (++u.t < 5) return;
      if (s.flags.groupJoined === undefined && s.flags.groupLate === undefined) { u.people = 6; flag(s, 'groupJoined'); note(s, 'boarded', 'hall'); }
      next(); return;
    }
    if (st.k === 'unload') {
      if (++u.t < balance.unloadMinutes) return;
      if (u.people) { s.sites[st.site].households += u.people; u.people = 0; note(s, 'arrived', st.site, { n: 6 }); visual(s, 'towels', st.site); }
      const free = space(s, st.site, false), drop: Inv = {};
      for (const r of RESOURCES) { const n = fit(free, r, u.carry[r] ?? 0); if (n > 0) add(drop, { [r]: n }); }
      add(s.sites[st.site].stock, drop); add(u.carry, drop, -1);
      const n = sum(drop);
      if (n) {
        const svc = u.kind === 'porter' ? s.services.find((v) => v.id === u.id) : null;
        const src = svc ? (st.site === svc.to ? svc.from : svc.to) : u.from;
        if (svc && st.site === svc.to) { svc.trips++; svc.delivered += n; }
        if (src) { const k = `${src}>${st.site}`; s.hauls[k] = (s.hauls[k] ?? 0) + n; }
        if (u.kind === 'crew') note(s, 'delivered', st.site, { n, crew: u.id });
        visual(s, 'delivery', st.site);
      }
      if (sum(u.carry)) { u.blocked = 'full'; return; }
      next(); return;
    }
    if (st.k === 'work') return;
  }
  if (had && !u.steps.length && u.kind === 'crew' && !u.queue.length) { u.order = null; stops.push('idle'); }
}
function work(s: State, stops: string[]) {
  const at = new Map<string, Unit[]>();
  for (const u of s.units) { const st = u.steps[0]; if (st?.k === 'work') at.set(st.job, [...(at.get(st.job) ?? []), u]); }
  for (const [id, us] of at) {
    const j = s.jobs[id];
    if (!j || j.done) { for (const u of us) { u.steps.shift(); u.t = 0; } continue; }
    if (us.every((u) => u.t === 0) && !j.started) { j.started = true; add(s.ledger.used, j.staged); j.staged = {}; }
    for (const u of us) u.t++;
    j.progress += Math.round(100000 / workMinutes(s, id, us.map((u) => u.id)));
    if (j.progress >= 99900) {
      for (const u of us) { u.steps = []; u.t = 0; }
      finishJob(s, id, us);
      for (const u of us) if (!u.steps.length && !u.queue.length) u.order = null;
      stops.push('job');
    }
  }
}

/** What a destination still has a use for. Keeps carts from burying a porch in water. */
export function wants(s: State, site: SiteId, r: Resource): number {
  const x = s.sites[site];
  let target = 0;
  if (x.households && (r === 'food' || r === 'water')) target += need(x.households)[r]! * (x.steward === 'local' ? 3 : x.steward === 'share' ? 1 : 2);
  for (const f of x.facilities) target += (FACILITIES[f.kind].in?.[r] ?? 0) * 4;
  if (site === 'church') target = r === 'water' || r === 'food' ? 32 : 24;
  if (!x.households && !x.facilities.length) target = 16;
  return Math.max(0, target - (x.stock[r] ?? 0) - (incoming(s, site)[r] ?? 0));
}
function runService(s: State, v: Service) {
  const u = s.units.find((x) => x.id === v.id);
  if (!u || !v.active || v.state === 'staff' || u.steps.length) return;
  const pick = (a: SiteId, b: SiteId, cargo: Inv): Inv => {
    const have = available(s, a), out: Inv = {};
    const sp = space(s, b);
    // The source keeps enough for its own next settlement.
    const floor = need(s.sites[a].households);
    for (const r of RESOURCES) {
      const own = s.sites[a].facilities.reduce((n, f) => n + (FACILITIES[f.kind].in?.[r] ?? 0), 0);
      const n = Math.min(cargo[r] ?? 0, (have[r] ?? 0) - (floor[r] ?? 0) - own, wants(s, b, r));
      if (n > 0) { const k = fit(sp, r, n); if (k) out[r] = k; }
    }
    return out;
  };
  const go = pick(v.from, v.to, v.cargo), n = sum(go);
  const soon = nextSettlement(s.tick) - s.tick < 60;
  if (!n || (n < Math.ceil(sum(v.cargo) / 2) && !soon)) { v.state = 'waiting'; return; }
  v.state = 'running';
  u.steps = [
    ...(v.vehicle !== 'foot' && u.vehicle === 'foot' ? [{ k: 'go', site: 'church' }, { k: 'take', vehicle: v.vehicle }] as Unit['steps'] : []),
    { k: 'go', site: v.from }, { k: 'load', site: v.from, cargo: go }, { k: 'go', site: v.to }, { k: 'unload', site: v.to },
  ];
  const back = pick(v.to, v.from, v.back);
  if (sum(back)) u.steps.push({ k: 'load', site: v.to, cargo: back }, { k: 'go', site: v.from }, { k: 'unload', site: v.from });
}
