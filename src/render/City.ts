import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { type Building, type District, type EN, HALF, inside, siteByBuilding } from '../geo/geo';
import { N, type Nav } from '../geo/nav';
import { glow } from './glow';
import { rng } from './rand';

const PLASTER = ['#c9b697', '#b8a283', '#cfc0a6', '#b4957a', '#bfae9b', '#a8937a', '#c4b08c', '#a99c8c', '#9fa79b', '#b98f78'];
const ROOF = ['#6b645b', '#7a6d5f', '#5d5750', '#7f5747', '#72685d', '#8a5644', '#645c54'];
const len = (a: EN, b: EN) => Math.hypot(b[0] - a[0], b[1] - a[1]);

/** Parallel offset of a counter-clockwise ring. Positive d moves inward. Null if the shape folds over itself. */
export function offset(r: readonly EN[], d: number): EN[] | null {
  const n = r.length, out: EN[] = [];
  for (let i = 0; i < n; i++) {
    const p = r[(i + n - 1) % n], q = r[i], s = r[(i + 1) % n], l1 = len(p, q) || 1, l2 = len(q, s) || 1;
    const n1 = [-(q[1] - p[1]) / l1, (q[0] - p[0]) / l1], n2 = [-(s[1] - q[1]) / l2, (s[0] - q[0]) / l2];
    const k = 1 + n1[0] * n2[0] + n1[1] * n2[1];
    if (k < 0.25) return null;
    out.push([q[0] + ((n1[0] + n2[0]) * d) / k, q[1] + ((n1[1] + n2[1]) * d) / k]);
  }
  for (let i = 0; i < n; i++) {
    const a = r[i], b = r[(i + 1) % n], c = out[i], e = out[(i + 1) % n];
    if ((b[0] - a[0]) * (e[0] - c[0]) + (b[1] - a[1]) * (e[1] - c[1]) <= 0) return null;
  }
  return out;
}

class Buf {
  p: number[] = []; c: number[] = []; w: number[] = []; id: number[] = [];
  /** wall: [u metres, v metres, edge length, kind]; kind 1 = facade, 0 = plain. */
  tri(a: number[], b: number[], c: number[], col: T.Color, id: number, w: number[][] = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]) {
    for (const [i, v] of [a, b, c].entries()) { this.p.push(v[0], v[1], v[2]); this.c.push(col.r, col.g, col.b); this.w.push(...w[i]); this.id.push(id); }
  }
  quad(a: number[], b: number[], c: number[], d: number[], col: T.Color, id: number, w?: number[][]) {
    this.tri(a, b, c, col, id, w && [w[0], w[1], w[2]]); this.tri(a, c, d, col, id, w && [w[0], w[2], w[3]]);
  }
  geometry() {
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3));
    g.setAttribute('color', new T.Float32BufferAttribute(this.c, 3));
    g.setAttribute('aWall', new T.Float32BufferAttribute(this.w, 4));
    g.setAttribute('aId', new T.Float32BufferAttribute(this.id, 1));
    g.computeVertexNormals();
    return g;
  }
}
/** About one house in nine burned or fell in. Story places never do. Condition is decoration, not a claim about a real address. */
export const isRuin = (b: Building, i: number) => b.area > 90 && b.area < 500 && !siteByBuilding.has(b.id) && rng(i * 131 + 7)() < 0.11;
const at = (p: EN, y: number) => [p[0], y, -p[1]];

