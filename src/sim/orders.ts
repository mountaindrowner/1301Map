import { type EN, type SiteId } from '../geo/geo';
import type { Nav, Travel } from '../geo/nav';
import {
  FACILITIES, INTERVAL, SITES, add, available, balance, capacityOf, covers, fits, flag, has, isGoods, jobDef, need, nextSettlement,
  note, remember, space, speedOf, sum, unit, vehiclesFree, visual,
} from './world';
import { type Command, type CrewId, type Facility, type FacilityKind, type Inv, RESOURCES, type State, type Step, type Unit } from './types';

export type Refusal = string;
const REPEATABLE = ['scrap', 'relief', 'swap', 'newcart', 'sort'];

/** Why a job cannot be ordered right now, or null. Also drives which buttons a site shows. */
export function jobBlocked(s: State, id: string): Refusal | null {
  const d = jobDef(s, id);
  if (!d) return 'unknown';
  const f = s.flags, j = s.jobs[id];
  if (j?.done && !REPEATABLE.includes(id)) return 'done';
  if (id.startsWith('build:')) {
    const [, site, kind] = id.split(':') as [string, SiteId, FacilityKind];
    const x = s.sites[site], def = SITES[site];
    if (!def.options.includes(kind)) return 'unsuitable';
    if (x.status === 'unknown') return 'unknown-site';
    if (x.status === 'entrusted') return 'entrusted';
    if (site === 'hall' && f.unlocked === undefined) return 'locked';
    if (site === 'yard' && f.truck === undefined) return 'locked';
    if (x.facilities.some((q) => q.kind === kind)) return 'done';
    const pending = Object.entries(s.jobs).filter(([k, v]) => k !== id && k.startsWith(`build:${site}:`) && !v.done).length;
    if (x.facilities.filter((q) => !FACILITIES[q.kind].socket).length + pending >= def.slots) return 'slots';
  }
  if (id === 'cart' && f.cart !== undefined) return 'done';
  if (id === 'unlock' && f.group === undefined) return 'unknown-site';
  if (id === 'terms' && (f.groupLate === undefined || f.groupJoined !== undefined)) return 'done';
  if (id === 'terms' && f.unlocked === undefined) return 'locked';
  if ((id === 'tow' || id === 'scrap' || id === 'market' || id === 'swap') && s.sites[d.site].status === 'unknown') return 'unknown-site';
  if (id === 'scrap' && f.truck === undefined) return 'locked';
  if ((id === 'strip' || id === 'entrust') && s.sites.signal.status === 'unknown') return 'unknown-site';
  if ((id === 'strip' || id === 'entrust') && (s.sites.signal.facilities.length || Object.keys(s.jobs).some((k) => k.startsWith('build:signal') ))) return 'slots';
  if (id === 'strip' && s.sites.signal.status === 'entrusted') return 'entrusted';
  if (id === 'entrust' && s.sites.signal.scar) return 'stripped';
  if (id.startsWith('agree-') && f.lead === undefined) return 'lead-first';
  if (id === 'newcart' && !has(s, 'workshop')) return 'locked';
  if (id === 'swap' && f.swapUsed !== undefined && s.tick - f.swapUsed < 1440) return 'daily';
  if (id === 'sort' && !fits(space(s, 'church'), { material: 2 })) return 'shelf-full';
  if (id === 'sort' && f.lead === undefined) return 'lead-first';
  if (id === 'relief' && !reliefTarget(s)) return 'not-needed';
  return null;
}

/** The household site that most needs an emergency shift, if any. Relief can never be stockpiled. */
export function reliefTarget(s: State): SiteId | null {
  let best: SiteId | null = null, worst = 0;
  for (const x of Object.values(s.sites)) {
    if (!x.households || sum(x.relief)) continue;
    const n = need(x.households), short = Math.max(0, n.food! - (x.stock.food ?? 0)) + Math.max(0, n.water! - (x.stock.water ?? 0));
    if (short > worst) { worst = short; best = x.id; }
  }
  return best;
}

/** Nobody heard the truck in time: flat battery, one more part. No parts must never mean no truck, only a slow push. */
export function towTerms(s: State, crews: number): { cost: Inv; byHand: boolean } {
  const parts = (crews < 2 ? 1 : 0) + (s.flags.yardLate !== undefined ? 1 : 0);
  return (available(s, 'church').parts ?? 0) >= parts ? { cost: parts ? { parts } : {}, byHand: false } : { cost: {}, byHand: true };
}

