/**
 * Seven Nights. The whole game as plain data: no DOM, no Three.js, no clock and no Math.random.
 * One step is one game minute. The same seed and commands always give the same state.
 */
import { type EN, HALF, district, inside, segDist, siteBuilding } from '../geo/geo';
import type { Nav } from '../geo/nav';
import rules from './rules.json';

export { rules };
export type Kind = keyof typeof rules.build;
export type Mode = 'story' | 'free';
export type Level = keyof typeof rules.levels;
export type Side = 'north' | 'east' | 'south' | 'west';
export type Card = 'sol' | 'luna' | 'gallo' | 'estrella' | 'mano' | 'nopal' | 'cantaro' | 'campana' | 'barril' | 'musico' | 'escalera' | 'corazon' | 'mundo' | 'bota';
export const CARDS: Card[] = ['sol', 'luna', 'gallo', 'estrella', 'mano', 'nopal', 'cantaro', 'campana', 'barril', 'musico', 'escalera', 'corazon', 'mundo', 'bota'];
export type EventId = 'raspas' | 'pulga' | 'truck' | 'thursday' | 'norte' | 'porches';
const EVENTS: Record<number, EventId> = { 2: 'raspas', 3: 'pulga', 4: 'truck', 5: 'thursday', 6: 'norte', 7: 'porches' };

export interface Job { id: number; kind: 'search' | Kind; b: number; at: EN; work: number; left: number; paid: number }
export interface Crew { id: number; pos: EN; path: EN[]; job: number | null }
export interface Thing { id: number; kind: Kind; at: EN; b: number; on: boolean; hp: number; lit: boolean; fed: number }
export interface Towel { b: number; n: number }
export interface Dawn { day: number; ate: number; hungry: number; left: number; made: { rations: number; power: number }; lost: number; back: number; home: number; gone: number; road: number }
export type Phase = 'day' | 'night' | 'dawn' | 'won' | 'lost';
export interface State {
  v: 1; mode: Mode; level: Level; seed: number; day: number; phase: Phase; minute: number; steps: number;
  people: number; missing: { b: number; n: number }[]; rations: number; scrap: number; power: number;
  /** 0 clear .. 100 white, one per 10 m cell, west to east then south to north. */
  white: number[]; searched: number[]; towels: Towel[]; things: Thing[]; jobs: Job[]; crews: Crew[]; next: number;
  side: Side; rain: boolean; cards: Card[]; offer: Card[]; event: EventId | null; seen: EventId[]; ease: number; quick: boolean; roadHold: number; homeHold: number;
  church: number; mine: { b: number; name: string } | null; paint: Record<number, string>; dawn: Dawn | null; found: number[]; cause: string;
  tally: { searched: number; rescued: number; best: number };
}
export type Command =
  | { k: 'search'; b: number } | { k: 'street'; b: number } | { k: 'build'; kind: Kind; at: EN; b?: number } | { k: 'cancel'; job: number }
  | { k: 'switch'; id: number } | { k: 'remove'; id: number } | { k: 'feed'; id: number } | { k: 'dusk' } | { k: 'card'; card: Card } | { k: 'answer'; a: 0 | 1 }
  | { k: 'mine'; b: number; name: string } | { k: 'paint'; b: number; color: string };
/** What just happened, for the view and the sound. Never saved. */
export interface Note { k: 'found' | 'saved' | 'built' | 'fed' | 'out' | 'lost' | 'back' | 'keepsake' | 'ready'; at: EN; text: Record<string, number>; b?: number }

export const M = (2 * HALF) / rules.cell;
const C = rules.cell, mid = (c: number) => (c + 0.5) * C - HALF;
export const cellAt = (p: EN) => Math.max(0, Math.min(M - 1, Math.floor((p[1] + HALF) / C))) * M + Math.max(0, Math.min(M - 1, Math.floor((p[0] + HALF) / C)));
const dist = (a: EN, b: EN) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const B = district.buildings;
const cellOfB = B.map((b) => cellAt(b.centroid));
const churchIndex = B.indexOf(siteBuilding('church'));
export { churchIndex };

