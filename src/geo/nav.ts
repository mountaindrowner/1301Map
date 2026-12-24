import { type District, type EN, HALF, type SiteId, SITE_IDS, inside, segDist, siteBuilding } from './geo';

export const CELL = 2;
export const N = (2 * HALF) / CELL;
export type Travel = 'foot' | 'cart' | 'truck';
/** Walls are inflated by this much; larger than half a cell so a straight step can never clip a wall. */
const RADIUS = 1.2;
/** Off-road cost, tenths of road cost. */
const OFFROAD: Record<Travel, number> = { foot: 13, cart: 20, truck: 70 };

const cellOf = (x: number) => Math.max(0, Math.min(N - 1, Math.floor((x + HALF) / CELL)));
const centre = (c: number) => (c + 0.5) * CELL - HALF;

export interface Route { points: EN[]; length: number }

/**
 * One 2 m grid covers the whole starter square, so walking, carts and trucks share a pathfinder and
 * differ only in how much they dislike leaving a mapped road. Bigger maps will need the street graph.
 */
export class Nav {
  readonly blocked = new Uint8Array(N * N);
  readonly road = new Uint8Array(N * N);
  readonly access = {} as Record<SiteId, EN>;
  private cache = new Map<string, Route | null>();
  private g = new Int32Array(N * N);
  private from = new Int32Array(N * N);
  private stamp = new Int32Array(N * N);
  private run = 0;

  constructor(private d: District) {
    for (const b of d.buildings) {
      const xs = b.ring.map((p) => p[0]), ys = b.ring.map((p) => p[1]);
      for (let j = cellOf(Math.min(...ys) - 2); j <= cellOf(Math.max(...ys) + 2); j++)
        for (let i = cellOf(Math.min(...xs) - 2); i <= cellOf(Math.max(...xs) + 2); i++) {
          const x = centre(i), y = centre(j);
          if (inside(b.ring, x, y) || b.ring.some((p, k) => segDist(x, y, p, b.ring[(k + 1) % b.ring.length]) < RADIUS))
            this.blocked[j * N + i] = 1;
        }
    }
    for (const r of d.roads)
      for (let k = 1; k < r.points.length; k++) {
        const a = r.points[k - 1], b = r.points[k], w = r.width / 2;
        for (let j = cellOf(Math.min(a[1], b[1]) - w); j <= cellOf(Math.max(a[1], b[1]) + w); j++)
          for (let i = cellOf(Math.min(a[0], b[0]) - w); i <= cellOf(Math.max(a[0], b[0]) + w); i++)
            if (segDist(centre(i), centre(j), a, b) <= w) this.road[j * N + i] = 1;
      }
    const home = this.pickAccess('church', null);
    this.access.church = home;
    const reach = this.flood(home);
    for (const s of SITE_IDS) if (s !== 'church') this.access[s] = this.pickAccess(s, reach);
  }

  free(x: number, y: number): boolean {
    return Math.abs(x) < HALF && Math.abs(y) < HALF && !this.blocked[cellOf(y) * N + cellOf(x)];
  }

