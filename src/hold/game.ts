import './hold.css';
import { type EN, district } from '../geo/geo';
import { Nav } from '../geo/nav';
import { type City, buildCity } from '../render/City';
import { type Quality, Stage } from '../render/Stage';
import { packSave, readSave } from './save';
import { ICON, cardArt } from './art';
import { type Card, type Command, type Kind, type Level, type Mode, type Note, M, STREETS, type State, burns, clear, command, cost, create, crewCount, dayEnd, eats, finds, forecast, has, homes, isWhite, lamps, lostB, made, nightEnd, refuse, roadLit, rules, size, spec, step, street, streetOf, waiting, churchIndex } from './sim';
import { Sound } from './sound';
import { PAINT, View, skyMinute } from './view';
import words from './words.json';
import * as T from 'three';

const B = district.buildings, KINDS: Kind[] = ['lamp', 'home', 'tower', 'solar', 'garden', 'tank', 'kitchen', 'mast', 'kiosk'];
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const say = (s: string, v: Record<string, string | number> = {}) => s.replace(/\{(\w+)\}/g, (_, k) => esc(String(v[k] ?? '')));
interface Prefs { quality: Quality; sound: boolean; calm: boolean; text: number }
const store = { get: (k: string) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k: string, v: string) => { try { localStorage.setItem(k, v); return true; } catch { return false; } }, del: (k: string) => { try { localStorage.removeItem(k); } catch { /* nothing kept */ } } };
const SAVE = 'tml-nights', DAWN = 'tml-nights-dawn';
/** Brings `to` in line with `from` without replacing nodes that stay. A button swapped out between press and release would swallow the click. */
function morph(to: Node, from: Node) {
  const a = [...to.childNodes], b = [...from.childNodes];
  b.forEach((n, i) => {
    const o = a[i]; if (!o) { to.appendChild(n); return; } if (o.nodeName !== n.nodeName) { to.replaceChild(n, o); return; }
    if (!(o instanceof Element) || !(n instanceof Element)) { if (o.nodeValue !== n.nodeValue) o.nodeValue = n.nodeValue; return; }
    if (o.nodeName === 'INPUT' && (o as HTMLInputElement).placeholder === (n as HTMLInputElement).placeholder) return;
    for (const { name } of [...o.attributes]) if (!n.hasAttribute(name)) o.removeAttribute(name); for (const { name, value } of [...n.attributes]) if (o.getAttribute(name) !== value) o.setAttribute(name, value); morph(o, n);
  });
  for (const o of a.slice(b.length)) to.removeChild(o);
}

type Modal = null | 'intro' | 'streets' | 'menu' | 'mine' | 'over';
export class Nights {
  readonly nav = new Nav(district); stage!: Stage; city!: City; view!: View; state: State; started = false; speed = 1; tool: Kind | null = null; sel: { b?: number; id?: number } | null = null; modal: Modal = null;
  prefs: Prefs; sound = new Sound(); level: Level = 'normal';
  private root: HTMLElement; private shown = new Map<string, string>(); private acc = 0; private last = performance.now(); private time = 0; private was: { id: number; pos: EN }[] = []; private uiAt = 0; private savedAt = 0; private hover: { x: number; y: number } | null = null; private touch = false; private finger = matchMedia('(pointer:coarse)').matches;
  private radio: { lines: string[][]; until: number; key: string } | null = null; private heard = 0; private floats: { el: HTMLElement; at: EN; until: number }[] = []; private signs: { el: HTMLElement; a: EN; b: EN }[] = []; private bars: HTMLElement[] = []; private ahead: { key: string; on: boolean } = { key: '', on: false }; private aheadMesh: T.Mesh | null = null; private frames = 0;

  constructor(private host: HTMLElement) {
    const small = Math.min(innerWidth, innerHeight) < 600 || matchMedia('(pointer:coarse)').matches; let p: Partial<Prefs> = {}; try { p = JSON.parse(store.get('tml-prefs') ?? '{}'); } catch { /* first run */ }
    this.prefs = { quality: small ? 'low' : 'high', sound: true, calm: matchMedia('(prefers-reduced-motion: reduce)').matches, text: 1, ...p }; this.sound.on = this.prefs.sound; this.state = create(this.nav);
    this.root = document.createElement('div'); this.root.id = 'hold'; document.body.append(this.root);
    this.root.innerHTML = `<div class="vig"></div><div id="h-names"></div><div id="h-bars"></div><div id="h-floats"></div><div class="sign hide" id="h-sign"></div><div class="mid p hide" id="h-mid"></div><div class="stock p hide" id="h-stock" aria-label="Supplies"></div><div class="corner hide" id="h-corner"></div><div class="left"><div class="goal p hide" id="h-goal"></div><div class="radio p hide" id="h-radio" role="status"></div></div><div class="info p hide" id="h-info"></div><div class="foot"><div class="tip p hide" id="h-tip"></div><div class="p hide" id="h-tray"></div></div><div class="cur p hide" id="h-cur"></div><div class="modal hide" id="h-modal" role="dialog" aria-modal="true"></div><div class="title hide" id="h-title"></div>`;
    this.scene(); this.names(); this.input();
    this.stage.rig.fly([10, -30], 250, false, -0.5, 0.36); this.stage.rig.snap(); this.draw(); requestAnimationFrame(() => this.frame());
  }
  private el(id: string) { return document.getElementById(id)!; }
  private scene() {
    const rig = this.stage?.rig; if (this.stage) { this.view.dispose(); this.stage.renderer.dispose(); this.stage.renderer.domElement.remove(); }
    this.stage = new Stage(this.host, this.prefs.quality); this.city = buildCity(district, this.nav, this.prefs.quality === 'low'); this.stage.scene.add(this.city.group); this.view = new View(this.stage, this.city, this.prefs.quality === 'low'); this.aheadMesh = null; this.ahead.key = '';
    if (rig) { this.stage.rig.fly([rig.target.x, -rig.target.z], rig.dist, false, rig.yaw, rig.pitch); this.stage.rig.snap(); } this.pointer(this.stage.renderer.domElement);
  }