/** Seeded and position-based, so the order things are asked in never matters. */
export function roll(seed: number, a: number, b = 0, c = 0): number {
  let h = Math.imul(seed ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(a + 0x3c6ef372, 0xc2b2ae35);
  h = Math.imul(h ^ (h >>> 15) ^ (b + 0x165667b1), 0x27d4eb2f); h = Math.imul(h ^ (h >>> 13) ^ (c + 0x5bd1e995), 0x85ebca6b);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
export const size = (b: number): 'shed' | 'house' | 'hall' => (B[b].area < 90 ? 'shed' : B[b].area < 520 ? 'house' : 'hall');

/** The named street nearest to each building. */
export const streetOf: string[] = B.map((b) => {
  let best = '', d = Infinity;
  for (const r of district.roads) if (r.name && r.width > 5) for (let i = 1; i < r.points.length; i++) { const q = segDist(b.centroid[0], b.centroid[1], r.points[i - 1], r.points[i]); if (q < d) { d = q; best = r.name; } }
  return best;
});
export const STREETS = [...new Set(streetOf)].sort();

/** International Boulevard from the church drive to the north edge: the way home. */
export const ROAD: EN[] = (() => {
  const pts: EN[] = []; const segs = district.roads.filter((r) => r.name === 'International Boulevard' && r.points.some((p) => p[1] > -60));
  const north = segs.find((r) => r.points[0][1] > 540)!, main = segs.find((r) => r !== north)!;
  const line = [...[...main.points].reverse(), ...[...north.points].reverse()]; let carry = 0;
  for (let i = 1; i < line.length; i++) { const a = line[i - 1], b = line[i], l = dist(a, b); for (; carry < l; carry += 10) { const t = carry / l, p: EN = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; if (p[1] > -40 && p[1] < 535) pts.push(p); } carry -= l; }
  return pts;
})();

// ---- places ----
const doors = new Map<number, EN | null>(); let reach: Uint8Array | null = null;
const navCell = (p: EN) => Math.floor((p[1] + HALF) / 2) * HALF + Math.floor((p[0] + HALF) / 2);
const reachable = (nav: Nav, p: EN) => { reach ??= nav.flood(nav.access.church); return nav.free(p[0], p[1]) && !!reach[navCell(p)]; };
/** Where a crew stands to work on a building: the reachable wall side closest to its street. */
export function door(nav: Nav, i: number): EN | null {
  if (i === churchIndex) return nav.access.church;
  let d = doors.get(i);
  if (d === undefined) {
    d = null; let best = Infinity; const r = B[i].ring;
    for (let k = 0; k < r.length; k++) {
      const a = r[k], b = r[(k + 1) % r.length], l = dist(a, b); if (l < 1.5) continue;
      for (const s of [3, -3]) {
        const p: EN = [(a[0] + b[0]) / 2 + (s * (b[1] - a[1])) / l, (a[1] + b[1]) / 2 - (s * (b[0] - a[0])) / l];
        if (inside(r, p[0], p[1]) || !reachable(nav, p)) continue;
        let q = Infinity; for (const w of district.roads) for (let j = 1; j < w.points.length; j++) q = Math.min(q, segDist(p[0], p[1], w.points[j - 1], w.points[j]));
        if (q < best) { best = q; d = p; }
      }
    }
    doors.set(i, d);
  }
  return d;
}
export const isWhite = (s: State, p: EN) => s.white[cellAt(p)] >= 60;
export const lostB = (s: State, b: number) => s.white[cellOfB[b]] >= 60;
export const has = (s: State, c: Card) => s.cards.includes(c);
export const homes = (s: State) => s.things.filter((t) => t.kind === 'home');
export const settled = (s: State) => homes(s).length * rules.homeSize;
export const waiting = (s: State) => Math.max(0, s.people - settled(s) - s.jobs.filter((j) => j.kind === 'home').length * rules.homeSize);
export const crewCount = (s: State) => Math.max(1, Math.min(rules.maxCrews, Math.floor(s.people / rules.crewSize)));
export const eats = (s: State) => Math.ceil(s.people * 0.55 * (s.things.some((t) => t.kind === 'kitchen') ? 0.67 : 1));
export const burns = (s: State) => s.things.reduce((a, t) => a + (t.on ? spec(t.kind).burn : 0), 0);
export const dayEnd = (s: State) => rules.dayEnd + (has(s, 'gallo') ? 60 : 0);
interface Spec { scrap: number; work: number; r: number; push: number; hp: number; burn: number; power: number; rations: number; rain: number; one: boolean }
export const spec = (k: Kind): Spec => ({ r: 0, push: 0, hp: 0, burn: 0, power: 0, rations: 0, rain: 0, one: false, ...rules.build[k] });
export const cost = (s: State, k: Kind) => (s.mode === 'free' ? 0 : Math.max(1, Math.round(spec(k).scrap * (has(s, 'escalera') && (k === 'lamp' || k === 'tower') ? 0.7 : 1))));
export const made = (s: State) => {
  const n = (k: Kind) => s.things.filter((t) => t.kind === k).length;
  return { power: n('solar') * (3 + (has(s, 'sol') ? 2 : 0)), rations: n('garden') * (3 + (has(s, 'nopal') ? 2 : 0)) + n('tank') * ((s.rain ? 7 : 2) + (has(s, 'cantaro') ? 2 : 0)) };
};

// ---- light ----
export interface Lamp { id: number; at: EN; r: number; full: number; hp: number; max: number; push: number }
/** Every light standing now. Radius shrinks as a light weakens, so trouble shows on the map before it costs anything. */
export function lamps(s: State, all = false): Lamp[] {
  const k = has(s, 'estrella') ? 1.15 : 1, more = has(s, 'mundo') ? 22 : 0, out: Lamp[] = [], bell = has(s, 'campana');
  const add = (id: number, at: EN, full: number, hp: number, max: number, push: number) => { if (hp > 0) out.push({ id, at, full, r: full * (0.6 + 0.4 * Math.min(1, hp / max)), hp, max, push: push + more }); };
  add(0, churchLight, rules.church.r * (bell ? 1.35 : 1), s.church, churchHp(s), rules.church.push);
  for (const t of s.things) { const q = spec(t.kind); if (q.r && t.on && (all || t.lit)) add(t.id, t.at, q.r * (t.kind === 'home' ? 1 : k), all && !t.lit ? maxHp(s, t) : t.hp, maxHp(s, t), q.push); }
  return out;
}
const churchLight: EN = [0, -8];
const churchHp = (s: State) => rules.church.hp * (has(s, 'campana') ? 1.5 : 1);
export const onRoad = (p: EN) => ROAD.some((q) => dist(p, q) < 40);
export const maxHp = (s: State, t: Thing) => spec(t.kind).hp * (t.kind === 'home' ? (has(s, 'corazon') ? 1.6 : 1) * (1 + s.homeHold) * (s.mine && s.mine.b === t.b ? 2 : 1) : 1) * (s.roadHold && onRoad(t.at) ? 1 + s.roadHold : 1);
/** Share of the way home that is lit. */
export function roadLit(s: State, all = false): number { const l = lamps(s, all); return ROAD.filter((p) => !isWhite(s, p) && l.some((q) => dist(p, q.at) <= q.r + 6)).length / ROAD.length; }

const SIDES: Side[] = ['north', 'east', 'south', 'west'];
const DIR: Record<Side, EN> = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] };
const nightIndex = (s: State) => Math.min(rules.nights, s.day) - 1;
/** How hard the white pushes at a place: about three times harder on tonight's side than on the far one. */
function force(s: State, x: number, y: number): number {
  const l = Math.hypot(x, y) || 1, d = DIR[s.side], a = (x * d[0] + y * d[1]) / l;
  return (0.85 + 0.6 * a) * rules.levels[s.level] * (has(s, 'luna') ? 0.85 : 1) * s.ease;
}
let coverKey = '', covered: (number[] | undefined)[] = [];
/** Which lights reach each cell. Radii move slowly, so most minutes reuse the last answer. */
function cover(ls: Lamp[]): (number[] | undefined)[] {
  const key = ls.map((l) => `${l.id},${l.at[0]},${l.at[1]},${Math.round(l.r)}`).join(';'); if (key === coverKey) return covered;
  coverKey = key; covered = new Array(M * M);
  for (const l of ls) { const R = Math.round(l.r), r = Math.ceil(R / C) + 1, cx = Math.floor((l.at[0] + HALF) / C), cy = Math.floor((l.at[1] + HALF) / C);
    for (let j = Math.max(0, cy - r); j <= Math.min(M - 1, cy + r); j++) for (let i = Math.max(0, cx - r); i <= Math.min(M - 1, cx + r); i++) if (Math.hypot(mid(i) - l.at[0], mid(j) - l.at[1]) <= R) (covered[j * M + i] ??= []).push(l.id); }
  return covered;
}
function flow(s: State, w: number[], ls: Lamp[], hurt: ((i: number, n: number) => void) | null) {
  const near = cover(ls), n = nightIndex(s), late = 1 + 0.12 * Math.max(0, s.day - rules.nights), step = (100 * rules.reach[n] * (s.day > rules.nights ? 1 + 0.05 * (s.day - rules.nights) : 1)) / (C * rules.nightLength), was = w.slice();
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) {
    const c = j * M + i; if (was[c] >= 100) continue;
    const side = (i > 0 && was[c - 1] >= 100) || (i < M - 1 && was[c + 1] >= 100) || (j > 0 && was[c - M] >= 100) || (j < M - 1 && was[c + M] >= 100);
    const corner = !side && ((i > 0 && j > 0 && was[c - M - 1] >= 100) || (i < M - 1 && j > 0 && was[c - M + 1] >= 100) || (i > 0 && j < M - 1 && was[c + M - 1] >= 100) || (i < M - 1 && j < M - 1 && was[c + M + 1] >= 100));
    if (!side && !corner) continue;
    const f = force(s, mid(i), mid(j)), over = near[c];
    if (over) { if (side && hurt) for (const id of over) hurt(id, (f * rules.pressure[n] * late * rules.drain) / over.length); if (was[c] > 0) w[c] = Math.max(0, was[c] - 4); continue; }
    w[c] = Math.min(100, was[c] + step * f * (0.55 + 0.9 * roll(s.seed, c, s.day, 5)) * (corner ? 0.7 : 1));
  }
}
/** Where the white would be by morning if nothing else were built and every light held. */
export function forecast(s: State): number[] {
  const w = s.white.slice(), l = lamps({ ...s, church: churchHp(s) }, true).map((q) => ({ ...q, r: q.full }));
  for (let i = 0; i < rules.nightLength; i++) flow(s, w, l, null); return w;
}

