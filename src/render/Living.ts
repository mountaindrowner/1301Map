import * as T from 'three';
import { type EN, SITE_IDS, type SiteId, district, siteBuilding } from '../geo/geo';
import type { Nav } from '../geo/nav';
import { type State, type Unit } from '../sim/types';
import { balance, sum } from '../sim/world';
import { type City, box, cyl, offset, parts } from './City';
import { rng } from './rand';

const V = (p: EN, y = 0) => new T.Vector3(p[0], y, -p[1]);
const MARIGOLD = '#ffaa31', TURQUOISE = '#24ccbc';
const near = (p: EN, n: number, skip = 0) => district.buildings.map((b, i) => ({ b, i, d: Math.hypot(b.centroid[0] - p[0], b.centroid[1] - p[1]) })).filter((x) => x.b.area > 100 && x.b.area < 500).sort((a, b) => a.d - b.d || a.i - b.i).slice(skip, skip + n);

/** The homes that light up with each agreement. Every home stays its own building. */
export const BLOCKS: Record<'bluedoor' | 'neighbors', number[]> = { bluedoor: [], neighbors: [] };
{
  const a = siteBuilding('bluedoor').centroid, b = siteBuilding('neighbors').centroid;
  for (const x of near([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], 34)) {
    const da = Math.hypot(x.b.centroid[0] - a[0], x.b.centroid[1] - a[1]), db = Math.hypot(x.b.centroid[0] - b[0], x.b.centroid[1] - b[1]);
    const k = da < db ? 'bluedoor' : 'neighbors';
    if (BLOCKS[k].length < (k === 'bluedoor' ? 14 : 10)) BLOCKS[k].push(x.i);
  }
}
const NORTH_HOMES = near(siteBuilding('north').centroid, 12).map((x) => x.i);
const index = new Map(district.buildings.map((b, i) => [b.id, i]));
export const siteIndex = (s: SiteId) => index.get(siteBuilding(s).id)!;

