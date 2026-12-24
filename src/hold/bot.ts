/** Scripted players. They show whether the numbers hold together; they cannot show whether it is fun. */
import { type EN, HALF, district } from '../geo/geo';
import type { Nav } from '../geo/nav';
import { type Card, type Kind, type Level, M, ROAD, type State, burns, command, cost, create, door, eats, isWhite, lamps, lostB, made, refuse, rules, size, spec, step, waiting } from './sim';

export type Style = 'idle' | 'homes' | 'lamps' | 'greedy' | 'road';
const B = district.buildings, d = (a: EN, b: EN) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const PICK: Card[] = ['luna', 'escalera', 'estrella', 'mundo', 'corazon', 'mano', 'gallo', 'sol', 'nopal', 'musico', 'campana', 'bota', 'cantaro', 'barril'];

export function play(nav: Nav, style: Style, o: { seed?: number; level?: Level; nights?: number } = {}, each?: (s: State) => void): State {
  const s = create(nav, o), end = o.nights ?? 12;
  while (s.phase !== 'won' && s.phase !== 'lost' && s.day <= end) {
    if (s.event) { if (command(s, nav, { k: 'answer', a: s.event === 'norte' || s.event === 'pulga' || s.event === 'porches' ? 0 : 1 })) command(s, nav, { k: 'answer', a: 1 }); }
    if (s.phase === 'dawn') { each?.(s); command(s, nav, { k: 'card', card: PICK.find((c) => s.offer.includes(c)) ?? s.offer[0] }); continue; }
    if (style !== 'idle' && s.phase === 'day' && s.minute % 15 === 0) plan(s, nav, style);
    if (style !== 'idle' && s.phase === 'night' && s.minute % 5 === 0) { const ls = lamps(s); if (!s.rung && ls.filter((l) => l.hp < l.max * 0.4).length > 1) command(s, nav, { k: 'bell' }); if (s.call && s.power > 3) command(s, nav, { k: 'guide' }); for (const l of ls) if (l.hp < l.max * 0.35) command(s, nav, { k: 'feed', id: l.id }); }
    step(s, nav);
  }
  each?.(s); return s;
}
function plan(s: State, nav: Nav, style: Style) {
  const busy = s.jobs.length, free = s.crews.length - busy; if (free <= 0) return;
  for (const t of s.towels) if (!s.jobs.some((j) => j.b === t.b)) command(s, nav, { k: 'search', b: t.b });
  const count = (k: Kind) => s.things.filter((t) => t.kind === k).length + s.jobs.filter((j) => j.kind === k).length, keep = Math.min(8, s.day * 1.5), spare = s.power - burns(s) - keep;
  const spot = (r: number, road: boolean): EN | null => {
    const ls = lamps(s, true), aim = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] }[s.side]; let best: EN | null = null, v = -1e9;
    const pool: EN[] = road ? ROAD.flatMap((p) => [p, [p[0] + 9, p[1]] as EN]) : []; if (!road) for (let j = 2; j < M - 2; j += 2) for (let i = 2; i < M - 2; i += 2) pool.push([i * 10 - HALF + 5, j * 10 - HALF + 5]);
    for (const p of pool) { if (isWhite(s, p)) continue; const m = Math.min(...ls.map((q) => d(p, q.at) - q.full)), l = Math.hypot(...p); if (m > r * 0.55 || m < r * (road ? 0.1 : -0.1)) continue; const x = road ? p[1] : (p[0] * aim[0] + p[1] * aim[1]) * 0.6 - l * 0.15; if (x > v && refuse(s, nav, { k: 'build', kind: 'lamp', at: p }) === null) { v = x; best = p; } }
    return best;
  };
  const put = (k: Kind, road = false) => { const at = spec(k).r ? spot(spec(k).r, road) : ground(s, nav, k); return !!at && command(s, nav, { k: 'build', kind: k, at }) === null; };
  const income = made(s), from = style === 'road' ? 1 : 3;
  if (income.rations + s.rations * 0.4 < eats(s) && count('garden') < 5 && s.scrap >= cost(s, 'garden')) put('garden');
  if (style !== 'greedy') {
    if (count('home') < (style === 'homes' ? 12 : style === 'road' ? 6 : 3) && waiting(s) >= rules.homeSize && s.scrap >= 2) {
      const ls = lamps(s, true); const b = s.searched.filter((i) => size(i) !== 'shed' && !lostB(s, i)).map((i) => ({ i, m: Math.min(...ls.map((q) => d(B[i].centroid, q.at) - q.full)) })).filter((x) => x.m > -25 && x.m < 25).sort((a, c) => (B[c.i].centroid[1] - B[a.i].centroid[1]) || c.i - a.i)[0];
      if (b) command(s, nav, { k: 'build', kind: 'home', at: B[b.i].centroid, b: b.i });
    }
    if (count('solar') < 2 + s.day * 1.5 && income.power < burns(s) + 2 + keep && s.scrap >= cost(s, 'solar')) put('solar');
    if (spare >= 3 && s.scrap >= cost(s, 'tower') && s.day > 2) put('tower', s.day > from) || put('tower');
    if (spare >= 1 && s.scrap >= cost(s, 'lamp')) put('lamp', s.day > from) || put('lamp');
  }
  if (s.jobs.length < s.crews.length + 1) {
    const b = B.map((_, i) => i).filter((i) => !s.searched.includes(i) && !lostB(s, i) && !s.jobs.some((j) => j.b === i)).map((i) => ({ i, v: Math.hypot(...B[i].centroid) - (size(i) === 'hall' ? 150 : 0) })).sort((a, c) => a.v - c.v);
    let n = 0; for (const x of b) { if (n > 1) break; if (command(s, nav, { k: 'search', b: x.i }) === null) n++; }
  }
}
function ground(s: State, nav: Nav, k: Kind): EN | null { for (let r = 30; r < 120; r += 12) for (let a = 0; a < 12; a++) { const p: EN = [Math.round(Math.cos(a / 1.91) * r), Math.round(Math.sin(a / 1.91) * r)]; if (door(nav, 0) !== undefined && refuse(s, nav, { k: 'build', kind: k, at: p }) === null) return p; } return null; }