// ---- start ----
export function create(nav: Nav, o: { seed?: number; mode?: Mode; level?: Level } = {}): State {
  const seed = o.seed ?? 617, mode = o.mode ?? 'story', q = rules.start;
  const white: number[] = [];
  for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const x = mid(i), y = mid(j), a = Math.atan2(y, x); white.push(mode === 'story' && Math.hypot(x, y) > rules.startRadius + 22 * Math.sin(a * 3 + 1) + 14 * Math.sin(a * 7 + seed) + 14 * roll(seed, j * M + i, 1) ? 100 : 0); }
  const s: State = {
    v: 1, mode, level: o.level ?? 'normal', seed, day: 1, phase: 'day', minute: rules.dayStart, steps: 0, people: mode === 'free' ? 60 : q.people, missing: [], rations: q.rations, scrap: q.scrap, power: q.power,
    white, searched: [churchIndex], towels: [], things: [], jobs: [], crews: [], next: 1, side: 'west', rain: false, cards: [], offer: [], event: null, seen: [], ease: 1, quick: false, roadHold: 0, homeHold: 0,
    church: rules.church.hp, mine: null, paint: {}, dawn: null, found: [], cause: '', tally: { searched: 0, rescued: 0, best: 0 },
  };
  muster(s, nav); if (mode === 'story') towels(s, nav, 3, 170); s.tally.best = clear(s); return s;
}
export const clear = (s: State) => B.reduce((a, _, i) => a + (lostB(s, i) ? 0 : 1), 0);
function muster(s: State, nav: Nav) { const n = crewCount(s); while (s.crews.length < n) s.crews.push({ id: s.crews.length + 1, pos: nav.access.church, path: [], job: null }); while (s.crews.length > n) { const c = s.crews.pop()!; c.job = null; } }
/** Someone alive hangs something orange outside. The far ones are worth the walk before dark. */
function towels(s: State, nav: Nav, n: number, far: number) {
  const pool = B.map((_, i) => i).filter((i) => size(i) === 'house' && !s.searched.includes(i) && !lostB(s, i) && !s.towels.some((t) => t.b === i) && !s.jobs.some((j) => j.b === i) && door(nav, i) && Math.hypot(...B[i].centroid) > 60);
  pool.sort((a, b) => key(b) - key(a) || a - b); function key(i: number) { return roll(s.seed, i, s.day, 9) - Math.abs(Math.hypot(...B[i].centroid) - far) / 160; }
  for (const b of pool.slice(0, n)) s.towels.push({ b, n: 2 + Math.floor(roll(s.seed, b, 3) * 2.4) });
}