function addBuilding(o: Buf, b: Building, i: number) {
  const R = rng(i * 7919 + 17), site = siteByBuilding.get(b.id), church = site === 'church';
  const wall = new T.Color(church ? '#e6d8bf' : PLASTER[Math.floor(R() * PLASTER.length)]).offsetHSL(0, (R() - 0.5) * 0.05, (R() - 0.5) * 0.05);
  const roof = new T.Color(b.area > 500 ? ['#b9b0a0', '#c5bcab', '#a79f92'][i % 3] : ROOF[Math.floor(R() * ROOF.length)]).offsetHSL(0, 0, (R() - 0.5) * 0.05);
  if (church) roof.set('#a5674e');
  const trim = wall.clone().multiplyScalar(0.82);
  // Source height is the estimated total, so the roof rise comes out of it.
  const pitched = b.area < 500 || church, rise = pitched ? Math.min(1.9, b.height * 0.32) : 0, h = Math.max(2.3, b.height - rise);
  const r = b.ring;
  if (isRuin(b, i)) {
    // A shell: walls broken down to different heights, a burnt floor, and what is left of the roof lying in it.
    const soot = wall.clone().multiplyScalar(0.55), ash = new T.Color('#2b2825'), thick = offset(r, 0.3) ?? r;
    let prev = 0.8 + R() * (h - 0.8), first = prev;
    for (let k = 0; k < r.length; k++) {
      const p = r[k], q = r[(k + 1) % r.length], pi = thick[k], qi = thick[(k + 1) % r.length], l = len(p, q), n = Math.max(1, Math.round(l / 1.7));
      for (let j = 0; j < n; j++) {
        const t0 = j / n, t1 = (j + 1) / n, end = k === r.length - 1 && j === n - 1 ? first : Math.max(0.3, Math.min(h, prev + (R() - 0.52) * 2.2)), mix = (a: EN, c: EN, t: number): EN => [a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t];
        const a = mix(p, q, t0), c = mix(p, q, t1), ai = mix(pi, qi, t0), ci = mix(pi, qi, t1);
        o.quad(at(a, 0), at(c, 0), at(c, end), at(a, prev), wall, i, [[l * t0, 0, l, 1], [l * t1, 0, l, 1], [l * t1, end, l, 1], [l * t0, prev, l, 1]]);
        o.quad(at(ci, 0), at(ai, 0), at(ai, prev), at(ci, end), soot, i); o.quad(at(a, prev), at(c, end), at(ci, end), at(ai, prev), trim, i); prev = end;
      }
    }
    for (const [a, c, d] of T.ShapeUtils.triangulateShape(r.map(([x, z]) => new T.Vector2(x, z)), [])) o.tri(at(r[a], 0.12), at(r[c], 0.12), at(r[d], 0.12), ash, i, [[0, 0, 0, 0.3], [0, 0, 0, 0.3], [0, 0, 0, 0.3]]);
    for (let k = 0, tries = 0; k < b.area / 9 && tries < 160; tries++) {
      const xs = r.map((q) => q[0]), ys = r.map((q) => q[1]), x = Math.min(...xs) + R() * (Math.max(...xs) - Math.min(...xs)), y = Math.min(...ys) + R() * (Math.max(...ys) - Math.min(...ys)); if (!inside(r, x, y)) continue; k++;
      const a = R() * 6.28, L = 0.6 + R() * 2.6, w = 0.12 + R() * 0.5, u: EN = [Math.cos(a) * L, Math.sin(a) * L], v: EN = [-Math.sin(a) * w, Math.cos(a) * w], y0 = 0.15 + R() * 0.9, y1 = 0.15 + R() * 1.5, col = new T.Color(['#3a322b', '#5b4a3a', '#6d6458', '#7f5747'][k % 4]);
      o.quad(at([x - u[0] - v[0], y - u[1] - v[1]], y0), at([x + u[0] - v[0], y + u[1] - v[1]], y1), at([x + u[0] + v[0], y + u[1] + v[1]], y1 + 0.1), at([x - u[0] + v[0], y - u[1] + v[1]], y0 + 0.1), col, i, [[0, 0, 0, 0.3], [0, 0, 0, 0.3], [0, 0, 0, 0.3], [0, 0, 0, 0.3]]);
    }
    return;
  }
  for (let k = 0; k < r.length; k++) {
    const p = r[k], q = r[(k + 1) % r.length], l = len(p, q);
    o.quad(at(p, 0), at(q, 0), at(q, h), at(p, h), wall, i, [[0, 0, l, 1], [l, 0, l, 1], [l, h, l, 1], [0, h, l, 1]]);
  }
  const cap = (ring: EN[], y: number, col: T.Color) => {
    for (const [a, c, d] of T.ShapeUtils.triangulateShape(ring.map(([x, z]) => new T.Vector2(x, z)), [])) o.tri(at(ring[a], y), at(ring[c], y), at(ring[d], y), col, i);
  };
  const eave = pitched ? offset(r, -0.55) : null;
  if (pitched && eave) {
    const under = trim;
    cap([...eave].reverse(), h - 0.02, under);
    if (r.length === 4) {
      // A plain hip: ridge along the long axis.
      const e = eave, long = len(e[0], e[1]) >= len(e[1], e[2]) ? 0 : 1;
      const a = e[long], c = e[(long + 1) % 4], d = e[(long + 2) % 4], f = e[(long + 3) % 4];
      const half = Math.min(len(c, d), len(f, a)) / 2, L = len(a, c), t = Math.min(0.49, half / L);
      const m1: EN = [(a[0] + f[0]) / 2, (a[1] + f[1]) / 2], m2: EN = [(c[0] + d[0]) / 2, (c[1] + d[1]) / 2];
      const r1: EN = [m1[0] + (m2[0] - m1[0]) * t, m1[1] + (m2[1] - m1[1]) * t], r2: EN = [m2[0] + (m1[0] - m2[0]) * t, m2[1] + (m1[1] - m2[1]) * t];
      const y = h + rise;
      o.quad(at(a, h), at(c, h), at(r2, y), at(r1, y), roof, i); o.tri(at(c, h), at(d, h), at(r2, y), roof, i);
      o.quad(at(d, h), at(f, h), at(r1, y), at(r2, y), roof, i); o.tri(at(f, h), at(a, h), at(r1, y), roof, i);
      return;
    }
    for (let d = 4; d > 0.8; d -= 0.5) {
      const top = offset(eave, d);
      if (!top) continue;
      const y = h + rise * Math.min(1, d / 3);
      for (let k = 0; k < r.length; k++) { const n = (k + 1) % r.length; o.quad(at(eave[k], h), at(eave[n], h), at(top[n], y), at(top[k], y), roof, i); }
      cap(top, y, roof.clone().multiplyScalar(1.04));
      return;
    }
  }
  // Flat roof behind a parapet, the fallback for anything complicated.
  const inn = offset(r, 0.35);
  if (!inn) { cap(r as EN[], h, roof); return; }
  for (let k = 0; k < r.length; k++) {
    const n = (k + 1) % r.length;
    o.quad(at(r[k], h), at(r[n], h), at(inn[n], h), at(inn[k], h), trim, i);
    o.quad(at(inn[k], h), at(inn[n], h), at(inn[n], h - 0.7), at(inn[k], h - 0.7), trim, i);
  }
  cap(inn, h - 0.7, roof);
  const units = Math.min(26, Math.floor(b.area / 170)), metal = new T.Color('#8d9290');
  for (let k = 0, tries = 0; k < units && tries < 200; tries++) {
    const a = r[Math.floor(R() * r.length)], c = r[Math.floor(R() * r.length)], t = R(), x = a[0] + (c[0] - a[0]) * t, y = a[1] + (c[1] - a[1]) * t;
    const s = 1 + R() * 1.3;
    if (![[-s, -s], [s, -s], [s, s], [-s, s]].every(([dx, dy]) => inside(inn, x + dx * 1.4, y + dy * 1.4))) continue;
    k++;
    const q: EN[] = [[x - s, y - s], [x + s, y - s], [x + s, y + s], [x - s, y + s]], top = h - 0.7 + 1.1 + R();
    q.forEach((p, j) => o.quad(at(p, h - 0.7), at(q[(j + 1) % 4], h - 0.7), at(q[(j + 1) % 4], top), at(p, top), metal, i));
    cap(q, top, metal);
  }
}

