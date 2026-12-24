import css from './style.css?inline';
import { SITE_IDS, type SiteId, siteBuilding } from '../geo/geo';
import type { Travel } from '../geo/nav';
import type { Game } from '../game';
import { forecast, labour, staffed } from '../sim/economy';
import { jobCost, preview, stable } from '../sim/orders';
import { BEATS, partyReady } from '../sim/story';
import type { CrewId, FacilityKind, Inv, Resource, Unit } from '../sim/types';
import { FACILITIES, SITES, balance, capacityOf, isHeat, nextSettlement, power, sum, unit, vehiclesFree } from '../sim/world';
import type { SaveFile } from '../save';
import { type Draft, actionTitle, actionsFor, toCommand } from './actions';
import { dur, err, esc, fill, hhmm, inv, jobName, reportText, resName, siteName, tr } from './text';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const bt = (act: string, label: string, o: { cls?: string; off?: boolean; on?: boolean; aria?: string; arg?: string } = {}) =>
  `<button data-act="${act}" ${o.arg !== undefined ? `data-arg="${esc(o.arg)}"` : ''} class="${o.cls ?? ''}" ${o.off ? 'disabled' : ''} ${o.on !== undefined ? `aria-pressed="${o.on}"` : ''} ${o.aria ? `aria-label="${esc(o.aria)}"` : ''}>${label}</button>`;
export type Modal = null | 'routes' | 'staff' | 'log' | 'menu' | 'settle' | 'party' | 'credits';