// ---- commands ----
export const near = (s: State, p: EN) => s.things.some((t) => t.kind !== 'home' && dist(t.at, p) < 9) || s.jobs.some((j) => j.kind !== 'search' && j.kind !== 'home' && dist(j.at, p) < 9);
/** Says why not, or null. The interface shows the reason before the player commits. */
export function refuse(s: State, nav: Nav, c: Command): string | null {
  switch (c.k) {
    case 'search': if (s.phase !== 'day') return 'dark'; if (!B[c.b]) return 'nothing'; if (s.searched.includes(c.b)) return 'searched'; if (s.jobs.some((j) => j.b === c.b)) return 'already'; if (lostB(s, c.b)) return 'white'; if (!door(nav, c.b)) return 'shut'; return cut(s, nav, door(nav, c.b)!);
    case 'street': return s.phase !== 'day' ? 'dark' : street(s, nav, c.b).length ? null : 'searched';
    case 'build': {
      if (s.phase !== 'day') return 'dark'; const q = spec(c.kind); if (!q.work) return 'nothing';
      if (q.one && (s.things.some((t) => t.kind === c.kind) || s.jobs.some((j) => j.kind === c.kind))) return 'one';
      if (c.kind === 'home') {
        if (c.b === undefined || !B[c.b] || size(c.b) === 'shed') return 'nothing'; if (lostB(s, c.b)) return 'white'; if (s.things.some((t) => t.b === c.b && t.kind === 'home') || s.jobs.some((j) => j.b === c.b)) return 'already';
        if (!s.searched.includes(c.b) && s.mode === 'story') return 'search-first'; if (waiting(s) < rules.homeSize) return 'people'; if (s.scrap < cost(s, 'home')) return 'scrap'; if (!door(nav, c.b)) return 'shut'; return cut(s, nav, door(nav, c.b)!);
      }
      if (isWhite(s, c.at)) return 'white'; if (!reachable(nav, c.at)) return 'blocked'; if (near(s, c.at)) return 'close'; if (s.scrap < cost(s, c.kind)) return 'scrap'; return cut(s, nav, c.at);
    }
    case 'cancel': return s.jobs.some((j) => j.id === c.job) ? null : 'nothing';
    case 'switch': return s.things.some((t) => t.id === c.id && spec(t.kind).burn) && s.phase === 'day' ? null : 'nothing';
    case 'remove': return s.phase === 'day' && s.things.some((t) => t.id === c.id) ? null : 'nothing';
    case 'feed': { const l = lamps(s).find((q) => q.id === c.id); return s.phase !== 'night' || !l ? 'nothing' : l.hp > l.max * 0.92 ? 'strong' : s.power < 1 ? 'power' : null; }
    case 'dusk': return s.phase === 'day' && !s.event ? null : 'nothing';
    case 'card': return s.phase === 'dawn' && s.offer.includes(c.card) ? null : 'nothing';
    case 'answer': return s.event ? (s.event === 'pulga' && c.a === 0 && s.scrap < 6 ? 'scrap' : null) : 'nothing';
    case 'mine': return B[c.b] && c.b !== churchIndex && size(c.b) !== 'shed' ? null : 'nothing';
    case 'paint': return B[c.b] && !lostB(s, c.b) && /^#[0-9a-f]{6}$|^$/.test(c.color) ? null : 'nothing';
  }
}
/** Nobody walks through the white: a place must join the church by clear ground. */
function cut(s: State, _nav: Nav, p: EN): string | null { return s.mode === 'free' || joined(s)[cellAt(p)] ? null : 'cut'; }
let joinKey: number[] | null = null, joinSum = -1, join = new Uint8Array(0);
function joined(s: State): Uint8Array {
  let sum = 0; for (let i = 0; i < s.white.length; i++) if (s.white[i] >= 60) sum = (Math.imul(sum, 31) + i) | 0;
  if (joinKey === s.white && joinSum === sum) return join;
  joinKey = s.white; joinSum = sum; join = new Uint8Array(M * M); const q = [cellAt(churchLight)]; join[q[0]] = 1;
  while (q.length) { const c = q.pop()!, x = c % M; for (const n of [x > 0 ? c - 1 : -1, x < M - 1 ? c + 1 : -1, c - M, c + M]) if (n >= 0 && n < M * M && !join[n] && s.white[n] < 60) { join[n] = 1; q.push(n); } }
  return join;
}
export const street = (s: State, nav: Nav, b: number) => B.map((_, i) => i).filter((i) => streetOf[i] === streetOf[b] && refuse(s, nav, { k: 'search', b: i }) === null).sort((x, y) => dist(B[x].centroid, B[b].centroid) - dist(B[y].centroid, B[b].centroid) || x - y).slice(0, 8);
const addJob = (s: State, kind: Job['kind'], b: number, at: EN, work: number, paid: number) => { s.jobs.push({ id: s.next++, kind, b, at, work, left: work, paid }); };