  // ---- play ----
  begin(s: State, fresh = false) { this.state = s; this.started = true; this.speed = 1; this.tool = null; this.sel = null; this.radio = null; this.heard = s.day * 2 + (s.minute > 1097 ? 1 : 0); this.was = []; this.modal = fresh && s.mode === 'story' ? 'intro' : null; this.sound.start(); // A tall phone puts its panels over the top half, so the opening view sets the first houses below them.
    const tall = innerWidth < innerHeight, first = tall && s.mode === 'story' && s.day === 1 ? this.near().map((b) => B[b].centroid) : []; this.stage.rig.fly(first.length ? [first.reduce((a, p) => a + p[0], 0) / first.length * 0.7, first.reduce((a, p) => a + p[1], 0) / first.length + 92] : [0, -20], tall ? 480 : 400, !this.prefs.calm, 0, 0.9); if (!fresh) this.morning(false); this.draw(); }
  do(c: Command): boolean {
    const no = command(this.state, this.nav, c); if (no) { this.toast((words.why as Record<string, string>)[no] ?? no); this.sound.play('no'); return false; }
    this.sound.play(c.k === 'feed' ? 'feed' : c.k === 'card' ? 'card' : 'tap'); if (c.k === 'card') { this.sel = null; this.save(true); this.morning(true); } return true;
  }
  private tick() {
    const s = this.state, phase = s.phase, notes: Note[] = []; this.was = s.crews.map((c) => ({ id: c.id, pos: c.pos })); step(s, this.nav, notes);
    for (const n of notes) this.note(n);
    if (s.mode === 'story' && s.phase === 'day' && s.minute >= 1097 && this.heard < s.day * 2 + 1) { this.heard = s.day * 2 + 1; this.speak(words.radio[Math.min(7, s.day - 1)], 'radio'); }
    if (s.phase !== phase) {
      if (s.phase === 'night') { this.tool = null; this.sel = null; this.sound.play('dusk'); if (s.mode === 'story') this.stage.rig.fly([0, 0], Math.min(this.stage.rig.dist, 520), !this.prefs.calm); }
      if (s.phase === 'dawn') { this.sound.play('dawn'); this.save(); } if (s.phase === 'won') { this.sound.play('won'); this.coming = this.prefs.calm ? 0.999 : 0; this.sel = null; this.tool = null; store.del(SAVE); } if (s.phase === 'lost') { this.sound.play('lost'); this.modal = 'over'; store.del(SAVE); }
      if (s.phase === 'day' && s.mode === 'free') this.save();
    }
    if (s.event) this.sound.play('radio');
  }
  private coming = -1;
  /** The last scene plays out on the map before any words. A click skips to them. */
  private arrival(dt: number) {
    if (this.state.phase !== 'won' || this.coming < 0) return; this.coming = Math.min(1, this.coming + dt / 15); const t = this.coming, e = t < 0.8 ? t * 1.09 : 0.872 + 0.128 * (1 - (1 - (t - 0.8) * 5) ** 2), at = this.view.arrive(e);
    this.stage.rig.fly([at[0] - 10, at[1] - 24 - 26 * t], 215 - 60 * t, true, -0.35 + 0.5 * t, 0.62); if (t >= 1) { this.coming = -1; this.modal = 'over'; }
  }
  private morning(play: boolean) { const s = this.state; if (s.mode !== 'story') return; this.speak([words.morning[Math.min(7, s.day - 1)]], play ? 'tap' : 'tap'); }
  private speak(lines: string[][], sound: 'radio' | 'tap') { this.radio = { lines, until: this.time + 9 + lines.length * 4.5, key: `${this.state.day}${sound}` }; this.sound.play(sound); }
  private note(n: Note) {
    const t = n.text, some = (['rations', 'scrap', 'power'] as const).filter((k) => t[k]).map((k) => `+${t[k]} ${k}`).join('  ');
    if (n.k === 'found') { this.float(n.at, some || 'Nothing left'); this.sound.play('found'); } if (n.k === 'saved') { this.float(n.at, `${t.people} people found`, true); this.sound.play('saved'); } if (n.k === 'built') this.sound.play('built'); if (n.k === 'out') { this.float(n.at, 'Light out'); this.sound.play('out'); }
    if (n.k === 'back') this.float(n.at, `${t.people} walked back out`, true); if (n.k === 'keepsake') this.speak([[`KEPT, ${n.b === undefined ? '' : streetOf[n.b].toUpperCase()}`, words.keepsakes[t.n]]], 'tap');
  }
  private float(at: EN, text: string, big = false) { const e = document.createElement('div'); e.className = `fl${big ? ' big' : ''}`; e.innerHTML = `<span>${esc(text)}</span>`; this.el('h-floats').append(e); this.floats.push({ el: e, at, until: this.time + 2.8 }); }
  private tipText = ''; private tipUntil = 0; private toast(t: string) { this.tipText = t; this.tipUntil = this.time + 3; this.draw(); }
  save(dawn = false) { if (!this.started || this.state.phase === 'lost' || this.state.phase === 'won') return; const t = packSave(this.state); store.set(SAVE, t); if (dawn) store.set(DAWN, t); this.savedAt = this.time; }

