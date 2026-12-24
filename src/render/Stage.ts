import * as T from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { type EN, HALF, HORIZON_M } from '../geo/geo';

export type Quality = 'high' | 'medium' | 'low';
const clamp = T.MathUtils.clamp, lerp = T.MathUtils.lerp;

/** Low-distortion planning camera: 32 degrees tall, looking down at a street. */
export class CameraRig {
  readonly camera = new T.PerspectiveCamera(32, 1, 1, 9000);
  readonly target = new T.Vector3(0, 0, 10);
  yaw = 0; pitch = 0.92; dist = 150;
  private want = { x: 0, z: 10, yaw: 0, pitch: 0.92, dist: 150 };
  private ease = 9;
  constructor() { this.apply(); }
  fly(p: EN | null, dist = this.want.dist, slow = false, yaw = this.want.yaw, pitch = this.want.pitch) { if (p) { this.want.x = p[0]; this.want.z = -p[1]; } Object.assign(this.want, { dist: clamp(dist, 34, 1500), yaw, pitch }); this.ease = slow ? 0.7 : 5; }
  snap() { Object.assign(this, { yaw: this.want.yaw, pitch: this.want.pitch, dist: this.want.dist }); this.target.set(this.want.x, 0, this.want.z); this.apply(); }
  pan(dx: number, dz: number) { this.want.x = clamp(this.want.x + dx, -HALF, HALF); this.want.z = clamp(this.want.z + dz, -HALF, HALF); this.ease = 16; }
  rotate(dy: number, dp: number) { this.want.yaw += dy; this.want.pitch = clamp(this.want.pitch + dp, 0.24, 1.42); this.ease = 14; }
  zoom(f: number, at?: T.Vector3 | null) {
    const d = clamp(this.want.dist * f, 34, 1500), k = 1 - d / this.want.dist;
    if (at) { this.want.x = clamp(this.want.x + (at.x - this.want.x) * k, -HALF, HALF); this.want.z = clamp(this.want.z + (at.z - this.want.z) * k, -HALF, HALF); }
    this.want.dist = d; this.ease = 11;
  }
  update(dt: number) {
    const k = 1 - Math.exp(-dt * this.ease);
    this.target.x = lerp(this.target.x, this.want.x, k); this.target.z = lerp(this.target.z, this.want.z, k);
    this.yaw = lerp(this.yaw, this.want.yaw, k); this.pitch = lerp(this.pitch, this.want.pitch, k); this.dist = lerp(this.dist, this.want.dist, k);
    this.apply();
  }
  private apply() {
    const c = Math.cos(this.pitch) * this.dist;
    this.camera.position.set(this.target.x + Math.sin(this.yaw) * c, Math.sin(this.pitch) * this.dist, this.target.z + Math.cos(this.yaw) * c);
    this.camera.lookAt(this.target);
  }
}

// minute, sky, sun colour, sun strength, ambient strength
const KEYS: [number, string, string, number, number][] = [
  [0, '#121a26', '#8098c4', 0.62, 0.62], [330, '#161f2c', '#8098c4', 0.6, 0.62], [395, '#b58a68', '#ffa268', 1.7, 0.85], [480, '#cdb48c', '#ffd6a0', 2.7, 0.95],
  [720, '#d6c6a2', '#fff0d0', 3.3, 1.05], [1020, '#d4b988', '#ffd9a2', 3.1, 0.95], [1130, '#cf9f6c', '#ffbd7c', 3.0, 0.95], [1200, '#b5704c', '#ff9558', 2.3, 0.85], [1245, '#54424e', '#b98a92', 0.95, 0.8], [1290, '#18212f', '#8098c4', 0.6, 0.65], [1440, '#121a26', '#8098c4', 0.62, 0.62],
];