export function command(s: State, nav: Nav, c: Command): string | null {
  const no = refuse(s, nav, c); if (no) return no;
  switch (c.k) {
    case 'search': addJob(s, 'search', c.b, door(nav, c.b)!, rules.search[size(c.b)], 0); break;
    case 'street': for (const b of street(s, nav, c.b)) addJob(s, 'search', b, door(nav, b)!, rules.search[size(b)], 0); break;
    case 'build': { const p = cost(s, c.kind); s.scrap -= p; addJob(s, c.kind, c.b ?? -1, c.kind === 'home' ? door(nav, c.b!)! : c.at, s.mode === 'free' ? 8 : spec(c.kind).work * (has(s, 'mano') ? 0.6 : 1), p); break; }
    case 'cancel': { const j = s.jobs.find((q) => q.id === c.job)!; s.scrap += j.paid; s.jobs = s.jobs.filter((q) => q !== j); for (const w of s.crews) if (w.job === j.id) { w.job = null; w.path = []; } break; }
    case 'switch': { const t = s.things.find((q) => q.id === c.id)!; t.on = !t.on; break; }
    case 'remove': { const t = s.things.find((q) => q.id === c.id)!; s.things = s.things.filter((q) => q !== t); s.scrap += Math.floor(cost(s, t.kind) / 2); break; }
    case 'feed': { s.power--; if (c.id === 0) s.church = Math.min(churchHp(s), s.church + churchHp(s) * 0.3); else { const t = s.things.find((q) => q.id === c.id)!, m = maxHp(s, t); t.hp = Math.min(m, t.hp + m * rules.feed); t.fed++; } const l = lamps(s).find((q) => q.id === c.id)!; burnBack(s, l.at, l.r + 24); break; }
    case 'dusk': s.minute = dayEnd(s); break;
    case 'card': take(s, c.card); morning(s, nav); break;
    case 'answer': answer(s, nav, c.a); break;
    case 'mine': s.mine = { b: c.b, name: c.name.slice(0, 24) }; break;
    case 'paint': if (c.color) s.paint[c.b] = c.color; else delete s.paint[c.b]; break;
  }
  return null;
}
function burnBack(s: State, at: EN, r: number): void { for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) if (Math.hypot(mid(i) - at[0], mid(j) - at[1]) <= r) s.white[j * M + i] = 0; }

