import { describe, expect, it } from 'vitest';
import { district } from '../../src/geo/geo';
import { Nav } from '../../src/geo/nav';
import fs from 'node:fs';
import lengths from '../../src/hold/audio/lengths.json';
import { play } from '../../src/hold/bot';
import { packSave, readSave } from '../../src/hold/save';
import { CARDS, KEEPSAKES, ROLES, type State, clear, closes, command, create, hash, homes, isWhite, lamps, lines, lostB, refuse, rules, sees, size, step, strings } from '../../src/hold/sim';
import words from '../../src/hold/words.json';

const nav = new Nav(district);
const run = (s: State, n: number) => { for (let i = 0; i < n; i++) { if (s.event) command(s, nav, { k: 'answer', a: 1 }); step(s, nav); } };
const until = (s: State, f: (s: State) => boolean) => { for (let i = 0; i < 3000 && !f(s); i++) run(s, 1); return f(s); };
const houses = (s: State) => district.buildings.map((_, i) => i).filter((i) => size(i) === 'house' && !refuse(s, nav, { k: 'search', b: i }));

describe('Seven Nights', () => {
  it('gives the same world for the same seed and orders', () => {
    const a = play(nav, 'homes', { seed: 5, nights: 3 }), b = play(nav, 'homes', { seed: 5, nights: 3 }), c = play(nav, 'homes', { seed: 6, nights: 3 });
    expect(hash(a)).toBe(hash(b)); expect(hash(a)).not.toBe(hash(c));
  });
  it('punishes doing nothing and rewards lighting the road', () => {
    const idle = play(nav, 'idle', { seed: 11, nights: 11 }); expect(idle.phase).toBe('lost');
    const road = play(nav, 'road', { seed: 11, nights: 9 }); expect(road.phase).toBe('won'); expect(road.day).toBe(rules.nights);
  });
  it('searches a house once, and takes the scrap for a lamp once', () => {
    const s = create(nav, { seed: 3 }), b = houses(s)[0]; expect(command(s, nav, { k: 'search', b })).toBeNull(); expect(refuse(s, nav, { k: 'search', b })).toBe('already');
    expect(until(s, (q) => q.searched.includes(b))).toBe(true); expect(refuse(s, nav, { k: 'search', b })).toBe('searched');
    const had = s.scrap; let at: [number, number] | null = null; for (let x = 20; x < 120 && !at; x += 5) if (!refuse(s, nav, { k: 'build', kind: 'lamp', at: [x, 40] })) at = [x, 40];
    expect(command(s, nav, { k: 'build', kind: 'lamp', at: at! })).toBeNull(); expect(s.scrap).toBe(had - rules.build.lamp.scrap);
  });
  it('sends nobody out after dark or into the white', () => {
    const s = create(nav, { seed: 3 }), b = houses(s)[0], under = district.buildings.findIndex((_, i) => lostB(s, i) && size(i) === 'house');
    expect(refuse(s, nav, { k: 'search', b: under })).toBe('white'); command(s, nav, { k: 'dusk' }); expect(until(s, (q) => q.phase === 'night')).toBe(true); expect(refuse(s, nav, { k: 'search', b })).toBe('dark');
  });
  it('restores a save exactly, even in the middle of a night, and refuses damaged ones', () => {
    const s = create(nav, { seed: 9 }); command(s, nav, { k: 'search', b: houses(s)[0] }); command(s, nav, { k: 'mine', b: houses(s)[1], name: 'Casa "Peña" <b>' }); until(s, (q) => q.phase === 'night'); run(s, 80);
    const back = readSave(packSave(s))!; expect(back.mine).toEqual(s.mine); expect(back.white).toEqual(s.white); run(s, 60); run(back, 60); expect(hash(back)).toBe(hash(s));
    for (const bad of [null, '', '{', '{}', packSave(s).replace('"map":', '"map":1')]) expect(readSave(bad)).toBeNull();
  });
  it('never lets the white move or charges for anything when building freely', () => {
    const s = create(nav, { mode: 'free', seed: 1 }), before = clear(s); expect(before).toBe(district.buildings.length);
    const b = district.buildings.findIndex((_, i) => size(i) === 'house' && !refuse(s, nav, { k: 'build', kind: 'home', at: district.buildings[i].centroid, b: i }));
    expect(command(s, nav, { k: 'build', kind: 'home', at: district.buildings[b].centroid, b })).toBeNull(); expect(homes(s).length + s.jobs.length).toBe(1); run(s, 1600); expect(clear(s)).toBe(before); expect(isWhite(s, [0, 0])).toBe(false);
  });
  it('has words for every card, keepsake and night', () => {
    for (const c of CARDS) expect(words.cards[c]).toHaveLength(2); expect(words.keepsakes).toHaveLength(KEEPSAKES); expect(words.radio.length).toBe(8); expect(words.morning.length).toBe(8);
    for (const k of Object.keys(rules.build)) expect(words.build[k as keyof typeof words.build]).toHaveLength(2);
  });
  it('has a recording for every spoken line, and no spares', () => {
    const files = fs.readdirSync('src/hold/audio/voice').map((f) => f.replace('.mp3', '')).sort(); expect(Object.keys(words.lines).sort()).toEqual(files); expect(Object.keys(lengths).sort()).toEqual(files);
    for (const id of [...words.radio.flat(), ...words.morning.flat()]) expect(files).toContain(id);
  });
  it('strings overlapping lights together, and they share the strain', () => {
    const pair = (far: boolean) => { const s = create(nav, { seed: 4 }); s.phase = 'night'; s.minute = 1217; s.kind = 'wall'; s.things = [[60, 40], [far ? -120 : 60, far ? -20 : 100]].map((at, i) => ({ id: 50 + i, kind: 'lamp', at: at as [number, number], b: -1, on: true, hp: i ? 100 : 20, lit: true, fed: 0 })); s.white = s.white.map(() => 0); return s; };
    const near = pair(false), apart = pair(true); expect(strings(lamps(near)).some(([a, b]) => a + b === 3)).toBe(true); run(near, 20); run(apart, 20); expect(near.things.find((t) => t.id === 51)!.hp).toBeLessThan(100); expect(near.things.find((t) => t.id === 50)!.hp).toBeGreaterThan(20); expect(apart.things.find((t) => t.id === 51)!.hp).toBe(100);
  });
  it('gives each past its own head start, once', () => {
    const plain = create(nav, { seed: 3 }); for (const role of ROLES) { const s = create(nav, { seed: 3 }); expect(command(s, nav, { k: 'role', role, name: 'Rosa' })).toBeNull(); expect(refuse(s, nav, { k: 'role', role, name: '' })).toBe('nothing'); expect(s.scrap + s.power + s.people + +sees(s)).toBeGreaterThan(plain.scrap + plain.power + plain.people); }
  });
  it('pays for a finished line on the board', () => {
    const s = create(nav, { seed: 3 }); s.cards = s.tabla.slice(0, 2); expect(closes(s, s.tabla[2])).toBe(true); expect(closes(s, s.tabla[4])).toBe(false); s.phase = 'dawn'; s.offer = [s.tabla[2]]; const p = s.power; command(s, nav, { k: 'card', card: s.tabla[2] }); expect(lines(s)).toHaveLength(1); expect(s.power).toBeGreaterThanOrEqual(p + rules.line.power);
  });
  it('stops the white for the bell, once a night', () => {
    const s = create(nav, { seed: 3 }); s.things = []; until(s, (q) => q.phase === 'night'); run(s, 30); expect(command(s, nav, { k: 'bell' })).toBeNull(); expect(refuse(s, nav, { k: 'bell' })).toBe('rung'); const w = s.white.slice(); run(s, rules.bell - 1); expect(s.white).toEqual(w); run(s, 20); expect(s.white).not.toEqual(w);
  });
  it('lets one battery bring in whoever is at the edge', () => {
    const s = create(nav, { seed: 11 }); let found = false; for (let i = 0; i < 6000 && !found && s.phase !== 'lost'; i++) { if (s.phase === 'dawn') command(s, nav, { k: 'card', card: s.offer[0] }); run(s, 1); if (s.call) { found = true; s.power = 1; const n = s.people, m = s.call.n; expect(command(s, nav, { k: 'guide' })).toBeNull(); expect(s.people).toBe(n + m); expect(s.power).toBe(0); expect(s.call).toBeNull(); } } expect(found).toBe(true);
  });
  it('changes the night, tells the player first, and keeps the first and seventh the same for everyone', () => {
    for (const seed of [1, 2, 3, 4]) { const s = play(nav, 'road', { seed, level: 'easy', nights: 8 }); expect(s.log[0].kind).toBe('wall'); if (s.log[6]) expect(s.log[6].kind).toBe('wall'); for (let i = 1; i < s.log.length; i++) if (s.log[i].day !== 7) expect(s.log[i].kind).not.toBe(s.log[i - 1].kind); }
  });
  it('goes on after the bus is home', () => {
    const s = create(nav, { seed: 2 }); s.phase = 'won'; s.day = 7; expect(command(s, nav, { k: 'stay' })).toBeNull(); command(s, nav, { k: 'card', card: s.offer[0] }); expect(s.day).toBe(8); expect(s.phase).toBe('day'); expect(s.after).toBe(true);
  });
  it('opens games saved by the last version', () => {
    const s = create(nav, { seed: 9 }); run(s, 200); const old = JSON.parse(packSave(s)); old.s.v = 1; for (const k of ['role', 'name', 'kind', 'call', 'rung', 'bell', 'dog', 'after', 'tabla', 'today', 'log']) delete old.s[k]; delete old.s.tally.guided;
    const back = readSave(JSON.stringify(old))!; expect(back.v).toBe(2); expect(back.tabla).toHaveLength(9); expect(until(back, (q) => q.phase === 'dawn' || q.phase === 'lost')).toBe(true);
  });
});