export class Stage {
  readonly scene = new T.Scene();
  readonly rig = new CameraRig();
  readonly renderer: T.WebGLRenderer;
  readonly sun = new T.DirectionalLight('#fff', 3);
  private hemi = new T.HemisphereLight('#fff', '#a08c70', 1);
  private composer: EffectComposer | null = null;
  private bloom: UnrealBloomPass | null = null;
  private edge: T.ShaderMaterial; private plain: T.ShaderMaterial;
  night = 0; /** Below 1, nights lose moonlight, so only lamps show the way. */ moon = 1; readonly far: T.Object3D[] = []; reachOf = 3600;
  constructor(host: HTMLElement, public quality: Quality) {
    this.renderer = new T.WebGLRenderer({ antialias: quality !== 'high', powerPreference: 'high-performance' });
    this.renderer.toneMapping = T.ACESFilmicToneMapping; this.renderer.shadowMap.type = T.PCFShadowMap;
    this.renderer.shadowMap.enabled = quality !== 'low';
    host.prepend(this.renderer.domElement);
    this.scene.background = new T.Color(); this.scene.fog = new T.Fog('#fff', 700, 3600);
    const s = quality === 'high' ? 4096 : 2048; this.sun.castShadow = true; this.sun.shadow.mapSize.set(s, s); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.5;
    this.scene.add(this.sun, this.sun.target, this.hemi);

    // Beyond the mapped square the map honestly says so: bare ground and survey ticks, no invented streets.
    this.plain = new T.ShaderMaterial({
      uniforms: { sky: { value: new T.Color() }, lum: { value: 1 } },
      vertexShader: 'varying vec2 p;void main(){p=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `varying vec2 p;uniform vec3 sky;uniform float lum;
float g(float s,float w){vec2 q=abs(fract(p/s+.5)-.5)*s;float f=fwidth(p.x)+fwidth(p.y);return (1.-smoothstep(w,w+f,min(q.x,q.y)))*smoothstep(.5,.1,f/s);}
void main(){vec2 a=abs(p)-${HALF.toFixed(1)};float d=max(a.x,a.y);if(d<0.)discard;
vec3 c=mix(vec3(.36,.31,.235),vec3(.29,.27,.225),smoothstep(0.,260.,d))*lum;c+=.05*lum*g(100.,.35);
float dash=step(.5,fract((a.x>a.y?p.y:p.x)/16.));c=mix(c,vec3(.95,.62,.2)*lum,dash*(1.-smoothstep(1.2,2.,abs(d-3.)))*.75);
c=mix(c,sky,smoothstep(350.,2900.,length(p)));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
    const plain = new T.Mesh(new T.CircleGeometry(HORIZON_M + 40, 96).rotateX(-Math.PI / 2), this.plain); plain.position.y = -0.05; this.scene.add(plain); this.far.push(plain);
    this.edge = new T.ShaderMaterial({
      side: T.BackSide, transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, sky: { value: new T.Color() }, lum: { value: 1 } },
      vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `varying vec3 p;uniform float t,lum;uniform vec3 sky;void main(){float a=atan(p.z,p.x);float w=sin(a*90.+t*.12)*sin(a*37.-t*.07);
vec3 c=mix(vec3(.957,.949,.914),vec3(.32,.33,.47),smoothstep(60.,0.,p.y+w*9.)*.65)*mix(.5,1.,lum);
float top=smoothstep(900.,240.,p.y+w*26.);gl_FragColor=vec4(mix(sky,c,.35+.65*top),top);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
    const edge = new T.Mesh(new T.CylinderGeometry(HORIZON_M, HORIZON_M, 1000, 128, 1, true).translate(0, 500, 0), this.edge); edge.renderOrder = -1; this.scene.add(edge); this.far.push(edge);
    if (quality === 'high') {
      const rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 });
      this.composer = new EffectComposer(this.renderer, rt);
      this.composer.addPass(new RenderPass(this.scene, this.rig.camera));
      this.bloom = new UnrealBloomPass(new T.Vector2(4, 4), 0.3, 0.55, 1); this.composer.addPass(this.bloom);
      this.composer.addPass(new OutputPass());
    }
    this.resize(); addEventListener('resize', () => this.resize());
  }
  resize() {
    const w = innerWidth, h = innerHeight, px = Math.min(devicePixelRatio, this.quality === 'high' ? 2 : this.quality === 'medium' ? 1.5 : 1);
    this.rig.camera.aspect = w / h; this.rig.camera.updateProjectionMatrix();
    this.renderer.setPixelRatio(px); this.renderer.setSize(w, h);
    this.composer?.setPixelRatio(px); this.composer?.setSize(w, h);
  }
  /** minute is a fractional minute of the day. heat hardens the light a little. */
  light(minute: number, heat: number, time: number) {
    let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1][0] <= minute) i++;
    const a = KEYS[i], b = KEYS[i + 1], t = clamp((minute - a[0]) / (b[0] - a[0]), 0, 1);
    const sky = new T.Color(a[1]).lerp(new T.Color(b[1]), t), col = new T.Color(a[2]).lerp(new T.Color(b[2]), t);
    const day = minute > 385 && minute < 1250;
    this.night = 1 - clamp(Math.min((minute - 370) / 60, (1260 - minute) / 75), 0, 1);
    const p = day ? (minute - 385) / 865 : 0.32, az = lerp(-1.75, 1.75, p), el = day ? 0.2 + 0.95 * Math.sin(Math.PI * p) : 0.95;
    this.sun.color.copy(col); const dim = lerp(1, this.moon, this.night); this.sun.intensity = lerp(a[3], b[3], t) * (1 + heat * 0.15) * dim;
    const c = this.rig, r = clamp(c.dist * 0.95, 80, 620), dir = new T.Vector3(-Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el) * 0.75 + 0.25).normalize();
    // Snap the shadow frame to its own texels so edges do not crawl while panning.
    const q = (2 * r) / this.sun.shadow.mapSize.x * 8, tx = Math.round(c.target.x / q) * q, tz = Math.round(c.target.z / q) * q;
    this.sun.target.position.set(tx, 0, tz); this.sun.position.set(tx, 0, tz).addScaledVector(dir, 900);
    const sc = this.sun.shadow.camera; if (Math.abs(sc.right - r) > r * 0.04) { sc.left = sc.bottom = -r; sc.right = sc.top = r; sc.near = 100; sc.far = 1900; sc.updateProjectionMatrix(); }
    this.hemi.color.copy(sky).lerp(new T.Color('#bcd0ff'), 0.45); this.hemi.groundColor.set('#8a7458').lerp(new T.Color('#2a3350'), this.night); this.hemi.intensity = lerp(a[4], b[4], t) * 1.25 * dim;
    (this.scene.background as T.Color).copy(sky); const fog = this.scene.fog as T.Fog; fog.color.copy(sky); fog.near = Math.min(500, this.reachOf * 0.25) + c.dist * 0.7; fog.far = this.reachOf + c.dist;
    const lum = lerp(1, 0.2, this.night);
    this.plain.uniforms.sky.value.copy(sky); this.plain.uniforms.lum.value = lum; this.edge.uniforms.sky.value.copy(sky); this.edge.uniforms.lum.value = lum; this.edge.uniforms.t.value = time;
    if (this.bloom) this.bloom.strength = 0.12 + 0.4 * this.night;
    this.renderer.toneMappingExposure = lerp(1.0, 1.25, this.night);
  }
  render() { if (this.composer) this.composer.render(); else this.renderer.render(this.scene, this.rig.camera); }
  private ray = new T.Raycaster();
  castFrom(x: number, y: number) { this.ray.setFromCamera(new T.Vector2((2 * x) / innerWidth - 1, 1 - (2 * y) / innerHeight), this.rig.camera); return this.ray; }
  ground(x: number, y: number): T.Vector3 | null { return this.castFrom(x, y).ray.intersectPlane(new T.Plane(new T.Vector3(0, 1, 0), 0), new T.Vector3()); }
  project(p: EN, y: number): { x: number; y: number; off: boolean } {
    const v = new T.Vector3(p[0], y, -p[1]).project(this.rig.camera);
    return { x: ((v.x + 1) / 2) * innerWidth, y: ((1 - v.y) / 2) * innerHeight, off: v.z > 1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.1 };
  }
}
