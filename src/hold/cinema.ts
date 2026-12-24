/** The scenes. Each is a list of shots played by the same map, lights and camera as the game, so nothing here can show the player a place the game cannot. */
import { type EN, HALF, district } from '../geo/geo';
import lengths from './audio/lengths.json';
import { M, ROAD, type State, type Thing, churchIndex, rules, size } from './sim';
import { PAINT, type View } from './view';
import type { Track } from './score';
import words from './words.json';

const B = district.buildings, clamp = (n: number, a = 0, b = 1) => Math.max(a, Math.min(b, n)), mix = (a: number, b: number, t: number) => a + (b - a) * t, smooth = (t: number) => { const k = clamp(t); return k * k * (3 - 2 * k); };
export const voiceLength = (id: string) => (lengths as Record<string, number>)[id] ?? 2;
export interface Cam { at: EN; dist: number; yaw: number; pitch: number }
export interface Stagehand { voice(id: string): void; music(t: Track | null, o?: { fade?: number; level?: number; skip?: number }): void; radio(on: boolean): void; effect(n: 'white' | 'bell' | 'evening' | 'bus', level?: number): void; quiet(): void }
interface Shot { len: number; cam?: (t: number) => Cam; minute?: (t: number) => number; say?: [number, string][]; at?: [number, () => void][]; each?: (t: number, sec: number) => void; enter?: () => void }
/** Lines with room after each one, as cue times. */
export const cues = (ids: string[], from = 0.4, gap = 0.35): [number, string][] => { let t = from; return ids.map((id) => { const c: [number, string] = [t, id]; t += voiceLength(id) + gap; return c; }); };
const after = (c: [number, string][], rest = 0.6) => { const [t, id] = c[c.length - 1]; return t + voiceLength(id) + rest; };

export class Film {
  time = 0; shot = -1; private sec = 0; private fired = 0; private spoken = 0; private hush = 0;
  caption: [string, string] | null = null; title: [string, string] | null = null; card = ''; veil = 0; black = 0; haze = 0; pins: { at: EN; text: string[] }[] = []; minute: number | null = null; cam: Cam | null = null; over = false; rate: number | null = null;
  constructor(readonly name: string, readonly s: State | null, private hand: Stagehand, private shots: Shot[], readonly calm: boolean) {}
  get length() { return this.shots.reduce((n, q) => n + q.len, 0); }
  update(dt: number) {
    if (this.over) return; if (this.shot < 0) this.go(0); this.time += dt; this.sec += dt; let q = this.shots[this.shot];
    if (this.sec >= q.len) { q.each?.(1, q.len); const spare = this.sec - q.len; if (this.shot + 1 >= this.shots.length) { this.over = true; return; } this.go(this.shot + 1); this.sec = spare; q = this.shots[this.shot]; }
    const t = clamp(this.sec / q.len); while (q.at && this.fired < q.at.length && this.sec >= q.at[this.fired][0]) q.at[this.fired++][1]();
    while (q.say && this.spoken < q.say.length && this.sec >= q.say[this.spoken][0]) { const id = q.say[this.spoken++][1]; this.caption = (words.lines as unknown as Record<string, [string, string]>)[id]; this.hush = this.time + voiceLength(id) + 0.5; this.hand.voice(id); }
    if (this.caption && this.time > this.hush) this.caption = null; q.each?.(t, this.sec); this.minute = q.minute ? q.minute(t) : null; this.cam = q.cam ? q.cam(this.calm ? 0.6 : t) : null;
    // With less motion asked for, shots hold still and meet in the dark instead of cutting.
    if (this.calm && this.shots.length > 1) this.black = Math.max(this.shots.indexOf(q) ? 1 - this.sec / 0.5 : 0, 1 - (q.len - this.sec) / 0.5, 0);
  }
  private go(i: number) { this.shot = i; this.sec = 0; this.fired = this.spoken = 0; this.shots[i].enter?.(); }
}