function person(shirt: string) {
  return parts([cyl(0.13, 0.75, -0.11, 0, 0, 0.11, 6), '#3d4650'], [cyl(0.13, 0.75, 0.11, 0, 0, 0.11, 6), '#353d46'], [cyl(0.24, 0.66, 0, 0.72, 0, 0.27, 8), shirt], [new T.SphereGeometry(0.17, 8, 6).translate(0, 1.58, 0), '#a9764f'], [new T.SphereGeometry(0.18, 8, 4, 0, 6.3, 0, 1.4).translate(0, 1.61, 0), '#2d221c']);
}
const chair = () => parts([box(0.42, 0.05, 0.42, 0, 0.42, 0), '#c9ccc8'], [box(0.42, 0.42, 0.05, 0, 0.5, -0.2), '#c9ccc8'], [box(0.04, 0.42, 0.4, -0.18, 0, 0), '#8a8f8e'], [box(0.04, 0.42, 0.4, 0.18, 0, 0), '#8a8f8e']);
function canopy(w: number, d: number, col: string) {
  const legs = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => [cyl(0.05, 2.4, (x * w) / 2, 0, (z * d) / 2, 0.05, 5), '#d8d4c8'] as [T.BufferGeometry, string]);
  return parts([new T.ConeGeometry(0.76, 0.95, 4, 1).rotateY(Math.PI / 4).scale(w * 0.98, 1, d * 0.98).translate(0, 2.85, 0), col], [box(w + 0.1, 0.28, d + 0.1, 0, 2.2, 0), col], ...legs);
}
const umbrella = (c: string) => parts([cyl(0.04, 2.3, 0, 0, 0, 0.04, 5), '#e8e2d2'], [new T.ConeGeometry(1.45, 0.6, 8, 1).translate(0, 2.45, 0), c], [cyl(0.55, 0.05, 0, 0.72), '#d9c7ab'], [box(0.36, 0.42, 0.36, 0.95, 0, 0), '#b98a5a'], [box(0.36, 0.42, 0.36, -0.95, 0, 0), '#b98a5a']);
const lamp = () => parts([cyl(0.05, 3.1, 0, 0, 0, 0.05, 5), '#4a4f50'], [box(0.5, 0.28, 0.25, 0, 3, 0), '#ffce80']);
const crates = () => parts([box(1.1, 0.9, 1.1), '#a87f52'], [box(1, 0.8, 1, 1.25, 0, 0.2), '#97704a'], [box(0.9, 0.8, 0.9, 0.5, 0.9, 0.1), '#b88d5c'], [cyl(0.36, 0.95, -1.1, 0, 0.3), '#4f7f86']);
const tank = () => parts([cyl(1.7, 2.6, 0, 0.5, 0, 1.7, 18), '#e7e2d2'], [cyl(1.74, 0.5, 0, 1.5, 0, 1.74, 18), TURQUOISE], [cyl(1.9, 0.5, 0, 0, 0, 1.9, 18), '#9a948a'], [cyl(0.3, 0.25, 0.4, 3.1, 0.2), '#8f9592'], [new T.BoxGeometry(0.14, 0.14, 2.4).translate(0, 0.9, 2.6), '#24867e'], [cyl(0.07, 0.9, 0, 0, 3.7, 0.07, 6), '#24867e']);
const generator = () => parts([box(2.6, 1.35, 1.25, 0, 0.18), '#c98a35'], [box(2.65, 0.18, 1.3, 0, 0), '#34393b'], [cyl(0.09, 0.75, 0.95, 1.5, 0.3, 0.09, 6), '#34393b'], [box(0.05, 0.75, 0.85, 1.32, 0.45), '#2a2e30'], [box(0.7, 0.4, 0.04, -0.6, 0.85, 0.64), '#24ccbc']);
const bed = () => parts([box(1.4, 0.4, 6), '#8b6a48'], ...Array.from({ length: 9 }, (_, i) => [new T.IcosahedronGeometry(0.36, 0).translate((i % 2 ? 0.28 : -0.28), 0.55, -2.6 + i * 0.65), i % 3 ? '#6f8a48' : '#88a05a'] as [T.BufferGeometry, string]));
const panel = () => parts([new T.BoxGeometry(2.9, 0.08, 1.9).rotateX(0.42).translate(0, 1.25, 0), '#1f3b57'], [new T.BoxGeometry(3, 0.05, 2).rotateX(0.42).translate(0, 1.2, -0.02), '#cfd3d2'], [cyl(0.06, 1.1, -1, 0, 0, 0.06, 5), '#8b8f8e'], [cyl(0.06, 1.1, 1, 0, 0, 0.06, 5), '#8b8f8e']);
const heap = () => parts([new T.IcosahedronGeometry(1.5, 0).scale(1.2, 0.5, 1).translate(0, 0.5, 0), '#7d746a'], [box(2, 0.12, 0.3, 0.2, 0.9, 0.2).rotateY(0.5), '#a5674e'], [box(1.6, 0.12, 0.25, -0.3, 1, -0.2).rotateY(-0.7), '#c2b193'], [cyl(0.3, 0.9, 1.5, 0, 0.8), '#8a9290']);
const cot = () => parts([box(1.9, 0.12, 0.75, 0, 0.36), '#d8cfba'], [box(0.35, 0.12, 0.6, -0.7, 0.48), '#f1ece0'], [box(1.1, 0.06, 0.78, 0.35, 0.47), '#6f9fa4'], [box(0.06, 0.36, 0.7, -0.85), '#777'], [box(0.06, 0.36, 0.7, 0.85), '#777']);
const mast = () => parts([cyl(0.09, 9, 0, 0, 0, 0.05, 6), '#c5c8c6'], [box(1.7, 0.06, 0.06, 0, 7.4), '#c5c8c6'], [box(1.2, 0.06, 0.06, 0, 8), '#c5c8c6'], [box(0.2, 0.2, 0.2, 0, 9), '#fa6552']);
const cartGeo = () => parts([box(1.9, 0.5, 1.1, 0, 0.55), '#b98a5a'], [new T.TorusGeometry(0.42, 0.06, 5, 14).translate(0, 0.44, 0.62), '#33373a'], [new T.TorusGeometry(0.42, 0.06, 5, 14).translate(0, 0.44, -0.62), '#33373a'], [box(1, 0.06, 0.06, -1.35, 0.95, 0.4), '#8a6540'], [box(1, 0.06, 0.06, -1.35, 0.95, -0.4), '#8a6540'], [box(0.06, 0.06, 0.9, -1.85, 0.95, 0), MARIGOLD]);
const truckGeo = () => parts([box(6.4, 0.35, 2.1, 0, 0.55), '#33393c'], [box(1.6, 1.75, 2.1, 2.3, 0.8), '#e3dccb'], [box(0.7, 0.75, 1.9, 2.8, 1.6), '#26343c'], [box(4.1, 2.1, 2.2, -0.9, 0.9), '#d9812b'], [box(4.12, 0.4, 2.22, -0.9, 1.7), '#f4ead2'], ...[[2.2, 1], [2.2, -1], [-1.9, 1], [-1.9, -1]].map(([x, z]) => [new T.CylinderGeometry(0.48, 0.48, 0.32, 12).rotateX(Math.PI / 2).translate(x, 0.48, z), '#17191a'] as [T.BufferGeometry, string]));
const cargoGeo = () => parts([box(0.62, 0.5, 0.45), '#ffffff'], [box(0.64, 0.08, 0.47, 0, 0.21), '#d9c7ab']);
const cargoColour = { water: TURQUOISE, food: '#d9812b', produce: '#7f9a4c', material: '#b98a5a', parts: '#8d9290', fuel: '#fa6552', care: '#f4f2e9', scrap: '#7d746a' } as const;
const mat = () => new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 });

