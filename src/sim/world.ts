import balance from '../content/balance.json';
import facilities from '../content/facilities.json';
import jobs from '../content/jobs.json';
import siteDefs from '../content/sites.json';
import { type EN, SITE_IDS, type SiteId } from '../geo/geo';
import type { Nav, Travel } from '../geo/nav';
import { type Facility, type FacilityKind, type Inv, RESOURCES, type Resource, type Site, type State, type Unit } from './types';

export { balance };
export interface FacilityDef {
  cost: Inv; power: number; shifts: number; build: number; berths?: number; batch?: number; in?: Inv; out?: Inv;
  unpowered?: number; wing?: boolean; gift?: Inv; matures?: number; supply?: number; solar?: number; socket?: boolean;
}
export const FACILITIES = facilities as unknown as Record<FacilityKind, FacilityDef>;
export interface JobDef { site: SiteId; solo: number; duo: number; kind: 'repair' | 'talk' | 'work'; cost?: Inv }
export const JOBS = jobs as unknown as Record<string, JobDef>;
export const SITES = siteDefs as unknown as Record<SiteId, { cap: number; slots: number; options: FacilityKind[] }>;
export const INTERVAL = balance.interval;

export const sum = (i: Inv) => RESOURCES.reduce((a, r) => a + (i[r] ?? 0), 0);
export const add = (a: Inv, b: Inv, k = 1) => { for (const r of RESOURCES) if (b[r]) { const v = (a[r] ?? 0) + k * b[r]!; if (v) a[r] = v; else delete a[r]; } return a; };
export const covers = (a: Inv, b: Inv) => RESOURCES.every((r) => (a[r] ?? 0) >= (b[r] ?? 0));

/** build:<site>:<kind> jobs come from the facility table, so a new recipe never needs a new controller. */
export function jobDef(s: State, id: string): JobDef | null {
  if (!id.startsWith('build:')) {
    const j = JOBS[id] ?? null;
    if (id === 'relief' && j) return { ...j, site: 'church' };
    return j;
  }
  const [, site, kind] = id.split(':') as [string, SiteId, FacilityKind];
  const f = FACILITIES[kind];
  if (!f || !SITES[site]) return null;
  const cost = { ...f.cost };
  // Stripping a shell for tonight's parts makes reopening it dearer.
  if (s.sites[site].scar) cost.material = (cost.material ?? 0) + 2;
  return { site, solo: f.build, duo: Math.ceil(f.build * 0.6), kind: 'repair', cost };
}

export function newWorld(nav: Nav, seed = 1301): State {
  const mk = (id: SiteId, stock: Inv = {}): Site => ({
    id, status: 'unknown', stock, households: 0, berths: 0, facilities: [], misses: 0, supplied: 0, fill: 100,
    coveredUntil: 0, relief: {}, steward: null, scar: false, history: [],
  });
  const sites = Object.fromEntries(SITE_IDS.map((id) => [id, mk(id)])) as Record<SiteId, Site>;
  const b = balance.start;
  Object.assign(sites.church, { status: 'online', stock: { ...b.stock }, households: b.households, berths: b.berths });
  Object.assign(sites.bluedoor, { status: 'observed', stock: { water: 8 } });
  sites.neighbors.status = 'observed';
  sites.yard.stock = { material: 6, parts: 2 };
  const crew = (id: string): Unit => ({
    id, kind: 'crew', pos: nav.access.church, site: 'church', steps: [], t: 0, path: null, pathCm: 0, doneCm: 0,
    carry: {}, people: 0, vehicle: 'foot', order: null, blocked: null, queue: [], from: null,
  });
  return {
    schema: 1, seed, tick: 0, commands: [], sites, units: [crew('neighbors'), crew('repair')], services: [], jobs: {},
    vehicles: { cart: 0, truck: 0 }, truckCm: 0, priority: [], tank: b.tankMinutes, trust: b.trust, trustLog: [], flags: {},
    heat: { start: balance.heat.first[0], end: balance.heat.first[1], settled: false },
    reports: [], log: [], events: [], eventSeq: 0, settlement: null, hauls: {}, ledger: { made: {}, used: {} }, nextId: 1,
  };
}