export class UI {
  modal: Modal = null; toastText = ''; private toastUntil = 0; private shown = new Map<string, string>(); private labels = new Map<SiteId, HTMLElement>();
  saves: SaveFile[] = []; confirm: string | null = null;
  route = { from: 'well' as SiteId, to: 'church' as SiteId, vehicle: 'foot' as Travel, cargo: { water: 4 } as Inv, back: {} as Inv, error: '' };
  constructor(private g: Game) {
    document.head.append(Object.assign(document.createElement('style'), { textContent: css }));
    $('ui').innerHTML = `<div id="top"><div id="clock" class="panel"></div><div id="needs" class="panel"></div></div>
<div id="left"><div id="tabs"></div><div id="crews" style="display:grid;gap:8px"></div></div>
<div id="dock"><div id="toast" class="panel hidden" role="status"></div><div id="coach" class="panel hidden"></div><div id="draft" class="panel hidden"></div></div>
<div id="right"><div id="board" class="panel" aria-label="Radio reports"></div><div id="inspect" class="panel hidden"></div></div><button id="credit" data-act="modal" data-arg="credits">Map © OpenStreetMap contributors, Microsoft</button><div id="caption" class="panel hidden"></div><div id="modal" class="hidden" role="dialog" aria-modal="true"></div><div id="title"></div>`;
    $('ui').addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest<HTMLElement>('[data-act]'); if (b && !(b as HTMLButtonElement).disabled) { g.act(b.dataset.act!, b.dataset.arg ?? '', e.shiftKey); } else if (e.target === $('modal') && this.modal !== 'party') g.act('close', '', false); });
    $('ui').addEventListener('change', (e) => { const t = e.target as HTMLInputElement; if (t.dataset.field) g.field(t.dataset.field, t.type === 'checkbox' ? String(t.checked) : t.value, t); });
    // Panels size themselves around the bars, whose height follows the text size and the window.
    const fit = new ResizeObserver(() => { const r = document.documentElement.style; r.setProperty('--th', `${$('top').offsetHeight}px`); r.setProperty('--lh', `${$('left').offsetHeight}px`); });
    fit.observe($('top')); fit.observe($('left'));
    // Drag a crew card onto the map to send that crew there.
    $('crews').addEventListener('pointerdown', (e) => {
      const c = (e.target as HTMLElement).closest<HTMLElement>('.crew'); if (!c || e.button) return;
      const x = e.clientX, y = e.clientY, id = c.dataset.arg as CrewId;
      const up = (q: PointerEvent) => { removeEventListener('pointerup', up); if (Math.hypot(q.clientX - x, q.clientY - y) > 30) g.dropCrew(id, q.clientX, q.clientY); };
      addEventListener('pointerup', up);
    });
  }
  private set(id: string, html: string | null) {
    const e = $(id); e.classList.toggle('hidden', html === null);
    if (html === null) { this.shown.delete(id); if (e.innerHTML) e.innerHTML = ''; return; }
    if (this.shown.get(id) === html) return;
    const a = document.activeElement as HTMLElement | null, key = a && e.contains(a) ? [a.dataset.act, a.dataset.arg, a.dataset.field] : null, scroll = e.scrollTop, inner = e.firstElementChild?.scrollTop ?? 0;
    e.innerHTML = html; this.shown.set(id, html); e.scrollTop = scroll; if (e.firstElementChild) e.firstElementChild.scrollTop = inner;
    if (key) [...e.querySelectorAll<HTMLElement>('button,select,input')].find((b) => b.dataset.act === key[0] && b.dataset.arg === key[1] && b.dataset.field === key[2])?.focus({ preventScroll: true });
  }
  toast(t: string, ms = 4200) { this.toastText = t; this.toastUntil = performance.now() + ms; }

  render() {
    const g = this.g, s = g.state, playing = g.started, set = g.settings;
    document.documentElement.style.setProperty('--s', String(set.text)); document.body.classList.toggle('contrast', set.contrast);
    for (const id of ['top', 'left', 'dock', 'right', 'credit']) $(id).classList.toggle('hidden', !playing);
    this.set('title', playing ? null : this.title());
    const said = g.caption && !g.selected && !g.draft && !g.state.commands.length; this.set('caption', said ? `<b class="gold small">MARA</b> ${esc(tr.report.towel[2])}` : null);
    this.set('modal', this.modal ? `<div class="panel">${this.modalHtml()}</div>` : null);
    if (!playing) return;
    this.set('clock', this.clock()); this.set('needs', this.needs());
    this.set('tabs', bt('modal', 'Routes', { arg: 'routes' }) + bt('modal', 'Staff', { arg: 'staff' }) + bt('modal', 'Log', { arg: 'log' }) + bt('modal', 'Menu', { arg: 'menu' }));
    this.set('crews', (['neighbors', 'repair'] as const).map((c) => this.crew(unit(s, c))).join(''));
    this.set('board', this.board()); this.set('inspect', g.selected ? this.inspect(g.selected) : null);
    this.set('draft', g.draft ? this.draft(g.draft) : null); $('right').className = `${g.selected ? 'has' : ''} ${g.draft ? 'drafting' : ''}`;
    this.set('toast', performance.now() < this.toastUntil ? esc(this.toastText) : null);
    const c = this.coach(); this.set('coach', c && !g.draft && !said ? esc(c) : null);
  }
  private title() {
    const cont = this.saves[0];
    return `<div><h1>${tr.title}</h1><p class="lead">The world ends two miles from your front door. Bring it back one neighborhood at a time.</p>
<div class="rowx">${cont ? bt('continue', `Continue from ${hhmm(cont.header.tick)}, day ${Math.floor((cont.header.tick + balance.clock.startMinute) / 1440) + 1}`, { cls: 'go' }) + bt('begin', 'Start a new evening') : bt('begin', 'Begin the first evening', { cls: 'go' })}${bt('modal', 'Settings and credits', { arg: 'menu' })}${bt('leave', 'All games')}</div>
<p class="small">${tr.fiction}</p><p class="small dim" style="margin-top:.6rem">Map data © OpenStreetMap contributors and Microsoft Global ML Building Footprints, under ODbL.</p></div>`;
  }
  private clock() {
    const g = this.g, s = g.state, f = forecast(s), left = f.at - s.tick, day = Math.floor((s.tick + balance.clock.startMinute) / 1440) + 1;
    const sky = isHeat(s) ? `<span class="bad">▲ Heat until ${hhmm(s.heat.end)}</span>` : s.heat.start - s.tick <= 180 ? `▲ Heat at ${hhmm(s.heat.start)}` : 'Clear and hot';
    const sp = (n: number, l: string, a: string) => bt('speed', l, { arg: String(n), on: g.speed === n, aria: a });
    return `<div><div class="t num">${hhmm(s.tick)}</div><div class="small dim">Day ${day}</div></div><div class="small f"><div>${sky}</div><div class="${f.short ? (left <= 120 ? 'bad' : 'gold') : 'dim'}">${f.short ? (left <= 120 ? '! Short at' : 'More needed by') : 'Next meal'} ${hhmm(f.at)}, in ${dur(left)}</div></div>
<div id="speeds">${sp(0, '❚❚', 'Pause')}${sp(1, '1×', 'Normal speed')}${sp(3, '3×', 'Triple speed')}${sp(8, '8×', 'Eight times speed')}${bt('skip', 'Skip ▸', { aria: 'Skip to the next decision' })}</div>`;
  }
  private needs() {
    const s = this.g.state, f = forecast(s), st = staffed(s), p = power(s);
    const cell = (r: 'food' | 'water') => {
      const have = f.rows.reduce((a, x) => a + (x.have[r] ?? 0), 0), n = f.rows.reduce((a, x) => a + (x.need[r] ?? 0), 0), short = f.rows.reduce((a, x) => a + (x.short[r] ?? 0), 0);
      const hours = n ? Math.max(0, Math.round(((have / n) * balance.interval + (f.at - s.tick) - balance.interval) / 60 + balance.interval / 60)) : 0;
      return `<button data-act="modal" data-arg="settle"><b class="num ${short ? (f.at - s.tick <= 120 ? 'bad' : 'gold') : ''}">${short && f.at - s.tick <= 120 ? '! ' : ''}${have}</b><span class="small dim">${r}, ${short ? `${short} to find` : `${hours} h`}</span></button>`;
    };
    const cellB = (v: string, l: string, bad = false) => `<button data-act="modal" data-arg="staff"><b class="num ${bad ? 'bad' : ''}">${v}</b><span class="small dim">${l}</span></button>`;
    return cell('water') + cell('food') + cellB(`${p.used} / ${p.supply}`, 'watts', p.supply === 0) + cellB(`${st.used} / ${st.total}`, 'shifts', s.services.some((v) => v.state === 'staff') || SITE_IDS.some((x) => s.sites[x].facilities.some((q) => q.status === 'staff'))) + cellB(String(s.trust), 'trust', s.trust < 30);
  }
  private crew(u: Unit) {
    const g = this.g, s = g.state, [name, trait] = tr.crew[u.id], st = u.steps[0], e = g.eta(u);
    let what = trait, bar = 0;
    if (u.steps.length) {
      const dest = st.k === 'go' ? siteName(st.site) : '', job = u.steps.find((x) => x.k === 'work');
      if (u.blocked === 'full') what = `<span class="bad">Waiting: the shelf at ${siteName(u.site!)} is full</span>`;
      else if (st.k === 'go') what = `To ${dest}${sum(u.carry) ? ` with ${inv(u.carry)}` : u.people ? ` with ${u.people} households` : job?.k === 'work' ? `, ${jobName(job.job).toLowerCase()}` : ''}`;
      else if (st.k === 'work') { what = jobName(st.job); bar = (s.jobs[st.job]?.progress ?? 0) / 1000; }
      else what = st.k === 'unload' ? 'Unloading' : 'Loading';
      if (u.path) bar = (100 * u.doneCm) / u.pathCm;
    } else what = `Ready at ${siteName(u.site ?? 'church')}. <span class="d">${trait}</span>`;
    const on = g.draft?.crews.includes(u.id as CrewId);
    return `<div class="crewrow">${`<button class="crew" data-act="crew" data-arg="${u.id}" aria-pressed="${!!on}"><div class="head"><h3>${name}</h3><span class="num small ${u.steps.length ? 'dim' : 'gold'}">${u.steps.length ? `free ${hhmm(s.tick + e)}` : 'Free'}</span></div><div class="small dim">${what}${u.queue.length ? `, then ${u.queue.length} more` : ''}</div>${u.steps.length ? `<div class="bar"><i style="width:${Math.round(bar / 2) * 2}%"></i></div>` : ''}</button>`}${u.steps.length && u.order !== 'return' ? bt('cancel', '✕', { arg: u.id, cls: 'x', aria: `Cancel ${name} order` }) : ''}</div>`;
  }
  private board() {
    const s = this.g.state, rank = (id: string) => BEATS.findIndex((b) => b.id === id);
    const open = s.reports.filter((r) => r.state === 'open').sort((a, b) => Number(b.deadline !== null) - Number(a.deadline !== null) || rank(a.id) - rank(b.id));
    if (!open.length) return `<h2>${s.flags.party !== undefined ? tr.sandbox : 'Radio'}</h2><p class="small dim">${s.flags.party !== undefined ? 'Nobody is waiting on you. Improve what you like.' : 'Quiet for now.'}</p>`;
    return open.slice(0, 3).map((r) => { const t = reportText(r), left = r.deadline ? r.deadline - s.tick : 0;
      const p = r.id === 'lights' ? partyReady(s) : null, tick = (b: boolean, l: string) => `<div class="small ${b ? 'good' : 'dim'}">${b ? '✓' : '○'} ${l}</div>`;
      return `<div class="r"><button data-act="report" data-arg="${r.id}"><h3>${t.title}</h3>${r.read ? '' : `<p class="quote small"><span class="who">${t.who}</span>${esc(t.line)}</p>`}<p class="small dim">${t.ask}</p>${r.deadline ? `<p class="small ${left < 40 ? 'bad' : 'gold'}">▲ ${dur(left)} until the heat</p>` : ''}${p ? tick(p.blocks, 'Both blocks supplied at a settlement') + tick(p.service, 'A route has made two trips') + tick(p.served, 'Everyone fed at the last settlement') : ''}</button></div>`; }).join('') + (open.length > 3 ? `<p class="small dim">${open.length - 3} more waiting. They will keep.</p>` : '');
  }
  private inspect(id: SiteId) {
    const g = this.g, s = g.state, x = s.sites[id], b = siteBuilding(id), [name, text] = tr.sites[id], known = x.status !== 'unknown';
    const head = `<div class="head"><div><h2>${name}</h2><div class="small dim">${tr.status[x.status]}, ${Math.round(b.area).toLocaleString('en')} m² footprint</div></div>${bt('deselect', '✕', { cls: 'x', aria: 'Close' })}</div>`;
    if (!known) return `${head}<p class="small" style="margin-top:.5rem">No contact with this building yet.</p>`;
    let h = `${head}<p class="small" style="margin:.4rem 0">${text}</p>`;
    if (sum(x.stock)) h += `<div class="stock small">${(Object.keys(x.stock) as Resource[]).map((r) => `<span><b class="num">${x.stock[r]}</b> ${resName(r)}</span>`).join('')}<span class="dim">${sum(x.stock)} of ${SITES[id].cap} shelf space</span></div>`;
    if (x.households) {
      const r = forecast(s).rows.find((q) => q.site === id)!, need = r.need, bad = sum(r.short);
      h += `<section><h3>${x.households} households</h3><p class="small ${bad ? 'bad' : 'dim'}">${r.covered ? 'They have their own food and water for the next settlement.' : bad ? `! Needs ${inv(r.short)} more before ${hhmm(nextSettlement(s.tick))}.` : `Set for ${hhmm(nextSettlement(s.tick))}: needs ${inv(need)}.`}</p>`;
      if (id !== 'church') h += x.steward ? `<p class="small good" style="margin-top:.3rem">A steward runs this block.</p><div style="display:flex;gap:6px;margin-top:.3rem">${bt('steward', '<b>Keep local</b><span class="small dim">Hold three meals in reserve</span>', { arg: `${id}:local`, on: x.steward === 'local' })}${bt('steward', '<b>Share excess</b><span class="small dim">Hold one, lend the city a shift</span>', { arg: `${id}:share`, on: x.steward === 'share' })}</div>` : bt('steward', `<b>Appoint a steward</b><span class="small dim">${stable(s, id) ? 'Deliveries here stop costing you shifts.' : tr.error['not-stable'] + ` Supplied ${Math.min(2, x.supplied)} of 2.`}</span>`, { cls: 'act', arg: `${id}:local`, off: !stable(s, id) });
      h += '</section>';
    }
    if (id === 'church' && s.flags.lead !== undefined) {
      const cur = x.facilities.find((f) => FACILITIES[f.kind].socket);
      h += `<section><h3>One socket</h3>${(['cooling', 'radio'] as const).map((k) => bt('socket', `<b>${tr.facility[k][0]}</b><span class="small dim">${tr.facility[k][1]}</span>`, { cls: 'act', arg: k, on: cur?.kind === k })).join('')}</section>`;
    }
    const facs = x.facilities;
    if (facs.length) h += `<section>${facs.map((f) => this.facility(id, f.id)).join('')}</section>`;
    const wing = id === 'hall' && facs.find((f) => FACILITIES[f.kind].wing);
    if (wing && s.flags.converted === undefined) h += `<section><h3>Changed your mind?</h3><p class="small dim">One free conversion. It takes 10 minutes.</p><div style="display:flex;gap:6px;flex-wrap:wrap">${(['shelter', 'kitchen', 'workshop'] as FacilityKind[]).filter((k) => !facs.some((f) => f.kind === k)).map((k) => bt('convert', tr.facility[k][0], { arg: k })).join('')}</div></section>`;
    const acts = actionsFor(s, id);
    if (id === 'market' && s.flags.contract !== undefined) h += `<section><label class="check small"><input type="checkbox" data-field="contract" ${s.flags.contractOff === undefined ? 'checked' : ''}> Keep the food exchange running</label></section>`;
    if (acts.length) h += `<section><h3>Send a crew</h3>${acts.map((a) => { const cost = a.job ? jobCost(s, a.job, 2) : {}; return bt('action', `<b>${esc(a.label)}</b><span class="small dim">${esc(a.why ? err(a.why) : a.detail)}${sum(cost) && !a.why ? ` <span class="gold">Uses ${inv(cost)}.</span>` : ''}</span>`, { cls: 'act', arg: a.id, off: !!a.why, on: g.draft?.action.id === a.id }); }).join('')}</section>`;
    if (x.history.length) h += `<section class="small dim">${x.history.slice(-4).map((q) => `${hhmm(q.tick)} ${this.memory(q.key)}`).join('<br>')}</section>`;
    return h;
  }
  private memory(k: string) { const m: Record<string, string> = { agreed: 'joined by agreement', unlocked: 'opened', towed: 'truck recovered', contract: 'food exchange agreed', stripped: 'stripped for parts', entrusted: 'left to the family', steward: 'steward appointed', party: 'strung lights across the boulevard' }; return m[k] ?? (k.startsWith('built-') ? `${tr.facility[k.slice(6)][0].toLowerCase()} built` : k.startsWith('wing-') ? `converted to ${tr.facility[k.slice(5)][0].toLowerCase()}` : k); }
  private facility(site: SiteId, fid: string) {
    const s = this.g.state, f = s.sites[site].facilities.find((q) => q.id === fid)!, d = FACILITIES[f.kind], bad = !['running', 'starting', 'off', 'night'].includes(f.status);
    let why = tr.fstatus[f.status];
    if (f.status === 'input') { const r = (Object.keys(d.in!) as Resource[]).find((q) => (s.sites[site].stock[q] ?? 0) < d.in![q]!)!; why = `Needs ${d.in![r]} ${resName(r)} here`; }
    if (f.status === 'starting') why = `Ready at ${hhmm(f.readyAt)}`;
    if (f.manual) why = 'Hand-cranked at half speed. No power to spare';
    if (f.status === 'running' && d.batch) why += `, next ${inv(d.out!)} in ${dur(Math.ceil((d.batch * 2 - f.progress) / (f.manual ? 1 : 2)))}`;
    if (s.tick < f.ownPowerUntil) why += `. On its own supply until ${hhmm(f.ownPowerUntil)}`;
    return `<div class="fac"><div class="row"><h3>${tr.facility[f.kind][0]}</h3>${bt('toggle', f.on ? 'Switch off' : 'Switch on', { arg: `${site}|${fid}` })}</div><p class="small ${bad ? 'bad' : 'dim'}">${bad ? '! ' : ''}${why}.</p></div>`;
  }
  private draft(d: Draft) {
    const g = this.g, s = g.state, nav = g.nav, p = preview(s, nav, toCommand(d)), busy = d.crews.some((c) => unit(s, c).steps.length), duo = !!d.action.job;
    const time = (q: Draft) => { const r = preview(s, nav, toCommand(q)); return r.error ? '' : ` <span class="dim num">${dur(r.done)}</span>`; };
    const crewB = (c: CrewId[], l: string) => bt('draft-crew', `${l}${busy && c.some((q) => unit(s, q).steps.length) ? ' <span class="dim">busy</span>' : time({ ...d, crews: c })}`, { arg: c.join(','), on: c.join() === d.crews.join() });
    let h = `<div class="head"><h2>${esc(actionTitle(d.action))}</h2>${bt('draft-close', '✕', { cls: 'x', aria: 'Cancel this plan' })}</div><div class="opts">${crewB(['neighbors'], 'Neighbors')}${crewB(['repair'], 'Repair')}${duo ? crewB(['neighbors', 'repair'], 'Both') : ''}</div>`;
    if (d.action.haul) {
      const n = sum(d.cargo), keys = Object.keys(d.action.haul.cargo) as Resource[];
      h += `<div class="opts">${(['foot', 'cart', 'truck'] as const).filter((v) => v === 'foot' || s.vehicles[v]).map((v) => bt('draft-vehicle', `${tr.vehicle[v]}, ${capacityOf(v)}${v !== 'foot' && !vehiclesFree(s, v) ? ' <span class="dim">in use</span>' : time({ ...d, vehicle: v })}`, { arg: v, on: d.vehicle === v, off: v !== 'foot' && !vehiclesFree(s, v) })).join('')}</div>`;
      if (keys.length === 1) h += `<div class="opts" style="align-items:center">${bt('draft-qty', '−', { arg: '-1', aria: 'Less' })}<b class="num">${n} ${resName(keys[0])}</b>${bt('draft-qty', '+', { arg: '1', aria: 'More', off: n >= sum(d.action.haul.cargo) })}</div>`; else h += `<p class="small">${inv(d.cargo)}</p>`;
    }
    if (d.action.job === 'tow' && s.flags.group !== undefined && s.flags.groupJoined === undefined && s.flags.groupLate === undefined) h += `<label class="check small"><input type="checkbox" data-field="pickup" ${d.pickUp ? 'checked' : ''}> Collect the families at the hall on the way back</label>`;
    if (p.error) h += `<p class="bad">! ${esc(err(p.error, p.vars))}</p>`;
    else {
      const at = s.tick + p.done, dead = s.flags.group !== undefined && s.flags.groupJoined === undefined && ['unlock', 'collect', 'tow'].includes(d.action.id) ? s.heat.start : null, ns = nextSettlement(s.tick);
      h += `<p class="num"><b>Arrives ${hhmm(s.tick + p.arrive)}, done ${hhmm(at)}.</b> <span class="dim">${dur(p.travel)} on the road, ${dur(p.work)} at work, ${(p.meters / 1000).toFixed(1)} km${p.trips > 1 ? `, ${p.trips} trips` : ''}.</span></p>`;
      if (sum(p.cost)) h += `<p class="small gold">Uses ${inv(p.cost)} from Crossroads.</p>`;
      if (dead) h += `<p class="small ${at > dead ? 'bad' : 'good'}">${at > dead ? `! ${dur(at - dead)} after the heat starts` : `✓ ${dur(dead - at)} before the heat`}</p>`;
      else if (d.action.haul && at > ns) h += `<p class="small bad">! Arrives after the ${hhmm(ns)} settlement</p>`;
    }
    h += `<p class="small dim">${d.via.length ? `${d.via.length} waypoint${d.via.length > 1 ? 's' : ''} set. ` : ''}${matchMedia('(hover: hover)').matches ? 'Shift-click the map to add a waypoint.' : ''}</p>`;
    return h + `<div class="send">${bt('send', busy ? 'Queue after current order' : 'Send', { cls: 'go', off: !!p.error || (busy && d.crews.length > 1) })}</div>`;
  }
  private coach(): string | null {
    const g = this.g, s = g.state, f = s.flags;
    if (f.party !== undefined || s.commands.length > 14) return null;
    if (f.firstOrder === undefined) return g.selected ? tr.coach.send : tr.coach.pick;
    if (f.lead === undefined) return s.units[1].steps.length || s.vehicles.cart ? tr.coach.time : tr.coach.second;
    if (!s.jobs['build:well:water']) return tr.coach.well;
    if (f.socket === undefined) return tr.coach.socket;
    if (s.sites.well.facilities.length && !s.services.length && (s.sites.well.stock.water ?? 0) >= 2) return tr.coach.route;
    return null;
  }
  private modalHtml(): string {
    const s = this.g.state, top = (t: string) => `<div class="head"><h2>${t}</h2>${bt('close', '✕', { cls: 'x', aria: 'Close' })}</div>`;
    if (this.modal === 'routes') return top('Routes') + this.routes();
    if (this.modal === 'staff') return top('Staff and power') + this.staff();
    if (this.modal === 'settle') return top('Food and water') + this.settle();
    if (this.modal === 'log') return `${top('Log')}<table>${[...s.log].reverse().slice(0, 60).map((l) => `<tr><td class="num dim">${hhmm(l.tick)}</td><td>${esc(fill(tr.log[l.key] ?? l.key, { site: l.site, ...l.vars }))}</td></tr>`).join('') || '<tr><td>Nothing yet.</td></tr>'}</table>`;
    if (this.modal === 'party') return `<h2 style="font-size:1.6rem">${tr.party[0]}</h2><p style="margin:.7rem 0">${tr.party[1]}</p><p class="dim">${tr.party[2]}</p><div class="rowx">${bt('close', 'Stay on this street', { cls: 'go' })}</div>`;
    if (this.modal === 'credits') return `${top('Credits')}<p class="small" style="margin-top:.6rem">${tr.fiction}</p><p class="small" style="margin-top:.6rem">Streets: © <a style="color:var(--turq)" target="_blank" rel="noopener" href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>. Building outlines and heights: <a style="color:var(--turq)" target="_blank" rel="noopener" href="https://github.com/microsoft/GlobalMLBuildingFootprints">Microsoft Global ML Building Footprints</a>. The map database is available under <a style="color:var(--turq)" target="_blank" rel="noopener" href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> and is included with this game as district.json. Heights are estimates. Rendered with three.js, MIT licence.</p>`;
    return top('Menu') + this.menu();
  }
  private routes() {
    const s = this.g.state, r = this.route, known = SITE_IDS.filter((x) => s.sites[x].status !== 'unknown');
    if (s.flags.lead === undefined) return `<p style="margin-top:.6rem">Finish one of the first two errands, then you can set up repeating deliveries.</p>`;
    const opt = (v: SiteId) => known.map((x) => `<option value="${x}" ${x === v ? 'selected' : ''}>${siteName(x)}</option>`).join('');
    const rows = s.services.map((v) => `<tr><td><b>${siteName(v.from)} to ${siteName(v.to)}</b><div class="small dim">${tr.vehicle[v.vehicle]}, up to ${inv(v.cargo)}${sum(v.back) ? `, back with ${inv(v.back)}` : ''}</div></td><td class="small">${v.state === 'staff' ? '<span class="bad">! Not enough hands</span>' : v.state === 'waiting' ? 'Waiting for a load' : 'On the road'}<div class="dim">${v.trips} ${v.trips === 1 ? 'trip' : 'trips'}, ${v.delivered} delivered${v.replaces ? '. Took over from your crews' : ''}</div></td><td style="white-space:nowrap">${bt('route-copy', 'Copy', { arg: v.id })} ${bt('route-end', 'End', { arg: v.id })}</td></tr>`).join('');
    const qty = (which: 'cargo' | 'back', q: Resource) => `<label>${resName(q)}<input type="number" min="0" max="24" data-field="route-${which}-${q}" value="${r[which][q] ?? 0}"></label>`;
    const cap = capacityOf(r.vehicle), n = sum(r.cargo), len = this.g.nav.route(this.g.nav.access[r.from], this.g.nav.access[r.to], r.vehicle)?.length ?? 0, mins = 2 * Math.ceil((len * 100) / balance.speedCmPerMin[r.vehicle]) + 6;
    return `<p class="small dim" style="margin-top:.3rem">Volunteers run a route, not your crews. Each one uses 1 shift, or none once the destination has a steward. A cart goes out when it has at least half a load.</p>${rows ? `<table>${rows}</table>` : ''}
<h3 style="margin-top:1.1rem">New route</h3><div class="form"><label>From<select data-field="route-from">${opt(r.from)}</select></label><label>To<select data-field="route-to">${opt(r.to)}</select></label></div>
<div class="form" style="grid-template-columns:1fr"><label>Carried by<select data-field="route-vehicle">${(['foot', 'cart', 'truck'] as const).filter((v) => v === 'foot' || s.vehicles[v]).map((v) => `<option value="${v}" ${v === r.vehicle ? 'selected' : ''}>${tr.vehicle[v]}, carries ${capacityOf(v)}${v !== 'foot' && !vehiclesFree(s, v) ? ' (in use)' : ''}</option>`).join('')}</select></label></div>
<div class="form" style="grid-template-columns:repeat(3,1fr)">${(['water', 'food', 'produce', 'scrap', 'material', 'parts'] as const).map((q) => qty('cargo', q)).join('')}</div>
<details style="margin-top:.6rem"><summary class="small" style="min-height:32px;cursor:pointer">Bring something back</summary><div class="form" style="grid-template-columns:repeat(3,1fr)">${(['water', 'food', 'produce', 'scrap', 'material', 'parts'] as const).map((q) => qty('back', q)).join('')}</div></details>
<p class="small ${n > cap || r.error ? 'bad' : 'dim'}" style="margin-top:.7rem">${r.error ? `! ${esc(r.error)}` : n > cap ? `! ${n} is more than one trip can carry (${cap}).` : r.from === r.to ? 'Pick two different places.' : `Round trip about ${dur(mins)}. At most ${Math.floor(360 / mins) * n} per settlement, if the source keeps up.`}</p>
<div class="rowx">${bt('route-start', 'Start route', { cls: 'go', off: n > cap || !n || r.from === r.to })}</div>`;
  }
  private staff() {
    const s = this.g.state, st = staffed(s), p = power(s);
    const rows = s.priority.map((id, i) => {
      const v = s.services.find((q) => q.id === id); let name = '', cost = '', state = '', bad = false;
      if (v) { name = `Route: ${siteName(v.from)} to ${siteName(v.to)}`; cost = s.sites[v.to].steward ? 'steward' : '1 shift'; bad = v.state === 'staff'; state = bad ? 'Not enough hands' : 'Staffed'; }
      else { for (const x of SITE_IDS) for (const f of s.sites[x].facilities) if (f.id === id) { const d = FACILITIES[f.kind]; name = `${tr.facility[f.kind][0]}, ${siteName(x)}`; cost = [d.shifts && `${d.shifts} shift${d.shifts > 1 ? 's' : ''}`, d.power && `${d.power} W`, d.supply && `gives ${d.supply} W`, d.solar && `gives ${d.solar} W by day`].filter(Boolean).join(', '); state = f.manual ? 'Hand-cranked' : tr.fstatus[f.status]; bad = ['staff', 'power', 'fuel', 'input'].includes(f.status); } if (!name) return ''; }
      return `<tr><td><b>${name}</b><div class="small dim">${cost}</div></td><td class="small ${bad ? 'bad' : ''}">${bad ? '! ' : ''}${state}</td><td style="white-space:nowrap">${bt('prio', '▲', { arg: `${id}|-1`, off: i === 0, aria: `Raise ${name}` })} ${bt('prio', '▼', { arg: `${id}|1`, off: i === s.priority.length - 1, aria: `Lower ${name}` })}</td></tr>`;
    }).join('');
    return `<p style="margin-top:.5rem"><b class="num">${st.used} of ${st.total}</b> shifts working. Your two crews take one each. Every two households add one.</p><p><b class="num">${p.used} of ${p.supply}</b> watts in use. ${s.tank > 0 ? `The generator runs ${dur(s.tank)} more, then takes 1 of ${s.sites.church.stock.fuel ?? 0} fuel.` : '<span class="bad">! The generator is out of fuel.</span>'}</p>
<p class="small dim" style="margin-top:.5rem">When there is not enough to go around, the top of this list is served first.</p>${rows ? `<table>${rows}</table>` : '<p style="margin-top:.6rem">Nothing to staff yet.</p>'}
<h3 style="margin-top:1rem">Trust ${s.trust}</h3><p class="small dim">${s.trustLog.slice(-5).reverse().map((t) => `${hhmm(t.tick)} ${t.delta >= 0 ? '+' : '−'}${Math.abs(t.delta)} ${tr.report[t.key]?.[0] ?? ({ short: 'households went short', served: 'everyone fed', heat: 'left out in the heat', 'heat-safe': 'everyone safe from the heat', party: 'the lights went up' } as Record<string, string>)[t.key] ?? t.key}`).join('<br>') || 'No changes yet.'}</p>`;
  }
  private settle() {
    const s = this.g.state, f = forecast(s);
    const row = (r: (typeof f.rows)[0]) => `<tr><td><b>${siteName(r.site)}</b><div class="small dim">${r.covered ? 'Brought their own' : `needs ${inv(r.need)}`}</div></td><td class="num">${inv(r.have)}</td><td class="num dim">${sum(r.coming) ? inv(r.coming) : 'none'}</td><td class="${sum(r.short) ? 'bad' : 'good'}">${r.covered ? '✓ Covered' : sum(r.short) ? `! Short ${inv(r.short)}` : '✓ Ready'}</td></tr>`;
    const l = s.settlement;
    return `<p style="margin-top:.5rem">Every six hours each pair of households needs 1 food and 1 water, on the shelf where they live. Next at <b class="num">${hhmm(f.at)}</b>, in ${dur(f.at - s.tick)}.</p><table><tr><th>Place</th><th>On the shelf</th><th>On its way</th><th></th></tr>${f.rows.map(row).join('')}</table>
<p class="small dim" style="margin-top:.6rem">Citywide labour: ${labour(s)} shifts.</p>${l ? `<h3 style="margin-top:1rem">Last settlement, ${hhmm(l.tick)}</h3><table>${l.rows.map((r) => `<tr><td>${siteName(r.site)}</td><td class="num">${r.covered ? 'brought their own' : `got ${inv(r.got)} of ${inv(r.need)}`}</td></tr>`).join('')}</table>` : ''}`;
  }
  private menu() {
    const g = this.g, q = g.settings, chk = (k: string, l: string, v: boolean) => `<label class="check"><input type="checkbox" data-field="set-${k}" ${v ? 'checked' : ''}>${l}</label>`;
    const saves = this.saves.map((f) => `<tr><td><b>${f.header.slot.startsWith('auto') ? 'Autosave' : 'Saved game'}</b><div class="small dim num">Day ${Math.floor((f.header.tick + balance.clock.startMinute) / 1440) + 1}, ${hhmm(f.header.tick)}. Saved ${new Date(f.header.saved).toLocaleString()}</div></td><td>${bt('load', this.confirm === f.header.slot ? 'Load and lose this game?' : 'Load', { arg: f.header.slot })}</td></tr>`).join('');
    return `${g.started ? `<div class="rowx">${bt('save', 'Save now', { cls: 'go' })}${window === window.top ? bt('export', 'Export to a file') : ''}</div>` : ''}${saves ? `<table>${saves}</table>` : '<p class="small dim" style="margin-top:.6rem">No saved games yet.</p>'}
<div class="form" style="grid-template-columns:1fr"><label>Import a save file<input type="file" accept="application/json" data-field="import" style="min-height:44px;padding:.5rem 0"></label></div>
<h3 style="margin-top:1rem">Settings</h3><div class="form"><label>Text size<select data-field="set-text">${[1, 1.25, 1.5].map((v) => `<option value="${v}" ${v === q.text ? 'selected' : ''}>${v * 100}%</option>`).join('')}</select></label><label>Graphics (restarts the view)<select data-field="set-quality">${['high', 'medium', 'low'].map((v) => `<option ${v === q.quality ? 'selected' : ''}>${v}</option>`).join('')}</select></label></div>
${chk('pause', 'Pause when a new report arrives', q.pause)}${chk('motion', 'Reduced motion', q.motion)}${chk('contrast', 'High contrast panels', q.contrast)}
<h3 style="margin-top:.8rem">Controls</h3><p class="small dim">Drag to pan. Right-drag, or Q and E, to turn. Scroll to zoom. Click a place, or drag a crew card onto it. Space pauses, 1 2 3 set the speed, F follows a crew, Home returns to Crossroads, Esc clears. On touch: one finger pans, two fingers zoom and turn.</p>
<div class="rowx">${bt('modal', 'Credits and map sources', { arg: 'credits' })}${g.started ? bt('restart', this.confirm === 'restart' ? 'Start over? Autosaves stay.' : 'New evening') : ''}</div>`;
  }

  /** Place names follow the map; they are decoration, the board and inspector carry the same facts. */
  place() {
    const g = this.g, s = g.state, box = $('labels'); box.classList.toggle('hidden', !g.started);
    if (!g.started) return;
    const open = new Set(s.reports.filter((r) => r.state === 'open').map((r) => r.site)), rows = new Map(forecast(s).rows.map((r) => [r.site, sum(r.short)]));
    // Nearest-to-matter first; a label that would cover one already placed is left out.
    const placed: [number, number, number][] = [], rank = (id: SiteId) => (g.selected === id ? 0 : open.has(id) ? 1 : id === 'church' ? 2 : 3);
    for (const id of [...SITE_IDS].sort((a, b) => rank(a) - rank(b))) {
      let e = this.labels.get(id); const known = s.sites[id].status !== 'unknown';
      if (!e) { e = document.createElement('div'); e.className = 'label'; box.append(e); this.labels.set(id, e); }
      const b = siteBuilding(id), p = g.stage.project(b.centroid, b.height + 4);
      if (!known || p.off) { e.style.display = 'none'; continue; }
      const short = rows.get(id), hh = s.sites[id].households, html = `${siteName(id)}${short ? `<small>! ${short} short</small>` : hh ? `<small>${hh} households</small>` : ''}`;
      if (e.innerHTML !== html) e.innerHTML = html;
      const w = (html.length - (html.includes('<') ? 15 : 0)) * 4 * g.settings.text + 10;
      if (placed.some(([x, y, q]) => Math.abs(x - p.x) < w + q && Math.abs(y - p.y) < 24 * g.settings.text)) { e.style.display = 'none'; continue; }
      placed.push([p.x, p.y, w]);
      e.className = `label ${open.has(id) ? 'alert' : ''} ${g.selected === id ? 'sel' : ''}`; e.style.display = ''; e.style.transform = `translate(${Math.round(p.x)}px,${Math.round(p.y)}px) translate(-50%,-100%)`;
    }
  }
}