/** Streets, lawns, drives and contact shade painted once from the mapped geometry. */
function groundTexture(d: District, nav: Nav, size: number): T.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d')!, k = size / (2 * HALF), X = (e: number) => (e + HALF) * k, Y = (n: number) => (HALF - n) * k, R = rng(99);
  g.fillStyle = '#a08c69'; g.fillRect(0, 0, size, size);
  for (let i = 0; i < 5200; i++) {
    const x = R() * size, y = R() * size, r = (4 + R() * 26) * k, q = g.createRadialGradient(x, y, 0, x, y, r);
    const col = ['122,104,70', '172,148,108', '104,98,64', '186,162,120'][Math.floor(R() * 4)];
    q.addColorStop(0, `rgba(${col},.34)`); q.addColorStop(1, `rgba(${col},0)`); g.fillStyle = q; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  /** Every shape goes on one layer that is blurred once; filtering each fill separately takes minutes. */
  const soft = (blur: number, grow: (b: Building) => number, fill: (b: Building) => string) => {
    const layer = document.createElement('canvas'); layer.width = layer.height = size; const q = layer.getContext('2d')!;
    for (const b of d.buildings) { q.fillStyle = fill(b); q.beginPath(); (offset(b.ring, -grow(b)) ?? b.ring).forEach(([e, n], i) => (i ? q.lineTo(X(e), Y(n)) : q.moveTo(X(e), Y(n)))); q.closePath(); q.fill(); }
    g.filter = `blur(${blur * k}px)`; g.drawImage(layer, 0, 0); g.filter = 'none';
  };
  const line = (p: readonly EN[], w: number, col: string, dash: number[] = []) => { g.beginPath(); p.forEach(([e, n], i) => (i ? g.lineTo(X(e), Y(n)) : g.moveTo(X(e), Y(n)))); g.lineWidth = w * k; g.strokeStyle = col; g.setLineDash(dash.map((q) => q * k)); g.stroke(); g.setLineDash([]); };
  g.lineJoin = g.lineCap = 'round';
  // Yards: sunburnt lawns that thin out toward the street.
  soft(3, (b) => (b.area < 500 ? 5 : 12), (b) => (b.area < 500 ? (R() > 0.45 ? 'rgba(120,112,70,.62)' : 'rgba(146,122,82,.6)') : 'rgba(158,146,122,.75)'));
  const named = d.roads.filter((r) => r.width > 5), lanes = d.roads.filter((r) => r.width <= 5);
  // Drives run from each home to the closest point of its street.
  for (const b of d.buildings) {
    if (b.area < 110) continue;
    let best = 34, to: EN | null = null;
    for (const r of named) for (let i = 1; i < r.points.length; i++) {
      const [ax, ay] = r.points[i - 1], [bx, by] = r.points[i], dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy || 1;
      const t = Math.max(0, Math.min(1, ((b.centroid[0] - ax) * dx + (b.centroid[1] - ay) * dy) / l)), q: EN = [ax + t * dx, ay + t * dy], w = len(q, b.centroid);
      if (w < best) { best = w; to = q; }
    }
    if (!to) continue;
    const dx = (to[0] - b.centroid[0]) / best, dy = (to[1] - b.centroid[1]) / best, s = (R() - 0.5) * 7;
    line([[b.centroid[0] - dy * s, b.centroid[1] + dx * s], [to[0] - dy * s, to[1] + dx * s]], 4.6, '#a3977f');
  }
  for (const r of named) line(r.points, r.width + 5, '#a99b80');
  for (const r of named) line(r.points, r.width + 2.4, '#8d8060');
  for (const r of named) line(r.points, r.width + 0.8, '#a89c86');
  // A parking aisle is a drive with a row of bays on each side, so the whole width is paved.
  for (const r of lanes) line(r.points, r.width + 12.5, '#a0947b');
  for (const r of lanes) line(r.points, r.width + 11, '#6b665c');
  for (const r of named) line(r.points, r.width, '#57544e');
  for (const r of lanes) line(r.points, r.width + 0.5, '#66625a');
  // Patches, oil and dust keep the asphalt from reading as a flat vector.
  for (const r of d.roads) for (let i = 1; i < r.points.length; i++) {
    const a = r.points[i - 1], b = r.points[i], l = len(a, b);
    for (let n = 0; n < l / 5; n++) {
      const t = R(), s = (R() - 0.5) * r.width * 0.8, x = a[0] + (b[0] - a[0]) * t - ((b[1] - a[1]) / l) * s, y = a[1] + (b[1] - a[1]) * t + ((b[0] - a[0]) / l) * s;
      g.fillStyle = R() > 0.5 ? 'rgba(62,66,66,.2)' : 'rgba(150,142,120,.14)';
      g.save(); g.translate(X(x), Y(y)); g.rotate(-Math.atan2(b[1] - a[1], b[0] - a[0])); g.fillRect(-R() * 3 * k, -R() * k, (1 + R() * 5) * k, (0.5 + R() * 1.6) * k); g.restore();
    }
  }
  // Nobody has swept: tar seams, long cracks, and sand blown across from the verges.
  for (const r of d.roads) for (let i = 1; i < r.points.length; i++) {
    const a = r.points[i - 1], b = r.points[i], l = len(a, b), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l;
    for (let n = 0; n < l / 9; n++) {
      const t0 = R() * l, s0 = (R() - 0.5) * r.width * 0.8; let x = a[0] + ux * t0 - uy * s0, y = a[1] + uy * t0 + ux * s0, h = R() * 6.28; const p: EN[] = [[x, y]];
      for (let q = 0; q < 6; q++) { h += (R() - 0.5) * 1.5; x += Math.cos(h) * 1.3; y += Math.sin(h) * 1.3; p.push([x, y]); }
      line(p, 0.14 + R() * 0.12, 'rgba(28,25,22,.55)');
    }
    for (let n = 0; n < l / 13; n++) {
      const t = R() * l, s = (R() > 0.5 ? 1 : -1) * r.width * (0.28 + R() * 0.25), x = X(a[0] + ux * t - uy * s), y = Y(a[1] + uy * t + ux * s), w = (3 + R() * 9) * k;
      g.save(); g.translate(x, y); g.rotate(-Math.atan2(uy, ux) + (R() - 0.5) * 0.5); g.scale(1, 0.26); const q = g.createRadialGradient(0, 0, 0, 0, 0, w); q.addColorStop(0, 'rgba(176,150,108,.75)'); q.addColorStop(1, 'rgba(176,150,108,0)'); g.fillStyle = q; g.fillRect(-w, -w, 2 * w, 2 * w); g.restore();
    }
  }
  for (const r of named) if (r.width >= 10) line(r.points, 0.22, 'rgba(196,160,84,.7)', r.width > 10 ? [] : [3, 5]);
  // Parking bays beside the church lot's mapped service lanes.
  g.globalAlpha = 0.5;
  for (const r of lanes) for (let i = 1; i < r.points.length; i++) {
    const a = r.points[i - 1], b = r.points[i], l = len(a, b);
    if (l < 14 || Math.hypot(...a) > 190) continue;
    const ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l;
    for (let q = 5; q < l - 5; q += 2.8) for (const s of [1, -1]) {
      const p: EN = [a[0] + ux * q - uy * s * 3, a[1] + uy * q + ux * s * 3], e: EN = [p[0] - uy * s * 4.4, p[1] + ux * s * 4.4];
      if (nav.free(...p) && nav.free(...e)) line([p, e], 0.13, '#d8d2c2');
    }
  }
  g.globalAlpha = 1;
  // Contact shade.
  soft(1.6, () => 1, () => 'rgba(38,32,28,.6)');
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
}

