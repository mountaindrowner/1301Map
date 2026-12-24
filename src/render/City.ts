import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { type Building, type District, type EN, HALF, inside, siteByBuilding } from '../geo/geo';
import { N, type Nav } from '../geo/nav';
import { rng } from './rand';

const PLASTER = ['#d9c7ab', '#cdb796', '#e2d5bf', '#c9ab8a', '#d6c4b2', '#bfa98c', '#dccaa4', '#c8b9a6'];
const ROOF = ['#7d7468', '#8f7f6d', '#6f665e', '#9a6a52', '#86796c', '#a5674e', '#786d63'];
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
  g.fillStyle = '#ab9f7c'; g.fillRect(0, 0, size, size);
  for (let i = 0; i < 5200; i++) {
    const x = R() * size, y = R() * size, r = (4 + R() * 26) * k, q = g.createRadialGradient(x, y, 0, x, y, r);
    const col = ['130,122,82', '176,158,120', '112,118,80', '188,170,132'][Math.floor(R() * 4)];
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
  soft(3, (b) => (b.area < 500 ? 5 : 12), (b) => (b.area < 500 ? (R() > 0.45 ? 'rgba(108,124,80,.7)' : 'rgba(140,128,88,.6)') : 'rgba(176,167,146,.75)'));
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
    line([[b.centroid[0] - dy * s, b.centroid[1] + dx * s], [to[0] - dy * s, to[1] + dx * s]], 4.6, '#b3aa99');
  }
  for (const r of named) line(r.points, r.width + 5, '#bdb3a0');
  for (const r of named) line(r.points, r.width + 2.4, '#97906f');
  for (const r of named) line(r.points, r.width + 0.8, '#c2baa9');
  for (const r of lanes) line(r.points, r.width + 7, 'rgba(98,100,96,.8)');
  for (const r of named) line(r.points, r.width, '#5f6463');
  for (const r of lanes) line(r.points, r.width + 0.5, '#676a66');
  // Patches, oil and dust keep the asphalt from reading as a flat vector.
  for (const r of d.roads) for (let i = 1; i < r.points.length; i++) {
    const a = r.points[i - 1], b = r.points[i], l = len(a, b);
    for (let n = 0; n < l / 5; n++) {
      const t = R(), s = (R() - 0.5) * r.width * 0.8, x = a[0] + (b[0] - a[0]) * t - ((b[1] - a[1]) / l) * s, y = a[1] + (b[1] - a[1]) * t + ((b[0] - a[0]) / l) * s;
      g.fillStyle = R() > 0.5 ? 'rgba(62,66,66,.2)' : 'rgba(150,142,120,.14)';
      g.save(); g.translate(X(x), Y(y)); g.rotate(-Math.atan2(b[1] - a[1], b[0] - a[0])); g.fillRect(-R() * 3 * k, -R() * k, (1 + R() * 5) * k, (0.5 + R() * 1.6) * k); g.restore();
    }
  }
  for (const r of named) if (r.width >= 10) line(r.points, 0.22, '#d3b35d', r.width > 10 ? [] : [3, 5]);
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
  setLit(i: number, v: number): void; flush(): void;
}