export function jobCost(s: State, id: string, crews: number): Inv {
  if (s.jobs[id]?.started || sum(s.jobs[id]?.staged ?? {})) return {};
  const d = jobDef(s, id)!, c = { ...(d.cost ?? {}) };
  if (id === 'tow') return towTerms(s, crews).cost;
  return c;
}

export interface Plan { error?: Refusal; vars?: Record<string, string | number>; steps: Step[]; cost: Inv }
const refuse = (error: string, vars?: Plan['vars']): Plan => ({ error, vars, steps: [], cost: {} });

export function planFor(s: State, nav: Nav, cmd: Command): Plan {
  if (cmd.kind === 'job') {
    const why = jobBlocked(s, cmd.job);
    if (why) return refuse(why);
    if (!cmd.crews.length) return refuse('no-crew');
    const others = s.units.filter((u) => !cmd.crews.includes(u.id as CrewId) && u.steps.some((x) => x.k === 'work' && x.job === cmd.job)).length;
    const cost = jobCost(s, cmd.job, cmd.crews.length + others), have = available(s, 'church');
    if (!covers(have, cost)) return refuse('cost', missing(cost, have));
    const d = jobDef(s, cmd.job)!;
    return { steps: [{ k: 'go', site: d.site, via: cmd.via }, { k: 'work', job: cmd.job }], cost };
  }
  if (cmd.kind === 'haul') {
    const { from, to } = cmd, want = clean(cmd.cargo);
    if (from === to || !sum(want)) return refuse('nothing');
    if (s.sites[from].status === 'unknown' || s.sites[to].status === 'unknown') return refuse('unknown-site');
    if (!covers(available(s, from), want)) return refuse('reserved', missing(want, available(s, from)));
    const sp = space(s, to);
    if (!fits(sp, want)) return refuse('full', { n: Math.max(0, RESOURCES.some((r) => isGoods(r) && want[r]) ? Math.min(sp.any, sp.goods) : sp.any) });
    const steps: Step[] = [], v = vehicleSteps(s, cmd.vehicle);
    if (v.error) return refuse(v.error);
    steps.push(...v.steps);
    const loads = split(want, capacityOf(cmd.vehicle));
    loads.forEach((cargo, i) => steps.push({ k: 'go', site: from, via: i ? undefined : cmd.via }, { k: 'load', site: from, cargo }, { k: 'go', site: to }, { k: 'unload', site: to }));
    if (cmd.vehicle !== 'foot') { if (to !== 'church') steps.push({ k: 'go', site: 'church' }); steps.push({ k: 'release' }); }
    return { steps, cost: {} };
  }
  if (cmd.kind === 'collect') {
    if (s.flags.group === undefined || s.flags.groupLate !== undefined || s.flags.groupJoined !== undefined) return refuse('done');
    const v = vehicleSteps(s, 'truck');
    if (v.error) return refuse(v.error);
    return { steps: [...v.steps, { k: 'go', site: 'hall' }, { k: 'board', site: 'hall' }, { k: 'go', site: 'church' }, { k: 'unload', site: 'church' }, { k: 'release' }], cost: {} };
  }
  void nav;
  return { steps: [], cost: {} };
}

function vehicleSteps(s: State, v: Travel): { error?: string; steps: Step[] } {
  if (v === 'foot') return { steps: [] };
  if (vehiclesFree(s, v) < 1) return { error: v === 'cart' ? 'no-cart' : 'no-truck', steps: [] };
  if (v === 'truck' && (s.sites.church.stock.fuel ?? 0) < 1 && s.truckCm > balance.truckMetersPerFuel * 60) return { error: 'no-fuel', steps: [] };
  return { steps: [{ k: 'go', site: 'church' }, { k: 'take', vehicle: v }] };
}
export const clean = (i: Inv): Inv => Object.fromEntries(RESOURCES.filter((r) => (i[r] ?? 0) > 0).map((r) => [r, Math.floor(i[r]!)]));
function missing(want: Inv, have: Inv) {
  const r = RESOURCES.find((q) => (want[q] ?? 0) > (have[q] ?? 0))!;
  return { resource: r, need: want[r] ?? 0, have: Math.max(0, have[r] ?? 0) };
}
export function split(cargo: Inv, cap: number): Inv[] {
  const out: Inv[] = [], left = { ...cargo };
  while (sum(left)) {
    const load: Inv = {};
    for (const r of RESOURCES) { const n = Math.min(left[r] ?? 0, cap - sum(load)); if (n > 0) add(load, { [r]: n }); }
    add(left, load, -1); out.push(load);
  }
  return out;
}