const NOISE = /* glsl */ `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
`;

export interface City {
  group: T.Group; buildings: T.Mesh; uniforms: { night: { value: number }; time: { value: number } };
  /** Per-building light: 0 dark .. 1 fully home. */
  setLit(i: number, v: number): void; setPaint(i: number, hex: string | null): void; flush(): void;
}

export function buildCity(d: District, nav: Nav, low: boolean): City {
  const group = new T.Group(), uniforms = { night: { value: 0 }, time: { value: 0 } };
  const lit = new Uint8Array(d.buildings.length * 4), tex = new T.DataTexture(lit, d.buildings.length, 1); tex.needsUpdate = true;
  const coat = new Uint8Array(d.buildings.length * 4), coatTex = new T.DataTexture(coat, d.buildings.length, 1); coatTex.needsUpdate = true;

  const ground = new T.Mesh(new T.PlaneGeometry(2 * HALF, 2 * HALF).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map: groundTexture(d, nav, low ? 2048 : 4096), roughness: 1 }));
  glow(ground.material, 'ground', (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vG;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=position.xz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vG;${NOISE}`)
      .replace('#include <map_fragment>', '#include <map_fragment>\nfloat gn=vn(vG*.9)*.5+vn(vG*3.7)*.3+vn(vG*11.)*.2;diffuseColor.rgb*=.80+.36*gn;float drift=smoothstep(.56,.78,vn(vG*.045+3.)*.65+vn(vG*.21)*.35);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.33,.215)*(.85+.3*gn),drift*.6);');
  });
  ground.receiveShadow = true; group.add(ground);

  const buf = new Buf(); d.buildings.forEach((b, i) => addBuilding(buf, b, i));
  const mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 });
  glow(mat, 'building', (s) => {
    Object.assign(s.uniforms, { uLit: { value: tex }, uCoat: { value: coatTex }, uNight: uniforms.night, uCount: { value: d.buildings.length } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aWall;attribute float aId;varying vec4 vWall;flat varying vec2 vF;varying vec3 vP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWall=aWall;vF=vec2(aId,aWall.z);vP=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vWall;flat varying vec2 vF;varying vec3 vP;uniform sampler2D uLit,uCoat;uniform float uNight,uCount;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float litHere=texture2D(uLit,vec2((vF.x+.5)/uCount,.5)).r;float glow=0.;vec4 coat=texture2D(uCoat,vec2((vF.x+.5)/uCount,.5));
float idh=h21(vec2(vF.x*1.7,3.1)),cared=max(litHere,coat.a);
if(vWall.w>.5){
  diffuseColor.rgb=mix(diffuseColor.rgb,coat.rgb,coat.a*.92);
  float grime=smoothstep(1.3,0.,vWall.y),run=vn(vec2(dot(vP.xz,vec2(1.3,1.7)),vP.y*.22));
  diffuseColor.rgb*=(.90+.18*vn(vP.xz*.7+vP.y))*(1.-.38*grime*(1.-.6*cared));
  diffuseColor.rgb*=1.-(.42*smoothstep(.52,.8,run)*(1.-.75*cared));
  float bare=smoothstep(.66,.72,vn(vP.xz*.55+vP.y*.6+vF.x))*(1.-cared);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.29,.23),bare*.75);
  float n=floor(vF.y/3.4);
  if(n>=1.){
    float w=vF.y/n,b=floor(vWall.x/w),x=(vWall.x-(b+.5)*w),storey=floor(vWall.y/3.1),y=vWall.y-storey*3.1;
    float r=h21(vec2(b+mod(vF.x*3.1,97.),floor(mod(vF.y*7.,89.))+storey*13.)),r2=fract(r*53.3);
    bool door=r>.86&&storey<.5;
    float hw=door?.5:.62+.18*fract(r*7.),lo=door?0.:.95,hi=2.15;
    float e=max(abs(x)-hw,max(lo-y,y-hi));
    bool lamp=fract(r*31.7)<litHere*.9;
    if(r>.2&&!door&&r2<.42&&!lamp&&cared<.5){
      float tilt=x*.09*(r2-.2)*8.,py=y+tilt,ep=max(abs(x)-hw-.16,max(lo-.12-py,py-hi-.12));
      if(ep<0.){float pl=fract(py/.31);diffuseColor.rgb=vec3(.40,.29,.185)*(.72+.5*h21(vec2(floor(py/.31),b+vF.x)))*(pl<.1?.3:1.)*(.8+.4*vn(vec2(x*3.,py*22.)));}
    }else if(r>.2&&e<.1){
      if(e>0.)diffuseColor.rgb*=1.12;
      else if(door)diffuseColor.rgb=mix(mix(vec3(.21,.13,.09),vec3(.02),step(.55,r2)*(1.-cared)),vec3(.05,.24,.26),step(.95,r));
      else{diffuseColor.rgb=mix(vec3(.03,.035,.035),vec3(.13,.135,.12),smoothstep(lo,hi,y)*.5);
        float shard=vn(vec2(x*5.+r*40.,y*5.));if(r2>.6&&shard>.55&&cared<.5)diffuseColor.rgb=vec3(.012);
        if(abs(x)<.035)diffuseColor.rgb=vec3(.30);
        else glow=lamp?1.:0.;}
    }
  }
}else if(vWall.w<.2){
  float ribs=.93+.07*sin(vP.y*26.),a=vn(vP.xz*.38+vF.x*2.),c=vn(vP.xz*1.7+vF.x);
  diffuseColor.rgb*=(.78+.36*vn(vP.xz*1.6))*ribs;
  diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.25,.80,.55),smoothstep(.55,.8,a)*.6);
  // Work along the slope of each roof, so torn-off patches follow the rafters and tarps hang square.
  vec3 rn=normalize(cross(dFdx(vP),dFdy(vP)));vec2 ax=length(rn.xz)>.06?normalize(vec2(-rn.z,rn.x)):vec2(1.,0.);
  float u=dot(vP.xz,ax),v=dot(vP.xz,vec2(-ax.y,ax.x));vec2 cell=floor(vec2(u/2.4,v/1.7)+vF.x*.37);
  float gone=step(.72,h21(cell+vF.x))*step(.44,vn(vP.xz*.3+vF.x*3.)),fringe=step(.5,fract(u*1.25));
  float hole=gone*step(.62,idh)*(1.-cared);
  diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.026,.023,.020),vec3(.085,.062,.044),fringe),hole);
  float patchy=step(.80,h21(cell.yx*1.3+vF.x*.7))*step(.3,idh)*step(idh,.62)*(1.-cared);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*.52,patchy*.7);
  vec2 tc=vec2(fract(u/8.5+idh*7.),fract(v/6.4+idh*3.));
  if(idh>.84&&idh<.96&&tc.x<.72&&tc.y<.86){float fold=vn(vec2(u*2.2,v*.5)+vF.x);diffuseColor.rgb=mix(vec3(.05,.13,.215),vec3(.12,.22,.29),fold)*(tc.x<.03||tc.x>.69||tc.y<.04||tc.y>.82?1.35:1.);}
}else diffuseColor.rgb*=.7+.5*vn(vP.xz*2.);`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.60,.22)*glow*(.12+1.55*uNight);');
  });
  const buildings = new T.Mesh(buf.geometry(), mat); buildings.castShadow = buildings.receiveShadow = true; group.add(buildings);
  group.add(...flora(d, nav, low), ...cars(d, nav), ...wreckage(d, nav, low));
  return { group, buildings, uniforms, setLit: (i, v) => { lit[i * 4] = Math.round(v * 255); }, setPaint: (i, hex) => { const c = new T.Color(hex ?? '#000'); coat.set([c.r * 255, c.g * 255, c.b * 255, hex ? 255 : 0], i * 4); }, flush: () => { tex.needsUpdate = true; coatTex.needsUpdate = true; } };
}

