import './hold.css';
import { type EN, district } from '../geo/geo';
import { Nav } from '../geo/nav';
import { type City, buildCity } from '../render/City';
import { type Quality, Stage } from '../render/Stage';
import { packSave, readSave } from './save';
import { ICON, cardArt } from './art';
import { type Card, type Command, type Kind, type Level, type Mode, type Note, M, STREETS, type Role, type State, ROLES, burns, clear, closes, command, cost, create, crewCount, dayEnd, eats, finds, forecast, has, homes, isWhite, lamps, lead, lines, lostB, made, nightEnd, refuse, roadLit, rules, sees, size, spec, step, street, streetOf, strings, waiting, churchIndex } from './sim';
import { Film, type Stagehand, before, dark, dusk, markers, page, prologue, schedule, thursday, tonight, voiceLength } from './cinema';
import type { Volumes } from './score';
import { Sound } from './sound';
import { PAINT, View, height, skyMinute } from './view';
import words from './words.json';
import * as T from 'three';

const B = district.buildings, KINDS: Kind[] = ['lamp', 'home', 'tower', 'solar', 'garden', 'tank', 'kitchen', 'mast', 'kiosk'];
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const say = (s: string, v: Record<string, string | number> = {}) => s.replace(/\{(\w+)\}/g, (_, k) => esc(String(v[k] ?? '')));
interface Prefs extends Volumes { quality: Quality; sound: boolean; calm: boolean; text: number }
interface Line { who: string; text: string; id?: string; len: number }
const LINES = words.lines as unknown as Record<string, [string, string]>;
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

const clampTo = (n: number, a: number, b: number) => Math.max(a, Math.min(b, n));
type Modal = null | 'who' | 'streets' | 'menu' | 'story' | 'people' | 'how' | 'board' | 'over'; const PAGES: Modal[] = ['menu', 'story', 'people', 'how', 'board'];
export class Nights {
  readonly nav = new Nav(district); stage!: Stage; city!: City; view!: View; state: State; started = false; speed = 1; tool: Kind | null = null; sel: { b?: number; id?: number } | null = null; modal: Modal = null;
  prefs: Prefs; sound = new Sound(); level: Level = 'normal';
  private root: HTMLElement; private shown = new Map<string, string>(); private acc = 0; private last = performance.now(); private time = 0; private was: { id: number; pos: EN }[] = []; private uiAt = 0; private savedAt = 0; private hover: { x: number; y: number } | null = null; private touch = false; private finger = matchMedia('(pointer:coarse)').matches;
  private radio: { lines: Line[]; until: number } | null = null; private heard = 0;
  film: Film | null = null; private then: (() => void) | null = null; picking = false; private town: State | null = null; private role: Role | null = null; private haze = 0; private queue: Line[] = []; private nextLine = 0; private barkAt = 0; private once = new Set<string>(); private dawnAt = -9; private tollAt = -99; private who: number | null = null; private mineUp = false; private floats: { el: HTMLElement; at: EN; until: number }[] = []; private signs: { el: HTMLElement; a: EN; b: EN }[] = []; private bars: HTMLElement[] = []; private ahead: { key: string; on: boolean } = { key: '', on: false }; private aheadMesh: T.Mesh | null = null; private frames = 0;

