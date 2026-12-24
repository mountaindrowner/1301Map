import { type EN, type SiteId, district, siteBuilding, siteByBuilding } from './geo/geo';
import { Nav, type Travel } from './geo/nav';
import { type City, buildCity } from './render/City';
import { Living, siteIndex, unitAt } from './render/Living';
import { type Quality, Stage } from './render/Stage';
import { autosave, list, pack, verify, write } from './save';
import { loadMinutes, preview, travel, workMinutes } from './sim/orders';
import { command, create, step } from './sim/step';
import type { Command, CrewId, FacilityKind, Inv, Policy, Resource, State, Unit } from './sim/types';
import { balance, capacityOf, isHeat, speedOf, sum, unit } from './sim/world';
import { type Draft, actionsFor, defaultDraft, toCommand } from './ui/actions';
import { type Modal, UI } from './ui/ui';
import { err, fill, reportText, siteName, tr } from './ui/text';

export interface Settings { quality: Quality; text: number; pause: boolean; motion: boolean; contrast: boolean }
const loadSettings = (): Settings => {
  let s = {} as Partial<Settings>; try { s = JSON.parse(localStorage.getItem('tml-settings') ?? '{}'); } catch { /* first run */ }
  const small = Math.min(innerWidth, innerHeight) < 600 || matchMedia('(pointer:coarse)').matches;
  return { quality: small ? 'low' : 'high', text: 1, pause: false, contrast: false, motion: matchMedia('(prefers-reduced-motion: reduce)').matches, ...s };
};

export class Game {
  readonly nav = new Nav(district); state: State; settings = loadSettings();
  stage!: Stage; city!: City; living!: Living; ui: UI;
  started = false; caption = false; speed = 0; selected: SiteId | null = null; hover: SiteId | null = null; draft: Draft | null = null; follow: string | null = null;
  private acc = 0; private last = performance.now(); private clock = 0; private savedAt = 0; private dawn = -1; private seen = 0; private uiAt = 0; private focus: EN = [0, 0]; private resume = 1;

  constructor(private host: HTMLElement) {
    this.state = create(this.nav); this.view(); this.ui = new UI(this);
    this.stage.rig.fly([10, -48], 128, false, 0.12, 0.62); this.stage.rig.snap();
    list().then((l) => { this.ui.saves = l; }).catch(() => {});
    addEventListener('keydown', (e) => this.key(e)); document.addEventListener('visibilitychange', () => { if (document.hidden && this.speed) { this.resume = this.speed; this.speed = 0; } this.last = performance.now(); });
    requestAnimationFrame(() => this.frame());
  }
  private view() {
    if (this.stage) { this.stage.renderer.dispose(); this.stage.renderer.domElement.remove(); }
    const low = this.settings.quality === 'low', old = this.stage?.rig;
    this.stage = new Stage(this.host, this.settings.quality); this.city = buildCity(district, this.nav, low); this.living = new Living(this.nav, this.city, low);
    this.stage.scene.add(this.city.group, this.living.group); if (old) { this.stage.rig.fly([old.target.x, -old.target.z], old.dist, false, old.yaw, old.pitch); this.stage.rig.snap(); }
    this.pointer(this.stage.renderer.domElement);
  }