export function pathAt(path: EN[], cm: number): { p: EN; a: number } {
  let left = cm / 100;
  for (let i = 1; i < path.length; i++) {
    const [ax, ay] = path[i - 1], [bx, by] = path[i], l = Math.hypot(bx - ax, by - ay);
    if (left <= l || i === path.length - 1) { const t = l ? Math.min(1, left / l) : 0; return { p: [ax + (bx - ax) * t, ay + (by - ay) * t], a: Math.atan2(by - ay, bx - ax) }; }
    left -= l;
  }
  return { p: path[0] ?? [0, 0], a: 0 };
}
/** Smooth travel between ticks. Purely visual: it reads the simulation and never advances it. */
export function unitAt(u: Unit, alpha: number): { p: EN; a: number; moving: boolean } {
  if (!u.path) return { p: u.pos, a: -Math.PI / 2, moving: false };
  return { ...pathAt(u.path, Math.min(u.pathCm, u.doneCm + balance.speedCmPerMin[u.vehicle] * alpha)), moving: true };
}

interface Prop { mesh: T.Mesh; born: number }
export class Living {
  readonly group = new T.Group();
  private people = this.pool(person('#ffffff'), 260); private crew = this.pool(person(MARIGOLD), 24); private chairs = this.pool(chair(), 90);
  private towels: T.InstancedMesh; private towelAt: { i: number; m: T.Matrix4; order: number }[] = [];
  private cargo = this.pool(cargoGeo(), 120); private carts = this.pool(cartGeo(), 8); private trucks = this.pool(truckGeo(), 2);
  private props = new Map<string, Prop>(); private geo = new Map<string, T.BufferGeometry>(); private propMat = mat();
  private bulbs: T.InstancedMesh; private wires: T.LineSegments; private pools: T.InstancedMesh; private rings = new Map<string, T.Mesh>();
  private points: T.PointLight[] = []; private ribbons = new Map<string, { mesh: T.Mesh; key: string }>();
  private spots = new Map<string, EN[]>(); private o = new T.Object3D(); private c = new T.Color(); private litShown = new Float32Array(district.buildings.length);
  constructor(private nav: Nav, private city: City, low: boolean) {
    this.group.add(this.people, this.crew, this.chairs, this.cargo, this.carts, this.trucks);
    this.towels = new T.InstancedMesh(new T.PlaneGeometry(1.3, 1.9, 3, 4), new T.MeshStandardMaterial({ color: MARIGOLD, side: T.DoubleSide, roughness: 0.9, emissive: MARIGOLD, emissiveIntensity: 0.22 }), 90);
    this.placeTowels(); this.group.add(this.towels);
    this.bulbs = new T.InstancedMesh(new T.SphereGeometry(0.2, 6, 4), new T.MeshBasicMaterial({ color: new T.Color('#ffce78').multiplyScalar(2.6) }), 700);
    this.wires = new T.LineSegments(new T.BufferGeometry(), new T.LineBasicMaterial({ color: '#3b3630' })); this.strings();
    const glow = document.createElement('canvas'); glow.width = glow.height = 64; const g = glow.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,190,105,1)'); r.addColorStop(0.4, 'rgba(255,170,80,.35)'); r.addColorStop(1, 'rgba(255,160,70,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64);
    this.pools = new T.InstancedMesh(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: new T.CanvasTexture(glow), transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0.34, polygonOffset: true, polygonOffsetFactor: -4 }), 220);
    this.pools.frustumCulled = false; this.group.add(this.pools);
    if (!low) for (let i = 0; i < 4; i++) { const p = new T.PointLight('#ffb766', 0, 42, 1.7); this.points.push(p); this.group.add(p); }
  }
  private pool(g: T.BufferGeometry, n: number) { const m = new T.InstancedMesh(g, mat(), n); m.count = 0; m.castShadow = true; m.frustumCulled = false; m.setColorAt(0, new T.Color('#fff')); return m; }
  private put(m: T.InstancedMesh, p: EN, y: number, a: number, s = 1, col?: string, tilt = 0) {
    if (m.count >= m.instanceMatrix.count) return;
    this.o.position.set(p[0], y, -p[1]); this.o.rotation.set(tilt, a, 0); this.o.scale.setScalar(s); this.o.updateMatrix(); m.setMatrixAt(m.count, this.o.matrix); if (col) m.setColorAt(m.count, this.c.set(col)); m.count++;
  }
  /** Clear ground near a site's door, deterministic, never in a mapped lane or through a wall. */
  spot(site: SiteId, n: number): EN {
    let list = this.spots.get(site);
    if (!list) {
      list = []; const a = this.nav.access[site], taken: EN[] = [];
      for (let r = 6; r < 60 && list.length < 14; r += 2) for (let k = 0; k < 20 && list.length < 14; k++) {
        const t = (k / 20) * 6.283 + r * 0.37, p: EN = [a[0] + Math.cos(t) * r, a[1] + Math.sin(t) * r];
        const clear = [0, 1, 2, 3, 4, 5, 6, 7].every((q) => { const x = p[0] + Math.cos(q * 0.785) * 3.6, y = p[1] + Math.sin(q * 0.785) * 3.6; return this.nav.free(x, y) && !this.nav.road[Math.floor((y + 550) / 2) * 550 + Math.floor((x + 550) / 2)]; });
        if (clear && taken.every((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) > 7.4)) { taken.push(p); list.push(p); }
      }
      if (!list.length) list.push(a);
      this.spots.set(site, list);
    }
    return list[n % list.length];
  }
  private placeTowels() {
    const R = rng(612), homes = near([0, -40], 62), first = siteIndex('bluedoor'), order = [first, ...homes.map((h) => h.i).filter((i) => i !== first)];
    order.forEach((i, n) => {
      const r = district.buildings[i].ring; let best = -9, at: [EN, EN] = [r[0], r[1]];
      // Hang it on the wall facing the opening camera to the south.
      r.forEach((a, k) => { const b = r[(k + 1) % r.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 3) return; const s = (b[0] - a[0]) / l + Math.min(l, 10) * 0.05 + (i === first ? 0 : R() * 0.5); if (s > best) { best = s; at = [a, b]; } });
      const [a, b] = at, l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = 0.35 + R() * 0.3, nx = (b[1] - a[1]) / l, ny = -(b[0] - a[0]) / l;
      this.o.position.set(a[0] + (b[0] - a[0]) * t + nx * 0.62, 1.75, -(a[1] + (b[1] - a[1]) * t + ny * 0.62)); this.o.rotation.set(-0.06, Math.atan2(nx, -ny), 0); this.o.scale.setScalar(i === first ? 1.7 : 1); this.o.updateMatrix();
      this.towelAt.push({ i, m: this.o.matrix.clone(), order: n });
    });
    this.towels.count = 0; this.towels.castShadow = true; this.towels.frustumCulled = false;
  }
  /** Extension lights across International Boulevard, between the first two blocks. */
  private strings() {
    const road: EN[] = [[-44, -79], [-22, -73], [-4, -66.7], [14, -59.3], [33, -49], [52, -38.3], [68, -28], [84, -17]], pts: EN[] = [];
    for (let i = 1; i < road.length; i++) for (let t = 0; t < 1; t += 0.5) pts.push([road[i - 1][0] + (road[i][0] - road[i - 1][0]) * t, road[i - 1][1] + (road[i][1] - road[i - 1][1]) * t]);
    const seg: number[] = []; let n = 0, prev: T.Vector3 | null = null;
    pts.forEach((p, i) => {
      const q = pts[Math.min(i + 1, pts.length - 1)], o = pts[Math.max(0, i - 1)], l = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1, s = i % 2 ? 9 : -9;
      const post = V([p[0] - ((q[1] - o[1]) / l) * s, p[1] + ((q[0] - o[0]) / l) * s], 5.2);
      seg.push(post.x, 0, post.z, post.x, post.y, post.z);
      if (prev) for (let k = 0, last = prev.clone(); k < 16; k++) { const t = (k + 1) / 16, v = prev.clone().lerp(post, t); v.y -= Math.sin(Math.PI * t) * 1.5; seg.push(last.x, last.y, last.z, v.x, v.y, v.z); last = v; if (n < 700) this.bulbs.setMatrixAt(n++, new T.Matrix4().makeTranslation(v.x, v.y - 0.15, v.z)); }
      prev = post;
    });
    this.bulbs.count = n; this.wires.geometry.setAttribute('position', new T.Float32BufferAttribute(seg, 3)); this.bulbs.visible = this.wires.visible = false; this.group.add(this.bulbs, this.wires);
  }
  private prop(key: string, make: () => T.BufferGeometry, kind: string, p: EN, a: number, time: number, s = 1) {
    let q = this.props.get(key);
    if (!q) { if (!this.geo.has(kind)) this.geo.set(kind, make()); const m = new T.Mesh(this.geo.get(kind)!, this.propMat); m.castShadow = m.receiveShadow = true; m.position.copy(V(p)); m.rotation.y = a; this.group.add(m); this.props.set(key, (q = { mesh: m, born: time })); }
    q.mesh.visible = true; const t = Math.min(1, (time - q.born) * 1.8); q.mesh.scale.setScalar(s * (0.02 + 0.98 * (1 - (1 - t) ** 3)));
  }
  clear() { for (const p of this.props.values()) this.group.remove(p.mesh); this.props.clear(); for (const r of this.ribbons.values()) { this.group.remove(r.mesh); r.mesh.geometry.dispose(); } this.ribbons.clear(); this.litShown.fill(0); }

  ring(name: string, site: SiteId | null, col: string, time: number) {
    let m = this.rings.get(name);
    if (!site) { if (m) m.visible = false; return; }
    if (!m) { m = new T.Mesh(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: col, transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -6 })); m.renderOrder = 3; this.rings.set(name, m); this.group.add(m); }
    if (m.userData.site !== site) {
      const r = siteBuilding(site).ring, a = offset(r, -1.2) ?? r, b = offset(r, -1.9) ?? r, p: number[] = [];
      for (let i = 0; i < r.length; i++) { const j = (i + 1) % r.length; for (const [q, y] of [[a[i], 0], [b[i], 0], [b[j], 0], [a[i], 0], [b[j], 0], [a[j], 0]] as [EN, number][]) p.push(q[0], 0.14 + y, -q[1]); }
      m.geometry.dispose(); m.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(p, 3)); m.userData.site = site;
    }
    m.visible = true; (m.material as T.MeshBasicMaterial).opacity = 0.75 + 0.2 * Math.sin(time * 3);
  }
  /** Solid for certain travel, moving dashes while something is on its way. */
  ribbon(name: string, path: EN[] | null, col: string, width: number, flow: boolean) {
    let r = this.ribbons.get(name);
    const key = path ? `${path.length}|${path[0]}|${path.at(-1)}|${path[path.length >> 1]}` : '';
    if (!path || path.length < 2) { if (r) r.mesh.visible = false; return; }
    if (!r) {
      const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -5, uniforms: { col: { value: new T.Color(col) }, t: { value: 0 }, flow: { value: 0 } }, vertexShader: 'attribute vec2 q;varying vec2 v;void main(){v=q;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform vec3 col;uniform float t,flow;void main(){float e=smoothstep(1.,.65,abs(v.y));float d=mix(1.,smoothstep(.32,.4,fract(v.x/5.-t*.55))*.75+.25,flow);gl_FragColor=vec4(col,e*d*.85);\n#include <colorspace_fragment>\n}' });
      r = { mesh: new T.Mesh(new T.BufferGeometry(), m), key: '' }; r.mesh.renderOrder = 2; r.mesh.frustumCulled = false; this.ribbons.set(name, r); this.group.add(r.mesh);
    }
    if (r.key !== key) {
      const p: number[] = [], q: number[] = []; let d = 0;
      for (let i = 0; i < path.length; i++) {
        const a = path[Math.max(0, i - 1)], b = path[Math.min(path.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (-(b[1] - a[1]) / l) * width, ny = ((b[0] - a[0]) / l) * width;
        if (i) d += Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]);
        p.push(path[i][0] + nx, 0.2, -(path[i][1] + ny), path[i][0] - nx, 0.2, -(path[i][1] - ny)); q.push(d, 1, d, -1);
      }
      const ix: number[] = []; for (let i = 0; i < path.length - 1; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
      r.mesh.geometry.dispose(); r.mesh.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(p, 3)).setAttribute('q', new T.Float32BufferAttribute(q, 2)).setIndex(ix); r.key = key;
    }
    const m = r.mesh.material as T.ShaderMaterial; m.uniforms.col.value.set(col); m.uniforms.flow.value = flow ? 1 : 0; r.mesh.visible = true;
  }
  hideRibbons(keep: Set<string>) { for (const [k, r] of this.ribbons) if (!keep.has(k)) r.mesh.visible = false; }

  update(s: State, alpha: number, time: number, dt: number, night: number, calm: boolean) {
    for (const m of [this.people, this.crew, this.chairs, this.cargo, this.carts, this.trucks, this.pools]) m.count = 0;
    for (const p of this.props.values()) p.mesh.visible = false;
    for (const r of this.ribbons.values()) (r.mesh.material as T.ShaderMaterial).uniforms.t.value = calm ? 0 : time;
    const bob = (i: number) => (calm ? 0 : Math.abs(Math.sin(time * 7 + i * 1.7)) * 0.07), glow = (p: EN, size: number) => { if (night > 0.05) this.put(this.pools, p, 0.12, 0, size * (0.6 + 0.4 * night)); };
    const lights: [EN, number, number][] = [];

    // One towel, then six, then dozens.
    const shown = time < 1.5 ? 1 : time < 4 ? 6 : Math.min(this.towelAt.length, 6 + Math.floor((time - 4) * 14));
    this.towels.count = 0;
    for (const t of this.towelAt) if (t.order < shown || s.tick > 5) this.towels.setMatrixAt(this.towels.count++, t.m);
    this.towels.instanceMatrix.needsUpdate = true;

    // Units: three people to a crew, one or two to a delivery.
    for (const u of s.units) {
      const { p, a, moving } = unitAt(u, alpha), crew = u.kind === 'crew', busy = u.steps[0]?.k === 'work', load = sum(u.carry);
      const fx = Math.cos(a), fy = Math.sin(a), rel = (f: number, r: number): EN => [p[0] + fx * f + fy * r, p[1] + fy * f - fx * r];
      const stand = !moving && u.site ? (u.id === 'repair' ? 1 : -1) * 2.2 : 0;
      if (u.vehicle === 'truck') { this.put(this.trucks, p, 0, a); if (night > 0.2) glow(rel(7, 0), 11); }
      else {
        if (u.vehicle === 'cart') this.put(this.carts, rel(0, 0), 0, a);
        for (let i = 0; i < (crew ? 3 : 1 + (u.vehicle === 'cart' ? 1 : 0)); i++) {
          const q = u.vehicle === 'cart' ? rel(-2.3 - (i >> 1) * 1.2, (i % 2 ? 0.55 : -0.55)) : rel(-i * 1.5 + 1, (i % 2 ? 0.8 : -0.5) + stand);
          this.put(crew ? this.crew : this.people, q, moving || busy ? bob(i) : 0, moving ? a + Math.PI / 2 : i * 2.1 + (busy ? Math.sin(time * 2 + i) * 0.4 : 0), 1.12, crew ? '#ffffff' : TURQUOISE);
          if (u.vehicle === 'foot' && i < load) this.put(this.cargo, [q[0] + fx * 0.4, q[1] + fy * 0.4], 0.95, a, 0.9, cargoColour[first(u)]);
        }
        if (u.vehicle === 'cart') for (let i = 0; i < Math.min(8, load); i++) this.put(this.cargo, rel(-0.6 + (i % 4) * 0.42, i % 8 < 4 ? 0.28 : -0.28), 1.05, a, 0.68, cargoColour[kindAt(u, i)]);
      }
      for (let i = 0; i < u.people; i++) if (u.vehicle !== 'truck') this.put(this.people, rel(-3 - i, i % 2), bob(i), a);
      if (busy && night > 0.2) { glow(p, 12); lights.push([p, 26, 3]); }
    }
    const usedCart = s.units.filter((u) => u.vehicle === 'cart').length, usedTruck = s.units.some((u) => u.vehicle === 'truck'), home = this.nav.access.church;
    for (let i = 0; i < s.vehicles.cart - usedCart; i++) this.put(this.carts, [home[0] - 6 - i * 3, home[1] - 3], 0, 0.4);
    if (s.vehicles.truck && !usedTruck) this.put(this.trucks, [home[0] + 10, home[1] - 3.5], 0, 0.05);
    if (!s.vehicles.truck && s.sites.yard.status !== 'unknown') { const y = this.nav.access.yard; this.put(this.trucks, [y[0] + 5, y[1] + 2], 0, 1.1); }

    this.sites(s, time, glow, lights);
    this.lit(s, dt, time);
    const party = s.flags.party !== undefined; this.wires.visible = party; this.bulbs.visible = party && night > 0.1;
    if (party && night > 0.2) for (const p of [[-33, -76], [-4, -66], [22, -55], [50, -39], [74, -24]] as EN[]) { glow(p, 26); }
    if (party && night > 0.2) { lights.unshift([[8, -62], 70, 6], [[55, -36], 60, 6]); }
    this.points.forEach((l, i) => { const q = lights[i]; l.intensity = q ? q[1] * night * 1.5 : 0; if (q) l.position.copy(V(q[0], q[2])); });
    for (const m of [this.people, this.crew, this.chairs, this.cargo, this.carts, this.trucks, this.pools]) { m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
  }

  private sites(s: State, time: number, glow: (p: EN, size: number) => void, lights: [EN, number, number][]) {
    const R = rng(5), a = this.nav.access, shirt = ['#c96f4a', '#5f8f98', '#d9b45b', '#7b8a5a', '#a6555a', '#e5dcc8', '#58688a'], on = (site: SiteId, k: string) => s.sites[site].facilities.some((f) => f.kind === k && f.status === 'running');
    const crowd = (at: EN, n: number, seated: boolean, spread: number) => { for (let i = 0; i < n; i++) { const t = R() * 6.28, r = 1 + R() * spread, p: EN = [at[0] + Math.cos(t) * r, at[1] + Math.sin(t) * r * 0.6]; if (!this.nav.free(...p)) continue; const f = R() * 6.28; if (seated && i % 3) this.put(this.chairs, p, 0, f); this.put(this.people, p, seated && i % 3 ? -0.32 : 0, f, 0.95 + R() * 0.12, shirt[Math.floor(R() * shirt.length)]); } };
    // The church: folding chairs under the awning, a generator, a banner's worth of light.
    const c = this.spot('church', 0), c2 = this.spot('church', 1), gen = this.spot('church', 2);
    this.prop('awn1', () => canopy(6, 4.6, '#e9dfc8'), 'awnA', c, 0.12, time); this.prop('awn2', () => canopy(6, 4.6, on('church', 'cooling') ? TURQUOISE : '#e9dfc8'), on('church', 'cooling') ? 'awnT' : 'awnA', c2, -0.1, time);
    this.prop('gen', generator, 'gen', gen, 0.5, time); this.prop('lampA', lamp, 'lamp', [c[0] + 3.6, c[1] - 1], 0, time);
    crowd(c, 7, true, 3); crowd(c2, Math.min(10, s.sites.church.households - 5), true, 3);
    const powered = s.tank > 0;
    if (powered) { glow(c, 17); glow(c2, 17); lights.push([c, 26, 5]); }
    if (s.sites.church.facilities.some((f) => f.kind === 'radio')) this.prop('mast', mast, 'mast', this.spot('church', 3), 0, time);
    // Water point.
    if (s.sites.well.status !== 'unknown') { const w = this.spot('well', 0); this.prop('tank', tank, 'tank', w, 2.6, time, s.sites.well.facilities.length ? 1 : 0.85); if (on('well', 'water')) { glow(w, 13); for (let i = 0; i < Math.min(10, s.sites.well.stock.water ?? 0); i++) this.put(this.cargo, [w[0] + 3.6 + (i % 5) * 0.8, w[1] - 1.2 - Math.floor(i / 5) * 0.8], 0, 0, 1, TURQUOISE); } }
    for (let i = 0; i < (s.sites.bluedoor.stock.water ?? 0) && s.sites.bluedoor.households === 0; i++) this.put(this.cargo, [a.bluedoor[0] + 3 + (i % 4) * 0.8, a.bluedoor[1] + 1.5 + Math.floor(i / 4) * 0.8], 0, 0, 1.1, TURQUOISE);
    for (const id of ['bluedoor', 'neighbors'] as const) {
      const p = a[id]; crowd([p[0] + (id === 'bluedoor' ? -4 : 4), p[1]], id === 'bluedoor' ? 3 : 4, false, 3);
      if (s.sites[id].households) { const q = this.spot(id, 0); this.prop(`um${id}`, () => umbrella(MARIGOLD), 'umA', q, 0.3, time); crowd(q, s.sites[id].households + 2, false, 3); glow(q, 14); lights.push([q, 34, 3]); if (s.sites[id].steward) this.prop(`fl${id}`, lamp, 'lamp', [q[0] + 2.6, q[1]], 0, time); }
    }
    // The hall reads differently for each wing.
    if (s.flags.group !== undefined) { const h = this.spot('hall', 0); if (s.flags.groupJoined === undefined || s.sites.hall.households) crowd(h, s.sites.hall.households ? 9 : 7, false, 5); if (s.flags.unlocked !== undefined) { this.prop('hallLamp', lamp, 'lamp', [h[0] + 4, h[1]], 0, time); glow(h, 16); lights.push([h, 50, 4]); } }
    let n = 1;
    for (const id of SITE_IDS) for (const f of s.sites[id].facilities) {
      const at = (k: number) => this.spot(id, n + k), key = f.id;
      if (f.kind === 'shelter') { for (let i = 0; i < 3; i++) { this.prop(`${key}${i}`, () => canopy(6, 5, TURQUOISE), 'awnS', at(i), i * 0.1, time); this.prop(`${key}c${i}`, cot, 'cot', at(i), 0.2, time); } glow(at(1), 20); n += 3; }
      if (f.kind === 'kitchen') { for (let i = 0; i < 3; i++) { this.prop(`${key}${i}`, () => umbrella(['#ffaa31', '#fa6552', '#f4ead2'][i]), `um${i}`, at(i), i, time, 1.2); crowd(at(i), f.status === 'running' ? 4 : 1, false, 2.4); } glow(at(1), 20); n += 3; }
      if (f.kind === 'workshop') { this.prop(key, crates, 'crates', at(0), 0.4, time, 1.3); this.prop(`${key}a`, () => canopy(5, 4, '#8f9b9c'), 'awnW', at(1), 0, time); glow(at(1), 16); n += 2; }
      if (f.kind === 'garden') { const p = at(0); for (let i = 0; i < 3; i++) this.prop(`${key}${i}`, bed, 'bed', [p[0] - 2.4 + i * 2.2, p[1]], 0, time, s.tick < f.readyAt ? 0.62 : 0.95); n++; }
      if (f.kind === 'generator') { this.prop(key, generator, 'gen', at(0), 1, time); n++; }
      if (f.kind === 'solar') { const p = at(0); for (let i = 0; i < 2; i++) this.prop(`${key}${i}`, panel, 'panel', [p[0] - 1.6 + i * 3.2, p[1]], 0, time); n++; }
      if (f.kind === 'reuse') { this.prop(key, heap, 'heap', at(0), 0.3, time, 1.2); this.prop(`${key}b`, crates, 'crates', at(1), 1, time); n += 2; }
      if (f.kind === 'water' && id !== 'well') { this.prop(key, tank, 'tank', at(0), 1, time); n++; }
    }
    if (s.sites.yard.status !== 'unknown') this.prop('yardheap', heap, 'heap', this.spot('yard', 3), 1, time);
    if (s.sites.market.status !== 'unknown') { for (let i = 0; i < 2; i++) this.prop(`mk${i}`, () => canopy(4, 3.4, i ? '#fa6552' : '#f4ead2'), `mk${i}`, this.spot('market', i), 0.2, time); crowd(this.spot('market', 0), 5, false, 3); if (s.flags.contract !== undefined) glow(this.spot('market', 0), 18); }
    if (s.sites.signal.status === 'entrusted') { this.prop('mast2', mast, 'mast', this.spot('signal', 0), 0, time); glow(this.spot('signal', 0), 12); crowd(this.spot('signal', 0), 3, false, 2); }
    if (s.flags.party !== undefined) { crowd([6, -57], 26, false, 17); crowd(this.spot('north', 0), 6, false, 4); glow(this.spot('north', 0), 24); }
    // Scaffolding tarps while a crew is working.
    for (const [k, j] of Object.entries(s.jobs)) if (k.startsWith('build:') && j.started && !j.done) { const id = k.split(':')[1] as SiteId, p = this.spot(id, n); this.prop(`tarp${k}`, crates, 'crates', p, 0.5, time); this.prop(`tl${k}`, lamp, 'lamp', [p[0] + 2, p[1] + 1], 0, time); }
  }
  private lit(s: State, dt: number, time: number) {
    const want = new Float32Array(this.litShown.length), set = (i: number, v: number) => { want[i] = Math.max(want[i], v); };
    if (s.tank > 0) set(siteIndex('church'), 0.8);
    for (const k of ['bluedoor', 'neighbors'] as const) { set(siteIndex(k), 0.35); const x = s.sites[k]; if (x.households) for (const i of BLOCKS[k]) set(i, x.misses ? 0.3 : 0.55 + Math.min(3, x.supplied) * 0.12); }
    if (s.flags.unlocked !== undefined) set(siteIndex('hall'), 0.25 + 0.2 * s.sites.hall.facilities.filter((f) => f.status === 'running').length);
    for (const id of ['signal', 'well', 'yard'] as const) if (s.sites[id].facilities.some((f) => f.status === 'running') || s.sites[id].status === 'entrusted') set(siteIndex(id), 0.8);
    if (s.flags.contract !== undefined) set(siteIndex('market'), 0.7);
    if (s.flags.party !== undefined) { set(siteIndex('north'), 0.9); NORTH_HOMES.forEach((i, n) => set(i, n % 3 ? 0.55 : 0)); }
    let dirty = false;
    want.forEach((w, i) => {
      if (Math.abs(w - this.litShown[i]) < 0.004) return;
      // Windows come on house by house, not all at once.
      if (w > this.litShown[i] && Math.sin(i * 12.9 + Math.floor(time * 2)) < 0.2) return;
      this.litShown[i] += Math.sign(w - this.litShown[i]) * Math.min(Math.abs(w - this.litShown[i]), dt * 0.9); this.city.setLit(i, this.litShown[i]); dirty = true;
    });
    if (dirty) this.city.flush();
  }
}
const first = (u: Unit) => (Object.keys(u.carry)[0] ?? 'material') as keyof typeof cargoColour;
function kindAt(u: Unit, i: number) { for (const [r, n] of Object.entries(u.carry)) { if (i < n!) return r as keyof typeof cargoColour; i -= n!; } return first(u); }