// ---- Derived facts. Reservations are computed from what units are committed to do, never stored twice. ----

export const minuteOfDay = (tick: number) => (balance.clock.startMinute + tick) % 1440;
export const nextSettlement = (tick: number) => (Math.floor(tick / INTERVAL) + 1) * INTERVAL;
export const households = (s: State) => SITE_IDS.reduce((a, id) => a + s.sites[id].households, 0) + s.units.reduce((a, u) => a + u.people, 0);
export const need = (hh: number): Inv => (hh ? { food: Math.ceil(hh / 2), water: Math.ceil(hh / 2) } : {});
export const unit = (s: State, id: string) => s.units.find((u) => u.id === id)!;
export const allFacilities = (s: State) => SITE_IDS.flatMap((id) => s.sites[id].facilities.map((f) => ({ f, site: s.sites[id] })));
export const has = (s: State, kind: FacilityKind, site?: SiteId) => allFacilities(s).some((x) => x.f.kind === kind && (!site || x.site.id === site) && s.tick >= x.f.readyAt);

export function reservedOut(s: State, site: SiteId): Inv {
  const out: Inv = {};
  for (const u of s.units) for (const st of u.steps) if (st.k === 'load' && st.site === site) add(out, st.cargo);
  return out;
}
export function available(s: State, site: SiteId): Inv { return add({ ...s.sites[site].stock }, reservedOut(s, site), -1); }
export function incoming(s: State, site: SiteId): Inv {
  const inn: Inv = {};
  for (const u of s.units) {
    const held: Inv = { ...u.carry };
    for (const st of u.steps) {
      if (st.k === 'load') add(held, st.cargo);
      if (st.k === 'loadall') add(held, available(s, st.site));
      if (st.k === 'unload') { if (st.site === site) add(inn, held); for (const r of RESOURCES) delete held[r]; }
    }
  }
  return inn;
}
const GOODS: Resource[] = ['material', 'parts', 'fuel', 'care', 'scrap'];
export const isGoods = (r: Resource) => GOODS.includes(r);
const goods = (i: Inv) => GOODS.reduce((a, r) => a + (i[r] ?? 0), 0);
/** Building stock may fill at most this share of a shelf, so lumber can never crowd out drinking water. */
export const GOODS_SHARE = 0.6;
/** Raw produce waits for a kitchen. Without a limit a garden fills the hall and leaves the cook no room to work. */
export const PRODUCE_SHARE = 0.25;
/** Room every shelf keeps open for food, and again for water, whatever else arrives. */
export const STAPLE_SHARE = 0.15;
export interface Space { any: number; goods: number; produce: number; food: number; water: number }
/** Free room at a site. `freed` is what a workshop is about to use up before it puts its output down. */
export function space(s: State, site: SiteId, withIncoming = true, freed: Inv = {}): Space {
  const held = add({ ...s.sites[site].stock }, withIncoming ? incoming(s, site) : {}), cap = SITES[site].cap, keep = Math.floor(cap * STAPLE_SHARE);
  for (const r of RESOURCES) if (freed[r]) held[r] = (held[r] ?? 0) - freed[r]!;
  return { any: cap - sum(held), goods: Math.floor(cap * GOODS_SHARE) - goods(held), produce: Math.floor(cap * PRODUCE_SHARE) - (held.produce ?? 0), food: Math.max(0, keep - (held.food ?? 0)), water: Math.max(0, keep - (held.water ?? 0)) };
}
/** Take up to n of r out of the remaining space. */
export function fit(sp: Space, r: Resource, n: number): number {
  const kept = (r === 'food' ? 0 : sp.food) + (r === 'water' ? 0 : sp.water);
  const k = Math.max(0, Math.min(n, sp.any - kept, isGoods(r) ? sp.goods : r === 'produce' ? sp.produce : Infinity));
  sp.any -= k; if (isGoods(r)) sp.goods -= k;
  if (r === 'produce') sp.produce -= k;
  if (r === 'food' || r === 'water') sp[r] = Math.max(0, sp[r] - k);
  return k;
}
export function fits(sp: Space, i: Inv): boolean { const q = { ...sp }; return RESOURCES.every((r) => fit(q, r, i[r] ?? 0) === (i[r] ?? 0)); }
export const vehiclesFree = (s: State, v: 'cart' | 'truck') =>
  s.vehicles[v] - s.units.filter((u) => u.vehicle === v || u.steps.some((x) => x.k === 'take' && x.vehicle === v)).length;