const cell = (i: number) => i * rules.cell - HALF + 5;
/** Paints the white from a rule: how many metres into it each place stands, with a ragged edge. */
function paint(s: State, deep: (x: number, y: number) => number) { for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) { const x = cell(i), y = cell(j), rag = 9 * Math.sin(x * 0.041 + y * 0.023) + 7 * Math.sin(y * 0.057 - x * 0.031); s.white[j * M + i] = Math.round(100 * clamp((deep(x, y) + rag) / 14 + 0.5)); } }
const road = (t: number): EN => { const f = clamp(t) * (ROAD.length - 1), i = Math.min(ROAD.length - 2, Math.floor(f)), k = f - i; return [mix(ROAD[i][0], ROAD[i + 1][0], k), mix(ROAD[i][1], ROAD[i + 1][1], k)]; };
/** Everybody home, an ordinary evening. */
export function before(real: State): State {
  const near = (i: number) => Math.min(...ROAD.map((p) => Math.hypot(p[0] - B[i].centroid[0], p[1] - B[i].centroid[1])));
  const lived: Thing[] = B.map((_, i) => i).filter((i) => i !== churchIndex && size(i) === 'house').map((i) => ({ i, d: near(i) })).sort((a, b) => a.d - b.d).slice(0, 280).map(({ i }, n) => ({ id: 10000 + n, kind: 'home', at: B[i].centroid, b: i, hp: 90, on: true, lit: true }) as Thing);
  return { ...structuredClone(real), white: real.white.map(() => 0), things: lived, jobs: [], towels: [], phase: 'day', minute: 1097, mine: null, paint: Object.fromEntries(B.map((_, i) => i).filter((i) => i !== churchIndex && size(i) === 'house').map((i) => [i, PAINT[(i * 7) % PAINT.length]])) };
}
/** The porch that held. A house well inside the first night's ground, picked by shape alone; its street is never named. */
const PORCH = B.map((b, i) => ({ i, d: Math.abs(Math.hypot(...b.centroid) - 190) })).filter((q) => size(q.i) === 'house' && B[q.i].centroid[1] < 0).sort((a, b) => a.d - b.d)[0].i;