function answer(s: State, nav: Nav, a: 0 | 1) {
  const e = s.event!; s.event = null; s.seen.push(e);
  if (e === 'raspas') { if (a === 0) { s.rations = Math.max(0, s.rations - 2); s.quick = true; } else s.rations += 7; }
  if (e === 'pulga') { if (a === 0) { s.scrap -= 6; s.power += 6; } else { s.rations += 4; s.scrap += 2; } }
  if (e === 'truck') { if (a === 0) { s.rations += 6; s.people += 3; } else s.power += 7; }
  if (e === 'thursday') {
    const b = a === 1 ? B.map((_, i) => i).filter((i) => size(i) === 'house' && !lostB(s, i) && door(nav, i) && !cut(s, nav, door(nav, i)!) && !s.things.some((t) => t.b === i) && !s.jobs.some((j) => j.b === i)).sort((x, y) => Math.hypot(...B[y].centroid) - Math.hypot(...B[x].centroid) || x - y)[0] : undefined;
    s.people += 4; if (b !== undefined) { if (!s.searched.includes(b)) s.searched.push(b); s.towels = s.towels.filter((t) => t.b !== b); s.things.push({ id: s.next++, kind: 'home', at: B[b].centroid, b, on: true, hp: spec('home').hp, lit: false, fed: 0 }); } else s.rations += 5;
  }
  if (e === 'norte') { if (a === 0) { s.ease = 0.72; s.minute = Math.min(dayEnd(s) - 1, s.minute + 90); } else { s.ease = 1.12; s.rations += 12; } }
  if (e === 'porches') { if (a === 0) s.roadHold = 1; else s.homeHold = 1; }
  muster(s, nav);
}
function take(s: State, c: Card) { s.cards.push(c); if (c === 'barril') s.rations += 16; if (c === 'sol') s.power += 4; if (c === 'nopal') s.rations += 5; if (c === 'cantaro') s.rations += 5; s.offer = []; }