  /** Exterior point beside the wall edge that is nearest to a mapped road and reachable from the church. */
  private pickAccess(s: SiteId, reach: Uint8Array | null): EN {
    const { ring } = siteBuilding(s);
    let best: EN | null = null, score = Infinity;
    ring.forEach((a, k) => {
      const b = ring[(k + 1) % ring.length], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 3) return;
      for (const side of [1, -1]) {
        const x = (a[0] + b[0]) / 2 + (side * (b[1] - a[1]) * 3) / len;
        const y = (a[1] + b[1]) / 2 - (side * (b[0] - a[0]) * 3) / len;
        if (inside(ring, x, y) || !this.free(x, y)) continue;
        const c = cellOf(y) * N + cellOf(x);
        if (reach && !reach[c]) continue;
        let road = Infinity;
        for (const r of this.d.roads) for (let q = 1; q < r.points.length; q++) road = Math.min(road, segDist(x, y, r.points[q - 1], r.points[q]));
        const v = road - Math.min(len, 12) * 0.3 + Math.hypot(x, y) * 0.15;
        if (v < score - 1e-6) { score = v; best = [centre(cellOf(x)), centre(cellOf(y))]; }
      }
    });
    if (!best) throw new Error(`${s} has no reachable exterior access point`);
    return best;
  }

  flood(p: EN): Uint8Array {
    const seen = new Uint8Array(N * N), stack = [cellOf(p[1]) * N + cellOf(p[0])];
    seen[stack[0]] = 1;
    while (stack.length) {
      const c = stack.pop()!, x = c % N;
      for (const n of [x > 0 ? c - 1 : -1, x < N - 1 ? c + 1 : -1, c - N, c + N])
        if (n >= 0 && n < N * N && !seen[n] && !this.blocked[n]) { seen[n] = 1; stack.push(n); }
    }
    return seen;
  }

  clear(a: EN, b: EN): boolean {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l / 0.5);
    for (let i = 0; i <= n; i++) if (!this.free(a[0] + ((b[0] - a[0]) * i) / (n || 1), a[1] + ((b[1] - a[1]) * i) / (n || 1))) return false;
    return true;
  }

  route(a: EN, b: EN, how: Travel): Route | null {
    const key = `${how}|${cellOf(a[0])},${cellOf(a[1])}|${cellOf(b[0])},${cellOf(b[1])}`;
    let r = this.cache.get(key);
    if (r === undefined) {
      r = this.search(a, b, how);
      if (this.cache.size > 400) this.cache.clear();
      this.cache.set(key, r);
    }
    return r;
  }

  private search(a: EN, b: EN, how: Travel): Route | null {
    const s = cellOf(a[1]) * N + cellOf(a[0]), t = cellOf(b[1]) * N + cellOf(b[0]);
    if (this.blocked[s] || this.blocked[t]) return null;
    if (s === t) return { points: [a, b], length: Math.hypot(a[0] - b[0], a[1] - b[1]) };
    const run = ++this.run, { g, from, stamp } = this, off = OFFROAD[how];
    const tx = t % N, ty = (t / N) | 0;
    const h = (c: number) => { const x = Math.abs((c % N) - tx), y = Math.abs(((c / N) | 0) - ty); return 100 * (x + y) - 58 * Math.min(x, y); };
    // Binary heap ordered by f, then cell index: equal-cost routes always resolve the same way.
    const hf: number[] = [], hc: number[] = [];
    const less = (i: number, j: number) => hf[i] < hf[j] || (hf[i] === hf[j] && hc[i] < hc[j]);
    const swap = (i: number, j: number) => { [hf[i], hf[j]] = [hf[j], hf[i]]; [hc[i], hc[j]] = [hc[j], hc[i]]; };
    const push = (f: number, c: number) => { let i = hf.push(f) - 1; hc.push(c); while (i && less(i, (i - 1) >> 1)) { swap(i, (i - 1) >> 1); i = (i - 1) >> 1; } };
    const pop = () => {
      const c = hc[0], f = hf.pop()!, l = hc.pop()!;
      if (hf.length) { hf[0] = f; hc[0] = l; for (let i = 0; ;) { let m = i; const q = 2 * i + 1; if (q < hf.length && less(q, m)) m = q; if (q + 1 < hf.length && less(q + 1, m)) m = q + 1; if (m === i) break; swap(i, m); i = m; } }
      return c;
    };
    g[s] = 0; stamp[s] = run; from[s] = -1; push(h(s), s);
    const closed = new Set<number>();
    while (hf.length) {
      const c = pop();
      if (c === t) break;
      if (closed.has(c)) continue;
      closed.add(c);
      const x = c % N, y = (c / N) | 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dy) continue;
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= N || ny >= N) continue;
        const n = ny * N + nx;
        if (this.blocked[n] || (dx && dy && (this.blocked[y * N + nx] || this.blocked[ny * N + x]))) continue;
        const ng = g[c] + (dx && dy ? 14.2 : 10) * (this.road[n] ? 10 : off);
        if (stamp[n] !== run || ng < g[n]) { g[n] = ng; stamp[n] = run; from[n] = c; push(ng + h(n), n); }
      }
    }
    if (stamp[t] !== run) return null;
    const cells: number[] = [];
    for (let c = t; c !== -1; c = from[c]) cells.push(c);
    cells.reverse();
    // Pull the staircase tight, only across cells of the same surface so carts stay on the street.
    const pt = (c: number): EN => [centre(c % N), centre((c / N) | 0)];
    const points: EN[] = [pt(cells[0])];
    for (let i = 0; i < cells.length - 1;) {
      let j = i + 1;
      const surface = this.road[cells[i + 1]];
      while (j + 1 < cells.length && j - i < 40 && this.road[cells[j + 1]] === surface && this.clear(pt(cells[i]), pt(cells[j + 1]))) j++;
      points.push(pt(cells[j])); i = j;
    }
    let length = 0;
    for (let i = 1; i < points.length; i++) length += Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]);
    return { points, length };
  }
}
