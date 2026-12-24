/** Draws Seven Nights. Reads the state and never changes it. */
import * as T from 'three';
import { type EN, HALF, district } from '../geo/geo';
import type { City } from '../render/City';
import type { Stage } from '../render/Stage';
import { glow, lampPower, lampTex, paintLamps } from '../render/glow';
import { rng } from '../render/rand';
import { MODELS, bird, bus, person, porch, post, towel, truck } from './models';
import { type Kind, M, ROAD, type State, type Thing, churchIndex, dayEnd, isWhite, lamps, nightEnd, rules, spec, strings } from './sim';

const B = district.buildings, NOISE = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.1+7.)*.28+vn(p*4.3+3.)*.14+vn(p*9.+1.)*.08;}`;
const SAMPLE = `uniform sampler2D uW;uniform float uT;
float raw(vec2 x){vec2 u=vec2(x.x,-x.y)/${(2 * HALF).toFixed(1)}+.5;float o=smoothstep(${HALF - 6}.,${HALF + 10}.,max(abs(x.x),abs(x.y)));return max(texture2D(uW,u).r,o);}
float sea(vec2 x){vec2 q=x+7.*(vec2(vn(x*.045+uT*.05),vn(x*.045+31.-uT*.04))-.5)*2.;return raw(q);}`;
export const PAINT = ['#e0457b', '#2f9d94', '#f2b233', '#3f7fc0', '#c5533a', '#7a9a4e', '#8a5fa8', '#f1e8d4'];
const COLORS = ['#e3ded2', '#b8542f', '#3f7f86', '#d6a23c', '#7b8d5a'];

export class View {
  readonly group = new T.Group();
  private white = new Uint8Array(M * M * 4); private tex = new T.DataTexture(this.white, M, M); private shown = new Float32Array(M * M);
  private sea: T.ShaderMaterial; private puffs: T.InstancedMesh; private puffMat: T.ShaderMaterial; private frontAt = -1;
  private kinds = new Map<Kind, T.InstancedMesh>(); private porches: T.InstancedMesh; private trucks: T.InstancedMesh; private folk: T.InstancedMesh; private birds: T.InstancedMesh; private towels: T.InstancedMesh; private posts: T.InstancedMesh; private halo: T.Points; private dust: T.Points; private marks: T.InstancedMesh; private pick: T.InstancedMesh;
  private rings: T.Mesh[] = []; private ghost = new T.Group(); private ghostKind: Kind | null = null; private flag: T.Mesh; private pole: T.Mesh; private red: T.Mesh; private bus: T.InstancedMesh; private busAt = -1;
  private o = new T.Object3D(); private c = new T.Color(); private key = ''; private lampKey = ''; private yaw = new Map<number, number>();
  constructor(private stage: Stage, private city: City, low: boolean) {
    this.tex.magFilter = this.tex.minFilter = T.LinearFilter;
    for (const m of stage.far) m.visible = false; stage.reachOf = 1700; stage.moon = 0.5;
    const xs: number[] = [-5000, -2600, -1500, -1000, -760]; for (let x = -620; x <= 620; x += low ? 10 : 5) xs.push(x); xs.push(760, 1000, 1500, 2600, 5000);
    const n = xs.length, pos = new Float32Array(n * n * 3), idx: number[] = []; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { pos[(j * n + i) * 3] = xs[i]; pos[(j * n + i) * 3 + 2] = xs[j]; if (i < n - 1 && j < n - 1) { const a = j * n + i; idx.push(a, a + n, a + 1, a + 1, a + n, a + n + 1); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setIndex(idx);
    const u = { uW: { value: this.tex }, uT: { value: 0 }, uLum: { value: 1 }, uSky: { value: new T.Color() }, uSun: { value: new T.Vector3(0, 1, 0) }, uSunC: { value: new T.Color() }, uLamp: { value: lampTex }, uLampPower: lampPower, uFar: { value: 1700 }, uHaze: { value: 0 } };
    this.sea = new T.ShaderMaterial({ uniforms: u, transparent: true, side: T.DoubleSide,
      vertexShader: `varying vec3 vP;varying float vW;uniform float uHaze;${NOISE}${SAMPLE}
