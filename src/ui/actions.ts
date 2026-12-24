import type { EN, SiteId } from '../geo/geo';
import type { Travel } from '../geo/nav';
import { jobBlocked } from '../sim/orders';
import type { Command, CrewId, Inv, State } from '../sim/types';
import { JOBS, SITES, available, fit, need, space, sum, vehiclesFree } from '../sim/world';
import { FACILITIES, jobDef } from '../sim/world';
import { inv, jobName, jobText, siteName } from './text';

export interface Action { id: string; label: string; detail: string; why: string | null; job?: string; haul?: { from: SiteId; to: SiteId; cargo: Inv }; collect?: boolean }
export interface Draft { action: Action; crews: CrewId[]; vehicle: Travel; via: EN[]; pickUp: boolean; cargo: Inv }

const HIDE = new Set(['unknown', 'unknown-site', 'done', 'not-needed', 'unsuitable', 'stripped', 'entrusted', 'slots']);
/** Everything a crew could do at a place, derived from the same checks the simulation uses. */
export function actionsFor(s: State, site: SiteId): Action[] {
  const out: Action[] = [];
  const job = (id: string) => { const why = jobBlocked(s, id); if (!why || !HIDE.has(why)) out.push({ id, label: jobName(id), detail: jobText(id), why, job: id }); };
  const haul = (from: SiteId, to: SiteId, cargo: Inv, label: string, detail: string) => { if (sum(cargo)) out.push({ id: `haul-${from}-${to}-${Object.keys(cargo)}`, label, detail, why: null, haul: { from, to, cargo } }); };
  const have = available(s, site), x = s.sites[site];
  if (site !== 'church' && !(site === 'yard' && s.flags.truck === undefined)) for (const r of ['water', 'food', 'produce', 'material', 'parts', 'fuel', 'scrap'] as const) {
    const n = have[r] ?? 0, own = need(x.households)[r] ?? 0;
    if (n > own) haul(site, 'church', { [r]: Math.min(24, n - own) }, `Bring ${r} to Crossroads`, `${n} here${own ? `, ${own} needed for the next settlement` : ''}`);
  }
  if (site === 'market' && (have.produce ?? 0) && s.sites.hall.facilities.some((f) => f.kind === 'kitchen')) haul('market', 'hall', { produce: have.produce }, 'Take produce to the kitchen', 'The hall kitchen cooks it into food');
  if (site !== 'church' && (x.households || x.facilities.length)) {
    const c = available(s, 'church'), want: Inv = {}, n = need(x.households), sp = space(s, site);
    for (const r of ['food', 'water'] as const) { const k = fit(sp, r, Math.min(c[r] ?? 0, Math.max(0, (n[r] ?? 0) - (x.stock[r] ?? 0)) || (x.households ? n[r]! : 0))); if (k > 0) want[r] = k; }
    haul('church', site, want, 'Bring supplies here', `${inv(want)} from Crossroads`);
    for (const f of x.facilities) for (const r of Object.keys(FACILITIES[f.kind].in ?? {}) as (keyof Inv)[]) if (r !== 'food' && (c[r] ?? 0) > 0) haul('church', site, { [r]: Math.min(4, c[r]!) }, `Bring ${r} here`, `${c[r]} at Crossroads`);
  }
  if (site === 'hall' && s.vehicles.truck && s.flags.group !== undefined && s.flags.groupJoined === undefined && s.flags.groupLate === undefined)
    out.push({ id: 'collect', label: 'Bring the families to Crossroads', detail: '6 households. Without a cooling room, they will be exposed when the heat comes.', why: vehiclesFree(s, 'truck') ? null : 'no-truck', collect: true });
  for (const id of Object.keys(JOBS)) if (JOBS[id].site === site) job(id);
  for (const k of SITES[site].options) job(`build:${site}:${k}`);
  return out;
}
export function defaultDraft(s: State, a: Action, prefer?: CrewId): Draft {
  const kind = a.job ? jobDef(s, a.job)?.kind : 'haul', want: CrewId = prefer ?? (kind === 'repair' ? 'repair' : 'neighbors'), other: CrewId = want === 'repair' ? 'neighbors' : 'repair';
  const idle = (c: CrewId) => !s.units.find((u) => u.id === c)!.steps.length;
  return { action: a, crews: [prefer || idle(want) || !idle(other) ? want : other], vehicle: a.haul && sum(a.haul.cargo) > 4 && vehiclesFree(s, 'cart') ? 'cart' : 'foot', via: [], pickUp: true, cargo: { ...(a.haul?.cargo ?? {}) } };
}
export function toCommand(d: Draft, queue = false): Command {
  const via = d.via.length ? d.via : undefined;
  if (d.action.job) return { kind: 'job', crews: d.crews, job: d.action.job, via, queue, collect: d.action.job === 'tow' && d.pickUp };
  if (d.action.collect) return { kind: 'collect', crew: d.crews[0] };
  const h = d.action.haul!;
  return { kind: 'haul', crew: d.crews[0], from: h.from, to: h.to, cargo: d.cargo, vehicle: d.vehicle, via, queue };
}
export const actionTitle = (a: Action) => (a.haul ? `${a.label}` : `${a.label}${a.job?.startsWith('build:') ? ` at ${siteName(a.job.split(':')[1])}` : ''}`);