const tint = (g: T.BufferGeometry, c: string) => {
  const k = new T.Color(c), q = g.index ? g.toNonIndexed() : g, n = q.getAttribute('position').count;
  q.deleteAttribute('uv'); q.setAttribute('color', new T.Float32BufferAttribute(Array.from({ length: n }, () => [k.r, k.g, k.b]).flat(), 3)); return q;
};
export const parts = (...g: [T.BufferGeometry, string][]) => mergeGeometries(g.map(([q, c]) => tint(q, c)));
export const box = (w: number, h: number, d: number, x = 0, y = 0, z = 0) => new T.BoxGeometry(w, h, d).translate(x, y + h / 2, z);
export const cyl = (r: number, h: number, x = 0, y = 0, z = 0, r2 = r, s = 10) => new T.CylinderGeometry(r2, r, h, s).translate(x, y + h / 2, z);

function flora(d: District, nav: Nav, low: boolean): T.Object3D[] {
  const R = rng(4242), spots: [number, number, number][] = [], open = (x: number, y: number, r: number) => [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].every(([a, b]) => nav.free(x + a, y + b) && !onRoad(nav, x + a, y + b));
  const want = low ? 700 : 1500;
  for (const b of d.buildings) if (b.area > 110 && b.area < 500 && spots.length < want) for (let i = 0; i < 2; i++) {
    const a = R() * 6.28, r = 9 + R() * 8, x = b.centroid[0] + Math.cos(a) * r, y = b.centroid[1] + Math.sin(a) * r;
    if (R() < 0.75 && open(x, y, 2)) spots.push([x, y, 0.7 + R() * 0.75]);
  }
  for (let i = 0; i < 2600 && spots.length < want + 500; i++) { const x = (R() - 0.5) * 1090, y = (R() - 0.5) * 1090; if (open(x, y, 5) && R() < 0.4) spots.push([x, y, 0.3 + R() * 0.5]); }
  const blob = (r: number, x: number, y: number, z: number) => { const g = new T.IcosahedronGeometry(r, 1); const p = g.getAttribute('position'); for (let i = 0; i < p.count; i++) { const k = 0.82 + 0.36 * Math.abs(Math.sin(p.getX(i) * 9.1 + p.getY(i) * 5.7 + p.getZ(i) * 7.3)); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * 0.72, p.getZ(i) * k); } g.computeVertexNormals(); return g.translate(x, y, z); };
  const mesquite = parts([cyl(0.2, 2.6, 0, 0, 0, 0.12, 6).rotateZ(0.12), '#5b4736'], [blob(2, 0.3, 3.7, 0.2), '#6b6a45'], [blob(1.5, -1.5, 3.2, 0.6), '#5f6040'], [blob(1.4, 1.2, 3.1, -1.1), '#77724c'], [blob(1.1, -0.4, 4.6, -0.7), '#807a54']);
  const fronds = Array.from({ length: 9 }, (_, i) => { const g = new T.ConeGeometry(0.42, 3, 3, 1).scale(1, 1, 0.18).translate(0, -1.4, 0).rotateZ(1.05 + (i % 3) * 0.28).rotateY((i * 6.28) / 9).translate(0, 7.4, 0); return [g, i % 2 ? '#7a6b41' : '#6b6a40'] as [T.BufferGeometry, string]; });
  const palm = parts([cyl(0.22, 7.4, 0, 0, 0, 0.15, 6), '#8b7355'], ...fronds);
  const limb = (l: number, r: number, y: number, tilt: number, turn: number) => cyl(r, l, 0, 0, 0, r * 0.35, 5).rotateZ(tilt).rotateY(turn).translate(0, y, 0);
  const dead = parts([limb(2.6, 0.2, 0, 0.1, 0), '#4d4034'], ...Array.from({ length: 9 }, (_, i) => [limb(1.5 + (i % 3) * 0.6, 0.09, 1.4 + (i % 4) * 0.35, 0.65 + (i % 3) * 0.25, i * 2.4), i % 2 ? '#54463a' : '#463a30'] as [T.BufferGeometry, string]));
  const pick = (f: (i: number) => boolean) => spots.filter((_, i) => f(i));
  return ([[mesquite, pick((i) => i % 8 > 0 && i % 5 !== 2 && i % 5 !== 4)], [dead, pick((i) => i % 8 > 0 && (i % 5 === 2 || i % 5 === 4))], [palm, spots.filter((s, i) => i % 8 === 0 && s[2] > 0.6)]] as const).map(([g, at]) => {
    const m = new T.InstancedMesh(g, glow(new T.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true }), 'props'), at.length), o = new T.Object3D(), c = new T.Color();
    at.forEach(([x, y, s], i) => { o.position.set(x, 0, -y); o.rotation.y = R() * 6.28; o.scale.set(s, s * (0.85 + R() * 0.35), s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.setScalar(0.82 + R() * 0.3)); });
    m.castShadow = true; m.receiveShadow = true; return m;
  });
}
const onRoad = (nav: Nav, x: number, y: number) => !!nav.road[Math.floor((y + HALF) / 2) * N + Math.floor((x + HALF) / 2)];

