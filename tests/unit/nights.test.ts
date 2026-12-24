import { describe, expect, it } from 'vitest';
import { district } from '../../src/geo/geo';
import { Nav } from '../../src/geo/nav';
import { play } from '../../src/hold/bot';
import { packSave, readSave } from '../../src/hold/save';
import { CARDS, KEEPSAKES, type State, clear, command, create, hash, homes, isWhite, lostB, refuse, rules, size, step } from '../../src/hold/sim';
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
});