  // ---- time ----
  private frame() {
    requestAnimationFrame(() => this.frame());
    const now = performance.now(), dt = Math.min(0.1, (now - this.last) / 1000); this.last = now; this.clock += dt;
    if (this.started && this.speed && this.ui.modal !== 'party') {
      const c = balance.clock; this.acc += (dt * this.speed * (this.state.tick < c.slowMinutes ? c.slowRate : c.rate)) / 60;
      // A slow frame may owe time, but never more than a few ticks of it.
      for (let n = 0; this.acc >= 1 && n < 6; n++) { this.acc--; this.react(step(this.state, this.nav)); if (!this.speed) { this.acc = 0; break; } }
      if (this.acc > 1) this.acc = 1;
    }
    const s = this.state, rig = this.stage.rig, calm = this.settings.motion;
    if (this.follow) { const u = s.units.find((x) => x.id === this.follow); if (u) rig.fly(unitAt(u, this.acc).p); }
    this.keysHeld(dt); rig.update(dt);
    if (calm && !this.started) rig.snap();
    this.stage.light((balance.clock.startMinute + s.tick + Math.min(1, this.acc)) % 1440, isHeat(s) ? 1 : 0, calm ? 0 : this.clock);
    this.city.uniforms.night.value = this.stage.night; this.city.uniforms.time.value = this.clock;
    this.living.update(s, Math.min(1, this.acc), this.clock, dt, this.stage.night, calm); this.overlay();
    this.stage.render(); this.ui.place();
    if (now - this.uiAt > 90) { this.uiAt = now; this.ui.render(); }
  }
  private overlay() {
    const s = this.state, keep = new Set<string>();
    this.living.ring('select', this.selected, '#ffaa31', this.settings.motion ? 0 : this.clock); this.living.ring('hover', this.hover && this.hover !== this.selected ? this.hover : null, '#24ccbc', 0);
    for (const u of s.units) if (u.path) { keep.add(u.id); this.living.ribbon(u.id, u.path, u.kind === 'crew' ? '#ffaa31' : '#24ccbc', u.kind === 'crew' ? 0.7 : 0.4, true); }
    const p = this.draftRoute(); if (p) { keep.add('draft'); this.living.ribbon('draft', p, '#fff0c8', 0.95, false); }
    this.living.hideRibbons(keep);
  }
  private routeKey = ''; private routePts: EN[] | null = null;
  private draftRoute(): EN[] | null {
    if (!this.draft) { this.routeKey = ''; return null; }
    const key = JSON.stringify([toCommand(this.draft), unit(this.state, this.draft.crews[0]).pos]);
    if (key !== this.routeKey) { this.routeKey = key; const p = preview(this.state, this.nav, toCommand(this.draft)); this.routePts = p.error ? null : p.route; }
    return this.routePts;
  }
  private react(stops: string[]) {
    const s = this.state;
    for (const r of s.reports) if (r.tick === s.tick && r.state === 'open') {
      this.ui.toast(`Radio: ${reportText(r).title}`);
      if (this.settings.pause) this.setSpeed(0); else if (this.speed > 1) this.speed = 1;
    }
    for (const e of s.events) if (e.n > this.seen) { this.seen = e.n; if (e.kind === 'dark') this.ui.toast(fill('Power cut at {site}.', { site: e.site })); if (e.kind === 'served') this.ui.toast(tr.log.settled.replace('{n}', String(s.settlement?.rows.reduce((a, r) => a + r.households, 0)))); if (e.kind === 'missed') { this.ui.toast(tr.log['settled-short']); if (this.speed > 1) this.speed = 1; } }
    if (stops.includes('party')) { this.ui.modal = 'party'; this.follow = null; this.selected = null; this.draft = null; this.stage.rig.fly([12, -58], 190, !this.settings.motion, 0.25, 0.66); void this.save(); }
    const c = balance.clock, day = Math.floor((s.tick + c.startMinute - 390) / 1440);
    if (day !== this.dawn) { if (this.dawn !== -1) void this.save(); this.dawn = day; }
    if (performance.now() - this.savedAt > 300000) void this.save();
  }
  skip() {
    if (!this.started) return;
    this.acc = 0;
    for (let i = 0; i < 360; i++) {
      const stops = step(this.state, this.nav); this.react(stops);
      if (stops.length) { this.speed = 0; const w = stops.includes('party') ? '' : stops.includes('missed') ? 'Somebody went short.' : stops.includes('power') ? 'A service lost power.' : stops.includes('report') ? 'The radio has news.' : 'A crew is free.'; if (w) this.ui.toast(`Skipped ${i + 1} minutes. ${w}`); return; }
    }
    this.speed = 0; this.ui.toast('Skipped six hours. Nothing needed you.');
  }
  /** Advance exactly one game minute while paused. */
  stepOnce() { this.acc = 0; this.react(step(this.state, this.nav)); }
  setSpeed(n: number) { if (n) this.resume = n; this.speed = n; }