export const carGeometry = () => parts(
  [box(4.3, 0.62, 1.75, 0, 0.35), '#ffffff'], [box(2.3, 0.56, 1.5, -0.15, 0.97), '#24313a'], [box(2, 0.08, 1.46, -0.15, 1.5), '#ffffff'],
  ...[[1.35, 0.82], [1.35, -0.82], [-1.35, 0.82], [-1.35, -0.82]].map(([x, z]) => [new T.CylinderGeometry(0.34, 0.34, 0.24, 10).rotateX(Math.PI / 2).translate(x, 0.34, z), '#1d1f20'] as [T.BufferGeometry, string]),
  [box(0.06, 0.14, 1.4, 2.15, 0.62), '#efe6cf'], [box(0.06, 0.14, 1.4, -2.15, 0.62), '#7d2a22'],
);
/** Cars where 6:17 left them: most in lane, a few stopped partway through a turn. */
function cars(d: District, nav: Nav): T.Object3D[] {
  const R = rng(617), at: [number, number, number][] = [];
  for (const r of d.roads) for (let i = 1; i < r.points.length; i++) {
    const a = r.points[i - 1], b = r.points[i], l = len(a, b), chance = r.width >= 12 ? 0.05 : r.width > 5 ? 0.014 : 0.03;
    for (let q = 6; q < l - 6; q += 7) {
      if (R() > chance) continue;
      const s = R() > 0.5 ? 1 : -1, off = r.width > 5 ? r.width * 0.25 : 5.2, x = a[0] + ((b[0] - a[0]) * q) / l + ((b[1] - a[1]) / l) * s * off, y = a[1] + ((b[1] - a[1]) * q) / l - ((b[0] - a[0]) / l) * s * off;
      if (nav.free(x, y) && Math.hypot(x, y) > 12) at.push([x, y, Math.atan2(b[1] - a[1], b[0] - a[0]) + (s < 0 ? Math.PI : 0) + (r.width <= 5 ? Math.PI / 2 : R() < 0.12 ? (R() - 0.5) * 1.6 : (R() - 0.5) * 0.06)]);
    }
  }
  const m = new T.InstancedMesh(carGeometry(), glow(new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, metalness: 0.1, flatShading: true }), 'props'), at.length), o = new T.Object3D(), c = new T.Color();
  const paint = ['#8d8375', '#6e4a38', '#4b4a48', '#7a4632', '#9a8f7c', '#5b5d4f', '#2a2624', '#80573f', '#55626a'];
  at.forEach(([x, y, a], i) => { const over = R() < 0.05; o.position.set(x, over ? 1.5 : -0.14, -y); o.rotation.set(over ? Math.PI : (R() - 0.5) * 0.07, a, (R() - 0.5) * 0.05); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.set(paint[Math.floor(R() * paint.length)])); });
  m.castShadow = true; m.receiveShadow = true; return [m];
}