export function prologue(real: State, hand: Stagehand, view: () => View, calm: boolean): Film {
  const s = before(real), all = s.things, c = B[PORCH].centroid; let bus = 0.92, front = 700, seen = -1;
  const take = (k: number) => { if (k === seen) return; seen = k; const n = all.filter((t) => s.white[Math.floor((t.at[1] + HALF) / 10) * M + Math.floor((t.at[0] + HALF) / 10)] < 55); if (n.length !== s.things.length) s.things = n; };
  const close = (y: number, r: number) => paint(s, (x, q) => Math.max(q - y, Math.hypot(x, q) - r));
  const drive = (t: number) => { bus = t; view().arrive(bus, true); };
  const film: Film = new Film('prologue', s, hand, [
    { len: 8.2, minute: (t) => mix(1118, 1140, t), cam: (t) => ({ at: [mix(70, 105, t), mix(0, 30, t)], dist: mix(265, 205, t), yaw: mix(-0.62, -0.34, t), pitch: mix(0.42, 0.33, t) }), say: [[1.4, 'pro1']], enter: () => { film.haze = 1; film.black = 1; hand.radio(true); hand.music('day', { level: 0.5, fade: 0.5 }); hand.effect('evening', 0.8); }, each: (_, x) => { if (!calm) film.black = clamp(1 - x / 1.4); drive(0.97 - 0.004 * x); } },
    { len: 8, minute: (t) => mix(1140, 1158, t), cam: (t) => { const p = road(1 - (0.94 - 0.42 * t)); return { at: [p[0], p[1] + 14], dist: mix(128, 104, t), yaw: mix(0.95, 0.35, smooth(t)), pitch: 0.36 }; }, say: [[0.5, 'pro2']], enter: () => { film.black = 0; hand.effect('bus', 0.5); }, each: (t) => drive(0.94 - 0.42 * t) },
    { len: 4.4, minute: () => 1158, cam: (t) => { const p = road(0.48 + 0.1 * t); return { at: [p[0], p[1] + 60], dist: mix(150, 176, t), yaw: mix(0.3, 0.12, t), pitch: mix(0.3, 0.2, t) }; }, say: [[1.0, 'pro3']], enter: () => { film.rate = 9; hand.music(null, { fade: 0.15 }); hand.effect('white', 1); }, each: (t, x) => { film.haze = 1 - smooth(x / 1.2); front = mix(620, 330, smooth((t - 0.15) / 0.85)); close(front, 900); take(Math.floor(x * 4)); drive(0.52 - 0.1 * t); film.veil = calm ? 0 : 0.5 * smooth(x / 1.1) * (1 - smooth((x - 1.6) / 1.8)); } },
    { len: 8.6, minute: (t) => mix(1158, 1215, t), cam: (t) => ({ at: [mix(178, 60, smooth(t)), mix(200, 0, smooth(t))], dist: mix(170, 330, t), yaw: mix(0.12, -0.25, t), pitch: mix(0.24, 0.5, t) }), say: [[0.5, 'pro4']], each: (t, x) => { film.veil = 0; front = mix(330, 190, smooth(t * 1.1)); close(front, mix(520, 205, smooth(t * 1.1))); take(100 + Math.floor(x * 4)); if (bus > 0.42) bus = 0.42; } },
    { len: 10.2, cam: (t) => ({ at: c, dist: mix(205, 158, t), yaw: mix(-0.7, 0.2, t), pitch: mix(1.0, 0.9, t) }), minute: (t) => (t < 0.42 ? 30 : mix(330, 455, smooth((t - 0.42) / 0.35))), say: [[0.6, 'pro5']], at: [[5.2, () => { hand.radio(false); hand.music('title', { fade: 0.3 }); }]],
      enter: () => { film.black = 0; s.phase = 'night'; s.things = [{ id: 1, kind: 'home', at: c, b: PORCH, hp: 90, on: true, lit: true } as Thing]; view().park(); }, each: (t, x) => { paint(s, (px, py) => Math.hypot(px - c[0], py - c[1]) - mix(150, 40, smooth(x / 3.4))); s.phase = t > 0.5 ? 'day' : 'night'; } },
    { len: 9.2, minute: (t) => mix(1080, 1300, smooth(t * 1.25)), cam: (t) => ({ at: [mix(-20, 5, t), mix(-10, -16, t)], dist: mix(235, 175, t), yaw: mix(0.5, 0.05, t), pitch: mix(0.5, 0.4, t) }), say: [[0.5, 'pro6']], enter: () => { s.phase = 'day'; s.minute = 1200; s.things = [[62, 26], [-66, 14], [8, -88], [84, -54], [-52, -66]].map((at, i) => ({ id: 20 + i, kind: 'lamp', at: at as unknown as EN, b: -1, hp: 100, on: true, lit: true }) as Thing); paint(s, (x, y) => Math.hypot(x, y) - 205); }, each: (t) => { if (t > 0.6) s.phase = 'night'; } },
    { len: 4.6, minute: (t) => mix(1216, 1238, t), cam: (t) => ({ at: [mix(30, 22, t), mix(-150, -128, t)], dist: mix(88, 76, t), yaw: mix(3.5, 3.3, t), pitch: 0.24 }), say: [[0.4, 'pro7']], each: (t) => paint(s, (x, y) => Math.hypot(x, y) - mix(205, 150, smooth(t))) },
    { len: 13.6, minute: () => 1330, cam: (t) => ({ at: [10, -10], dist: mix(300, 760, smooth(t)), yaw: mix(0.1, 0.42, t), pitch: mix(0.6, 0.86, t) }), say: [[0.5, 'pro8'], [6.9, 'i_pro']], each: (t) => paint(s, (x, y) => Math.hypot(x, y) - mix(150, 128, t)) },
    { len: 8.4, minute: () => 1330, cam: (t) => ({ at: [10, mix(-10, 100, smooth(t * 1.4))], dist: mix(760, 860, t), yaw: mix(0.42, 0.52, t), pitch: 0.86 }), enter: () => { film.title = ['Two Miles Left', words.tagline]; }, each: (_, x) => { film.black = calm ? film.black : smooth((x - 7) / 1.4); if (x > 7.2) film.title = null; } },
  ], calm);
  return film;
}