  // ---- orders ----
  send(cmd: Command): boolean { const why = command(this.state, this.nav, cmd); if (why) this.ui.toast(err(why)); return !why; }
  eta(u: Unit): number {
    let t = 0, pos = u.pos, how: Travel = u.vehicle;
    u.steps.forEach((st, i) => {
      if (st.k === 'go') { t += Math.ceil((i === 0 && u.path ? u.pathCm - u.doneCm : (travel(this.nav, pos, st.site, how, st.via)?.length ?? 0) * 100) / speedOf(how)); pos = this.nav.access[st.site]; }
      if (st.k === 'take') how = st.vehicle; if (st.k === 'load' || st.k === 'loadall') t += loadMinutes(u) - (i ? 0 : u.t); if (st.k === 'board') t += 5; if (st.k === 'unload') t += 1;
      if (st.k === 'work') t += Math.ceil(workMinutes(this.state, st.job, [u.id]) * (1 - (this.state.jobs[st.job]?.progress ?? 0) / 100000));
    });
    return t;
  }
  select(id: SiteId | null, look = false) { this.selected = id; this.draft = null; if (id && look) { this.follow = null; this.focus = siteBuilding(id).centroid; this.stage.rig.fly(this.focus, Math.min(this.stage.rig.dist, 190)); } }
  plan(actionId: string, crew?: CrewId) {
    if (!this.selected) return;
    const a = actionsFor(this.state, this.selected).find((x) => x.id === actionId && !x.why); if (!a) return;
    this.draft = this.draft?.action.id === actionId && !crew ? null : defaultDraft(this.state, a, crew);
    // First-order pause: nothing moves until the player has decided.
    if (this.state.flags.firstOrder === undefined) this.speed = 0;
  }
  dropCrew(id: CrewId, x: number, y: number) {
    const s = this.pick(x, y); if (!s || this.state.sites[s].status === 'unknown') return;
    this.selected = s; const a = actionsFor(this.state, s).find((q) => !q.why); if (a) { this.draft = null; this.plan(a.id, id); } else this.ui.toast(`Nothing for a crew to do at ${siteName(s)} right now.`);
  }
  begin(state?: State) {
    this.state = state ?? create(this.nav); this.living.clear(); this.seen = this.state.eventSeq; this.dawn = -1; this.acc = 0; this.speed = 0; this.selected = null; this.draft = null; this.ui.modal = null; this.started = true; this.savedAt = performance.now(); this.clock = state ? 100 : 0;
    const calm = this.settings.motion;
    if (state) { this.stage.rig.fly([0, -30], 190, false, 0, 0.92); return; }
    this.stage.rig.fly([-13, -20], 62, false, 0.3, 0.42); this.stage.rig.snap(); const wide = innerWidth / innerHeight; this.stage.rig.fly(wide < 1 ? [15, -78] : [30, -72], wide < 1 ? 540 : wide < 1.75 ? 340 : 300, !calm, 0, 0.88); if (calm) this.stage.rig.snap();
    this.caption = true; setTimeout(() => { this.caption = false; }, 7000);
  }
  async save(slot?: string) { this.savedAt = performance.now(); try { if (slot) await write(pack(this.state, slot)); else await autosave(this.state); this.ui.saves = await list(); if (slot) this.ui.toast('Saved.'); } catch { this.ui.toast('This browser would not store the save. Use Export in the menu.'); } }