  constructor(private host: HTMLElement) {
    const small = Math.min(innerWidth, innerHeight) < 600 || matchMedia('(pointer:coarse)').matches; let p: Partial<Prefs> = {}; try { p = JSON.parse(store.get('tml-prefs') ?? '{}'); } catch { /* first run */ }
    this.prefs = { quality: small ? 'low' : 'high', sound: true, music: 1, voices: 1, effects: 1, calm: matchMedia('(prefers-reduced-motion: reduce)').matches, text: 1, ...p }; this.sound.on = this.prefs.sound; this.sound.volumes = { music: this.prefs.music, voices: this.prefs.voices, effects: this.prefs.effects }; this.state = create(this.nav);
    this.root = document.createElement('div'); this.root.id = 'hold'; document.body.append(this.root);
    this.root.innerHTML = `<div class="vig"></div><div id="h-names"></div><div id="h-bars"></div><div id="h-floats"></div><div class="sign hide" id="h-sign"></div><div class="mid p hide" id="h-mid"></div><div class="stock p hide" id="h-stock" aria-label="Supplies"></div><div class="corner hide" id="h-corner"></div><div class="left"><div class="goal p hide" id="h-goal"></div><div class="radio p hide" id="h-radio" role="status"></div><div class="crew hide" id="h-crew"></div></div><div class="info p hide" id="h-info"></div><div class="foot"><div class="tip p hide" id="h-tip"></div><div class="p hide" id="h-tray"></div></div><div class="call hide" id="h-call"></div><div class="cur p hide" id="h-cur"></div><div class="modal hide" id="h-modal" role="dialog" aria-modal="true"></div><div class="title hide" id="h-title"></div><div class="film hide" id="h-film" role="region" aria-label="Scene"><div class="veil"></div><div class="black"></div><i class="up"></i><i class="dn"></i><div id="h-pins"></div><div class="big hide" id="h-big"></div><div class="slip hide" id="h-slip"></div><div class="cap" id="h-cap" role="status"></div><button data-a="skip">Skip</button></div>`;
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
  begin(s: State, fresh = false) {
    this.state = s; this.started = true; this.speed = 1; this.tool = null; this.sel = null; this.radio = null; this.queue = []; this.heard = s.day * 2 + (s.minute > 1097 ? 1 : 0); this.was = []; this.modal = null; this.who = null; this.film = null; this.picking = false; this.coming = -1; this.once.clear(); this.view.filming = false; this.view.rate = null; this.mineUp = !!s.mine && !lostB(s, s.mine.b);
    this.sound.start(); this.sound.score?.quiet(); this.sound.score?.radio(false);
    if (fresh && s.mode === 'story') { this.town = before(s); this.play(prologue(s, this.hand, () => this.view, this.prefs.calm), () => this.meet()); return; }
    this.arrive(); if (s.phase === 'day') this.tune(); else this.sound.score?.scene(s.phase === 'night' ? 'night' : 'dawn'); if (!fresh && s.phase === 'day') this.speak(s.after ? ['m_after'] : words.morning[Math.min(7, s.day - 1)]); this.draw();
  }
  /** The opening view of a day. A tall phone puts its panels over the top half, so the first houses are set below them. */
  private arrive() {
    const s = this.state, tall = innerWidth < innerHeight, first = tall && s.mode === 'story' && s.day === 1 ? this.near().map((b) => B[b].centroid) : [];
    this.stage.rig.fly(first.length ? [first.reduce((a, p) => a + p[0], 0) / first.length * 0.7, first.reduce((a, p) => a + p[1], 0) / first.length + 92] : [0, -20], tall ? 480 : 400, !this.prefs.calm, 0, 0.9);
  }
  /** Days one to three sound like home. From the fourth on they sound like the road. */
  private tune() { const s = this.state; this.sound.score?.scene(s.mode === 'free' || (s.day < 4 && !s.after) ? 'day' : 'road'); }
  private hand: Stagehand = {
    voice: (id) => { void this.sound.score?.voice(id); }, music: (t, o) => { void this.sound.score?.scene(t, o); }, radio: (on) => this.sound.score?.radio(on), effect: (n, l) => { void this.sound.score?.effect(n, l); }, quiet: () => this.sound.score?.quiet(),
  };
  play(f: Film, then: () => void) { this.film = f; this.then = then; this.tool = null; this.sel = null; this.modal = null; this.queue = []; this.radio = null; this.view.filming = f.name === 'prologue'; if (f.s) this.view.settle(f.s); this.sound.score?.quiet(); this.draw(); }
  private cut() {
    const f = this.film; if (!f) return; const then = this.then; this.film = null; this.then = null; this.view.filming = false; this.view.rate = null; this.sound.score?.quiet(); this.sound.score?.radio(false); if (f.name === 'prologue') { this.sound.score?.stopEffects(); this.view.park(); } if (f.s && f.name !== 'dark') this.view.settle(this.look()); then?.(); this.draw();
  }
  /** What is on the map right now: the game, a scene, or the town as it was while the player picks a house. */
  private look(): State { return this.film?.s ?? (this.picking && this.town ? this.town : this.state); }
  private meet() { this.picking = true; this.haze = 1; this.role = null; this.view.settle(this.town!); this.modal = 'who'; this.sound.score?.scene('title', { skip: 34 }); this.stage.rig.fly([30, 60], innerWidth < innerHeight ? 700 : 560, false, 0, 1.0); this.stage.rig.snap(); this.draw(); }
  private settleIn() { this.picking = false; this.town = null; this.sel = null; this.modal = null; this.sound.score?.effect('white', 0.45); this.arrive(); this.tune(); this.mineUp = !!this.state.mine && !lostB(this.state, this.state.mine.b); this.speak(words.morning[0], 1.6); this.save(true); this.draw(); }
  do(c: Command): boolean {
    const rows = lines(this.state).length; if ((c.k === 'search' || (c.k === 'build' && c.kind !== 'home')) && this.who) c.who = this.who; const no = command(this.state, this.nav, c); if (no) { this.toast((words.why as Record<string, string>)[no] ?? no); this.sound.play('no'); return false; }
    this.sound.play(c.k === 'feed' ? 'feed' : c.k === 'card' ? 'card' : 'tap'); if (c.k === 'search' || c.k === 'build') this.who = null;
    if (c.k === 'guide') { this.bark('m_guide', 0); this.sound.play('saved'); } if (c.k === 'bell') { this.tollAt = this.time; void this.sound.score?.effect('bell', 1); this.bark('t_bell', 0, 2.2); }
    if (c.k === 'card') { this.sel = null; this.save(true); if (lines(this.state).length > rows) this.play(this.lotto(), () => this.morning()); else this.morning(); } return true;
  }
  private tick() {
    const s = this.state, phase = s.phase, notes: Note[] = [], jobs = new Map(s.crews.map((c) => [c.id, c.job])); this.was = s.crews.map((c) => ({ id: c.id, pos: c.pos })); step(s, this.nav, notes);
    for (const n of notes) this.note(n);
    for (const c of s.crews) { const had = jobs.get(c.id); if (c.job !== null && had !== c.job && (had === null || had === undefined)) { const j = s.jobs.find((q) => q.id === c.job), k = { 1: 'm', 2: 't', 3: 'e' }[c.id]; if (k && j) this.bark(`${k}_go${k === 'm' ? (j.kind === 'search' ? 2 : 1) : k === 't' ? (j.kind === 'search' ? 1 : 2) : 1 + (s.minute % 2)}`, 26); } }
    if (s.crews.length > jobs.size && s.mode === 'story') { const n = lead(s.crews[s.crews.length - 1]).name, t = (words.joins as Record<string, string>)[n]; if (t && !this.once.has(n)) { this.once.add(n); this.say({ who: 'NEW CREW', text: t, len: 5 }); } }
    if (s.mode === 'story' && s.phase === 'day' && s.minute >= 1097 && this.heard < s.day * 2 + 1) { this.tuneIn(); }
    if (s.phase !== phase) {
      if (s.phase === 'night') { this.tool = null; this.sel = null; this.sound.play('dusk'); if (s.mode === 'story') { this.sound.score?.scene('night'); this.mineUp = !!s.mine && !lostB(s, s.mine.b); this.play(dusk(s, this.hand, this.prefs.calm), () => { this.stage.rig.fly([0, 0], innerWidth < innerHeight ? 560 : 470, !this.prefs.calm, 0, 0.92); if (this.heard < s.day * 2 + 1) this.tuneIn(); }); } }
      if (s.phase === 'dawn') { if (this.film) this.cut(); this.dawnAt = this.time; this.tollAt = -99; this.speed = 1; this.sound.score?.scene('dawn'); this.stage.rig.fly([0, 0], 520, !this.prefs.calm, 0.15, 0.7); this.save(); } if (s.phase === 'won') { this.sound.score?.scene('won'); void this.sound.score?.effect('bus', 0.7); this.queue = []; this.radio = null; this.coming = this.prefs.calm ? 0.999 : 0; this.sel = null; this.tool = null; store.del(SAVE); } if (s.phase === 'lost') { this.sound.play('lost'); store.del(SAVE); this.play(dark(s, this.hand, this.prefs.calm), () => { this.modal = 'over'; }); }
      if (s.phase === 'day' && s.mode === 'free') this.save();
    }
    if (s.event) this.sound.play('radio');
  }
  private coming = -1;
  /** The last scene plays out on the map before any words. A click skips to them. */
  private arrival(dt: number) {
    if (this.state.phase !== 'won' || this.coming < 0) return; this.coming = Math.min(1, this.coming + dt / 15); const t = this.coming, e = t < 0.8 ? t * 1.09 : 0.872 + 0.128 * (1 - (1 - (t - 0.8) * 5) ** 2), at = this.view.arrive(e);
    this.stage.rig.fly([at[0] - 10, at[1] - 24 - 26 * t], 215 - 60 * t, true, -0.35 + 0.5 * t, 0.62); if (t >= 1) { this.coming = -1; this.play(thursday(this.hand, this.prefs.calm), () => { this.modal = 'over'; }); }
  }
  /** A new day: the line that belongs to it, or its scene. */
  private morning() {
    const s = this.state; if (s.mode !== 'story' || s.phase !== 'day') return; const d = Math.min(8, s.day) - 1, say = () => { this.arrive(); const up = !!s.mine && !lostB(s, s.mine.b), extra = this.mineUp && !up ? ['m_under'] : []; this.mineUp = up; this.speak([...extra, ...(s.after ? (this.once.has('after') ? [] : ['m_after']) : d > 3 && d < 7 ? [] : words.morning[d])]); if (s.after) this.once.add('after'); };
    if (s.after || s.day < 5 || s.day > 7) { this.tune(); say(); return; } this.tune(); this.play([markers, schedule, tonight][s.day - 5](this.hand, this.prefs.calm), say);
  }
  private tuneIn() { const s = this.state; this.heard = s.day * 2 + 1; if (s.after) return; this.sound.play('radio'); this.speak(words.radio[Math.min(7, s.day - 1)], 0.5); }
  private lotto(): Film { const f = new Film('lotto', null, this.hand, [{ len: 3.4, say: [[0.3, 't_loteria']], enter: () => { f.title = words.lotto as [string, string]; }, each: (t) => { f.caption = null; f.black = 0.55 * Math.min(1, t * 8, (1 - t) * 8); } }], this.prefs.calm); return f; }
  /** Starts a conversation. The panel and the voices keep the same time, with or without sound. */
  private speak(ids: string[], wait = 0.3) { if (!ids.length) return; this.queue = []; this.radio = { lines: [], until: this.time + wait + 1 }; this.nextLine = this.time + wait; for (const id of ids) this.queue.push(this.line(id)); }
  private line(id: string): Line { return { who: LINES[id][0], text: LINES[id][1], id, len: voiceLength(id) }; }
  private say(l: Line) { if (!this.queue.length && this.time > this.nextLine) { this.radio = { lines: [], until: 0 }; this.nextLine = this.time; } this.queue.push(l); }
  /** A short remark, dropped if anybody is already talking. gap: seconds before the next one of its sort. */
  private bark(id: string, gap = 12, wait = 0) { if (this.film || this.queue.length || this.time < this.nextLine || (gap && this.time < this.barkAt)) return; this.barkAt = this.time + gap; this.radio = { lines: [], until: this.time + wait + 1 }; this.nextLine = this.time + wait; this.queue.push(this.line(id)); }
  private talk() {
    if (!this.queue.length || this.time < this.nextLine || this.film) return; const l = this.queue.shift()!; this.radio ??= { lines: [], until: 0 }; if (this.radio.lines.length > 4) this.radio.lines.shift(); this.radio.lines.push(l); this.nextLine = this.time + l.len + 0.35; this.radio.until = this.nextLine + (this.queue.length ? 9 : l.id && /_go/.test(l.id) ? 1.5 : 5); if (l.id) void this.sound.score?.voice(l.id); this.uiAt = 0;
  }
  private note(n: Note) {
    const t = n.text, some = (['rations', 'scrap', 'power'] as const).filter((k) => t[k]).map((k) => `+${t[k]} ${k}`).join('  ');
    if (n.k === 'found') { this.float(n.at, some || 'Nothing left'); this.sound.play('found'); } if (n.k === 'saved') { this.float(n.at, `${t.people} people found`, true); this.sound.play('saved'); this.bark('e_saved', 4); } if (n.k === 'built') { this.sound.play('built'); const s = this.state; if (s.mode === 'story') { const homey = homes(s); if (s.mine && homey.some((h) => h.b === s.mine!.b) && !this.once.has('lit')) { this.once.add('lit'); this.bark('m_lit', 0); } else if (homey.length === 5 && !this.once.has('homes')) { this.once.add('homes'); this.bark('m_homes', 0); } else if (s.day > 1 && s.day < 5 && !this.once.has('road') && roadLit(s, true) > 0.3) { this.once.add('road'); this.bark('t_road', 0); } } } if (n.k === 'out') { this.float(n.at, 'Light out'); this.sound.play('out'); this.bark('t_out', 20); }
    if (n.k === 'call') { this.speed = Math.min(this.speed, 1); this.bark('e_call', 0); this.sound.play('radio'); } if (n.k === 'gone') this.float(n.at, 'They stopped calling');
    if (n.k === 'back') this.float(n.at, `${t.people} walked back out`, true); if (n.k === 'keepsake') this.say({ who: `KEPT, ${n.b === undefined ? '' : streetOf[n.b].toUpperCase()}`, text: words.keepsakes[t.n], len: 4 });
  }
  private float(at: EN, text: string, big = false) { const e = document.createElement('div'); e.className = `fl${big ? ' big' : ''}`; e.innerHTML = `<span>${esc(text)}</span>`; this.el('h-floats').append(e); this.floats.push({ el: e, at, until: this.time + 2.8 }); }
  private tipText = ''; private tipUntil = 0; private toast(t: string) { this.tipText = t; this.tipUntil = this.time + 3; this.draw(); }
  save(dawn = false) { if (!this.started || this.state.phase === 'lost' || this.state.phase === 'won') return; const t = packSave(this.state); store.set(SAVE, t); if (dawn) store.set(DAWN, t); this.savedAt = this.time; }

  // ---- loop ----
  private frame() {
    requestAnimationFrame(() => this.frame()); const now = performance.now(), dt = Math.min(0.1, (now - this.last) / 1000); this.last = now; this.time += dt; this.frames++;
    const s = this.state, busy = this.modal !== null || !!this.film || this.picking || !!s.event || s.phase === 'dawn' || s.phase === 'won' || s.phase === 'lost';
    if (this.started && !busy && this.speed) { this.acc += dt * 5 * this.speed; let n = 0; while (this.acc >= 1 && n++ < 8) { this.acc -= 1; this.tick(); if (s.event || this.film || s.phase === 'dawn') { this.acc = 0; break; } } if (n >= 8) this.acc = 0; }
    const f = this.film; if (f) { f.update(dt); if (f.over) this.cut(); else if (f.cam) { this.stage.rig.fly(f.cam.at, f.cam.dist, false, f.cam.yaw, f.cam.pitch); this.stage.rig.snap(); } this.view.rate = this.film?.rate ?? null; }
    const v = this.look(), a = Math.min(1, this.acc), calm = this.prefs.calm, minute = this.film?.minute ?? (this.picking ? 960 : this.started ? skyMinute(s, a) : 1172); if (!this.film) this.keys(dt); if (!this.started && !calm) this.stage.rig.rotate(dt * 0.012, 0); this.arrival(dt); if (!this.film?.cam) this.stage.rig.update(dt); this.talk();
    const hz = this.film ? this.film.haze : this.picking ? 1 : 0; this.haze = this.film || this.picking ? hz : Math.max(0, this.haze - dt * 0.7); this.view.haze(this.haze); this.view.toll((this.time - this.tollAt) / 3.2);
    this.stage.light(minute, 0, calm ? 0 : this.time); this.city.uniforms.night.value = Math.max(this.stage.night, Math.min(1, Math.max(0, (minute - 1150) / 70)) * (minute > 1000 ? 1 : 0)); this.city.uniforms.time.value = this.time;
    const at = this.tool && this.tool !== 'home' ? this.spot() : null; this.tie(at); if (this.tool && this.tool !== 'home') { const ok = !!at && !refuse(s, this.nav, { k: 'build', kind: this.tool, at }); this.view.hold(this.tool, at, ok); this.view.ring(0, spec(this.tool).r ? at : null, spec(this.tool).r * (has(s, 'estrella') ? 1.15 : 1), ok ? '#ffb35c' : '#ff5a44', 0.95); } else { this.view.hold(null, null, true); this.view.ring(0, null, 1, '#fff', 0); }
    const dir = this.stage.sun.position.clone().sub(this.stage.sun.target.position).normalize(), hint = this.started && !this.film && !this.picking && s.mode === 'story' && s.day === 1 && s.tally.searched + s.jobs.length < 2 ? this.near() : [];
    this.view.update(v, a, dt, this.time, this.was, !!this.tool, hint, calm, dir); this.preview(); this.stage.render(); this.follow();
    if (this.time - this.uiAt > 0.12) { this.uiAt = this.time; this.draw(); let d = 0; if (s.phase === 'night') { const l = lamps(s); d = 1 - Math.min(...l.map((q) => q.hp / q.max)); } this.sound.mood(s.phase === 'night' || this.film?.name === 'dark', d); this.sound.score?.danger(d); this.sound.score?.muffle(this.started && !this.film && !this.picking && (this.speed === 0 || PAGES.includes(this.modal)) && (s.phase === 'day' || s.phase === 'night')); if (s.phase === 'night' && s.kind === 'hush' && s.minute - dayEnd(s) > 70 && s.minute - dayEnd(s) < 110 && !this.once.has(`q${s.day}`)) { this.once.add(`q${s.day}`); this.bark('e_quiet', 0); } }
    if (this.started && this.time - this.savedAt > 25 && s.phase === 'day') this.save();
  }
  /** What a light in hand would be strung to if it went up here. */
  private tie(at: EN | null) {
    const s = this.state, k = this.tool; this.ties = 0; if (!at || !k || !spec(k).r || s.mode !== 'story') { this.view.tie(null, 0, []); return; }
    const r = spec(k).r * (has(s, 'estrella') ? 1.15 : 1), to = lamps(s, true).map((l) => ({ l, d: Math.hypot(l.at[0] - at[0], l.at[1] - at[1]) })).filter((q) => q.d <= (r + q.l.full) * rules.string.reach).sort((x, y) => x.d - y.d).slice(0, 3); this.ties = to.length;
    this.view.tie(at, height(k), to.map(({ l }) => ({ at: l.at, h: l.id === 0 ? 9 : height(s.things.find((t) => t.id === l.id)?.kind ?? 'lamp') })));
  }
  private ties = 0;
  private nearList: { key: number; b: number[] } = { key: -1, b: [] };
  private near() { const s = this.state, k = s.searched.length * 100 + s.jobs.length; if (k !== this.nearList.key) this.nearList = { key: k, b: B.map((_, i) => i).filter((i) => size(i) === 'house' && Math.hypot(...B[i].centroid) < 150 && !refuse(s, this.nav, { k: 'search', b: i })).sort((x, y) => Math.hypot(...B[x].centroid) - Math.hypot(...B[y].centroid)).slice(0, 3) }; return this.nearList.b; }
  /** With a radio mast up, or a player who knew the streets, a red line shows where the white will stand by morning. */
  private preview() {
    const s = this.state, on = this.started && !this.film && !this.picking && s.mode === 'story' && s.phase === 'day' && sees(s), key = on ? `${s.day}|${s.things.map((t) => `${t.id}${t.on}`).join()}|${s.cards.length}` : ''; if (key === this.ahead.key) return; this.ahead.key = key;
    if (!this.aheadMesh) { this.aheadMesh = new T.Mesh(new T.BufferGeometry(), new T.MeshBasicMaterial({ color: '#ff4a32', transparent: true, opacity: 0.9, depthTest: false, side: T.DoubleSide })); this.aheadMesh.renderOrder = 8; this.aheadMesh.frustumCulled = false; this.view.group.add(this.aheadMesh); }
    this.aheadMesh.visible = on; if (!on) return; const w = forecast(s), p: number[] = []; for (let j = 1; j < M - 1; j++) for (let i = 1; i < M - 1; i++) { const c = j * M + i; if (w[c] < 60) for (const [n, x, y] of [[c - 1, -5, 0], [c + 1, 5, 0], [c - M, 0, -5], [c + M, 0, 5]]) if (w[n] >= 60) { const cx = i * 10 - 545 + x, cz = -(j * 10 - 545 + y), u = x ? 1.3 : 6.3, v = x ? 6.3 : 1.3; p.push(cx - u, 1, cz - v, cx + u, 1, cz - v, cx + u, 1, cz + v, cx - u, 1, cz - v, cx + u, 1, cz + v, cx - u, 1, cz + v); } }
    this.aheadMesh.geometry.dispose(); this.aheadMesh.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(p, 3));
  }