/** Work time in minutes for this crew mix. Specialists are quicker at their own trade. */
export function workMinutes(s: State, job: string, crews: string[]): number {
  const d = jobDef(s, job)!;
  let m = crews.length > 1 ? d.duo : d.solo;
  if (job === 'tow' && (s.jobs.tow ? s.jobs.tow.byHand : towTerms(s, crews.length).byHand)) m *= 2;
  if (d.kind === 'repair' && crews.includes('repair')) m *= 0.75;
  if (d.kind === 'talk' && crews.includes('neighbors')) m *= 0.67;
  return Math.ceil(m);
}
export const loadMinutes = (u: { id: string }) => (u.id === 'neighbors' ? 3 : balance.loadMinutes);

export interface Preview { error?: Refusal; vars?: Plan['vars']; arrive: number; done: number; travel: number; work: number; meters: number; cost: Inv; route: EN[]; trips: number }
export function preview(s: State, nav: Nav, cmd: Command): Preview {
  const p = planFor(s, nav, cmd), id = cmd.kind === 'job' ? cmd.crews[0] : cmd.kind === 'haul' || cmd.kind === 'collect' ? cmd.crew : null;
  const out: Preview = { error: p.error, vars: p.vars, arrive: 0, done: 0, travel: 0, work: 0, meters: 0, cost: p.cost, route: [], trips: 0 };
  if (p.error || !id) return out;
  const u = unit(s, id);
  let pos = u.pos, how: Travel = 'foot', t = 0;
  for (const st of p.steps) {
    if (st.k === 'go') {
      const r = travel(nav, pos, st.site, how, st.via);
      if (!r) return { ...out, error: 'unreachable' };
      const m = Math.ceil((r.length * 100) / speedOf(how));
      t += m; out.travel += m; out.meters += r.length; pos = nav.access[st.site];
      if (!out.trips) out.route.push(...r.points);
    }
    if (st.k === 'take') how = st.vehicle;
    if (st.k === 'load') { if (!out.arrive) out.arrive = t; t += loadMinutes(u); out.work += loadMinutes(u); }
    if (st.k === 'board') { out.arrive = t; t += 5; }
    if (st.k === 'unload') { t += 1; out.trips++; }
    if (st.k === 'work' && cmd.kind === 'job') { out.arrive = t; const w = Math.ceil(workMinutes(s, st.job, cmd.crews) * (1 - (s.jobs[st.job]?.progress ?? 0) / 100000)); t += w; out.work += w; }
  }
  out.done = t;
  return out;
}
export function travel(nav: Nav, a: EN, to: SiteId, how: Travel, via: EN[] = []): { points: EN[]; length: number } | null {
  const points: EN[] = []; let length = 0, at = a;
  for (const p of [...via, nav.access[to]]) {
    const r = nav.route(at, p, how);
    if (!r) return null;
    points.push(...(points.length ? r.points.slice(1) : r.points)); length += r.length; at = p;
  }
  return { points, length };
}

export function newFacility(s: State, kind: FacilityKind, site: SiteId, readyAt = s.tick): Facility {
  const f: Facility = { id: `${kind}@${site}`, kind, on: true, progress: 0, readyAt, ownPowerUntil: 0, tank: 0, status: 'starting', made: 0, manual: false };
  s.sites[site].facilities.push(f);
  if (!s.priority.includes(f.id)) s.priority.push(f.id);
  return f;
}
function dropFacility(s: State, site: SiteId, f: Facility) {
  s.sites[site].facilities = s.sites[site].facilities.filter((x) => x !== f);
  s.priority = s.priority.filter((x) => x !== f.id);
}

export function begin(s: State, u: Unit, cmd: Command, p: Plan) {
  u.steps = p.steps.map((x) => ({ ...x })); u.t = 0; u.path = null; u.blocked = null;
  u.order = cmd.kind === 'job' ? cmd.job : cmd.kind;
}
function stage(s: State, job: string, cost: Inv) {
  let j = s.jobs[job];
  if (!j || j.done) j = s.jobs[job] = { progress: 0, started: false, staged: {}, done: false };
  add(s.sites.church.stock, cost, -1); add(j.staged, cost);
}
export function unstage(s: State, job: string) {
  const j = s.jobs[job];
  if (!j || j.started || s.units.some((u) => u.steps.some((x) => x.k === 'work' && x.job === job))) return;
  add(s.sites.church.stock, j.staged); delete s.jobs[job];
}
const crewsOf = (c: Command): CrewId[] => (c.kind === 'job' ? c.crews : c.kind === 'haul' || c.kind === 'collect' ? [c.crew] : []);