  act(a: string, arg: string, shift: boolean) {
    const ui = this.ui, s = this.state, d = this.draft;
    if (!['load', 'restart'].includes(a)) ui.confirm = null;
    switch (a) {
      case 'begin': this.begin(); break;
      case 'leave': location.hash = ''; location.reload(); break;
      case 'continue': this.tryLoad(ui.saves[0]); break;
      case 'modal': ui.modal = arg as Modal; if (arg === 'routes') ui.route.error = ''; break;
      case 'close': ui.modal = null; break;
      case 'speed': this.setSpeed(Number(arg)); break;
      case 'skip': this.skip(); break;
      case 'report': { const r = s.reports.find((x) => x.id === arg); if (r) { this.send({ kind: 'read', report: arg }); this.select(r.site, true); if (arg === 'route') { ui.modal = 'routes'; } } break; }
      case 'deselect': this.select(null); break;
      case 'crew': { if (d) { d.crews = [arg as CrewId]; break; } const u = unit(s, arg); this.follow = this.follow === arg ? null : arg; if (this.follow) this.stage.rig.fly(u.pos, Math.min(this.stage.rig.dist, 85)); break; }
      case 'cancel': this.send({ kind: 'cancel', crew: arg as CrewId }); break;
      case 'action': this.plan(arg); break;
      case 'draft-close': this.draft = null; break;
      case 'draft-crew': if (d) d.crews = arg.split(',') as CrewId[]; break;
      case 'draft-vehicle': if (d) d.vehicle = arg as Travel; break;
      case 'draft-qty': if (d) { const r = Object.keys(d.cargo)[0] as Resource, max = d.action.haul!.cargo[r]!; d.cargo = { [r]: Math.max(1, Math.min(max, d.cargo[r]! + Number(arg))) }; } break;
      case 'send': if (d) { const busy = d.crews.some((c) => unit(s, c).steps.length), first = s.flags.firstOrder === undefined; if (this.send(toCommand(d, busy || shift))) { this.draft = null; if (first && !this.speed) this.speed = 1; } } break;
      case 'socket': this.send({ kind: 'socket', mode: arg as 'cooling' }); break;
      case 'convert': this.send({ kind: 'convert', to: arg as FacilityKind }); break;
      case 'toggle': { const [site, facility] = arg.split('|'); this.send({ kind: 'toggle', site: site as SiteId, facility }); break; }
      case 'steward': { const [site, policy] = arg.split(':'); this.send({ kind: 'steward', site: site as SiteId, policy: policy as Policy }); break; }
      case 'prio': { const [id, dir] = arg.split('|'); this.send({ kind: 'priority', id, dir: Number(dir) as 1 }); break; }
      case 'route-start': { const r = ui.route, why = command(s, this.nav, { kind: 'service', from: r.from, to: r.to, cargo: r.cargo, back: r.back, vehicle: r.vehicle }); r.error = why ? err(why) : ''; if (!why) { ui.modal = null; this.follow = s.services.length === 1 ? s.services[0].id : null; ui.toast(fill(tr.log['service-start'], { from: r.from, to: r.to })); if (this.follow) this.stage.rig.fly(null, 110); r.vehicle = 'foot'; } break; }
      case 'route-copy': { const v = s.services.find((x) => x.id === arg); if (v) ui.route = { from: v.from, to: v.to, vehicle: v.vehicle === 'foot' ? 'foot' : v.vehicle, cargo: { ...v.cargo }, back: { ...v.back }, error: 'Copied. Choose where it should go.' }; break; }
      case 'route-end': this.send({ kind: 'service-end', id: arg }); break;
      case 'save': void this.save('manual'); break;
      case 'load': if (this.started && ui.confirm !== arg) { ui.confirm = arg; break; } ui.confirm = null; this.tryLoad(ui.saves.find((f) => f.header.slot === arg)); break;
      case 'restart': if (ui.confirm !== 'restart') { ui.confirm = 'restart'; break; } ui.confirm = null; void this.save().then(() => this.begin()); break;
      case 'export': { const b = new Blob([JSON.stringify(pack(s, 'manual'))], { type: 'application/json' }), l = document.createElement('a'); l.href = URL.createObjectURL(b); l.download = `two-miles-left-${s.tick}.json`; l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 1000); break; }
    }
    ui.render();
  }
  private tryLoad(f: unknown) { try { this.begin(structuredClone(verify(f).state)); } catch (e) { this.ui.toast((e as Error).message, 8000); alertOnTitle(this, (e as Error).message); } }
  field(k: string, v: string, el: HTMLInputElement) {
    const ui = this.ui, r = ui.route, q = this.settings;
    if (k === 'contract') this.send({ kind: 'contract', on: v === 'true' });
    else if (k === 'pickup') { if (this.draft) this.draft.pickUp = v === 'true'; }
    else if (k === 'import') { void el.files?.[0]?.text().then((t) => { try { this.tryLoad(JSON.parse(t)); } catch { this.ui.toast('That file is not a save.'); } }); return; }
    else if (k === 'route-from' || k === 'route-to') { r[k === 'route-from' ? 'from' : 'to'] = v as SiteId; r.error = ''; }
    else if (k === 'route-vehicle') { r.vehicle = v as Travel; const res = Object.keys(r.cargo); if (res.length === 1) r.cargo = { [res[0]]: capacityOf(r.vehicle) }; }
    else if (k.startsWith('route-')) { const [, w, res] = k.split('-') as [string, 'cargo' | 'back', Resource], n = Math.max(0, Math.floor(Number(v) || 0)); r[w] = { ...r[w], [res]: n } as Inv; if (!n) delete r[w][res]; r.error = ''; }
    else if (k.startsWith('set-')) {
      const n = k.slice(4); if (n === 'text') q.text = Number(v); else if (n === 'quality') q.quality = v as Quality; else (q as any)[n] = v === 'true';
      try { localStorage.setItem('tml-settings', JSON.stringify(q)); } catch { /* private window */ }
      if (n === 'quality') this.view();
    }
    ui.render();
  }

  // ---- input ----
  pick(x: number, y: number): SiteId | null {
    const hit = this.stage.castFrom(x, y).intersectObject(this.city.buildings, false)[0];
    if (hit?.face) { const i = this.city.buildings.geometry.getAttribute('aId').getX(hit.face.a), s = siteByBuilding.get(district.buildings[i].id); if (s) return s; }
    // Be generous: a click in the yard counts for the building.
    const g = this.stage.ground(x, y); if (!g) return null;
    let best: SiteId | null = null, d = 1e9;
    for (const [, s] of siteByBuilding) { const b = siteBuilding(s), r = Math.sqrt(b.area) * 0.6 + 7, q = Math.hypot(b.centroid[0] - g.x, b.centroid[1] + g.z), a = Math.hypot(this.nav.access[s][0] - g.x, this.nav.access[s][1] + g.z); const w = Math.min(q / r, a / 9); if (w < 1 && w < d) { d = w; best = s; } }
    return best;
  }
  private held = new Set<string>();
  private keysHeld(dt: number) { const k = this.held, r = this.stage.rig, v = r.dist * dt * 0.7; if (k.has('q')) r.rotate(-dt * 1.6, 0); if (k.has('e')) r.rotate(dt * 1.6, 0); const x = Number(k.has('arrowright') || k.has('d')) - Number(k.has('arrowleft') || k.has('a')), y = Number(k.has('arrowdown') || k.has('s')) - Number(k.has('arrowup') || k.has('w')); if (x || y) { this.follow = null; const c = Math.cos(r.yaw), s = Math.sin(r.yaw); r.pan((x * c + y * s) * v, (-x * s + y * c) * v); } }
  private key(e: KeyboardEvent) {
    const t = e.target as HTMLElement; if (['INPUT', 'SELECT', 'TEXTAREA'].includes(t.tagName) || e.ctrlKey || e.metaKey) return;
    const k = e.key.toLowerCase();
    if (k === 'escape') { if (this.ui.modal) this.ui.modal = null; else if (this.draft) this.draft = null; else this.select(null); this.follow = null; this.ui.render(); return; }
    if (!this.started || this.ui.modal) return;
    if (k === ' ' && t.tagName !== 'BUTTON') { e.preventDefault(); this.setSpeed(this.speed ? 0 : this.resume); }
    else if (k === '1') this.setSpeed(1); else if (k === '2') this.setSpeed(3); else if (k === '3') this.setSpeed(8);
    else if (k === 'home') { this.follow = null; this.stage.rig.fly([0, -30], 190, false, 0, 0.92); }
    else if (k === 'f') this.act('crew', this.draft?.crews[0] ?? (unit(this.state, 'neighbors').steps.length ? 'neighbors' : 'repair'), false);
    else if (k === 'enter' && this.draft && t.tagName !== 'BUTTON') this.act('send', '', e.shiftKey);
    else { this.held.add(k); addEventListener('keyup', (u) => this.held.delete(u.key.toLowerCase()), { once: true }); addEventListener('blur', () => this.held.clear(), { once: true }); }
  }
  private pointer(c: HTMLCanvasElement) {
    const pts = new Map<number, { x: number; y: number }>(); let moved = 0, start = { x: 0, y: 0 }, grab: { x: number; z: number } | null = null, multi = false;
    c.addEventListener('contextmenu', (e) => e.preventDefault());
    c.addEventListener('pointerdown', (e) => { c.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 1) { moved = 0; multi = false; start = { x: e.clientX, y: e.clientY }; const g = this.stage.ground(e.clientX, e.clientY); grab = g && { x: g.x, z: g.z }; } else multi = true; });
    c.addEventListener('pointermove', (e) => {
      const p = pts.get(e.pointerId), rig = this.stage.rig;
      if (!p) { if (e.pointerType === 'mouse' && this.started) { this.hover = this.pick(e.clientX, e.clientY); if (this.hover && this.state.sites[this.hover].status === 'unknown') this.hover = null; c.classList.toggle('hot', !!this.hover); } return; }
      if (!this.started) return;
      const before = [...pts.values()].map((q) => ({ ...q })), dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; moved = Math.max(moved, Math.hypot(e.clientX - start.x, e.clientY - start.y));
      if (pts.size === 2) { const now = [...pts.values()], a = Math.hypot(before[0].x - before[1].x, before[0].y - before[1].y), b = Math.hypot(now[0].x - now[1].x, now[0].y - now[1].y), t = (q: { x: number; y: number }[]) => Math.atan2(q[1].y - q[0].y, q[1].x - q[0].x); if (a > 10 && b > 10) rig.zoom(a / b); let r = t(now) - t(before); if (Math.abs(r) > 3) r -= Math.sign(r) * 2 * Math.PI; rig.rotate(r, 0); return; }
      if (moved < 6 || multi) return;
      c.classList.add('drag'); this.follow = null;
      if (e.buttons & 2) { rig.rotate(-dx * 0.005, dy * 0.004); return; }
      const g = this.stage.ground(e.clientX, e.clientY); if (g && grab && g.distanceTo(rig.target) < rig.dist * 4) { const lag = { x: rig.target.x, z: rig.target.z }; rig.fly([lag.x + grab.x - g.x, -(lag.z + grab.z - g.z)]); rig.pan(0, 0); }
    });
    const up = (e: PointerEvent) => {
      const click = pts.size === 1 && moved < 6 && !multi && e.type === 'pointerup'; pts.delete(e.pointerId); if (!pts.size) c.classList.remove('drag');
      if (!click || !this.started) return;
      if (e.shiftKey && this.draft) { const g = this.stage.ground(e.clientX, e.clientY); if (g && this.nav.free(g.x, -g.z)) { if (this.draft.via.length < 4) this.draft.via.push([g.x, -g.z]); } else this.ui.toast('A crew cannot stand there.'); return; }
      const s = this.pick(e.clientX, e.clientY);
      if (s && this.state.sites[s].status !== 'unknown') { if (s !== this.selected) this.select(s); } else this.select(null);
      this.ui.render();
    };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('wheel', (e) => { e.preventDefault(); if (this.started) this.stage.rig.zoom(Math.exp(Math.max(-90, Math.min(90, e.deltaY)) * 0.0016), this.follow ? null : this.stage.ground(e.clientX, e.clientY)); }, { passive: false });
  }
  /** Counts for tests and the debug overlay. */
  facts() { const i = this.stage.renderer.info; return { calls: i.render.calls, triangles: i.render.triangles, buildings: district.buildings.length, church: siteIndex('church'), carried: this.state.units.reduce((a, u) => a + sum(u.carry), 0) }; }
}
function alertOnTitle(g: Game, m: string) { if (!g.started) { const p = document.querySelector('#title .lead'); if (p) p.textContent = m; } }