void main(){vec3 p=position;float w=sea(p.xz);float a=(raw(p.xz+vec2(38.,0))+raw(p.xz-vec2(38.,0))+raw(p.xz+vec2(0,38.))+raw(p.xz-vec2(0,38.)))*.25;
float b=fbm(p.xz*.028+vec2(uT*.03,-uT*.02));float s=smoothstep(.04,.85,w);p.y=-1.+s*(7.+26.*a*a)*(.62+.75*b)+s*3.*vn(p.xz*.13-uT*.12);p.y=mix(p.y,p.y*.55,uHaze);
vP=p;vW=w;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader: `varying vec3 vP;varying float vW;uniform float uLum,uLampPower,uFar,uHaze;uniform vec3 uSky,uSun,uSunC;uniform sampler2D uLamp;${NOISE}${SAMPLE}
void main(){if(vW<.03)discard;vec3 n=normalize(cross(dFdx(vP),dFdy(vP)));if(n.y<0.)n=-n;
n=normalize(n+.55*(vec3(fbm(vP.xz*.11+uT*.03),.5,fbm(vP.zx*.11-uT*.025))-.5));
float d=max(0.,dot(n,uSun))*.7+.3,f=fbm(vP.xz*.05+vec2(vP.y*.03-uT*.05,uT*.04)),g=fbm(vP.xz*.017-uT*.012);
vec3 c=mix(vec3(.60,.62,.70),vec3(.985,.972,.94),smoothstep(.22,1.05,d*.62+f*.42+g*.30));c*=mix(vec3(1.),uSunC,.35*d);
c=mix(vec3(.36,.37,.50),c,smoothstep(-2.,11.,vP.y+f*5.));c*=uLum;
vec2 lu=vec2(vP.x,-vP.z)/${(2 * HALF).toFixed(1)}+.5;float lp=0.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?1.:-1.,(i==0||i==2)?1.:-1.)*.012;lp+=texture2D(uLamp,lu+o).r*.25;}
c+=vec3(1.,.55,.2)*lp*uLampPower*1.15;
float far=length(vP-cameraPosition);c=mix(c,uSky,smoothstep(uFar*.45,uFar*2.2,far)*.92);
// Before the white came, the edge of the mapped ground is only evening haze.
float rim=smoothstep(-150.,60.,max(abs(vP.x),abs(vP.z))-545.);c=mix(c,uSky,uHaze*.94);
gl_FragColor=vec4(c,mix(smoothstep(.03,.42,vW),rim,uHaze));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
    const sea = new T.Mesh(g, this.sea); sea.frustumCulled = false; sea.renderOrder = 3; this.group.add(sea);
    this.puffMat = new T.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false,
      vertexShader: `varying vec2 q;varying float k;varying vec3 vP;uniform float uT;void main(){q=position.xy;vec3 c=(instanceMatrix*vec4(0.,0.,0.,1.)).xyz;float s=length(instanceMatrix[0].xyz);k=fract(c.x*.37+c.z*.71);
c.x+=sin(uT*.13+k*40.)*3.;c.z+=cos(uT*.11+k*30.)*3.;c.y+=sin(uT*.2+k*20.)*1.2;vP=c;vec4 v=viewMatrix*vec4(c,1.);v.xy+=position.xy*s*(1.+.12*sin(uT*.3+k*9.));gl_Position=projectionMatrix*v;}`,
      fragmentShader: `varying vec2 q;varying float k;varying vec3 vP;uniform float uLum,uT,uLampPower;uniform vec3 uSunC;uniform sampler2D uLamp;${NOISE}
void main(){float r=length(q)*2.;float a=smoothstep(1.,.1,r+.5*(fbm(q*3.+k*20.+uT*.03)-.5));vec3 c=mix(vec3(.66,.68,.76),vec3(.98,.97,.94),smoothstep(-.6,.45,q.y+.25*fbm(q*4.+k*9.)))*mix(vec3(1.),uSunC,.25)*uLum;
c+=vec3(1.,.55,.2)*texture2D(uLamp,vec2(vP.x,-vP.z)/${(2 * HALF).toFixed(1)}+.5).r*uLampPower*.8;gl_FragColor=vec4(c,a*.42);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
    this.puffs = new T.InstancedMesh(new T.PlaneGeometry(1, 1), this.puffMat, low ? 520 : 1500); this.puffs.count = 0; this.puffs.frustumCulled = false; this.puffs.renderOrder = 5; this.group.add(this.puffs);

    const inst = (geo: T.BufferGeometry, max: number, mat?: T.Material) => { const m = new T.InstancedMesh(geo, mat ?? glow(new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, flatShading: true, side: T.DoubleSide }), 'made'), max); m.count = 0; m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; this.group.add(m); return m; };
    for (const k of Object.keys(MODELS) as Exclude<Kind, 'home'>[]) this.kinds.set(k, inst(MODELS[k](), k === 'lamp' ? 400 : 120));
    this.porches = inst(porch(), 300); this.trucks = inst(truck(), 8); this.folk = inst(person(), 90); this.posts = inst(post(), ROAD.length); this.bus = inst(bus(), 1);
    this.birds = inst(bird(), 70, new T.MeshBasicMaterial({ color: '#14110f', side: T.DoubleSide })); this.birds.castShadow = false;
    const cloth = new T.MeshStandardMaterial({ color: '#ff7a1c', side: T.DoubleSide, roughness: 0.9, emissive: '#ff6a10', emissiveIntensity: 0.35 });
    cloth.onBeforeCompile = (s) => { s.uniforms.uT = u.uT; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat fl=(1.45-position.y)/2.9;transformed.z+=sin(position.x*2.2+uT*3.4+position.y*1.3)*.28*fl;'); }; cloth.customProgramCacheKey = () => 'cloth';
    this.towels = inst(towel(), 24, cloth);
    const dot = document.createElement('canvas'); dot.width = dot.height = 64; const q = dot.getContext('2d')!, gr = q.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.12, 'rgba(255,240,210,.75)'); gr.addColorStop(0.4, 'rgba(255,200,130,.16)'); gr.addColorStop(1, 'rgba(255,180,100,0)'); q.fillStyle = gr; q.fillRect(0, 0, 64, 64);
    const map = new T.CanvasTexture(dot), points = (max: number, size: number, color: string, add = true) => { const p = new T.Points(new T.BufferGeometry().setAttribute('position', new T.BufferAttribute(new Float32Array(max * 3), 3)), new T.PointsMaterial({ map, size, color, transparent: true, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending })); p.frustumCulled = false; p.renderOrder = 6; this.group.add(p); return p; };
    this.halo = points(1700, 17, '#ffb45e'); this.dust = points(low ? 160 : 420, 0.9, '#ffe2b4'); (this.dust.material as T.PointsMaterial).opacity = 0.5;
    const flat = (color: string, opacity: number) => new T.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false, side: T.DoubleSide });
    this.marks = inst(new T.RingGeometry(3.1, 4.1, 28).rotateX(-Math.PI / 2), 60, flat('#fff3d8', 0.95)); this.pick = inst(new T.ConeGeometry(1.5, 2.6, 4).rotateX(Math.PI), 8, new T.MeshBasicMaterial({ color: '#ff8a2a' })); this.marks.castShadow = this.pick.castShadow = false; this.marks.renderOrder = 4;
    this.pole = new T.Mesh(new T.CylinderGeometry(0.12, 0.12, 13, 6).translate(0, 6.5, 0), new T.MeshStandardMaterial({ color: '#d9d4c6' })); this.flag = new T.Mesh(new T.PlaneGeometry(4.4, 2.5, 10, 1).translate(2.2, 11.6, 0), cloth.clone()); (this.flag.material as T.MeshStandardMaterial).color.set('#e0457b'); (this.flag.material as T.MeshStandardMaterial).emissive.set('#e0457b'); this.pole.add(this.flag); this.pole.visible = false; this.group.add(this.pole);
    this.red = new T.Mesh(new T.SphereGeometry(0.3, 8, 6), new T.MeshBasicMaterial({ color: new T.Color('#ff3a2a').multiplyScalar(2) })); this.red.visible = false; this.group.add(this.red);
    this.bell = new T.Mesh(new T.RingGeometry(0.88, 1, 96).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color('#ffcf7a').multiplyScalar(1.6), transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide, blending: T.AdditiveBlending })); this.bell.position.y = 6; this.bell.visible = false; this.bell.renderOrder = 7; this.group.add(this.bell);
    const wire = (color: string, order: number, over: boolean) => { const m = new T.LineSegments(new T.BufferGeometry(), new T.LineBasicMaterial({ color, transparent: over, depthTest: !over })); m.frustumCulled = false; m.visible = false; m.renderOrder = order; this.group.add(m); return m; }; this.wires = wire('#2b221c', 2, false); this.tieLine = wire('#ffcf87', 8, true);
    this.ghost.visible = false; this.group.add(this.ghost); stage.scene.add(this.group);
  }
  dispose() { this.stage.scene.remove(this.group); }
  private put(m: T.InstancedMesh, i: number, x: number, y: number, n: number, yaw = 0, s = 1, color?: string | number) { this.o.position.set(x, y, -n); this.o.rotation.set(0, yaw, 0); this.o.scale.setScalar(s); this.o.updateMatrix(); m.setMatrixAt(i, this.o.matrix); if (color !== undefined) { typeof color === 'number' ? this.c.setScalar(color) : this.c.set(color); m.setColorAt(i, this.c); } }
  private done(m: T.InstancedMesh, n: number) { m.count = n; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }
  /** Rings show reach while building: thin for what stands, bright for what is in hand. */
  ring(i: number, at: EN | null, r: number, color: string, opacity: number) {
    let m = this.rings[i]; if (!m) { m = new T.Mesh(new T.RingGeometry(0.985, 1, 96).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide })); m.add(new T.Mesh(new T.CircleGeometry(1, 64).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, depthTest: false }))); m.renderOrder = 7; m.children[0].renderOrder = 7; this.rings[i] = m; this.group.add(m); }
    m.visible = !!at; if (!at) return; m.position.set(at[0], 0.6, -at[1]); m.scale.setScalar(r); const a = m.material as T.MeshBasicMaterial, b = (m.children[0] as T.Mesh).material as T.MeshBasicMaterial; a.color.set(color); a.opacity = opacity; b.color.set(color); b.opacity = opacity * 0.13;
  }
  hold(kind: Kind | null, at: EN | null, ok: boolean) {
    if (kind !== this.ghostKind) { this.ghost.clear(); this.ghostKind = kind; if (kind && kind !== 'home') this.ghost.add(new T.Mesh(MODELS[kind](), new T.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.8 }))); }
    this.ghost.visible = !!kind && !!at; if (at) this.ghost.position.set(at[0], 0.1, -at[1]); for (const m of this.ghost.children) ((m as T.Mesh).material as T.MeshBasicMaterial).color.set(ok ? '#ffffff' : '#ff5a44');
  }
  /** alpha: how far we are into the next step. hint: buildings worth pointing at. */
  update(s: State, alpha: number, dt: number, time: number, was: { id: number; pos: EN }[], building: boolean, hint: number[], calm: boolean, sunDir: T.Vector3) {
    const u = this.sea.uniforms, rate = 1 - Math.exp(-dt * (this.rate ?? (s.phase === 'night' ? 7 : 1.5))); let moved = false;
    for (let i = 0; i < this.shown.length; i++) { const t = s.white[i] / 100, d = t - this.shown[i]; if (Math.abs(d) > 0.004) { this.shown[i] += d * rate; moved = true; } else this.shown[i] = t; const v = Math.round(this.shown[i] * 255); if (this.white[i * 4] !== v) { this.white[i * 4] = v; moved = true; } }
    if (moved) this.tex.needsUpdate = true;
    u.uT.value = calm ? 0 : time; u.uLum.value = 1.02 - 0.72 * this.stage.night; u.uSky.value.copy(this.stage.scene.background as T.Color); u.uSunC.value.copy(this.stage.sun.color); u.uSun.value.copy(sunDir); u.uFar.value = 1700;
    if ((moved && time - this.frontAt > 0.25) || this.frontAt < 0) { this.frontAt = time; this.front(); }

    if (s.phase !== 'won' && !this.filming && this.beam) this.park(); this.string(s);
    const night = s.phase === 'night', dusk = s.phase === 'day' ? Math.max(0, Math.min(1, (s.minute - dayEnd(s) + 45) / 45)) : 1; lampPower.value = Math.max(this.stage.night, dusk * 0.9);
    const ls = lamps(s, !night), key = ls.map((l) => `${l.id}:${l.r | 0}`).join() + (this.beam ? Math.round(this.busAt * 400) : '');
    if (key !== this.lampKey) { this.lampKey = key; const pools = ls.map((l) => ({ at: l.at, r: l.r, k: l.id === 0 ? 1 : 0.62 + 0.38 * (l.hp / l.max) })); if (this.beam) pools.push({ at: this.beam, r: 34, k: 1.3 }); paintLamps(pools); }
    const lit = new Set(ls.map((l) => l.id)), things = `${s.things.map((t) => t.id).join()}|${s.towels.map((t) => t.b).join()}|${[...lit].join()}|${s.phase}|${s.day}|${Object.entries(s.paint).join()}|${s.mine?.b}`;
    if (things !== this.key) { this.key = things; this.things(s, lit); }
    const hp = this.halo.geometry.getAttribute('position') as T.BufferAttribute; let h = 0; const spark = (x: number, y: number, n: number) => { if (h < 1700) hp.setXYZ(h++, x, y, -n); };
    if (lampPower.value > 0.15) for (const t of s.things) { if (!lit.has(t.id)) continue; const weak = night && t.hp < maxed(t) * 0.35 && !calm && Math.sin(time * 23 + t.id) > 0.1; if (weak) continue; if (t.kind === 'lamp') { const a = this.turn(t); spark(t.at[0] + Math.cos(a) * 2.85, 11.3, t.at[1] + Math.sin(a) * 2.85); } if (t.kind === 'tower') for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) spark(t.at[0] + x * 1.9, 20.6, t.at[1] + y * 1.9); if (t.kind === 'home') { const p = this.front3(t.b); spark(p[0], 4.6, p[1]); } }
    if (lampPower.value > 0.15) for (const [x, y] of [[-14, -12], [0, -14], [14, -12], [22, 0]]) spark(x, 5, y);
    if (lampPower.value > 0.15) for (const [x, y, z, a, b] of this.bulbs) if (lit.has(a) && lit.has(b)) spark(x, y, -z);
    if (s.call && (calm || Math.sin(time * 9) > -0.2)) spark(s.call.at[0] + 1, 3.4, s.call.at[1]);
    this.halo.geometry.setDrawRange(0, h); hp.needsUpdate = true; (this.halo.material as T.PointsMaterial).opacity = lampPower.value;

    // Trucks, and the people working beside them.
    let f = 0; s.crews.forEach((c, i) => {
      const w = was.find((q) => q.id === c.id)?.pos ?? c.pos, x = w[0] + (c.pos[0] - w[0]) * alpha, y = w[1] + (c.pos[1] - w[1]) * alpha, dx = c.pos[0] - w[0], dy = c.pos[1] - w[1]; let a = this.yaw.get(c.id) ?? i;
      if (Math.hypot(dx, dy) > 0.2) { const t = Math.atan2(dy, dx); a += Math.atan2(Math.sin(t - a), Math.cos(t - a)) * Math.min(1, dt * 14); this.yaw.set(c.id, a); }
      const idle = c.job === null, px = idle ? -20 + i * 6.5 : x, py = idle ? -27 : y, k = idle && night ? 0 : 1; this.put(this.trucks, i, px, 0.05, py, idle ? 1.35 : a, 1.35 * k, COLORS[i % 5]);
      if (lampPower.value > 0.15 && !idle) spark(px + Math.cos(a) * 3.6, 1.4, py + Math.sin(a) * 3.6);
      const j = s.jobs.find((q) => q.id === c.job); if (j && !c.path.length) for (let q = 0; q < 3 && f < 90; q++) { const g = q * 2.1 + c.id + Math.sin(time * 0.9 + q) * 0.35; this.put(this.folk, f++, j.at[0] + Math.cos(g) * 3, calm ? 0 : Math.abs(Math.sin(time * 5 + q * 2)) * 0.12, j.at[1] + Math.sin(g) * 3, -g + 1.6, 1.25, COLORS[(q + i) % 5]); }
    }); this.done(this.trucks, s.crews.length);
    const idle = Math.min(16, Math.max(3, Math.round(s.people / 4))); for (let i = 0; i < idle && f < 90; i++) { const a = i * 2.4; this.put(this.folk, f++, -9 + (i % 6) * 3.4 + Math.sin(i * 7) * 0.9, 0, -18 - Math.floor(i / 6) * 2.4 - Math.cos(i * 5) * 0.8, a + (calm ? 0 : Math.sin(time * 0.3 + i) * 0.5), 1.25, COLORS[i % 5]); }
    if (s.call) for (let q = 0; q < s.call.n && f < 90; q++) this.put(this.folk, f++, s.call.at[0] + q * 1.9, 0, s.call.at[1] + (q % 2), q, 1.5, COLORS[(q + 1) % 5]);
    this.done(this.folk, f);
    s.jobs.slice(0, 60).forEach((j, i) => { const on = s.crews.some((c) => c.job === j.id && !c.path.length), at = j.b >= 0 ? B[j.b].centroid : j.at, y = j.b >= 0 ? B[j.b].height + 1.2 : 0.5; this.put(this.marks, i, at[0], y, at[1], 0, (on && !calm ? 1.1 + 0.14 * Math.sin(time * 6) : 1) * 1.15, on ? '#ff9a35' : '#f7efdc'); }); this.done(this.marks, Math.min(60, s.jobs.length));
    const tips = [...s.towels.map((t) => t.b), ...hint].slice(0, 8); tips.forEach((b, i) => this.put(this.pick, i, B[b].centroid[0], B[b].height + 7 + (calm ? 0 : Math.sin(time * 2.4 + i) * 0.8), B[b].centroid[1], time * (calm ? 0 : 0.9), 1.15, i < s.towels.length ? '#ff8a2a' : '#fff1d2')); this.done(this.pick, s.phase === 'day' ? tips.length : 0);
    this.flock(s, time, calm); this.motes(time, calm);
    let r = 0; if (building) for (const l of lamps(s, true).slice(0, 70)) this.ring(1 + r++, l.at, l.full, '#ffcf87', 0.42); for (let i = r + 1; i < this.rings.length; i++) this.rings[i].visible = false;
    if (this.red.visible) (this.red.material as T.MeshBasicMaterial).color.set('#ff3a2a').multiplyScalar(Math.sin(time * 3) > 0 || calm ? 2 : 0.2);
  }
  private turn(t: Thing) { return Math.atan2(-t.at[1], -t.at[0]) + Math.PI; }
  private frontCache = new Map<number, [number, number, number]>();
  /** Just outside the wall that faces the closest street, with the direction that wall faces. */
  front3(b: number): [number, number, number] {
    const old = this.frontCache.get(b); if (old) return old;
    const c = B[b].centroid, ring = B[b].ring; let best = Infinity, to: EN = [0, 0]; for (const w of district.roads) for (const x of w.points) { const d = Math.hypot(x[0] - c[0], x[1] - c[1]); if (d < best) { best = d; to = x; } }
    const ux = (to[0] - c[0]) / (best || 1), uy = (to[1] - c[1]) / (best || 1); let far = 0, a = Math.atan2(uy, ux);
    for (let i = 0; i < ring.length; i++) { const p = ring[i], q = ring[(i + 1) % ring.length], ex = q[0] - p[0], ey = q[1] - p[1], den = ux * ey - uy * ex; if (Math.abs(den) < 1e-6) continue; const px = p[0] - c[0], py = p[1] - c[1], t = (px * ey - py * ex) / den, k = (px * uy - py * ux) / den; if (t > far && k >= 0 && k <= 1) { far = t; a = Math.atan2(-ex, ey); if (Math.cos(a) * ux + Math.sin(a) * uy < 0) a += Math.PI; } }
    const p: [number, number, number] = [c[0] + ux * far + Math.cos(a) * 1.3, c[1] + uy * far + Math.sin(a) * 1.3, a]; this.frontCache.set(b, p); return p;
  }
  /** Drives the bus down International, from the top of the map (0) to the church (1). Returns where it is. */
  arrive(t: number, north = false): EN {
    this.busAt = t; const n = ROAD.length - 1, f = Math.max(0, Math.min(n - 0.001, (1 - t) * n)), i = Math.floor(f), k = f - i, at = (q: number): EN => ROAD[Math.max(0, Math.min(n, q))], a = at(i), b = at(i + 1), p: EN = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k], lo = at(i - 1), hi = at(i + 2), yaw = Math.atan2(lo[1] - hi[1], lo[0] - hi[0]) + (north ? Math.PI : 0);
    this.put(this.bus, 0, p[0], 0.05, p[1], yaw, 1.7, 1); this.done(this.bus, 1); this.beam = [p[0] + Math.cos(yaw) * 26, p[1] + Math.sin(yaw) * 26]; return p;
  }
  private beam: EN | null = null;
  /** Scenes set how fast the white follows its data, and may keep the bus on the road. */
  rate: number | null = null; filming = false;
  haze(k: number) { this.sea.uniforms.uHaze.value = k; }
  park() { this.beam = null; this.busAt = -1; this.done(this.bus, 0); }
  /** Puts the white straight where the state says it is, with no easing. */
  settle(s: State) { for (let i = 0; i < this.shown.length; i++) this.shown[i] = s.white[i] / 100; this.white.fill(0); this.frontAt = -1; }
  private bell: T.Mesh; private wires: T.LineSegments; private tieLine: T.LineSegments; private bulbs: [number, number, number, number, number][] = []; private wireKey = '';
  /** A ring runs out from the church, from 0 to 1. */
  toll(k: number) { this.bell.visible = k > 0 && k < 1; if (this.bell.visible) { this.bell.scale.setScalar(20 + 520 * (1 - (1 - k) ** 2)); (this.bell.material as T.MeshBasicMaterial).opacity = 0.6 * (1 - k); } }
  private sag(a: EN, ha: number, b: EN, hb: number, out: number[], bulbs: ((x: number, y: number, z: number) => void) | null) { const n = 10, l = Math.hypot(b[0] - a[0], b[1] - a[1]), dip = Math.min(3.4, l * 0.045); let px = a[0], py = ha, pz = -a[1]; for (let i = 1; i <= n; i++) { const t = i / n, x = a[0] + (b[0] - a[0]) * t, y = ha + (hb - ha) * t - dip * 4 * t * (1 - t), z = -(a[1] + (b[1] - a[1]) * t); out.push(px, py, pz, x, y, z); if (bulbs && i < n && i % 2) bulbs(x, y - 0.35, z); px = x; py = y; pz = z; } }
  /** Shows what a light in hand would be strung to. */
  tie(at: EN | null, h: number, to: { at: EN; h: number }[]) { this.tieLine.visible = !!at && to.length > 0; if (!at || !to.length) return; const p: number[] = []; for (const q of to) this.sag(at, h, q.at, q.h, p, null); this.tieLine.geometry.dispose(); this.tieLine.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(p, 3)); }
  private string(s: State) {
    const ls = lamps(s, true), key = ls.map((l) => `${l.id}:${l.full | 0}`).join(); if (key === this.wireKey) return; this.wireKey = key; const p: number[] = []; this.bulbs = [];
    if (s.mode === 'story') for (const [i, j] of strings(ls)) this.sag(ls[i].at, hang(s, ls[i].id), ls[j].at, hang(s, ls[j].id), p, (x, y, z) => this.bulbs.push([x, y, z, ls[i].id, ls[j].id]));
    this.wires.geometry.dispose(); this.wires.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(p, 3)); this.wires.visible = p.length > 0;
  }
  private things(s: State, lit: Set<number>) {
    const n = new Map<Kind, number>(); let home = 0; this.red.visible = false;
    for (let i = 0; i < B.length; i++) { this.city.setLit(i, 0); this.city.setPaint(i, s.paint[i] ?? null); }
    // People moving in is the biggest change a street can get, so it shows: patched roof, fresh paint, lit windows.
    for (const t of s.things) if (t.kind === 'home' && !s.paint[t.b]) this.city.setPaint(t.b, PAINT[(t.b * 7) % PAINT.length]); this.city.setLit(churchIndex, 1);
    for (const t of s.things) {
      if (t.kind === 'home') { if (lit.has(t.id) || s.phase !== 'night') this.city.setLit(t.b, 1); const p = this.front3(t.b); this.put(this.porches, home++, p[0], 0, p[1], p[2] + Math.PI / 2, 1.3, 1); continue; }
      const i = n.get(t.kind) ?? 0, m = this.kinds.get(t.kind)!; this.put(m, i, t.at[0], 0, t.at[1], t.kind === 'lamp' ? this.turn(t) : 0.2 * Math.sin(t.id), SCALE[t.kind] ?? 1.35, 1); n.set(t.kind, i + 1);
      if (t.kind === 'mast') { this.red.visible = true; this.red.position.set(t.at[0], 34.4, -t.at[1]); }
    }
    this.city.flush(); for (const [k, m] of this.kinds) this.done(m, n.get(k) ?? 0); this.done(this.porches, home);
    s.towels.forEach((t, i) => { const p = this.front3(t.b); this.put(this.towels, i, p[0] - Math.cos(p[2]) * 0.9, B[t.b].height * 0.55 + 0.9, p[1] - Math.sin(p[2]) * 0.9, p[2] + Math.PI / 2, 1.5); }); this.done(this.towels, s.towels.length);
    let p = 0; if (s.mode === 'story' && s.day >= 5) for (let i = 4; i < ROAD.length; i += 6) { const a = ROAD[i - 1], b = ROAD[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; this.put(this.posts, p++, b[0] + ((b[1] - a[1]) / l) * 8, 0, b[1] - ((b[0] - a[0]) / l) * 8, Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.PI / 2, 2, 1); } this.done(this.posts, p);
    this.pole.visible = !!s.mine; if (s.mine) { const b = B[s.mine.b]; this.pole.position.set(b.centroid[0], b.height * 0.7, -b.centroid[1]); this.pole.scale.set(1, isWhite(s, b.centroid) ? 2.9 : 1, 1); this.flag.scale.set(1, isWhite(s, b.centroid) ? 0.35 : 1, 1); this.flag.position.y = isWhite(s, b.centroid) ? 7.4 : 0; }
  }
  /** Soft billows along the edge hide the seam between solid white and clear air. */
  private front() {
    const at: number[] = [], R = rng(5), W = (i: number, j: number) => (i < 0 || j < 0 || i >= M || j >= M ? 1 : this.shown[j * M + i]);
    for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) if (W(i, j) > 0.4 && Math.min(W(i - 1, j), W(i + 1, j), W(i, j - 1), W(i, j + 1)) < 0.4) at.push(j * M + i);
    const max = this.puffs.instanceMatrix.count, step = Math.max(1, (at.length * 3) / max); let n = 0;
    for (let k = 0; k < at.length * 3 && n < max; k += step) { const c = at[Math.floor(k / 3)], x = (c % M) * rules.cell - HALF + 5 + (R() - 0.5) * 12, y = Math.floor(c / M) * rules.cell - HALF + 5 + (R() - 0.5) * 12, size = 13 + R() * 17, i = c % M, j = Math.floor(c / M);
      // Every other billow sits back on the crest, where the solid surface would otherwise end in a line.
      if (n % 2) { const gx = W(i + 1, j) - W(i - 1, j), gy = W(i, j + 1) - W(i, j - 1), l = Math.hypot(gx, gy) || 1, back = 8 + R() * 26; this.put(this.puffs, n++, x + (gx / l) * back, 9 + back * 0.55 + R() * 5, y + (gy / l) * back, 0, size * 1.45); } else this.put(this.puffs, n++, x, size * 0.26 + R() * 3, y, 0, size); }
    this.done(this.puffs, n);
  }
  private flock(s: State, time: number, calm: boolean) {
    const d = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] }[s.side], show = s.mode === 'story' && s.phase === 'day', left = dayEnd(s) - s.minute, home = Math.max(0, Math.min(1, 1 - (left - 40) / 150)); let edge = 80; while (edge < 520 && !isWhite(s, [d[0] * edge, d[1] * edge])) edge += 10;
    const t = calm ? 3 : time; for (let i = 0; i < 70; i++) { const k = edge * 0.82 * (1 - home * 1.6) + 26 * Math.sin(i * 1.9), a = t * (0.5 + (i % 7) * 0.05) + i * 0.9, r = 16 + (i % 9) * 4, x = d[0] * k + d[1] * 24 * Math.sin(i) + Math.cos(a) * r, y = d[1] * k + d[0] * 24 * Math.sin(i) + Math.sin(a) * r, up = 30 + (i % 8) * 3.2 + Math.sin(a * 2) * 3; this.o.position.set(x, up, -y); this.o.rotation.set(0, a + Math.PI / 2 + 1.57, 0.4); const flap = calm ? 1 : 0.35 + 0.65 * Math.abs(Math.sin(t * 9 + i)); this.o.scale.set(1.5, 1.5 * flap, 1.5); this.o.updateMatrix(); this.birds.setMatrixAt(i, this.o.matrix); } this.done(this.birds, show ? 70 : 0);
  }
  private motes(time: number, calm: boolean) { const p = this.dust.geometry.getAttribute('position') as T.BufferAttribute, t = this.stage.rig.target; if (calm && p.version > 1) return; for (let i = 0; i < p.count; i++) { const a = i * 12.9898, x = ((Math.sin(a) * 43758.5) % 1) * 130 + ((time * (2 + (i % 5))) % 260), z = ((Math.sin(a * 1.7) * 23421.6) % 1) * 130; p.setXYZ(i, t.x + ((x + 260) % 260) - 130, 2 + ((i * 7) % 40) + Math.sin(time * 0.5 + i) * 2, t.z + z); } p.needsUpdate = true; (this.dust.material as T.PointsMaterial).opacity = 0.42 * (1 - this.stage.night); }
}
const SCALE: Partial<Record<Kind, number>> = { lamp: 1.9, tower: 1.6, garden: 1.3, solar: 1.3, tank: 1.6, kitchen: 1.6, mast: 1.9, kiosk: 1.6 };
/** Where a string of lights ties on, in metres up. */
export const height = (k: Kind) => (k === 'tower' ? 13 : k === 'home' ? 4.6 : 11);
const hang = (s: State, id: number) => { const t = s.things.find((q) => q.id === id); return t ? height(t.kind) : 9; };
const maxed = (t: Thing) => spec(t.kind).hp;
/** Clock minute for the sky: nights run faster than days so dawn arrives with the last light. Mornings open bright enough to read the map. */
const MORNING = 490;
export const skyMinute = (s: State, alpha: number): number => {
  const e = dayEnd(s), m = s.minute + alpha;
  if (s.phase === 'day') return Math.min(1222, MORNING + ((m - rules.dayStart) / (e - rules.dayStart)) * (1222 - MORNING));
  if (s.phase === 'night') return (1222 + ((m - e) / (nightEnd(s) - e)) * 625) % 1440;
  return s.phase === 'lost' ? 60 : s.phase === 'won' ? 330 : 440;
};