// ---- time ----
export function step(s: State, nav: Nav, notes: Note[] = []): void {
  if (s.event || s.phase === 'dawn' || s.phase === 'won' || s.phase === 'lost') return;
  s.steps++;
  if (s.phase === 'day') {
    work(s, nav, notes); s.minute++;
    if (s.mode === 'story' && s.minute === 720 && EVENTS[s.day] && !s.seen.includes(EVENTS[s.day])) s.event = EVENTS[s.day];
    if (s.minute >= dayEnd(s)) nightfall(s, nav);
  } else {
    s.minute++; const drains = new Map<number, number>();
    if (s.mode === 'story') flow(s, s.white, lamps(s), (id, n) => drains.set(id, (drains.get(id) ?? 0) + n));
    for (const [id, n] of drains) { if (id === 0) s.church -= n; else { const t = s.things.find((q) => q.id === id)!; t.hp -= n; if (t.hp <= 0) { t.hp = 0; t.lit = false; notes.push({ k: 'out', at: t.at, text: {} }); } } }
    if (s.church <= 0 || s.white[cellAt(churchLight)] >= 60) { s.church = 0; s.phase = 'lost'; s.cause = 'church'; return; }
    if (s.minute >= nightEnd(s)) sunrise(s, nav, notes);
  }
}
export const nightEnd = (s: State) => dayEnd(s) + rules.nightLength;
function work(s: State, nav: Nav, notes: Note[]) {
  const free = s.mode === 'free', speed = rules.walk * (has(s, 'bota') ? 1.45 : 1) * (s.quick ? 1.25 : 1) * (free ? 5 : 1), pace = (has(s, 'musico') ? 1.2 : 1) * (s.things.some((t) => t.kind === 'kiosk') ? 1.2 : 1) * (s.quick ? 1.25 : 1);
  for (const j of s.jobs) {
    if (s.crews.some((c) => c.job === j.id)) continue;
    const c = s.crews.filter((q) => q.job === null).sort((a, b) => dist(a.pos, j.at) - dist(b.pos, j.at) || a.id - b.id)[0]; if (!c) break;
    c.job = j.id; c.path = nav.route(c.pos, j.at, 'truck')?.points.slice(1) ?? [j.at];
  }
  for (const c of s.crews) {
    const j = s.jobs.find((q) => q.id === c.job); if (!j) { c.job = null; continue; }
    let go = speed;
    while (c.path.length && go > 0) { const t = c.path[0], d = dist(c.pos, t); if (d <= go) { c.pos = t; c.path.shift(); go -= d; } else { c.pos = [c.pos[0] + ((t[0] - c.pos[0]) * go) / d, c.pos[1] + ((t[1] - c.pos[1]) * go) / d]; go = 0; } }
    if (c.path.length) continue;
    j.left -= pace; if (j.left > 0) continue;
    s.jobs = s.jobs.filter((q) => q !== j); c.job = null;
    if (j.kind === 'search') loot(s, nav, j, notes);
    else { const at = j.kind === 'home' ? B[j.b].centroid : j.at; s.things.push({ id: s.next++, kind: j.kind, at, b: j.b, on: true, hp: spec(j.kind).hp, lit: false, fed: 0 }); notes.push({ k: 'built', at, text: {}, b: j.b }); }
  }
}
export function finds(s: State, b: number): { rations: number; scrap: number; power: number } {
  const r = (c: number) => roll(s.seed, b, 21, c), k = size(b);
  if (k === 'shed') return { rations: 0, scrap: 2 + Math.floor(r(1) * 3), power: r(2) > 0.65 ? 1 : 0 };
  if (k === 'house') return { rations: r(1) > 0.75 ? 2 : r(1) > 0.35 ? 1 : 0, scrap: 1 + Math.floor(r(2) * 2.3), power: r(3) > 0.68 ? 1 : 0 };
  return { rations: 4 + Math.floor(r(1) * 5), scrap: 5 + Math.floor(r(2) * 4), power: 2 + Math.floor(r(3) * 3) };
}
export const KEEPSAKES = 12;
function loot(s: State, nav: Nav, j: Job, notes: Note[]) {
  s.searched.push(j.b); s.tally.searched++;
  const f = finds(s, j.b), at = B[j.b].centroid; s.rations += f.rations; s.scrap += f.scrap; s.power += f.power; notes.push({ k: 'found', at, text: { ...f }, b: j.b });
  const t = s.towels.find((q) => q.b === j.b); if (t) { s.towels = s.towels.filter((q) => q !== t); s.people += t.n; s.tally.rescued += t.n; notes.push({ k: 'saved', at, text: { people: t.n }, b: j.b }); muster(s, nav); }
  if (s.found.length < KEEPSAKES && s.tally.searched % 7 === 4) { s.found.push(j.b); notes.push({ k: 'keepsake', at, text: { n: s.found.length - 1 }, b: j.b }); }
}
function nightfall(s: State, nav: Nav) {
  s.phase = 'night'; s.minute = dayEnd(s); s.church = churchHp(s);
  for (const c of s.crews) { c.pos = nav.access.church; c.path = []; c.job = null; }
  // Nearest the church first, so a short battery bank darkens the edge and not the middle.
  for (const t of [...s.things].sort((a, b) => Math.hypot(...a.at) - Math.hypot(...b.at) || a.id - b.id)) { const q = spec(t.kind); t.fed = 0; t.lit = false; if (!q.r || !t.on) continue; if (s.mode === 'free' || s.power >= q.burn) { if (s.mode === 'story') s.power -= q.burn; t.lit = true; t.hp = maxHp(s, t); } }
}
function sunrise(s: State, nav: Nav, notes: Note[]) {
  const before = B.map((_, i) => lostB(s, i)), road = roadLit(s);
  // Morning burns the white back from every light that lasted.
  for (const l of lamps(s)) burnBack(s, l.at, l.full + l.push);
  for (let i = 0; i < s.white.length; i++) s.white[i] = s.white[i] >= 60 ? 100 : 0;
  let lost = 0, gone = 0, back = 0, home = 0;
  for (const t of [...s.things]) if (isWhite(s, t.at)) { s.things = s.things.filter((q) => q !== t); lost++; notes.push({ k: 'lost', at: t.at, text: {} }); if (t.kind === 'home') { const n = Math.min(2, s.people - 2); if (n > 0) { s.people -= n; gone += n; s.missing.push({ b: t.b, n }); } } }
  B.forEach((_, i) => { if (before[i] && !lostB(s, i)) back++; });
  // Whoever the white took walks out of it thinking no time has passed.
  for (const m of [...s.missing]) if (!lostB(s, m.b)) { s.people += m.n; home += m.n; s.missing = s.missing.filter((q) => q !== m); notes.push({ k: 'back', at: B[m.b].centroid, text: { people: m.n }, b: m.b }); }
  s.towels = s.towels.filter((t) => !lostB(s, t.b)); s.jobs = s.jobs.filter((j) => { if (!isWhite(s, j.at)) return true; s.scrap += j.paid; return false; });
  const m = made(s); s.rations += m.rations; s.power += m.power;
  const want = eats(s), ate = Math.min(want, s.rations), hungry = s.mode === 'free' ? 0 : want - ate; s.rations -= s.mode === 'free' ? 0 : ate;
  const left = hungry ? Math.min(Math.max(0, s.people - 4), Math.ceil(hungry * 0.7)) : 0; s.people -= left;
  s.tally.best = Math.max(s.tally.best, clear(s)); for (const t of s.things) t.lit = false;
  s.dawn = { day: s.day, ate, hungry, left, made: m, lost, back, home, gone, road }; notes.push({ k: 'ready', at: [0, 0], text: {} });
  if (s.mode === 'story' && s.day >= rules.nights && road >= rules.roadNeeded) { s.phase = 'won'; return; }
  s.phase = 'dawn';
  if (s.mode === 'free') { morning(s, nav); return; }
  s.offer = CARDS.filter((c) => !s.cards.includes(c)).sort((a, b) => roll(s.seed, CARDS.indexOf(a), s.day, 31) - roll(s.seed, CARDS.indexOf(b), s.day, 31)).slice(0, 3);
  if (!s.offer.length) morning(s, nav);
}
function morning(s: State, nav: Nav) {
  s.day++; s.phase = 'day'; s.minute = rules.dayStart; s.ease = 1; s.quick = false; s.roadHold = 0; s.homeHold = 0; s.church = churchHp(s);
  const last = s.side, order = SIDES.filter((q) => q !== last); s.side = s.day === 7 ? 'north' : order[Math.floor(roll(s.seed, s.day, 41) * order.length)];
  s.rain = s.day === 3 || (s.day !== 1 && roll(s.seed, s.day, 43) > 0.75); muster(s, nav);
  if (s.mode === 'story') towels(s, nav, 2, 150 + 30 * s.day);
}
export function hash(s: State): string { let h = 2166136261; const t = JSON.stringify(s); for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619); return (h >>> 0).toString(16); }