/** Power poles with their lines down, dry weeds, and the things people dropped. All of it is set dressing. */
function wreckage(d: District, nav: Nav, low: boolean): T.Object3D[] {
  const R = rng(1997), out: T.Object3D[] = [], o = new T.Object3D(), c = new T.Color(), wires: number[] = [], poles: { x: number; y: number; a: number; tilt: number }[] = [];
  for (const r of d.roads) {
    if (r.width <= 5) continue; let carry = 14, last: { x: number; y: number; a: number; tilt: number } | null = null;
    for (let i = 1; i < r.points.length; i++) {
      const a = r.points[i - 1], b = r.points[i], l = len(a, b), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l;
      for (; carry < l; carry += 42) {
        const off = r.width / 2 + 2.6, x = a[0] + ux * carry - uy * off, y = a[1] + uy * carry + ux * off; if (!nav.free(x, y) || onRoad(nav, x, y)) { last = null; continue; }
        const p = { x, y, a: Math.atan2(uy, ux), tilt: R() < 0.14 ? 0.5 + R() * 0.95 : (R() - 0.5) * 0.12 }; poles.push(p);
        if (last && last.tilt < 0.4 && p.tilt < 0.4 && len([last.x, last.y], [x, y]) < 60) for (const s of [-0.9, 0.9]) { const dead = R() < 0.18; let q: number[] | null = null; for (let k = 0; k <= (dead ? 5 : 8); k++) { const t = k / 8, w = [last.x + (x - last.x) * t - Math.sin(p.a) * s, dead ? 7.4 * (1 - (k / 5) ** 1.6) + 0.05 : 7.5 - 4 * 1.1 * t * (1 - t), -(last.y + (y - last.y) * t + Math.cos(p.a) * s)]; if (q) wires.push(...q, ...w); q = w; } }
        last = p;
      }
      carry -= l;
    }
  }
  const pole = parts([cyl(0.17, 8.2, 0, 0, 0, 0.12, 6), '#4c3d31'], [box(0.14, 0.16, 2.3, 0, 7.4, 0), '#43362b'], [cyl(0.24, 0.75, 0.3, 6.2, 0, 0.24, 7), '#6d6f6c']);
  const place = (g: T.BufferGeometry, n: number, set: (i: number) => void, shade = true) => { const m = new T.InstancedMesh(g, glow(new T.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true, side: T.DoubleSide }), 'props2'), n); for (let i = 0; i < n; i++) { o.rotation.set(0, 0, 0); o.scale.setScalar(1); set(i); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c); } m.castShadow = shade; m.receiveShadow = true; out.push(m); };
  place(pole, poles.length, (i) => { const p = poles[i]; o.position.set(p.x, 0, -p.y); o.rotation.set(0, p.a, 0); o.rotateX(p.tilt); c.setScalar(0.85 + R() * 0.3); });
  const w = new T.LineSegments(new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(wires, 3)), new T.LineBasicMaterial({ color: '#1f1b18', transparent: true, opacity: 0.8 })); out.push(w);
  const blade = (a: number, h: number, t: number) => new T.ConeGeometry(0.09, h, 3, 1).translate(0, h / 2, 0).rotateZ(t).rotateY(a), tuft = parts(...Array.from({ length: 7 }, (_, i) => [blade(i * 0.9, 0.7 + (i % 3) * 0.35, 0.2 + (i % 4) * 0.17), i % 2 ? '#a08a52' : '#8a7746'] as [T.BufferGeometry, string]));
  const spots: [number, number, number][] = [], want = low ? 1800 : 6500;
  for (let i = 0; i < want * 3 && spots.length < want; i++) { const x = (R() - 0.5) * 1096, y = (R() - 0.5) * 1096; if (nav.free(x, y) && (!onRoad(nav, x, y) || R() < 0.1)) { const n = 1 + Math.floor(R() * 4); for (let k = 0; k < n; k++) spots.push([x + (R() - 0.5) * 3, y + (R() - 0.5) * 3, 0.6 + R() * 1.1]); } }
  place(tuft, spots.length, (i) => { const [x, y, s] = spots[i]; o.position.set(x, 0, -y); o.rotation.y = R() * 6.28; o.scale.set(s, s, s); c.setScalar(0.7 + R() * 0.45); }, false);
  const heap = parts(...Array.from({ length: 11 }, (_, i) => [new T.BoxGeometry(0.4 + (i % 4) * 0.35, 0.14 + (i % 3) * 0.16, 0.5 + (i % 5) * 0.22).rotateX(i * 0.7).rotateY(i * 1.3).translate(Math.cos(i * 2.4) * (i / 9), 0.18 + (i % 4) * 0.13, Math.sin(i * 2.4) * (i / 9)), ['#6a5b4a', '#4b423a', '#84745f', '#5b3f31', '#74706a'][i % 5]] as [T.BufferGeometry, string]));
  const junk: [number, number][] = []; for (const b of d.buildings) if (b.area > 110 && R() < 0.4) { const a = R() * 6.28, q = Math.sqrt(b.area) * 0.7 + 2 + R() * 5, x = b.centroid[0] + Math.cos(a) * q, y = b.centroid[1] + Math.sin(a) * q; if (nav.free(x, y)) junk.push([x, y]); }
  place(heap, junk.length, (i) => { o.position.set(junk[i][0], 0, -junk[i][1]); o.rotation.y = R() * 6.28; const s = 0.7 + R() * 1.1; o.scale.set(s, s * (0.6 + R() * 0.6), s); c.setScalar(0.75 + R() * 0.4); });
  return out;
}