export function buildCity(d: District, nav: Nav, low: boolean): City {
  const group = new T.Group(), uniforms = { night: { value: 0 }, time: { value: 0 } };
  const lit = new Uint8Array(d.buildings.length * 4), tex = new T.DataTexture(lit, d.buildings.length, 1); tex.needsUpdate = true;

  const ground = new T.Mesh(new T.PlaneGeometry(2 * HALF, 2 * HALF).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map: groundTexture(d, nav, low ? 2048 : 4096), roughness: 1 }));
  ground.material.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vG;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=position.xz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vG;${NOISE}`)
      .replace('#include <map_fragment>', '#include <map_fragment>\nfloat gn=vn(vG*.9)*.5+vn(vG*3.7)*.3+vn(vG*11.)*.2;diffuseColor.rgb*=.86+.28*gn;');
  };
  ground.receiveShadow = true; group.add(ground);

  const buf = new Buf(); d.buildings.forEach((b, i) => addBuilding(buf, b, i));
  const mat = new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 });
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uLit: { value: tex }, uNight: uniforms.night, uCount: { value: d.buildings.length } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aWall;attribute float aId;varying vec4 vWall;flat varying vec2 vF;varying vec3 vP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWall=aWall;vF=vec2(aId,aWall.z);vP=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vWall;flat varying vec2 vF;varying vec3 vP;uniform sampler2D uLit;uniform float uNight,uCount;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
float litHere=texture2D(uLit,vec2((vF.x+.5)/uCount,.5)).r;float glow=0.;
if(vWall.w>.5){
  float grime=smoothstep(1.1,0.,vWall.y);
  diffuseColor.rgb*=(.93+.12*vn(vP.xz*.7+vP.y))*(1.-.24*grime);
  float n=floor(vF.y/3.4);
  if(n>=1.){
    float w=vF.y/n,b=floor(vWall.x/w),x=(vWall.x-(b+.5)*w),storey=floor(vWall.y/3.1),y=vWall.y-storey*3.1;
    float r=h21(vec2(b+mod(vF.x*3.1,97.),floor(mod(vF.y*7.,89.))+storey*13.));
    bool door=r>.86&&storey<.5;
    float hw=door?.5:.62+.18*fract(r*7.),lo=door?0.:.95,hi=2.15;
    float e=max(abs(x)-hw,max(lo-y,y-hi));
    if(r>.2&&e<.1){
      if(e>0.)diffuseColor.rgb*=1.14;
      else if(door)diffuseColor.rgb=mix(vec3(.24,.15,.1),vec3(.1,.22,.24),step(.95,r));
      else{diffuseColor.rgb=mix(vec3(.05,.075,.085),vec3(.16,.17,.16),smoothstep(lo,hi,y)*.5);
        if(abs(x)<.035)diffuseColor.rgb=vec3(.42);
        else glow=step(fract(r*31.7),litHere*.85);}
    }
  }
}else{diffuseColor.rgb*=.9+.2*vn(vP.xz*1.6);if(vWall.w<.5)diffuseColor.rgb*=.95+.05*sin(vP.y*26.);}`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.60,.22)*glow*(.10+1.25*uNight);');
  };
  const buildings = new T.Mesh(buf.geometry(), mat); buildings.castShadow = buildings.receiveShadow = true; group.add(buildings);
  group.add(...flora(d, nav, low), ...cars(d, nav));
  return { group, buildings, uniforms, setLit: (i, v) => { lit[i * 4] = Math.round(v * 255); }, flush: () => { tex.needsUpdate = true; } };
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
  const mesquite = parts([cyl(0.2, 2.6, 0, 0, 0, 0.12, 6).rotateZ(0.12), '#5b4736'], [blob(2, 0.3, 3.7, 0.2), '#707955'], [blob(1.5, -1.5, 3.2, 0.6), '#667049'], [blob(1.4, 1.2, 3.1, -1.1), '#7b8460'], [blob(1.1, -0.4, 4.6, -0.7), '#838b66']);
  const fronds = Array.from({ length: 9 }, (_, i) => { const g = new T.ConeGeometry(0.42, 3, 3, 1).scale(1, 1, 0.18).translate(0, -1.4, 0).rotateZ(1.05 + (i % 3) * 0.28).rotateY((i * 6.28) / 9).translate(0, 7.4, 0); return [g, i % 2 ? '#6d7a4c' : '#7c8656'] as [T.BufferGeometry, string]; });
  const palm = parts([cyl(0.22, 7.4, 0, 0, 0, 0.15, 6), '#8b7355'], ...fronds);
  return ([[mesquite, spots.filter((_, i) => i % 8)], [palm, spots.filter((s, i) => i % 8 === 0 && s[2] > 0.6)]] as const).map(([g, at]) => {
    const m = new T.InstancedMesh(g, new T.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true }), at.length), o = new T.Object3D(), c = new T.Color();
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
  const m = new T.InstancedMesh(carGeometry(), new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.15 }), at.length), o = new T.Object3D(), c = new T.Color();
  const paint = ['#c9c4b8', '#8e9596', '#4d5a63', '#8a4a3c', '#d8d2c4', '#5d6b5c', '#b39a6b', '#3b4147'];
  at.forEach(([x, y, a], i) => { o.position.set(x, 0.02, -y); o.rotation.y = a; o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.set(paint[Math.floor(R() * paint.length)])); });
  m.castShadow = true; m.receiveShadow = true; return [m];
}