/** Start a validated crew order. Reservation of crew, inputs and destination space is one step. */
export function start(s: State, nav: Nav, cmd: Command): Refusal | null {
  const p = planFor(s, nav, cmd);
  if (p.error) return p.error;
  for (const c of crewsOf(cmd)) for (const st of p.steps) if (st.k === 'go' && !travel(nav, unit(s, c).pos, st.site, 'foot', st.via)) return 'unreachable';
  if (cmd.kind === 'job') { const slow = cmd.job === 'tow' && !s.jobs.tow && towTerms(s, cmd.crews.length).byHand; stage(s, cmd.job, p.cost); if (slow) s.jobs.tow.byHand = true; if (cmd.job === 'tow' && cmd.collect) s.flags.towCollect = s.tick; }
  for (const c of crewsOf(cmd)) begin(s, unit(s, c), cmd, p);
  flag(s, 'firstOrder');
  return null;
}

export function apply(s: State, nav: Nav, cmd: Command): Refusal | null {
  switch (cmd.kind) {
    case 'job': case 'haul': case 'collect': {
      const us = crewsOf(cmd).map((c) => unit(s, c));
      if (!us.length || us.some((u) => !u)) return 'no-crew';
      if (us.some((u) => u.steps.length)) {
        if (!('queue' in cmd) || !cmd.queue) return 'busy';
        if (us.some((u) => u.queue.length >= 2)) return 'queue-full';
        if (us.length > 1) return 'queue-pair';
        us[0].queue.push({ ...cmd, queue: false } as Command);
        return null;
      }
      return start(s, nav, cmd);
    }
    case 'cancel': {
      const u = unit(s, cmd.crew);
      if (!u.steps.length) return 'idle';
      const job = u.steps.find((x) => x.k === 'work');
      u.queue = []; u.steps = []; u.path = null; u.t = 0; u.blocked = null; u.order = 'return';
      if (job?.k === 'work') unstage(s, job.job);
      u.steps.push({ k: 'go', site: 'church' });
      if (sum(u.carry) || u.people) u.steps.push({ k: 'unload', site: 'church' });
      if (u.vehicle !== 'foot') u.steps.push({ k: 'release' });
      return null;
    }
    case 'socket': {
      if (s.flags.lead === undefined) return 'lead-first';
      const old = s.sites.church.facilities.find((f) => FACILITIES[f.kind].socket);
      if (old?.kind === cmd.mode) return 'done';
      if (old) dropFacility(s, 'church', old);
      const f = newFacility(s, cmd.mode, 'church', s.tick + 5);
      s.priority = [...s.priority.filter((x) => x !== f.id), f.id];
      flag(s, 'socket'); note(s, `socket-${cmd.mode}`, 'church');
      return null;
    }
    case 'convert': {
      const wing = s.sites.hall.facilities.find((f) => FACILITIES[f.kind].wing);
      if (!wing || !FACILITIES[cmd.to]?.wing || s.flags.converted !== undefined) return 'done';
      if (wing.kind === cmd.to || s.sites.hall.facilities.some((f) => f.kind === cmd.to)) return 'done';
      dropFacility(s, 'hall', wing); delete s.jobs[`build:hall:${wing.kind}`];
      const f = newFacility(s, cmd.to, 'hall', s.tick + 10);
      f.ownPowerUntil = s.tick + 10 + INTERVAL;
      s.jobs[`build:hall:${cmd.to}`] = { progress: 100000, started: true, staged: {}, done: true };
      flag(s, 'converted'); remember(s, 'hall', `wing-${cmd.to}`); visual(s, 'renovate', 'hall');
      return null;
    }
    case 'toggle': {
      const f = s.sites[cmd.site].facilities.find((x) => x.id === cmd.facility);
      if (!f) return 'unknown';
      f.on = !f.on; return null;
    }
    case 'priority': {
      const i = s.priority.indexOf(cmd.id), j = i + cmd.dir;
      if (i < 0 || j < 0 || j >= s.priority.length) return 'edge';
      [s.priority[i], s.priority[j]] = [s.priority[j], s.priority[i]]; return null;
    }
    case 'service': {
      const { from, to, vehicle } = cmd, cargo = clean(cmd.cargo), back = clean(cmd.back ?? {});
      if (from === to || !sum(cargo)) return 'nothing';
      if (s.flags.lead === undefined) return 'lead-first';
      if (s.sites[from].status === 'unknown' || s.sites[to].status === 'unknown') return 'unknown-site';
      if (sum(cargo) > capacityOf(vehicle) || sum(back) > capacityOf(vehicle)) return 'capacity';
      if (vehicle !== 'foot' && vehiclesFree(s, vehicle) < 1) return vehicle === 'cart' ? 'no-cart' : 'no-truck';
      if (s.services.some((v) => v.from === from && v.to === to)) return 'duplicate';
      const id = `route-${s.nextId++}`;
      s.services.push({ id, from, to, cargo, back, vehicle, active: true, trips: 0, delivered: 0, created: s.tick, state: 'waiting', replaces: (s.hauls[`${from}>${to}`] ?? 0) > 0 });
      s.units.push({ id, kind: 'porter', pos: nav.access.church, site: 'church', steps: [], t: 0, path: null, pathCm: 0, doneCm: 0, carry: {}, people: 0, vehicle, order: 'service', blocked: null, queue: [], from: null });
      s.priority.push(id); note(s, 'service-start', to, { from, to }); visual(s, 'service', from);
      return null;
    }
    case 'service-end': {
      const v = s.services.find((x) => x.id === cmd.id);
      if (!v) return 'unknown';
      v.active = false; s.priority = s.priority.filter((x) => x !== v.id);
      const u = unit(s, v.id);
      // Whatever is on the cart still has to be put somewhere real.
      u.steps = [{ k: 'go', site: 'church' }, ...(sum(u.carry) ? [{ k: 'unload', site: 'church' } as Step] : []), { k: 'release' }];
      u.path = null; u.t = 0; return null;
    }
    case 'steward': {
      const x = s.sites[cmd.site];
      if (!x.steward && !stable(s, cmd.site)) return 'not-stable';
      if (!x.steward) { remember(s, cmd.site, 'steward'); note(s, 'steward', cmd.site); visual(s, 'steward', cmd.site); }
      x.steward = cmd.policy; return null;
    }
    case 'contract': { if (s.flags.contract === undefined) return 'locked'; if (cmd.on) delete s.flags.contractOff; else s.flags.contractOff = s.tick; return null; }
    case 'read': { const r = s.reports.find((x) => x.id === cmd.report); if (r) r.read = true; return null; }
  }
}