  // ---- input ----
  private held = new Set<string>();
  private keys(dt: number) { const k = this.held, r = this.stage.rig, v = r.dist * dt * 0.75, x = +(k.has('d') || k.has('arrowright')) - +(k.has('a') || k.has('arrowleft')), y = +(k.has('s') || k.has('arrowdown')) - +(k.has('w') || k.has('arrowup')); if (k.has('q')) r.rotate(-dt * 1.5, 0); if (k.has('e')) r.rotate(dt * 1.5, 0); if (x || y) r.pan((x * Math.cos(r.yaw) + y * Math.sin(r.yaw)) * v, (y * Math.cos(r.yaw) - x * Math.sin(r.yaw)) * v); }
  private input() {
    this.root.addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest<HTMLButtonElement>('[data-a]'); if (b && !b.disabled) this.act(b.dataset.a!, b.dataset.v ?? ''); });
    addEventListener('keydown', (e) => { if ((e.target as HTMLElement).tagName === 'INPUT' || e.ctrlKey || e.metaKey) return; const k = e.key.toLowerCase(); if (!this.started) return; if (this.film) { if (k === 'escape' || ((k === ' ' || k === 'enter') && (e.target as HTMLElement).tagName !== 'BUTTON')) { e.preventDefault(); this.cut(); } return; } if (k === 'escape') { if (this.modal && this.modal !== 'over' && this.modal !== 'who') this.modal = null; else if (this.tool) this.tool = null; else this.sel = null; this.draw(); return; } if (this.modal) return; if (k === ' ' && (e.target as HTMLElement).tagName !== 'BUTTON') { e.preventDefault(); this.speed = this.speed ? 0 : 1; } else if (k === 'f') this.act('weak', ''); else if (k === 'b') this.act('bell', ''); else if (k === 'g' && this.state.call) this.act('guide', ''); else if (/^[1-9]$/.test(k)) this.act('tool', KINDS[+k - 1]); else this.held.add(k); this.draw(); });
    addEventListener('keyup', (e) => this.held.delete(e.key.toLowerCase())); addEventListener('blur', () => this.held.clear());
    document.addEventListener('visibilitychange', () => { if (document.hidden && this.started) { if (this.state.phase === 'night' || this.state.phase === 'day') this.speed = 0; this.save(); this.draw(); } this.last = performance.now(); this.sound.wake(!document.hidden); });
    // Browsers allow no sound before the first touch, so the title music waits for one.
    addEventListener('pointerdown', () => { if (!this.started && this.prefs.sound) { this.sound.start(); void this.sound.score?.scene('title'); } }, { capture: true });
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
    if (this.coming >= 0 && this.coming < 1) { this.coming = 0.999; return; } if (!this.started || this.modal || this.film || this.state.event) return; const s = this.state;
    if (this.picking) { const b = this.building(x, y); this.sel = b !== null && b !== churchIndex && size(b) !== 'shed' ? { b } : null; this.sound.play('tap'); this.draw(); return; }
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
    const s = this.state; if (a === 'skip') { this.cut(); return; }
    if (a === 'story' || a === 'free') { this.begin(create(this.nav, { mode: a as Mode, level: this.level, seed: 617 + Math.floor(Math.random() * 9000) }), true); return; }
    if (a === 'continue') { const f = readSave(store.get(SAVE)); if (f) this.begin(f); return; } if (a === 'retry' || a === 'gentle') { const f = readSave(store.get(DAWN)); if (f) { this.begin(f); if (a === 'gentle') this.do({ k: 'gentle' }); } else this.act('story', ''); return; }
    if (a === 'dispatch') { this.save(); location.hash = 'dispatch'; location.reload(); return; } if (a === 'level') this.level = v as Level;
    if (a === 'role') this.role = this.role === v ? null : (v as Role); if (a === 'met') { const n = (this.el('h-modal').querySelector('input') as HTMLInputElement | null)?.value.trim() ?? ''; if (this.role) this.do({ k: 'role', role: this.role, name: n }); this.modal = null; void this.sound.score?.voice('m_which'); } if (a === 'later') this.settleIn();
    if (a === 'who') this.who = this.who === +v ? null : +v; if (a === 'bell') this.do({ k: 'bell' }); if (a === 'guide') this.do({ k: 'guide' }); if (a === 'opening') { this.started = true; this.state = create(this.nav); this.sound.start(); this.play(prologue(this.state, this.hand, () => this.view, this.prefs.calm), () => { this.started = false; this.home(); }); return; }
    if (a === 'vol') { const [k, n] = v.split('|'); this.prefs[k as keyof Volumes] = +n; this.sound.mix({ music: this.prefs.music, voices: this.prefs.voices, effects: this.prefs.effects }); this.keep(); } if (a === 'stay') { this.modal = null; this.do({ k: 'stay' }); this.speed = 1; this.dawnAt = this.time; this.sound.score?.scene('dawn'); this.stage.rig.fly([0, 0], 520, !this.prefs.calm, 0.15, 0.8); if (s.phase === 'day') this.morning(); }
    if (a === 'speed') this.speed = +v; if (a === 'dusk') this.do({ k: 'dusk' }); if (a === 'tool') { if (s.phase !== 'day') return; this.tool = this.tool === v ? null : (v as Kind); this.sel = null; this.tipUntil = 0; this.sound.play('tap'); }
    if (a === 'card') this.do({ k: 'card', card: v as Card }); if (a === 'answer') { this.do({ k: 'answer', a: +v as 0 | 1 }); this.save(); } if (a === 'close') { this.sel = null; }
    if (a === 'modal') { this.modal = (v || null) as Modal; } if (a === 'weak') { const l = lamps(s).sort((x, y) => x.hp / x.max - y.hp / y.max)[0]; if (l && s.phase === 'night') { this.do({ k: 'feed', id: l.id }); } }
    if (a === 'search') this.do({ k: 'search', b: +v }); if (a === 'street') this.do({ k: 'street', b: +v }); if (a === 'cancel') this.do({ k: 'cancel', job: +v }); if (a === 'home') this.do({ k: 'build', kind: 'home', at: B[+v].centroid, b: +v }); if (a === 'switch') this.do({ k: 'switch', id: +v }); if (a === 'remove') { if (this.do({ k: 'remove', id: +v })) this.sel = null; }
    if (a === 'paint') { const [b, c] = v.split('|'); this.do({ k: 'paint', b: +b, color: c }); } if (a === 'mine') { const n = (this.el('h-info').querySelector('input') as HTMLInputElement | null)?.value.trim() || 'Our house'; if (this.do({ k: 'mine', b: +v, name: n })) { this.sound.play('saved'); if (this.picking) { this.settleIn(); return; } this.mineUp = !lostB(s, +v); } }
    if (a === 'fly') { this.modal = null; const q = B.map((b, i) => ({ b, i })).filter((x) => streetOf[x.i] === v), c = q.reduce((p, x) => [p[0] + x.b.centroid[0] / q.length, p[1] + x.b.centroid[1] / q.length], [0, 0]) as [number, number]; this.stage.rig.fly(c, 260, !this.prefs.calm); }
    if (a === 'sound') { this.prefs.sound = v ? v === 'on' : !this.prefs.sound; this.sound.set(this.prefs.sound); this.keep(); } if (a === 'quality') { this.prefs.quality = v as Quality; this.keep(); this.scene(); } if (a === 'text') { this.prefs.text = +v; this.keep(); } if (a === 'calm') { this.prefs.calm = !this.prefs.calm; this.keep(); }
    if (a === 'title') { this.save(); this.started = false; this.film = null; this.picking = false; this.home(); } if (a === 'onward') { this.modal = null; const f: State = { ...s, mode: 'free', phase: 'day', minute: rules.dayStart, day: s.day + 1, scrap: 0, event: null, offer: [], white: s.white.map(() => 0) }; this.begin(f); this.save(); }
    this.draw();
  }
  private home() { this.modal = null; this.queue = []; this.radio = null; this.state = create(this.nav); this.view.settle(this.state); this.haze = 0; this.stage.rig.fly([10, -30], 250, false, -0.5, 0.36); this.stage.rig.snap(); this.sound.score?.scene('title'); }
  private keep() { store.set('tml-prefs', JSON.stringify(this.prefs)); }

  // ---- screen ----
  private put(id: string, html: string | null) {
    if (html && this.finger) html = html.replace(/\bClick\b/g, 'Tap').replace(/\bclick\b/g, 'tap'); const e = this.el(`h-${id}`); if (this.shown.get(id) === (html ?? '')) return; this.shown.set(id, html ?? ''); e.classList.toggle('hide', html === null); if (html === null) { if (id !== 'cur') e.replaceChildren(); return; }
    const t = document.createElement('template'); t.innerHTML = html; morph(e, t.content);
  }
  draw() {
    const s = this.state, on = this.started, w = words; this.root.style.setProperty('--t', String(this.prefs.text)); this.root.classList.toggle('night', on && s.phase === 'night'); this.root.classList.toggle('sel', !!this.sel);
    this.scenes(); this.put('title', on ? null : this.title()); const quiet = !on || !!this.film || this.picking || s.phase === 'won' || this.modal === 'over';
    const heard = this.heard % 2 === 1 && this.heard >= s.day * 2, miles = heard ? w.miles[Math.min(6, s.day - 1)] : s.day === 1 ? 38 : w.miles[Math.min(6, s.day - 2)];
    this.put('sign', quiet ? null : s.mode === 'free' ? `<div><span>Day</span><div class="n">${s.day}</div><span>${homes(s).length} ${homes(s).length === 1 ? 'home' : 'homes'} lit</span></div>` : `<div><span>Miles left</span><div class="n">${miles}</div><span>Night ${s.day}${s.day <= 7 ? ' of 7' : ''}</span></div>`.replace(/^.*$/s, (t) => (s.after ? `<div><span>Nights held</span><div class="n">${s.log.length}</div><span>${clear(s)} standing</span></div>` : t)));
    this.put('mid', quiet ? null : this.clock()); this.put('stock', quiet || s.mode === 'free' ? null : this.stock());
    this.put('corner', quiet ? null : `<button data-a="modal" data-v="streets" aria-label="Find a street">${ICON.pin}<span>Find a street</span></button><button class="sq" data-a="sound" aria-label="Sound ${this.prefs.sound ? 'on' : 'off'}">${ICON[this.prefs.sound ? 'sound' : 'mute']}</button><button class="sq" data-a="modal" data-v="menu" aria-label="Menu">${ICON.menu}</button>`);
    this.put('goal', quiet || s.phase === 'dawn' ? null : this.goal()); if (this.radio && this.time > this.radio.until) this.radio = null;
    this.put('radio', quiet || !this.radio || this.modal || s.phase === 'dawn' ? null : this.radio.lines.map((l) => `<p class="${l.who === 'RADIO' || l.who === 'INÉS' ? 'v' : ''}"><b>${esc(l.who)}</b>${esc(l.text)}</p>`).join('') || null);
    this.put('crew', quiet || s.mode !== 'story' || s.phase !== 'day' ? null : this.crews()); this.put('call', !quiet && s.phase === 'night' && s.call && !this.modal ? `<button data-a="guide"${s.power < 1 ? ' disabled' : ''}><b>${s.call.n} people out here</b>${s.power < 1 ? 'No power left to light their way' : 'Light their way, 1 power'}</button>` : null);
    this.put('info', this.picking && this.sel && !this.modal ? this.pickInfo() : quiet || !this.sel ? null : this.info()); this.put('tray', quiet || s.phase !== 'day' ? (on && !quiet && s.phase === 'night' && s.mode === 'story' ? `<div class="feed"><button class="go" data-a="weak"${s.power < 1 ? ' disabled' : ''}>Feed the weakest light</button><button data-a="bell"${s.rung ? ' disabled' : ''}>${s.bell > 0 ? 'The white has stopped' : s.rung ? 'Bell rung' : 'Ring the bell'}</button><p>${s.power} power left</p></div>` : null) : `<div class="tray">${KINDS.map((k) => { const c = cost(s, k), one = spec(k).one && (s.things.some((t) => t.kind === k) || s.jobs.some((j) => j.kind === k)); return `<button data-a="tool" data-v="${k}" class="${this.tool === k ? 'on' : ''}"${one || (s.mode === 'story' && s.scrap < c) ? ' disabled' : ''} aria-pressed="${this.tool === k}">${ICON[k]}<span>${w.build[k][0]}</span><small>${one ? 'Built' : s.mode === 'free' ? 'Free' : `${c} scrap`}</small></button>`; }).join('')}</div>`);
    this.put('tip', this.picking && !this.modal ? `<b>Which house is yours?</b> This is how it was. Drag to look around, then click it. <span class="row" style="justify-content:center;margin-top:.6em"><button data-a="modal" data-v="streets">Find a street</button><button data-a="later">I'll pick one later</button></span>` : quiet ? null : this.time < this.tipUntil ? esc(this.tipText) : this.tool ? `<b>${w.build[this.tool][0]}.</b> ${w.build[this.tool][1]} <span class="dim">${this.tool === 'home' ? (s.mode === 'free' ? 'Click any house.' : `Click a house you've searched. ${waiting(s)} people need a place.`) : this.ties ? `Strung to ${this.ties} ${this.ties === 1 ? 'light' : 'lights'}.` : 'Click open ground.'}</span>` : null);
    this.put('modal', this.dialog());
  }
  /** Captions, title cards and the dark over a scene. */
  private scenes() {
    const f = this.film, e = this.el('h-film'), q = (k: string) => e.querySelector<HTMLElement>(k)!; e.classList.toggle('hide', !f); this.root.classList.toggle('scene', !!f); if (!f) { this.put('cap', null); this.put('big', null); this.put('slip', null); this.put('pins', null); return; }
    this.put('cap', f.caption ? `<p><b>${esc(f.caption[0] === 'RADIO' ? 'THE RADIO' : f.caption[0])}</b>${esc(f.caption[1]).replace(/\w+-[\w-]+/g, '<span style="white-space:nowrap">$&</span>')}</p>` : null); this.put('big', f.title ? `<h1 class="${f.name}">${esc(f.title[0])}</h1><p>${esc(f.title[1])}</p>` : null); this.put('slip', f.card || null); this.put('pins', f.pins.length ? f.pins.map((p) => `<div class="mile"><b>${p.text[0]}</b>${p.text[1]}</div>`).join('') : null); q('.dn').className = `dn${f.name === 'lotto' ? ' hide' : ''}`; q('.up').className = `up${f.name === 'lotto' ? ' hide' : ''}`;
  }
  private crews() {
    const s = this.state; return s.crews.map((c) => { const l = lead(c), j = s.jobs.find((q) => q.id === c.job), kids = s.jobs.filter((q) => q.who === c.id && q.id !== c.job).length; return `<button data-a="who" data-v="${c.id}" class="p ${this.who === c.id ? 'on' : ''}" aria-pressed="${this.who === c.id}"><b>${l.name}</b><small>${this.who === c.id ? 'Gets the next job' : j ? (c.path.length ? 'On the way' : j.kind === 'search' ? 'Searching' : 'Building') + (kids ? `, ${kids} waiting` : '') : (words.leads as unknown as Record<string, string[]>)[l.name][0]}</small></button>`; }).join('');
  }
  private pickInfo(): string { const b = this.sel!.b!; return `<button class="x" data-a="close" aria-label="Close">✕</button><h3>${words.size[size(b)]}</h3><p class="dim">${esc(streetOf[b])}</p><p style="margin-top:.6em">${lostB(this.state, b) ? 'The white has this one now. Get it back.' : 'This one is still standing.'} Your house holds twice as long as any other.</p><input type="text" maxlength="24" placeholder="Our house" aria-label="Name this house" style="margin-top:.7em"><button class="w go" data-a="mine" data-v="${b}">This one is mine</button>`; }
  private title() {
    const f = readSave(store.get(SAVE)), m = (a: string, t: string, d: string, go = false) => `<button data-a="${a}" class="${go ? 'go' : ''}"><b>${t}</b><span>${d}</span></button>`;
    return `<div><h1>Two Miles Left</h1><p class="lead">${words.tagline}</p><div class="modes">${f ? m('continue', 'Keep going', f.mode === 'story' ? `Night ${f.day}. ${f.people} people, ${clear(f)} buildings still standing.` : `Day ${f.day} of your own Laredo.`, true) : ''}${m('story', f ? 'Start Seven Nights over' : 'Seven Nights', 'The story. Search houses by day, keep the lights on by night, and find out who is on the radio. Seven nights, about 45 minutes.', !f)}${m('free', 'Build freely', 'No white, no limits. Take the real streets and make them into what you want.')}${f ? '' : m('dispatch', 'Dispatch', 'The slower, deeper one. Run crews, routes and power for a single evening.')}</div>
<div class="lv"><span class="dim">Seven Nights is</span>${(['easy', 'normal', 'hard'] as Level[]).map((l) => `<button data-a="level" data-v="${l}" class="${this.level === l ? 'on' : ''}" aria-pressed="${this.level === l}">${{ easy: 'Gentle', normal: 'Tense', hard: 'Cruel' }[l]}</button>`).join('')}<button data-a="modal" data-v="how">How it works</button><button data-a="opening">Watch the opening</button>${f ? '<button data-a="dispatch">Play Dispatch instead</button>' : ''}</div><p class="fine">${words.fiction} Map © OpenStreetMap contributors and Microsoft Global ML Building Footprints, ODbL.</p></div>`;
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
    const s = this.state, g = words.goals, kind = words.kinds[s.kind], night = say(kind[1], { side: words.side[s.side] }), tonight = `<p class="tonight"><b>Tonight: ${kind[0].toLowerCase()}</b>${night}${sees(s) ? ' The red line is where it will stand by morning.' : ''}</p>`, h = (k: keyof typeof g, v: Record<string, string | number> = {}) => `<h3>${say(g[k][0], v)}</h3><p>${say(g[k][1], { ...v, night: '' })}</p>${s.mode === 'story' && s.phase === 'day' && (s.day > 1 || s.tally.searched) ? tonight : ''}`;
    if (s.mode === 'free') return h('free'); if (s.phase === 'night') return lamps(s).some((l) => l.hp < l.max * 0.9) ? h('night') : h('steady');
    const d = { north: [0, 1], east: [1, 0], south: [0, -1], west: [-1, 0] }[s.side], covered = [...s.things.filter((t) => spec(t.kind).r).map((t) => t.at), ...s.jobs.filter((j) => j.kind !== 'search').map((j) => j.at)].some((p) => p[0] * d[0] + p[1] * d[1] > 70);
    if (s.day === 1 && s.tally.searched + s.jobs.length < 2) return h('search'); if (s.day <= 2 && s.towels.some((t) => !s.jobs.some((j) => j.b === t.b))) return h('towel'); if (!covered && s.scrap >= cost(s, 'lamp')) return h('lamp', { side: words.side[s.side] });
    if (s.rations + made(s).rations < eats(s) && s.minute > 620) return h('food', { have: s.rations + made(s).rations, need: eats(s) }); if (s.power < burns(s)) return h('power', { have: s.power, need: burns(s) });
    if (s.day > 1 && s.things.filter((t) => t.kind === 'lamp' || t.kind === 'tower').length > 1 && !strings(lamps(s, true)).length) return h('string'); if (s.after) return h('after'); if (s.day >= 5) return h('road', { lit: Math.round(roadLit(s, true) * 100), need: Math.round(rules.roadNeeded[s.level] * 100) }); if (waiting(s) >= 4 && homes(s).length < 2 + s.day && s.scrap >= 2 && s.searched.length > 3) return h('home'); return h('dusk');
  }
  private info(): string {
    const s = this.state, x = '<button class="x" data-a="close" aria-label="Close">✕</button>', b = this.sel!.b, btn = (a: string, v: string | number, t: string, sub = '', cls = '', off = false) => `<button class="w ${cls}" data-a="${a}" data-v="${v}"${off ? ' disabled' : ''}>${t}${sub ? `<small>${sub}</small>` : ''}</button>`;
    if (b === undefined) { const t = s.things.find((q) => q.id === this.sel!.id); if (!t) { this.sel = null; return ''; } const w = words.build[t.kind]; return `${x}<h3>${w[0]}</h3><p>${w[1]}</p>${spec(t.kind).burn && s.mode === 'story' ? btn('switch', t.id, t.on ? 'Leave it dark tonight' : 'Light it tonight', t.on ? `Saves ${spec(t.kind).burn} power` : `Burns ${spec(t.kind).burn} power`) : ''}${btn('remove', t.id, 'Take it down', s.mode === 'story' ? `+${Math.floor(cost(s, t.kind) / 2)} scrap` : '')}`; }
    if (b === churchIndex) return `${x}<h3>Church of the Crossroads</h3><p>The generator here never quits. ${s.people} people, ${waiting(s)} without a home of their own. If this light goes out, that's the end.</p>`;
    const k = size(b), job = s.jobs.find((j) => j.b === b), home = homes(s).find((t) => t.b === b), searched = s.searched.includes(b), towel = s.towels.find((t) => t.b === b), mine = s.mine?.b === b; let h = `${x}<h3>${mine ? esc(s.mine!.name) : words.size[k]}</h3><p class="dim">${esc(streetOf[b])}</p>`;
    if (towel) h += `<p style="margin-top:.4em"><b class="bad" style="color:var(--lamp)">Orange towel.</b> Somebody's alive in there.</p>`;
    if (home) h += `<p style="margin-top:.4em">Four people live here. The porch light holds the white for free.</p>`; else if (job) h += `${(() => { const c = s.crews.find((q) => q.job === job.id); return `<p style="margin-top:.4em">${c ? `${lead(c).name} is on it.` : job.who ? `Waiting for ${lead({ id: job.who }).name}.` : 'Waiting for a crew.'}</p>`; })()}` + btn('cancel', job.id, 'Call it off', job.kind === 'search' ? 'Searching' : 'Moving in'); else if (!searched && s.mode === 'story') { const no = refuse(s, this.nav, { k: 'search', b }); h += btn('search', b, 'Search it', no ? (words.why as Record<string, string>)[no] : `${{ shed: 'Mostly scrap', house: 'Food, scrap, maybe batteries', hall: 'A lot of everything. Takes most of a morning.' }[k]}`, 'go', !!no); }
    if (searched && s.mode === 'story' && !home && !job) { const f = finds(s, b), got = (['rations', 'scrap', 'power'] as const).filter((q) => f[q]).map((q) => `${f[q]} ${q}`).join(', '); h += `<p style="margin-top:.4em" class="dim">Searched. ${got ? `Gave you ${got}.` : 'There was nothing.'}</p>`; }
    if (!home && !job && k !== 'shed' && (searched || s.mode === 'free')) { const no = refuse(s, this.nav, { k: 'build', kind: 'home', at: B[b].centroid, b }); h += btn('home', b, s.mode === 'free' ? 'Light this house' : 'Move a family in', no ? (words.why as Record<string, string>)[no] : s.mode === 'free' ? '' : `${cost(s, 'home')} scrap, 4 people`, 'go', !!no); }
    if (s.mode === 'story') { const n = street(s, this.nav, b).length; if (n > 1) h += btn('street', b, `Search ${n} more on ${esc(streetOf[b])}`); }
    if (home || s.mode === 'free') h += `<p style="margin-top:.8em">Paint it</p><div class="sw">${PAINT.map((c) => `<button data-a="paint" data-v="${b}|${s.paint[b] === c ? '' : c}" class="${s.paint[b] === c ? 'on' : ''}" style="background:${c}" aria-label="Paint ${c}"></button>`).join('')}</div>`;
    if (!mine && k !== 'shed') h += `<p style="margin-top:.8em">Know this one? Name it and it's yours. Your house holds twice as long.</p><input type="text" maxlength="24" placeholder="Abuela's house" aria-label="Name this house">${btn('mine', b, s.mine ? 'Make this one mine instead' : 'This one is mine')}`; return h;
  }
  private dialog(): string | null {
    const s = this.state, w = words, box = (t: string, wide = false) => `<div class="box p ${wide ? 'wide' : ''}">${t}</div>`; if (this.modal && PAGES.includes(this.modal)) return box(this.pages(), true);
    if (!this.started || this.film) return null;
    if (this.modal === 'who') return box(`<h2>You've got the lights now</h2><p>Mara would like to know who they're talking to.</p><label style="display:block;margin-top:1em">Your name, if you want to give it<input type="text" maxlength="20" autocomplete="off" aria-label="Your name" style="margin-top:.35em"></label><p style="margin-top:1em">What did you do, before?</p><div class="two roles">${ROLES.map((k) => `<button data-a="role" data-v="${k}" class="${this.role === k ? 'on' : ''}" aria-pressed="${this.role === k}"><b>${w.roles[k][0]}</b><small>${w.roles[k][1]}</small></button>`).join('')}</div><div class="row"><button class="go" data-a="met">${this.role ? 'That was me' : "I'd rather not say"}</button></div>`);
    if (this.modal === 'streets') return box(`<h2>Find a street</h2><p class="dim">Every street here is real. Go find one you know, then click a house to name it yours.</p><div class="list">${STREETS.map((n) => { const q = B.map((_, i) => i).filter((i) => streetOf[i] === n); return { n, q, c: q.filter((i) => this.picking || !lostB(s, i)).length }; }).sort((a, b) => +!a.c - +!b.c).map(({ n, q, c }) => `<button data-a="fly" data-v="${esc(n)}">${esc(n)}<small>${c ? `${c} of ${q.length} standing` : 'Under the white'}</small></button>`).join('')}</div><div class="row"><button data-a="modal" data-v="">Close</button></div>`, true);
    if (this.modal === 'over') return `<div class="box p wide low">${this.ending()}</div>`;
    if (s.event) { const e = w.events[s.event] as [string, string, string[], string[]]; return box(`<h2>${e[0]}</h2><p>${e[1]}</p><div class="two">${[e[2], e[3]].map((q, i) => `<button data-a="answer" data-v="${i}"${refuse(s, this.nav, { k: 'answer', a: i as 0 | 1 }) ? ' disabled' : ''}>${q[0]}<small>${q[1]}</small></button>`).join('')}</div>`); }
    if (s.phase === 'dawn' && s.dawn) { if (this.time - this.dawnAt < (this.prefs.calm ? 0 : 1.8)) return null;
      const d = s.dawn, t = w.dawn, line: string[] = []; line.push(d.lost ? `<span class="bad">${say(d.lost === 1 ? t.lost1 : t.lost, { n: d.lost })}</span>` : `<span class="good">${t.held}</span>`); if (d.back) line.push(say(t.back, { n: d.back })); if (d.home) line.push(`<span class="good">${say(t.home, { n: d.home })}</span>`); if (d.gone) line.push(`<span class="bad">${say(t.gone, { n: d.gone })}</span>`); line.push(d.left ? `<span class="bad">${say(t.hungry, { n: d.left })}</span>` : say(t.ate, { n: d.ate }));
      if (s.role && (d.day === 2 || d.day === 4)) line.push(`</p><p>${say(w.notes[s.role][d.day / 2 - 1])}`);
      return box(`<h2>Morning after night ${d.day}</h2><p>${line.join(' ')}</p><div class="draw"><p>Eli's lotería deck is missing most of its cards. Draw one. It stays with you. Three in a row on your board and every light holds longer for good.</p>${this.board(s.offer)}</div><div class="cards">${s.offer.map((c) => `<button data-a="card" data-v="${c}">${cardArt(c)}<b>${w.cards[c][0]}</b><span>${w.cards[c][1]}</span>${closes(s, c) ? '<em>Makes three in a row</em>' : s.tabla.includes(c) ? '<em class="on">On your board</em>' : ''}</button>`).join('')}</div>`, true);
    }
    return null;
  }
  private ending() {
    const s = this.state, w = words, tally = `<p class="dim">${s.day} ${s.day === 1 ? 'night' : 'nights'}. ${s.tally.rescued} people found, ${s.tally.searched} buildings searched, ${s.found.length} things worth keeping. At its widest, ${s.tally.best} of ${B.length} buildings.</p>`;
    if (s.phase === 'won') return `<h2>${w.won.title}</h2><div class="story" style="margin-top:.8em">${w.won.lines.map(([n, t]) => `<p>${n ? `<b>${esc(n)}</b>` : ''}${esc(t)}</p>`).join('')}${s.mine ? `<p>${say(lostB(s, s.mine.b) ? w.won.mineLost : w.won.mine, { name: s.mine.name })}</p>` : ''}</div>${tally}${s.role ? `<p>${w.ending[s.role]}${s.name ? ` Thank you, ${esc(s.name)}.` : ''}</p>` : ''}${this.wall()}<div class="row"><button class="go" data-a="stay">Leave it on. Keep holding nights</button><button data-a="onward">Keep building in peace</button><button data-a="title">Back to the start</button></div>`;
    return `<h2>${w.lost[0]}</h2><p>${w.lost[1]}</p>${tally}${this.wall()}<div class="row"><button class="go" data-a="retry">Try again from the last morning</button><button data-a="gentle">Try that night again, gentler</button><button data-a="title">Back to the start</button></div>`;
  }
  private board(offer: Card[] = []) { const s = this.state, won = new Set(lines(s).flat()); return `<div class="tabla" role="img" aria-label="Your board: ${s.tabla.filter((c) => s.cards.includes(c)).length} of 9 covered">${s.tabla.map((c, i) => `<i class="${s.cards.includes(c) ? 'bean' : ''}${won.has(i) ? ' won' : ''}${offer.includes(c) ? ' may' : ''}">${cardArt(c)}</i>`).join('')}</div>`; }
  /** What really happened, night by night. */
  private wall() { const s = this.state; return s.log.length ? `<h3 style="margin-top:1em">On the church wall</h3><div class="keep">${s.log.map((p) => `<p><b>Night ${p.day}.</b> ${esc(page(p))}</p>`).join('')}</div>` : ''; }
  private pages(): string {
    const s = this.state, on = this.started, w = words, tabs: [Modal, string][] = on ? [['menu', 'Menu'], ['how', 'How it works'], ...(s.mode === 'story' ? ([['story', 'Story so far'], ['people', "Who's who"], ['board', 'Your cards']] as [Modal, string][]) : [])] : [['how', 'How it works'], ['menu', 'Settings']];
    const bar = `<div class="tabs">${tabs.map(([k, t]) => `<button data-a="modal" data-v="${k}" class="${this.modal === k ? 'on' : ''}" aria-pressed="${this.modal === k}">${t}</button>`).join('')}</div>`, back = `<div class="row"><button class="go" data-a="modal" data-v="">${on ? 'Back to the game' : 'Close'}</button>${on ? '<button data-a="title">Leave to the title</button>' : ''}</div>`;
    const told = (ids: string[]) => ids.map((id) => `<p><b>${esc(LINES[id][0])}</b>${esc(LINES[id][1])}</p>`).join('');
    if (this.modal === 'how') return `${bar}<h2>${w.tagline}</h2><div class="steps">${w.how.map(([t, d], i) => `<div><span class="n">${i + 1}</span><h3>${t}</h3><p>${d}</p></div>`).join('')}</div><p><b>To win:</b> on night seven or after, have International Boulevard lit from the church to the top of the map when the sun comes up. <b>To lose:</b> let the church go dark.</p><h3 style="margin-top:1.1em">When you want more to think about</h3><div class="keep">${w.deep.map(([t, d]) => `<p><b>${t}.</b> ${d}</p>`).join('')}</div>${back}`;
    if (this.modal === 'story') { const days: string[] = [`<h3>Before</h3>${told(['pro1', 'pro2', 'pro3', 'pro4', 'pro5', 'pro6', 'pro7', 'pro8', 'i_pro'])}`]; for (let d = 1; d <= Math.min(s.day, 8) && !(s.after && d > 7); d++) { const p = s.log.find((q) => q.day === d); days.push(`<h3>Day ${d}</h3>${told(w.morning[d - 1])}${s.day > d || this.heard >= d * 2 + 1 ? told(w.radio[d - 1]) : ''}${p ? `<p class="dim">${esc(page(p))}</p>` : ''}`); } return `${bar}<div class="story said">${days.reverse().join('')}</div>${s.found.length ? `<h3 style="margin-top:1.2em">Things worth keeping</h3><div class="keep">${s.found.map((_, i) => `<p>${esc(w.keepsakes[i])}</p>`).join('')}</div>` : ''}${back}`; }
    if (this.modal === 'people') { const known = s.day > 6 || (s.day === 6 && !this.film), all = Object.entries(w.leads as unknown as Record<string, string[]>).map(([n, d], i) => `<p><b>${n}.</b> ${d[1]} <span class="dim">${d[0]}.${s.crews.length > i ? '' : ' Not out with a crew yet.'}</span></p>`); all.push(`<p><b>${w.caller[known ? 2 : 0]}.</b> ${w.caller[known ? 3 : 1]}</p>`); if (s.role) all.unshift(`<p><b>${esc(s.name || 'You')}.</b> “${w.roles[s.role][0]}.” ${w.roles[s.role][1]}${s.mine ? ` Your house: ${esc(s.mine.name)}, ${esc(streetOf[s.mine.b])}.` : ''}</p>`); return `${bar}<div class="keep">${all.join('')}</div>${back}`; }
    if (this.modal === 'board') return `${bar}<div class="draw"><p>Beans mark the cards you've drawn. Three in a row, any direction, and every light holds a fifth longer for the rest of the game. ${lines(s).length ? `You have ${lines(s).length} so far.` : ''}</p>${this.board()}</div>${s.cards.length ? `<div class="keep">${s.cards.map((c) => `<p><b>${w.cards[c][0]}.</b> ${w.cards[c][1]}</p>`).join('')}</div>` : '<p class="dim">You draw one card every sunrise.</p>'}${back}`;
    return `${bar}${this.menu()}${back}`;
  }
  private menu() {
    const p = this.prefs, pick = (a: string, v: string, now: string, t: string) => `<button data-a="${a}" data-v="${v}" class="${v === now ? 'on' : ''}" aria-pressed="${v === now}">${t}</button>`;
    const vol = (k: keyof Volumes, t: string) => `<div class="row set"><span>${t}</span>${pick('vol', `${k}|0`, `${k}|${p[k]}`, 'Off')}${pick('vol', `${k}|0.5`, `${k}|${p[k]}`, 'Low')}${pick('vol', `${k}|1`, `${k}|${p[k]}`, 'Full')}</div>`;
    return `<div class="row set"><span>Sound</span>${pick('sound', 'off', p.sound ? 'on' : 'off', 'Off')}${pick('sound', 'on', p.sound ? 'on' : 'off', 'On')}</div>${vol('music', 'Music')}${vol('voices', 'Voices')}${vol('effects', 'Effects')}<div class="row set"><span>Picture</span>${pick('quality', 'low', p.quality, 'Fast')}${pick('quality', 'medium', p.quality, 'Good')}${pick('quality', 'high', p.quality, 'Best')}</div><div class="row set"><span>Text</span>${pick('text', '1', String(p.text), 'Normal')}${pick('text', '1.2', String(p.text), 'Large')}${pick('text', '1.4', String(p.text), 'Larger')}</div><div class="row set"><span>Motion</span><button data-a="calm" class="${p.calm ? 'on' : ''}" aria-pressed="${p.calm}">Less motion</button></div>
<h3 style="margin-top:1.2em">Controls</h3><p>Drag to move, scroll or pinch to zoom, right-drag or Q and E to turn. 1 to 9 pick something to build, F feeds the weakest light, B rings the bell, G lights the way for somebody at the edge, space pauses, Escape skips a scene.</p><p class="dim" style="margin-top:.8em">Your game saves itself in this browser. ${words.fiction} Map © OpenStreetMap contributors and Microsoft Global ML Building Footprints, under ODbL. Three.js, MIT. Barlow typeface, OFL. Music, voices and four sound effects were made with ElevenLabs. No real person's voice is imitated.</p>`;
  }
  private names() {
    const host = this.el('h-names'), seen = new Map<string, EN[]>();
    for (const r of [...district.roads].sort((a, b) => b.points.length - a.points.length)) { if (!r.name || r.width <= 5) continue; const i = Math.max(1, Math.floor(r.points.length / 2)), a = r.points[i - 1], b = r.points[i], m: EN = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if ((seen.get(r.name) ?? []).some((q) => Math.hypot(q[0] - m[0], q[1] - m[1]) < 260)) continue; seen.set(r.name, [...(seen.get(r.name) ?? []), m]); const e = document.createElement('div'); e.className = 'st'; e.textContent = r.name; host.append(e); this.signs.push({ el: e, a, b }); }
  }
  /** Everything pinned to a place on the map follows the camera here. */
  private follow() {
    const s = this.look(), show = this.started && !this.film && s.phase !== 'won' && this.modal !== 'over' && this.modal !== 'who', d = this.stage.rig.dist, used: [number, number][] = [];
    for (const q of this.signs) {
      const m: EN = [(q.a[0] + q.b[0]) / 2, (q.a[1] + q.b[1]) / 2], p = this.stage.project(m, 0.5); let ok = show && !p.off && d < 640 && d > 60 && !isWhite(s, m); if (ok && used.some((u) => Math.abs(u[0] - p.x) < 118 && Math.abs(u[1] - p.y) < 30)) ok = false; q.el.style.visibility = ok ? 'visible' : 'hidden'; if (!ok) continue; used.push([p.x, p.y]);
      const x = this.stage.project(q.a, 0.5), y = this.stage.project(q.b, 0.5); let a = Math.atan2(y.y - x.y, y.x - x.x); if (a > 1.571) a -= Math.PI; if (a < -1.571) a += Math.PI; q.el.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) translate(-50%,-50%) rotate(${a.toFixed(3)}rad)`; q.el.style.opacity = s.phase === 'night' ? '.55' : '.92';
    }
    this.floats = this.floats.filter((f) => { if (this.time > f.until) { f.el.remove(); return false; } const p = this.stage.project(f.at, 9); f.el.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px)`; f.el.style.visibility = p.off ? 'hidden' : 'visible'; return true; });
    const f = this.film; if (f) { const e = this.el('h-film'); (e.querySelector('.veil') as HTMLElement).style.opacity = f.veil.toFixed(3); (e.querySelector('.black') as HTMLElement).style.opacity = Math.min(1, f.black).toFixed(3); const el = this.el('h-pins').children; f.pins.forEach((q, i) => { const p = this.stage.project(q.at, 46), h = el[i] as HTMLElement | undefined; if (h) { h.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) translate(-50%,-50%) scale(${(1 - i * 0.14).toFixed(2)})`; h.style.visibility = p.off ? 'hidden' : 'visible'; } }); }
    if (s.call && show) { const p = this.stage.project(s.call.at, 9), e = this.el('h-call'), w = Math.min(130, innerWidth / 2 - 10), top = innerWidth < 760 ? 230 : 130; e.style.transform = `translate(${clampTo(p.x, w, innerWidth - w).toFixed(1)}px,${clampTo(p.y, top, innerHeight - 170).toFixed(1)}px) translate(-50%,-100%)`; }
    let n = 0; if (show && s.phase === 'night' && s.mode === 'story') for (const l of lamps(s)) { const k = l.hp / l.max; if (k > 0.9) continue; const p = this.stage.project(l.at, l.id === 0 ? 14 : 10); if (p.off) continue; let e = this.bars[n]; if (!e) { e = document.createElement('div'); e.innerHTML = '<i></i>'; this.el('h-bars').append(e); this.bars.push(e); } n++; e.className = `bar${k < 0.35 ? ' low' : ''}`; e.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px)`; (e.firstChild as HTMLElement).style.width = `${Math.max(4, k * 100)}%`; } for (let i = n; i < this.bars.length; i++) this.bars[i].className = 'hide';
    this.cursor();
  }
  private cursor() {
    if (this.frames % 4) return; const s = this.state, h = this.hover; let t: string | null = null;
    if (h && !this.touch && this.started && !this.modal && !this.film && !this.picking && !s.event && s.phase === 'day' && (!this.tool || this.tool === 'home')) {
      const b = this.building(h.x, h.y); if (b !== null && !lostB(s, b)) { const home = homes(s).some((q) => q.b === b), job = s.jobs.some((j) => j.b === b), c: Command = this.tool === 'home' ? { k: 'build', kind: 'home', at: B[b].centroid, b } : { k: 'search', b }, no = refuse(s, this.nav, c); const line = b === churchIndex ? 'The light that never goes out' : this.tool === 'home' ? (no ? (words.why as Record<string, string>)[no] : 'Click to move a family in') : home ? 'Lived in' : job ? 'Crew assigned' : s.mode === 'free' ? 'Click to light or paint it' : no ? (words.why as Record<string, string>)[no] : 'Click to send a crew'; t = `<b>${b === churchIndex ? 'The church' : s.mine?.b === b ? esc(s.mine.name) : `${words.size[size(b)]}, ${esc(streetOf[b])}`}</b>${line}`; }
      this.stage.renderer.domElement.style.cursor = t ? 'pointer' : 'grab';
    } else this.stage.renderer.domElement.style.cursor = this.tool ? 'crosshair' : 'grab';
    this.put('cur', t); if (t && h) this.el('h-cur').style.transform = `translate(${Math.min(innerWidth - 250, h.x + 16)}px,${Math.min(innerHeight - 70, h.y + 18)}px)`;
  }
  where(b: number): EN { return B[b].centroid; }
  /** For tests: run the clock without waiting for it. */
  stepOnce() { this.tick(); }
}