/**
 * Volunteers a site can spare. After two misses in a row the unfed share stays home, but never more
 * than half of them: a late cart must not start a collapse the player cannot climb out of.
 */
export const restedAt = (s: State, id: SiteId) => { const x = s.sites[id]; return x.misses < 2 ? x.households : Math.ceil((x.households * Math.max(50, x.fill)) / 100); };
export function power(s: State): { supply: number; used: number } {
  let supply = s.tank > 0 ? balance.start.powerW : 0, used = 0;
  const m = minuteOfDay(s.tick), sun = m >= 420 && m < 1140;
  for (const { f } of allFacilities(s)) {
    if (s.tick < f.readyAt) continue;
    const d = FACILITIES[f.kind];
    if (d.supply && f.tank > 0 && f.on) supply += d.supply;
    if (d.solar && sun) supply += d.solar;
    if (d.power && f.status === 'running' && s.tick >= f.ownPowerUntil && !f.manual) used += d.power;
  }
  return { supply, used };
}
export const drawsGrid = (s: State, f: Facility) => FACILITIES[f.kind].power > 0 && s.tick >= f.ownPowerUntil;
export function safeBerths(s: State, site: SiteId): number {
  const x = s.sites[site];
  if (site === 'bluedoor' || site === 'neighbors') return x.households;
  return x.berths + x.facilities.reduce((a, f) => a + (f.status === 'running' ? (FACILITIES[f.kind].berths ?? 0) : 0), 0);
}
export const isHeat = (s: State) => s.tick >= s.heat.start && s.tick < s.heat.end;
export const speedOf = (v: Travel) => balance.speedCmPerMin[v];
export const capacityOf = (v: Travel) => balance.capacity[v];

// ---- Mutation helpers shared by the systems. ----

export function made(s: State, site: SiteId, i: Inv) { add(s.sites[site].stock, i); add(s.ledger.made, i); }
export function use(s: State, site: SiteId, i: Inv) { add(s.sites[site].stock, i, -1); add(s.ledger.used, i); }
export function note(s: State, key: string, site: SiteId | null = null, vars: Record<string, string | number> = {}) {
  s.log.push({ tick: s.tick, key, site, vars });
  if (s.log.length > 160) s.log.shift();
}
export function visual(s: State, kind: string, site: SiteId | null = null) {
  s.events.push({ n: ++s.eventSeq, tick: s.tick, kind, site });
  if (s.events.length > 40) s.events.shift();
}
export function trust(s: State, delta: number, key: string) {
  const v = Math.max(0, Math.min(100, s.trust + delta));
  s.trustLog.push({ tick: s.tick, delta: v - s.trust, key });
  if (s.trustLog.length > 40) s.trustLog.shift();
  s.trust = v;
}
export function flag(s: State, key: string) { if (s.flags[key] === undefined) { s.flags[key] = s.tick; return true; } return false; }
export function remember(s: State, site: SiteId, key: string) { s.sites[site].history.push({ tick: s.tick, key }); }
export const total = (s: State, r: Resource) => SITE_IDS.reduce((a, id) => a + (s.sites[id].stock[r] ?? 0), 0);

/** Everything that exists right now, wherever it is: shelves, hands and job sites. */
export function census(s: State): Inv {
  const t: Inv = {};
  for (const id of SITE_IDS) add(t, s.sites[id].stock);
  for (const u of s.units) add(t, u.carry);
  for (const j of Object.values(s.jobs)) add(t, j.staged);
  return t;
}
export function hash(s: State): string {
  const str = JSON.stringify(s);
  let a = 0x811c9dc5, b = 0x1b873593;
  for (let i = 0; i < str.length; i++) { const c = str.charCodeAt(i); a = Math.imul(a ^ c, 0x01000193); b = Math.imul(b ^ c, 0x5bd1e995) ^ (b >>> 13); }
  return (a >>> 0).toString(16).padStart(8, '0') + (b >>> 0).toString(16).padStart(8, '0');
}
export type { EN };