/** Two supplied settlements, a working delivery and a reserve on the shelf. */
export function stable(s: State, site: SiteId): boolean {
  const x = s.sites[site];
  return x.households > 0 && x.supplied >= 2 && covers(x.stock, need(x.households)) && s.services.some((v) => v.active && v.to === site && v.trips > 0);
}

export function finishJob(s: State, id: string, workers: Unit[]) {
  const j = s.jobs[id];
  j.done = true;
  add(s.ledger.used, j.staged); j.staged = {};
  const f = s.flags, lead = workers[0];
  const home = (u: Unit) => { u.steps = [{ k: 'go', site: 'church' }]; };
  if (id.startsWith('build:')) {
    const [, site, kind] = id.split(':') as [string, SiteId, FacilityKind], d = FACILITIES[kind];
    const fac = newFacility(s, kind, site, s.tick + (d.matures ?? 0));
    s.sites[site].status = 'online'; s.sites[site].scar = false;
    if (d.supply) fac.tank = 0;
    if (kind === 'water') s.priority = [fac.id, ...s.priority.filter((x) => x !== fac.id)];
    if (d.wing && f.wing === undefined) {
      f.wing = s.tick; fac.ownPowerUntil = s.tick + INTERVAL;
      if (d.gift) { add(s.sites[site].stock, d.gift); add(s.ledger.made, d.gift); }
    }
    remember(s, site, `built-${kind}`); note(s, `built-${kind}`, site); visual(s, d.power || d.supply || d.solar ? 'power' : 'renovate', site);
  } else switch (id) {
    case 'cart':
      s.vehicles.cart++; f.cart = s.tick; lead.vehicle = 'cart'; lead.steps = [{ k: 'go', site: 'church' }, { k: 'release' }];
      note(s, 'cart', 'neighbors'); visual(s, 'cart', 'neighbors'); break;
    case 'newcart': s.vehicles.cart++; note(s, 'newcart', 'hall'); break;
    case 'agree-bluedoor': case 'agree-neighbors': {
      const site = jobDef(s, id)!.site, x = s.sites[site];
      x.households = site === 'bluedoor' ? 4 : 2; x.status = 'recovered';
      x.coveredUntil = s.tick + (nextSettlement(s.tick) - s.tick < 150 ? INTERVAL : 0);
      remember(s, site, 'agreed'); note(s, id, site, { n: x.households }); visual(s, 'towels', site); break;
    }
    case 'unlock':
      f.unlocked = s.tick; s.sites.hall.status = 'recovered'; s.sites.hall.berths = 6;
      remember(s, 'hall', 'unlocked'); visual(s, 'open', 'hall');
      if (f.groupLate === undefined && f.groupJoined === undefined && !s.units.some((u) => u.steps[0]?.k === 'board')) joinHall(s);
      note(s, 'unlocked', 'hall'); break;
    case 'terms': f.groupOwn = s.tick; joinHall(s); note(s, 'terms', 'hall'); break;
    case 'tow': {
      s.vehicles.truck = 1; f.truck = s.tick; s.truckCm = -200000; s.sites.yard.status = 'recovered';
      lead.vehicle = 'truck';
      const pick = f.towCollect !== undefined && f.group !== undefined && f.groupLate === undefined && f.groupJoined === undefined;
      lead.steps = [{ k: 'loadall', site: 'yard' }, ...(pick ? [{ k: 'go', site: 'hall' }, { k: 'board', site: 'hall' }] as Step[] : []), { k: 'go', site: 'church' }, { k: 'unload', site: 'church' }, { k: 'release' }];
      workers.slice(1).forEach(home);
      remember(s, 'yard', 'towed'); note(s, 'tow', 'yard'); visual(s, 'truck', 'yard'); break;
    }
    case 'sort': add(s.sites.church.stock, { material: 2 }); add(s.ledger.made, { material: 2 }); note(s, 'sort', 'church'); break;
    case 'scrap': add(s.sites.yard.stock, { scrap: 4 }); add(s.ledger.made, { scrap: 4 }); note(s, 'scrap', 'yard'); break;
    case 'market': f.contract = s.tick; f.waived = 2; s.sites.market.status = 'recovered'; add(s.sites.market.stock, { food: 8 }); add(s.ledger.made, { food: 8 }); f.waived--; remember(s, 'market', 'contract'); note(s, 'contract', 'market'); visual(s, 'open', 'market'); break;
    case 'strip': s.sites.signal.scar = true; s.sites.signal.status = 'surveyed'; add(s.sites.signal.stock, { parts: 2 }); add(s.ledger.made, { parts: 2 }); lead.steps = [{ k: 'load', site: 'signal', cargo: { parts: 2 } }, { k: 'go', site: 'church' }, { k: 'unload', site: 'church' }]; f.signal = s.tick; remember(s, 'signal', 'stripped'); note(s, 'strip', 'signal'); break;
    case 'entrust': s.sites.signal.status = 'entrusted'; f.signal = s.tick; remember(s, 'signal', 'entrusted'); note(s, 'entrust', 'signal'); visual(s, 'steward', 'signal'); break;
    case 'swap': f.swapUsed = s.tick; add(s.sites.north.stock, { fuel: 2 }); add(s.ledger.made, { fuel: 2 }); lead.steps = [{ k: 'load', site: 'north', cargo: { fuel: 2 } }, { k: 'go', site: 'church' }, { k: 'unload', site: 'church' }]; note(s, 'swap', 'north'); break;
    case 'relief': {
      const t = reliefTarget(s);
      if (t) { const n = need(s.sites[t].households); s.sites[t].relief = { food: Math.ceil(n.food! / 2), water: Math.ceil(n.water! / 2) }; note(s, 'relief', t); }
      break;
    }
  }
}
/** Hall households get a grace settlement if they join just before one. */
function joinHall(s: State) { s.sites.hall.households += 6; s.sites.hall.coveredUntil = s.tick + (nextSettlement(s.tick) - s.tick < 150 ? INTERVAL : 0); flag(s, 'groupJoined'); visual(s, 'towels', 'hall'); }