  // ---- loop ----
  private frame() {
    requestAnimationFrame(() => this.frame()); const now = performance.now(), dt = Math.min(0.1, (now - this.last) / 1000); this.last = now; this.time += dt; this.frames++;
    const s = this.state, busy = this.modal !== null || !!s.event || s.phase === 'dawn' || s.phase === 'won' || s.phase === 'lost';
    if (this.started && !busy && this.speed) { this.acc += dt * 5 * this.speed; let n = 0; while (this.acc >= 1 && n++ < 8) { this.acc -= 1; this.tick(); if (s.event || s.phase === 'dawn') { this.acc = 0; break; } } if (n >= 8) this.acc = 0; }
    const a = Math.min(1, this.acc), calm = this.prefs.calm, minute = this.started ? skyMinute(s, a) : 1172; this.keys(dt); if (!this.started && !calm) this.stage.rig.rotate(dt * 0.012, 0); this.arrival(dt); this.stage.rig.update(dt);
    this.stage.light(minute, 0, calm ? 0 : this.time); this.city.uniforms.night.value = Math.max(this.stage.night, Math.min(1, Math.max(0, (minute - 1150) / 70)) * (minute > 1000 ? 1 : 0)); this.city.uniforms.time.value = this.time;
    const at = this.tool && this.tool !== 'home' ? this.spot() : null; if (this.tool && this.tool !== 'home') { const ok = !!at && !refuse(s, this.nav, { k: 'build', kind: this.tool, at }); this.view.hold(this.tool, at, ok); this.view.ring(0, spec(this.tool).r ? at : null, spec(this.tool).r * (has(s, 'estrella') ? 1.15 : 1), ok ? '#ffb35c' : '#ff5a44', 0.95); } else { this.view.hold(null, null, true); this.view.ring(0, null, 1, '#fff', 0); }
    const dir = this.stage.sun.position.clone().sub(this.stage.sun.target.position).normalize(), hint = this.started && s.mode === 'story' && s.day === 1 && s.tally.searched + s.jobs.length < 2 ? this.near() : [];
    this.view.update(s, a, dt, this.time, this.was, !!this.tool, hint, calm, dir); this.preview(); this.stage.render(); this.follow();
    if (this.time - this.uiAt > 0.12) { this.uiAt = this.time; this.draw(); let d = 0; if (s.phase === 'night') { const l = lamps(s); d = 1 - Math.min(...l.map((q) => q.hp / q.max)); } this.sound.mood(s.phase === 'night', d); }
    if (this.started && this.time - this.savedAt > 25 && s.phase === 'day') this.save();
  }
  private nearList: { key: number; b: number[] } = { key: -1, b: [] };
  private near() { const s = this.state, k = s.searched.length * 100 + s.jobs.length; if (k !== this.nearList.key) this.nearList = { key: k, b: B.map((_, i) => i).filter((i) => size(i) === 'house' && Math.hypot(...B[i].centroid) < 150 && !refuse(s, this.nav, { k: 'search', b: i })).sort((x, y) => Math.hypot(...B[x].centroid) - Math.hypot(...B[y].centroid)).slice(0, 3) }; return this.nearList.b; }
  /** With a radio mast up, a red line shows where the white will stand by morning. */
  private preview() {
    const s = this.state, on = this.started && s.mode === 'story' && s.phase === 'day' && s.things.some((t) => t.kind === 'mast'), key = on ? `${s.day}|${s.things.map((t) => `${t.id}${t.on}`).join()}|${s.cards.length}` : ''; if (key === this.ahead.key) return; this.ahead.key = key;
    if (!this.aheadMesh) { this.aheadMesh = new T.Mesh(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: '#ff4a32', transparent: true, opacity: 0.9, depthTest: false, side: T.DoubleSide })); this.aheadMesh.renderOrder = 8; this.aheadMesh.frustumCulled = false; this.view.group.add(this.aheadMesh); }
    this.aheadMesh.visible = on; if (!on) return; const w = forecast(s), p: number[] = []; for (let j = 1; j < M - 1; j++) for (let i = 1; i < M - 1; i++) { const c = j * M + i; if (w[c] < 60) for (const [n, x, y] of [[c - 1, -5, 0], [c + 1, 5, 0], [c - M, 0, -5], [c + M, 0, 5]]) if (w[n] >= 60) { const cx = i * 10 - 545 + x, cz = -(j * 10 - 545 + y), u = x ? 1.3 : 6.3, v = x ? 6.3 : 1.3; p.push(cx - u, 1, cz - v, cx + u, 1, cz - v, cx + u, 1, cz + v, cx - u, 1, cz - v, cx + u, 1, cz + v, cx - u, 1, cz + v); } }
    this.aheadMesh.geometry.dispose(); this.aheadMesh.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(p, 3));
  }

  // ---- input ----
  private held = new Set<string>();
  private keys(dt: number) { const k = this.held, r = this.stage.rig, v = r.dist * dt * 0.75, x = +(k.has('d') || k.has('arrowright')) - +(k.has('a') || k.has('arrowleft')), y = +(k.has('s') || k.has('arrowdown')) - +(k.has('w') || k.has('arrowup')); if (k.has('q')) r.rotate(-dt * 1.5, 0); if (k.has('e')) r.rotate(dt * 1.5, 0); if (x || y) r.pan((x * Math.cos(r.yaw) + y * Math.sin(r.yaw)) * v, (y * Math.cos(r.yaw) - x * Math.sin(r.yaw)) * v); }
  private input() {
    this.root.addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-a]'); if (b && !b.disabled) this.act(b.dataset.a!, b.dataset.v ?? ''); });
    addEventListener('keydown', (e) => { if ((e.target as HTMLElement).tagName === 'INPUT' || e.ctrlKey || e.metaKey) return; const k = e.key.toLowerCase(); if (!this.started) return; if (k === 'escape') { if (this.modal && this.modal !== 'over' && this.modal !== 'intro') this.modal = null; else if (this.tool) this.tool = null; else this.sel = null; this.draw(); return; } if (this.modal) return; if (k === ' ' && (e.target as HTMLElement).tagName !== 'BUTTON') { e.preventDefault(); this.speed = this.speed ? 0 : 1; } else if (k === 'f') this.act('weak', ''); else if (/^[1-9]$/.test(k)) this.act('tool', KINDS[+k - 1]); else this.held.add(k); this.draw(); });
    addEventListener('keyup', (e) => this.held.delete(e.key.toLowerCase())); addEventListener('blur', () => this.held.clear());
    document.addEventListener('visibilitychange', () => { if (document.hidden && this.started) { if (this.state.phase === 'night' || this.state.phase === 'day') this.speed = 0; this.save(); this.draw(); } this.last = performance.now(); });
  }
  private pointer(c: HTMLCanvasElement) {
    const live = new Map<number, { x: number; y: number }>(); let moved = 0, pinch = 0;
    c.addEventListener('contextmenu', (e) => e.preventDefault());
    c.addEventListener('pointerdown', (e) => { try { c.setPointerCapture(e.pointerId); } catch { /* synthetic */ } live.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0; this.touch = e.pointerType === 'touch'; if (this.touch) this.hover = { x: e.clientX, y: e.clientY }; });
    c.addEventListener('pointermove', (e) => {
      this.hover = { x: e.clientX, y: e.clientY }; const p = live.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; moved += Math.abs(dx) + Math.abs(dy); const r = this.stage.rig;
      if (live.size === 1 && moved > 6) { if (e.buttons & 2 || e.shiftKey) r.rotate(-dx * 0.006, dy * 0.005); else { const k = (r.dist * 0.573) / innerHeight, sy = k / Math.max(0.35, Math.sin(r.pitch)); r.pan(-(dx * k * Math.cos(r.yaw) + dy * sy * Math.sin(r.yaw)), -(dy * sy * Math.cos(r.yaw) - dx * k * Math.sin(r.yaw))); } }
      p.x = e.clientX; p.y = e.clientY; if (live.size === 2) { const [a, b] = [...live.values()], d = Math.hypot(a.x - b.x, a.y - b.y); if (pinch) r.zoom(pinch / d, this.stage.ground((a.x + b.x) / 2, (a.y + b.y) / 2)); pinch = d; }
    });
    const up = (e: PointerEvent) => { const had = live.size; live.delete(e.pointerId); pinch = 0; if (had === 1 && moved < 8 && e.type === 'pointerup' && e.button !== 2) this.click(e.clientX, e.clientY); else if (e.button === 2 && moved < 8) { this.tool = null; this.draw(); } };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up); c.addEventListener('pointerleave', () => { if (!this.touch) this.hover = null; });
    c.addEventListener('wheel', (e) => { e.preventDefault(); this.stage.rig.zoom(Math.exp(Math.sign(e.deltaY) * Math.min(0.25, Math.abs(e.deltaY) * 0.0016)), this.stage.ground(e.clientX, e.clientY)); }, { passive: false });
  }
  private spot(): EN | null { if (!this.hover) return null; const g = this.stage.ground(this.hover.x, this.hover.y); return g ? [Math.round(g.x), Math.round(-g.z)] : null; }
  private building(x: number, y: number): number | null { const h = this.stage.castFrom(x, y).intersectObject(this.city.buildings, false)[0]; return h?.face ? Math.round(this.city.buildings.geometry.getAttribute('aId').getX(h.face.a)) : null; }
  private thing(x: number, y: number, px = 30) { let best = px, id: number | null = null; const s = this.state; for (const t of s.things) { const q = this.stage.project(t.at, t.kind === 'home' ? 3 : t.kind === 'tower' ? 9 : 4), d = Math.hypot(q.x - x, q.y - y); if (!q.off && d < best) { best = d; id = t.id; } } return id; }
  private click(x: number, y: number) {
    if (this.coming >= 0 && this.coming < 1) { this.coming = 0.999; return; } if (!this.started || this.modal || this.state.event) return; const s = this.state;
    if (s.phase === 'night') { let id = this.thing(x, y, 46); const c = this.stage.project([0, -5], 4); if (id === null && Math.hypot(c.x - x, c.y - y) < 70) id = 0; if (id !== null) this.do({ k: 'feed', id }); this.draw(); return; }
    if (this.tool && this.tool !== 'home') { this.hover = { x, y }; const at = this.spot(); if (at && this.do({ k: 'build', kind: this.tool, at }) && (spec(this.tool).one || s.scrap < cost(s, this.tool))) this.tool = null; this.draw(); return; }
    const b = this.building(x, y), id = b !== null && homes(s).some((t) => t.b === b) ? null : this.thing(x, y);
    if (this.tool === 'home') { if (b !== null && this.do({ k: 'build', kind: 'home', at: B[b].centroid, b }) && waiting(s) < rules.homeSize) this.tool = null; this.draw(); return; }
    if (id !== null) { const t = s.things.find((q) => q.id === id)!; this.sel = t.kind === 'home' ? { b: t.b } : { id }; }
    else if (b === null || lostB(s, b)) this.sel = null;
    else { this.sel = { b }; if (s.mode === 'story' && !refuse(s, this.nav, { k: 'search', b })) this.do({ k: 'search', b }); else this.sound.play('tap'); }
    this.draw();
  }
  act(a: string, v: string) {
    const s = this.state;
    if (a === 'story' || a === 'free') { this.begin(create(this.nav, { mode: a as Mode, level: this.level, seed: 617 + Math.floor(Math.random() * 9000) }), true); return; }
    if (a === 'continue') { const f = readSave(store.get(SAVE)); if (f) this.begin(f); return; } if (a === 'retry') { const f = readSave(store.get(DAWN)); if (f) this.begin(f); else this.act('story', ''); return; }
    if (a === 'dispatch') { this.save(); location.hash = 'dispatch'; location.reload(); return; } if (a === 'level') this.level = v as Level;
    if (a === 'speed') this.speed = +v; if (a === 'dusk') this.do({ k: 'dusk' }); if (a === 'tool') { if (s.phase !== 'day') return; this.tool = this.tool === v ? null : (v as Kind); this.sel = null; this.tipUntil = 0; this.sound.play('tap'); }
    if (a === 'card') this.do({ k: 'card', card: v as Card }); if (a === 'answer') { this.do({ k: 'answer', a: +v as 0 | 1 }); this.save(); } if (a === 'close') { this.sel = null; }
    if (a === 'modal') { this.modal = (v || null) as Modal; if (v === '' && this.started && s.day === 1 && !this.radio) this.morning(true); } if (a === 'weak') { const l = lamps(s).sort((x, y) => x.hp / x.max - y.hp / y.max)[0]; if (l && s.phase === 'night') { this.do({ k: 'feed', id: l.id }); } }
    if (a === 'search') this.do({ k: 'search', b: +v }); if (a === 'street') this.do({ k: 'street', b: +v }); if (a === 'cancel') this.do({ k: 'cancel', job: +v }); if (a === 'home') this.do({ k: 'build', kind: 'home', at: B[+v].centroid, b: +v }); if (a === 'switch') this.do({ k: 'switch', id: +v }); if (a === 'remove') { if (this.do({ k: 'remove', id: +v })) this.sel = null; }
    if (a === 'paint') { const [b, c] = v.split('|'); this.do({ k: 'paint', b: +b, color: c }); } if (a === 'mine') { const n = (this.el('h-info').querySelector('input') as HTMLInputElement | null)?.value.trim() || 'Our house'; if (this.do({ k: 'mine', b: +v, name: n })) this.sound.play('saved'); }
    if (a === 'fly') { this.modal = null; const q = B.map((b, i) => ({ b, i })).filter((x) => streetOf[x.i] === v), c = q.reduce((p, x) => [p[0] + x.b.centroid[0] / q.length, p[1] + x.b.centroid[1] / q.length], [0, 0]) as [number, number]; this.stage.rig.fly(c, 260, !this.prefs.calm); }
    if (a === 'sound') { this.prefs.sound = !this.prefs.sound; this.sound.set(this.prefs.sound); this.keep(); } if (a === 'quality') { this.prefs.quality = v as Quality; this.keep(); this.scene(); } if (a === 'text') { this.prefs.text = +v; this.keep(); } if (a === 'calm') { this.prefs.calm = !this.prefs.calm; this.keep(); }
    if (a === 'title') { this.save(); this.started = false; this.modal = null; this.stage.rig.fly([10, -30], 250, false, -0.5, 0.36); } if (a === 'onward') { this.modal = null; const f: State = { ...s, mode: 'free', phase: 'day', minute: rules.dayStart, day: s.day + 1, scrap: 0, event: null, offer: [], white: s.white.map(() => 0) }; this.begin(f); this.save(); }
    this.draw();
  }
  private keep() { store.set('tml-prefs', JSON.stringify(this.prefs)); }

  // ---- screen ----
  private put(id: string, html: string | null) {
    if (html && this.finger) html = html.replace(/\bClick\b/g, 'Tap').replace(/\bclick\b/g, 'tap'); const e = this.el(`h-${id}`); if (this.shown.get(id) === (html ?? '')) return; this.shown.set(id, html ?? ''); e.classList.toggle('hide', html === null); if (html === null) { if (id !== 'cur') e.replaceChildren(); return; }
    const t = document.createElement('template'); t.innerHTML = html; if (id === 'radio') e.replaceChildren(t.content); else morph(e, t.content);
  }
  draw() {
    const s = this.state, on = this.started, w = words; this.root.style.setProperty('--t', String(this.prefs.text)); this.root.classList.toggle('night', on && s.phase === 'night'); this.root.classList.toggle('sel', !!this.sel);
    this.put('title', on ? null : this.title()); const quiet = !on || s.phase === 'won' || this.modal === 'over' || this.modal === 'intro';
    const heard = this.heard % 2 === 1 && this.heard >= s.day * 2, miles = heard ? w.miles[Math.min(6, s.day - 1)] : s.day === 1 ? 38 : w.miles[Math.min(6, s.day - 2)];
    this.put('sign', quiet ? null : s.mode === 'free' ? `<div><span>Day</span><div class="n">${s.day}</div><span>${homes(s).length} ${homes(s).length === 1 ? 'home' : 'homes'} lit</span></div>` : `<div><span>Miles left</span><div class="n">${miles}</div><span>Night ${s.day}${s.day <= 7 ? ' of 7' : ''}</span></div>`);
    this.put('mid', quiet ? null : this.clock()); this.put('stock', quiet || s.mode === 'free' ? null : this.stock());
    this.put('corner', quiet ? null : `<button data-a="modal" data-v="streets" aria-label="Find a street">${ICON.pin}<span>Find a street</span></button><button class="sq" data-a="sound" aria-label="Sound ${this.prefs.sound ? 'on' : 'off'}">${ICON[this.prefs.sound ? 'sound' : 'mute']}</button><button class="sq" data-a="modal" data-v="menu" aria-label="Menu">${ICON.menu}</button>`);
    this.put('goal', quiet || s.phase === 'dawn' ? null : this.goal()); if (this.radio && this.time > this.radio.until) this.radio = null;
    this.put('radio', quiet || !this.radio || this.modal || s.phase === 'dawn' ? null : this.radio.lines.map(([n, t], i) => `<p class="${n === 'RADIO' ? 'v' : ''}" style="animation-delay:${(i * 1.7).toFixed(1)}s"><b>${esc(n)}</b>${esc(t)}</p>`).join(''));
    this.put('info', quiet || !this.sel ? null : this.info()); this.put('tray', quiet || s.phase !== 'day' ? (on && !quiet && s.phase === 'night' && s.mode === 'story' ? `<div class="feed"><button class="go" data-a="weak"${s.power < 1 ? ' disabled' : ''}>Feed the weakest light</button><p>${s.power} power left</p></div>` : null) : `<div class="tray">${KINDS.map((k) => { const c = cost(s, k), one = spec(k).one && (s.things.some((t) => t.kind === k) || s.jobs.some((j) => j.kind === k)); return `<button data-a="tool" data-v="${k}" class="${this.tool === k ? 'on' : ''}"${one || (s.mode === 'story' && s.scrap < c) ? ' disabled' : ''} aria-pressed="${this.tool === k}">${ICON[k]}<span>${w.build[k][0]}</span><small>${one ? 'Built' : s.mode === 'free' ? 'Free' : `${c} scrap`}</small></button>`; }).join('')}</div>`);
    this.put('tip', quiet ? null : this.time < this.tipUntil ? esc(this.tipText) : this.tool ? `<b>${w.build[this.tool][0]}.</b> ${w.build[this.tool][1]} <span class="dim">${this.tool === 'home' ? (s.mode === 'free' ? 'Click any house.' : `Click a house you've searched. ${waiting(s)} people need a place.`) : 'Click open ground.'}</span>` : null);
    this.put('modal', this.dialog());
  }
  private title() {
    const f = readSave(store.get(SAVE)), m = (a: string, t: string, d: string, go = false) => `<button data-a="${a}" class="${go ? 'go' : ''}"><b>${t}</b><span>${d}</span></button>`;
    return `<div><h1>Two Miles Left</h1><p class="lead">${words.tagline}</p><div class="modes">${f ? m('continue', 'Keep going', f.mode === 'story' ? `Night ${f.day}. ${f.people} people, ${clear(f)} buildings still standing.` : `Day ${f.day} of your own Laredo.`, true) : ''}${m('story', f ? 'Start Seven Nights over' : 'Seven Nights', 'The story. Search by day, hold the light by night, and find out who is on the radio.', !f)}${m('free', 'Build freely', 'No white, no limits. Take the real streets and make them into what you want.')}${f ? '' : m('dispatch', 'Dispatch', 'The slower, deeper one. Run crews, routes and power for a single evening.')}</div>
<div class="lv"><span class="dim">Seven Nights is</span>${(['easy', 'normal', 'hard'] as Level[]).map((l) => `<button data-a="level" data-v="${l}" class="${this.level === l ? 'on' : ''}" aria-pressed="${this.level === l}">${{ easy: 'Gentle', normal: 'Tense', hard: 'Cruel' }[l]}</button>`).join('')}${f ? '<button data-a="dispatch">Play Dispatch instead</button>' : ''}</div><p class="fine">${words.fiction} Map © OpenStreetMap contributors and Microsoft Global ML Building Footprints, ODbL.</p></div>`;
  }
  private clock() {
    const s = this.state, night = s.phase === 'night', building = !!this.tool || s.jobs.some((j) => j.kind !== 'search') , now = s.phase === 'dawn' ? 3 : night ? 2 : building ? 1 : 0, left = night ? nightEnd(s) - s.minute : dayEnd(s) - s.minute, hm = `${Math.floor(left / 60)} h ${String(left % 60).padStart(2, '0')} m`, done = night ? 1 - left / rules.nightLength : (s.minute - rules.dayStart) / (dayEnd(s) - rules.dayStart);
    return `${s.mode === 'story' ? `<div class="loop">${['Search', 'Build', 'Hold', 'Draw'].map((t, i) => `<div class="${i === now ? 'now' : ''}">${t}</div>`).join('')}</div>` : ''}<div class="time"><button data-a="speed" data-v="${this.speed ? 0 : 1}" class="${this.speed ? '' : 'on'}" aria-label="${this.speed ? 'Pause' : 'Resume'}">${this.speed ? '❚❚' : '▶'}</button><button data-a="speed" data-v="${this.speed === 3 ? 1 : 3}" class="${this.speed === 3 ? 'on' : ''}" aria-label="Triple speed">3×</button><div class="track"><p>${s.phase === 'dawn' ? 'Sunrise' : !this.speed ? 'Paused' : night ? `Sunrise in ${hm}` : `Dark in ${hm}`}</p><i><b style="width:${Math.round(done * 100)}%"></b></i></div>${s.phase === 'day' ? '<button data-a="dusk">Let night fall</button>' : ''}</div>`;
  }
  private stock() {
    const s = this.state, e = eats(s), m = made(s), b = burns(s), c = crewCount(s), out = s.crews.filter((x) => x.job !== null).length, one = (i: string, n: number, t: string, bad = false) => `<div>${i}<span class="n">${n}</span><small class="${bad ? 'bad' : ''}">${t}</small></div>`;
    return one(ICON.people, s.people, `${c} crews, ${c - out} free`) + one(ICON.rations, s.rations, `−${e}${m.rations ? ` +${m.rations}` : ''} at dawn`, s.rations + m.rations < e) + one(ICON.scrap, s.scrap, 'scrap') + one(ICON.powers, s.power, s.phase === 'night' ? 'left to feed lights'   : `${b ? `−${b} tonight` : 'none used yet'}${m.power ? `, +${m.power} after` : ''}`, s.phase !== 'night' && s.power < b);
  }
  private goal(): string {
    const s = this.state, g = words.goals, h = (k: keyof typeof g, v: Record<string, string | number> = {}) => `<h3>${say(g[k][0], v)}</h3><p>${say(g[k][1], v)}</p>`;
    if (s.mode === 'free') return h('free'); if (s.phase === 'night') return lamps(s).some((l) => l.hp < l.max * 0.9) ? h('night') : h('steady', { side: words.side[s.side] });
    const d = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] }[s.side], covered = [...s.things.filter((t) => spec(t.kind).r).map((t) => t.at), ...s.jobs.filter((j) => j.kind !== 'search').map((j) => j.at)].some((p) => p[0] * d[0] + p[1] * d[1] > 70);
    if (s.day === 1 && s.tally.searched + s.jobs.length < 2) return h('search'); if (s.day <= 2 && s.towels.some((t) => !s.jobs.some((j) => j.b === t.b))) return h('towel'); if (!covered && s.scrap >= cost(s, 'lamp')) return h('lamp', { side: words.side[s.side] });
    if (s.rations + made(s).rations < eats(s) && s.minute > 620) return h('food', { have: s.rations + made(s).rations, need: eats(s) }); if (s.power < burns(s)) return h('power', { have: s.power, need: burns(s) });
    if (s.day >= 5) return h('road', { lit: Math.round(roadLit(s, true) * 100) }); if (waiting(s) >= 4 && homes(s).length < 2 + s.day && s.scrap >= 2 && s.searched.length > 3) return h('home'); return h('dusk') + `<p class="dim" style="margin-top:.4em">Tonight it comes from the ${words.side[s.side]}.${s.things.some((t) => t.kind === 'mast') ? ' The red line is where it will stand by morning.' : ''}</p>`;
  }
  private info(): string {
    const s = this.state, x = '<button class="x" data-a="close" aria-label="Close">✕</button>', b = this.sel!.b, btn = (a: string, v: string | number, t: string, sub = '', cls = '', off = false) => `<button class="w ${cls}" data-a="${a}" data-v="${v}"${off ? ' disabled' : ''}>${t}${sub ? `<small>${sub}</small>` : ''}</button>`;
    if (b === undefined) { const t = s.things.find((q) => q.id === this.sel!.id); if (!t) { this.sel = null; return ''; } const w = words.build[t.kind]; return `${x}<h3>${w[0]}</h3><p>${w[1]}</p>${spec(t.kind).burn && s.mode === 'story' ? btn('switch', t.id, t.on ? 'Leave it dark tonight' : 'Light it tonight', t.on ? `Saves ${spec(t.kind).burn} power` : `Burns ${spec(t.kind).burn} power`) : ''}${btn('remove', t.id, 'Take it down', s.mode === 'story' ? `+${Math.floor(cost(s, t.kind) / 2)} scrap` : '')}`; }
    if (b === churchIndex) return `${x}<h3>Church of the Crossroads</h3><p>The generator here never quits. ${s.people} people, ${waiting(s)} without a home of their own. If this light goes out, that's the end.</p>`;
    const k = size(b), job = s.jobs.find((j) => j.b === b), home = homes(s).find((t) => t.b === b), searched = s.searched.includes(b), towel = s.towels.find((t) => t.b === b), mine = s.mine?.b === b; let h = `${x}<h3>${mine ? esc(s.mine!.name) : words.size[k]}</h3><p class="dim">${esc(streetOf[b])}</p>`;
    if (towel) h += `<p style="margin-top:.4em"><b class="bad" style="color:var(--lamp)">Orange towel.</b> Somebody's alive in there.</p>`;
    if (home) h += `<p style="margin-top:.4em">Four people live here. The porch light holds the white for free.</p>`; else if (job) h += btn('cancel', job.id, 'Call the crew off', job.kind === 'search' ? 'Searching' : 'Moving in'); else if (!searched && s.mode === 'story') { const no = refuse(s, this.nav, { k: 'search', b }); h += btn('search', b, 'Search it', no ? (words.why as Record<string, string>)[no] : `${{ shed: 'Mostly scrap', house: 'Food, scrap, maybe batteries', hall: 'A lot of everything. Takes most of a morning.' }[k]}`, 'go', !!no); }
    if (searched && s.mode === 'story' && !home && !job) { const f = finds(s, b), got = (['rations', 'scrap', 'power'] as const).filter((q) => f[q]).map((q) => `${f[q]} ${q}`).join(', '); h += `<p style="margin-top:.4em" class="dim">Searched. ${got ? `Gave you ${got}.` : 'There was nothing.'}</p>`; }
    if (!home && !job && k !== 'shed' && (searched || s.mode === 'free')) { const no = refuse(s, this.nav, { k: 'build', kind: 'home', at: B[b].centroid, b }); h += btn('home', b, s.mode === 'free' ? 'Light this house' : 'Move a family in', no ? (words.why as Record<string, string>)[no] : s.mode === 'free' ? '' : `${cost(s, 'home')} scrap, 4 people`, 'go', !!no); }
    if (s.mode === 'story') { const n = street(s, this.nav, b).length; if (n > 1) h += btn('street', b, `Search ${n} more on ${esc(streetOf[b])}`); }
    if (home || s.mode === 'free') h += `<p style="margin-top:.8em">Paint it</p><div class="sw">${PAINT.map((c) => `<button data-a="paint" data-v="${b}|${s.paint[b] === c ? '' : c}" class="${s.paint[b] === c ? 'on' : ''}" style="background:${c}" aria-label="Paint ${c}"></button>`).join('')}</div>`;
    if (!mine && k !== 'shed') h += `<p style="margin-top:.8em">Know this one? Name it and it's yours. Your house holds twice as long.</p><input type="text" maxlength="24" placeholder="Abuela's house" aria-label="Name this house">${btn('mine', b, s.mine ? 'Make this one mine instead' : 'This one is mine')}`; return h;
  }
  private dialog(): string | null {
    const s = this.state, w = words, box = (t: string, wide = false) => `<div class="box p ${wide ? 'wide' : ''}">${t}</div>`; if (this.modal === 'menu') return box(this.menu());
    if (!this.started) return null;
    if (this.modal === 'intro') return box(`${w.intro.map((p) => `<p class="intro">${p}</p>`).join('')}<div class="row"><button class="go" data-a="modal" data-v="">Start the first day</button></div>`);
    if (this.modal === 'streets') return box(`<h2>Find a street</h2><p class="dim">Every street here is real. Go find one you know, then click a house to name it yours.</p><div class="list">${STREETS.map((n) => { const q = B.map((_, i) => i).filter((i) => streetOf[i] === n); return { n, q, c: q.filter((i) => !lostB(s, i)).length }; }).sort((a, b) => +!a.c - +!b.c).map(({ n, q, c }) => `<button data-a="fly" data-v="${esc(n)}">${esc(n)}<small>${c ? `${c} of ${q.length} standing` : 'Under the white'}</small></button>`).join('')}</div><div class="row"><button data-a="modal" data-v="">Close</button></div>`, true);
    if (this.modal === 'over') return `<div class="box p wide low">${this.ending()}</div>`;
    if (s.event) { const e = w.events[s.event] as [string, string, string[], string[]]; return box(`<h2>${e[0]}</h2><p>${e[1]}</p><div class="two">${[e[2], e[3]].map((q, i) => `<button data-a="answer" data-v="${i}"${refuse(s, this.nav, { k: 'answer', a: i as 0 | 1 }) ? ' disabled' : ''}>${q[0]}<small>${q[1]}</small></button>`).join('')}</div>`); }
    if (s.phase === 'dawn' && s.dawn) {
      const d = s.dawn, t = w.dawn, line: string[] = []; line.push(d.lost ? `<span class="bad">${say(d.lost === 1 ? t.lost1 : t.lost, { n: d.lost })}</span>` : `<span class="good">${t.held}</span>`); if (d.back) line.push(say(t.back, { n: d.back })); if (d.home) line.push(`<span class="good">${say(t.home, { n: d.home })}</span>`); if (d.gone) line.push(`<span class="bad">${say(t.gone, { n: d.gone })}</span>`); line.push(d.left ? `<span class="bad">${say(t.hungry, { n: d.left })}</span>` : say(t.ate, { n: d.ate }));
      return box(`<h2>Morning after night ${d.day}</h2><p>${line.join(' ')}</p><p>Eli's lotería deck is missing most of its cards. Draw one. It stays with you.</p><div class="cards">${s.offer.map((c) => `<button data-a="card" data-v="${c}">${cardArt(c)}<b>${w.cards[c][0]}</b><span>${w.cards[c][1]}</span></button>`).join('')}</div>`, true);
    }
    return null;
  }
  private ending() {
    const s = this.state, w = words, tally = `<p class="dim">${s.day} ${s.day === 1 ? 'night' : 'nights'}. ${s.tally.rescued} people found, ${s.tally.searched} buildings searched, ${s.found.length} things worth keeping. At its widest, ${s.tally.best} of ${B.length} buildings.</p>`;
    if (s.phase === 'won') return `<h2>${w.won.title}</h2><div class="story" style="margin-top:.8em">${w.won.lines.map(([n, t]) => `<p>${n ? `<b>${esc(n)}</b>` : ''}${esc(t)}</p>`).join('')}${s.mine ? `<p>${say(lostB(s, s.mine.b) ? w.won.mineLost : w.won.mine, { name: s.mine.name })}</p>` : ''}</div>${tally}<div class="row"><button class="go" data-a="onward">Keep building this city</button><button data-a="title">Back to the start</button></div>`;
    return `<h2>${w.lost[0]}</h2><p>${w.lost[1]}</p>${tally}<div class="row"><button class="go" data-a="retry">Try again from the last morning</button><button data-a="title">Back to the start</button></div>`;
  }
  private menu() {
    const p = this.prefs, s = this.state, pick = (a: string, v: string, now: string, t: string) => `<button data-a="${a}" data-v="${v}" class="${v === now ? 'on' : ''}" aria-pressed="${v === now}">${t}</button>`;
    return `<h2>Menu</h2><p class="dim">Your game saves itself in this browser.</p><div class="row"><span style="align-self:center">Picture</span>${pick('quality', 'low', p.quality, 'Fast')}${pick('quality', 'medium', p.quality, 'Good')}${pick('quality', 'high', p.quality, 'Best')}</div><div class="row"><span style="align-self:center">Text</span>${pick('text', '1', String(p.text), 'Normal')}${pick('text', '1.2', String(p.text), 'Large')}${pick('text', '1.4', String(p.text), 'Larger')}</div><div class="row"><button data-a="calm" class="${p.calm ? 'on' : ''}" aria-pressed="${p.calm}">Less motion</button><button data-a="sound" class="${p.sound ? 'on' : ''}" aria-pressed="${p.sound}">Sound</button></div>
${s.found.length ? `<h3 style="margin-top:1.2em">Things worth keeping</h3><div class="keep">${s.found.map((_, i) => `<p>${esc(words.keepsakes[i])}</p>`).join('')}</div>` : ''}${s.cards.length ? `<h3 style="margin-top:1.2em">Your cards</h3><div class="keep">${s.cards.map((c) => `<p><b>${words.cards[c][0]}.</b> ${words.cards[c][1]}</p>`).join('')}</div>` : ''}
<h3 style="margin-top:1.2em">Controls</h3><p>Drag to move, scroll or pinch to zoom, right-drag or Q and E to turn. 1 to 9 pick something to build, F feeds the weakest light, space pauses.</p><p class="dim" style="margin-top:.8em">${words.fiction} Map © OpenStreetMap contributors and Microsoft Global ML Building Footprints, under ODbL. Three.js, MIT. Barlow typeface, OFL.</p><div class="row"><button class="go" data-a="modal" data-v="">Back to the game</button><button data-a="title">Leave to the title</button></div>`;
  }
  private names() {
    const host = this.el('h-names'), seen = new Map<string, EN[]>();
    for (const r of [...district.roads].sort((a, b) => b.points.length - a.points.length)) { if (!r.name || r.width <= 5) continue; const i = Math.max(1, Math.floor(r.points.length / 2)), a = r.points[i - 1], b = r.points[i], m: EN = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if ((seen.get(r.name) ?? []).some((q) => Math.hypot(q[0] - m[0], q[1] - m[1]) < 260)) continue; seen.set(r.name, [...(seen.get(r.name) ?? []), m]); const e = document.createElement('div'); e.className = 'st'; e.textContent = r.name; host.append(e); this.signs.push({ el: e, a, b }); }
  }
  /** Everything pinned to a place on the map follows the camera here. */
  private follow() {
    const s = this.state, show = this.started && s.phase !== 'won' && this.modal !== 'over' && this.modal !== 'intro', d = this.stage.rig.dist, used: [number, number][] = [];
    for (const q of this.signs) {
      const m: EN = [(q.a[0] + q.b[0]) / 2, (q.a[1] + q.b[1]) / 2], p = this.stage.project(m, 0.5); let ok = show && !p.off && d < 640 && d > 60 && !isWhite(s, m); if (ok && used.some((u) => Math.abs(u[0] - p.x) < 118 && Math.abs(u[1] - p.y) < 30)) ok = false; q.el.style.visibility = ok ? 'visible' : 'hidden'; if (!ok) continue; used.push([p.x, p.y]);
      const x = this.stage.project(q.a, 0.5), y = this.stage.project(q.b, 0.5); let a = Math.atan2(y.y - x.y, y.x - x.x); if (a > 1.571) a -= Math.PI; if (a < -1.571) a += Math.PI; q.el.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) translate(-50%,-50%) rotate(${a.toFixed(3)}rad)`; q.el.style.opacity = s.phase === 'night' ? '.55' : '.92';
    }
    this.floats = this.floats.filter((f) => { if (this.time > f.until) { f.el.remove(); return false; } const p = this.stage.project(f.at, 9); f.el.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px)`; f.el.style.visibility = p.off ? 'hidden' : 'visible'; return true; });
    let n = 0; if (show && s.phase === 'night' && s.mode === 'story') for (const l of lamps(s)) { const k = l.hp / l.max; if (k > 0.9) continue; const p = this.stage.project(l.at, l.id === 0 ? 14 : 10); if (p.off) continue; let e = this.bars[n]; if (!e) { e = document.createElement('div'); e.innerHTML = '<i></i>'; this.el('h-bars').append(e); this.bars.push(e); } n++; e.className = `bar${k < 0.35 ? ' low' : ''}`; e.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px)`; (e.firstChild as HTMLElement).style.width = `${Math.max(4, k * 100)}%`; } for (let i = n; i < this.bars.length; i++) this.bars[i].className = 'hide';
    this.cursor();
  }
  private cursor() {
    if (this.frames % 4) return; const s = this.state, h = this.hover; let t: string | null = null;
    if (h && !this.touch && this.started && !this.modal && !s.event && s.phase === 'day' && (!this.tool || this.tool === 'home')) {
      const b = this.building(h.x, h.y); if (b !== null && !lostB(s, b)) { const home = homes(s).some((q) => q.b === b), job = s.jobs.some((j) => j.b === b), c: Command = this.tool === 'home' ? { k: 'build', kind: 'home', at: B[b].centroid, b } : { k: 'search', b }, no = refuse(s, this.nav, c); const line = b === churchIndex ? 'The light that never goes out' : this.tool === 'home' ? (no ? (words.why as Record<string, string>)[no] : 'Click to move a family in') : home ? 'Lived in' : job ? 'Crew assigned' : s.mode === 'free' ? 'Click to light or paint it' : no ? (words.why as Record<string, string>)[no] : 'Click to send a crew'; t = `<b>${b === churchIndex ? 'The church' : s.mine?.b === b ? esc(s.mine.name) : `${words.size[size(b)]}, ${esc(streetOf[b])}`}</b>${line}`; }
      this.stage.renderer.domElement.style.cursor = t ? 'pointer' : 'grab';
    } else this.stage.renderer.domElement.style.cursor = this.tool ? 'crosshair' : 'grab';
    this.put('cur', t); if (t && h) this.el('h-cur').style.transform = `translate(${Math.min(innerWidth - 250, h.x + 16)}px,${Math.min(innerHeight - 70, h.y + 18)}px)`;
  }
  where(b: number): EN { return B[b].centroid; }
  /** For tests: run the clock without waiting for it. */
  stepOnce() { this.tick(); }
}