/** Night falls: what kind it is, where it comes from, and one line from Tomás. */
export function dusk(real: State, hand: Stagehand, calm: boolean): Film {
  const d = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] }[real.side], yaw = { north: 0, east: -1.571, south: 3.1416, west: 1.571 }[real.side], line = `t_${real.kind}`, ring = real.kind === 'ring', k = words.kinds[real.kind];
  const film: Film = new Film('dusk', null, hand, [{ len: Math.max(4.6, voiceLength(line) + 2), say: [[1.1, line]], cam: (t) => (ring ? { at: [0, 0], dist: mix(300, 390, t), yaw: mix(0, 0.5, t), pitch: 0.62 } : { at: [d[0] * mix(40, 105, smooth(t)), d[1] * mix(40, 105, smooth(t))], dist: mix(300, 235, t), yaw: yaw + mix(-0.12, 0.12, t), pitch: mix(0.55, 0.36, t) }), enter: () => { film.title = [`Night ${real.day}`, k[0]]; } }], calm);
  return film;
}
export function markers(hand: Stagehand, calm: boolean): Film {
  const say = cues(['e_day5', 'm_road'], 0.6, 0.9), pins = [[165, 275], [85, 370], [150, 485], [65, 570]].map((at, i) => ({ at: at as unknown as EN, text: words.posts[3 - i] }));
  const film: Film = new Film('markers', null, hand, [{ len: after(say, 1.4), say, cam: (t) => { const k = smooth(t * 1.7), b = smooth((t - 0.7) / 0.3); return { at: [mix(mix(40, 105, k), 60, b), mix(mix(-10, 300, k), 40, b)], dist: mix(mix(260, 560, k), 430, b), yaw: mix(0.12, -0.04, t), pitch: mix(mix(0.5, 0.4, k), 0.74, b) }; }, at: [[1.9, () => { film.pins = pins.slice(3); }], [2.8, () => { film.pins = pins.slice(2); }], [3.6, () => { film.pins = pins.slice(1); }], [4.4, () => { film.pins = pins; }], [10.4, () => { film.pins = []; }]] }], calm);
  return film;
}
export function schedule(hand: Stagehand, calm: boolean): Film {
  const film: Film = new Film('schedule', null, hand, [{ len: voiceLength('m_day6') + 2.2, say: [[0.8, 'm_day6']], cam: (t) => ({ at: [0, -12], dist: mix(190, 150, t), yaw: mix(0.5, 0.2, t), pitch: 0.42 }), enter: () => { film.card = '<b>Route north</b><p><span>Departs</span>6:17 PM</p><p><span>Driver</span>I. Garza</p><p><span>Aboard</span>41</p>'; } }], calm);
  return film;
}
export function tonight(hand: Stagehand, calm: boolean): Film {
  return new Film('tonight', null, hand, [{ len: voiceLength('m_day7') + 1.6, say: [[0.6, 'm_day7']], cam: (t) => { const p = road(smooth(t)); return { at: [p[0], p[1]], dist: mix(150, 230, t), yaw: mix(0.35, 0.05, t), pitch: mix(0.5, 0.38, t) }; } }], calm);
}
/** The church goes dark and the white closes over it. */
export function dark(real: State, hand: Stagehand, calm: boolean): Film {
  const s: State = { ...structuredClone(real), phase: 'night', things: [], call: null }, from = real.white.slice();
  const film: Film = new Film('dark', s, hand, [{ len: 8.4, minute: () => 60, say: [[4.3, 'i_lost']], cam: (t) => ({ at: [0, -10], dist: mix(210, 330, t), yaw: mix(0, 0.25, t), pitch: 0.55 }), enter: () => { film.rate = 4; hand.music(null, { fade: 1.2 }); }, each: (_, x) => { const r = mix(150, -30, smooth(x / 4)); paint(s, (px, py) => Math.hypot(px, py) - r); for (let i = 0; i < from.length; i++) s.white[i] = Math.max(s.white[i], from[i]); if (!calm) film.black = smooth((x - 3) / 1.6); else film.black = x > 3.4 ? 1 : 0; } }], calm);
  return film;
}
/** The bus is standing at the church. */
export function thursday(hand: Stagehand, calm: boolean): Film {
  const say = cues(['i_day', 'm_thursday', 'i_which'], 0.9, 0.7), end = after(say, 1.6);
  const p = ROAD[0]; return new Film('thursday', null, hand, [{ len: end, say, cam: (t) => ({ at: [p[0] - 6, p[1] + 2], dist: mix(80, 66, t), yaw: mix(-0.5, -0.2, t), pitch: 0.62 }) }, { len: voiceLength('t_won') + 3, say: [[1, 't_won']], cam: (t) => ({ at: [mix(40, 100, t), mix(-10, 150, smooth(t))], dist: mix(150, 420, smooth(t)), yaw: mix(-0.2, 0.1, t), pitch: mix(0.4, 0.62, t) }) }], calm);
}
/** One line for the wall, from what actually happened. */
export const page = (p: State['log'][number]) => { const n = (k: number, one: string, many: string) => (k ? `${k} ${k === 1 ? one : many}` : ''), day = [p.searched ? `${n(p.searched, 'building', 'buildings')} searched${p.street ? `, mostly on ${p.street}` : ''}` : '', n(p.saved, 'person found', 'people found'), p.built ? `${p.built} built` : ''].filter(Boolean).join('. '), night = p.lost ? `Lost ${p.lost}.` : 'Every light held.'; return `${day ? `${day}. ` : ''}${words.kinds[p.kind][0]} came. ${night}${p.home ? ` ${n(p.home, 'person', 'people')} walked home.` : ''}`; };
