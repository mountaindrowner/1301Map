import type { SiteId } from '../geo/geo';
import { flag, has, minuteOfDay, note, remember, trust, visual } from './world';
import type { State } from './types';

interface Beat { id: string; site: SiteId; when: (s: State) => boolean; done: (s: State) => boolean; missed?: (s: State) => boolean; deadline?: (s: State) => number; onOpen?: (s: State) => void; reward?: number }
const f = (s: State, k: string) => s.flags[k];
const since = (s: State, k: string, n = 0) => f(s, k) !== undefined && s.tick >= f(s, k) + n;
const know = (id: SiteId, status: 'observed' | 'surveyed' = 'observed') => (s: State) => { if (s.sites[id].status === 'unknown') s.sites[id].status = status; };

/** Typed predicates only: content chooses from these, it never runs script. Order here is objective order. */
export const BEATS: Beat[] = [
  { id: 'towel', site: 'bluedoor', when: () => true, done: (s) => (s.hauls['bluedoor>church'] ?? 0) >= 8 || s.sites.bluedoor.households > 0 },
  { id: 'cart', site: 'neighbors', when: () => true, done: (s) => f(s, 'cart') !== undefined },
  { id: 'well', site: 'well', when: (s) => since(s, 'lead'), done: (s) => has(s, 'water', 'well'), onOpen: know('well', 'surveyed') },
  { id: 'socket', site: 'church', when: (s) => since(s, 'lead', 3), done: (s) => f(s, 'socket') !== undefined, reward: 0 },
  { id: 'group', site: 'hall', when: (s) => since(s, 'socket', 12) || s.tick >= 60, done: (s) => f(s, 'groupJoined') !== undefined && f(s, 'groupLate') === undefined, missed: (s) => f(s, 'groupLate') !== undefined, deadline: (s) => s.heat.start, onOpen: (s) => { know('hall')(s); flag(s, 'group'); } },
  { id: 'yard', site: 'yard', when: (s) => since(s, 'radioHeard') || f(s, 'signalTree') !== undefined || s.tick >= 130, done: (s) => f(s, 'truck') !== undefined, onOpen: (s) => { know('yard')(s); if (f(s, 'radioHeard') === undefined && f(s, 'signalTree') === undefined) flag(s, 'yardLate'); } },
  { id: 'terms', site: 'hall', when: (s) => since(s, 'groupLate', 5), done: (s) => f(s, 'groupOwn') !== undefined, reward: 2 },
  { id: 'hall', site: 'hall', when: (s) => since(s, 'unlocked'), done: (s) => f(s, 'wing') !== undefined },
  { id: 'signal', site: 'signal', when: (s) => has(s, 'water', 'well') || s.tick >= 100, done: (s) => f(s, 'signal') !== undefined || s.sites.signal.facilities.length > 0, onOpen: know('signal', 'surveyed') },
  { id: 'market', site: 'market', when: (s) => s.tick >= 80, done: (s) => f(s, 'contract') !== undefined, onOpen: know('market') },
  { id: 'route', site: 'well', when: (s) => since(s, 'wing') || s.sites.well.facilities.some((x) => x.made >= 2), done: (s) => s.services.some((v) => v.trips > 0) },
  { id: 'block-a', site: 'bluedoor', when: (s) => since(s, 'lead', 60), done: (s) => s.sites.bluedoor.households > 0 },
  { id: 'block-b', site: 'neighbors', when: (s) => since(s, 'lead', 60), done: (s) => s.sites.neighbors.households > 0 },
  { id: 'lights', site: 'church', when: (s) => s.sites.bluedoor.households > 0 && s.sites.neighbors.households > 0, done: (s) => f(s, 'party') !== undefined, reward: 0 },
  { id: 'north', site: 'north', when: (s) => since(s, 'party', 20), done: (s) => f(s, 'swapUsed') !== undefined, onOpen: know('north') },
];

export function partyReady(s: State): { blocks: boolean; service: boolean; served: boolean } {
  const real = (id: SiteId) => s.sites[id].supplied >= 1;
  return { blocks: real('bluedoor') && real('neighbors'), service: s.services.some((v) => v.active && v.trips >= 2), served: !!s.settlement?.ok };
}

export function story(s: State, stops: string[]) {
  if ((s.hauls['bluedoor>church'] ?? 0) >= 8 || f(s, 'cart') !== undefined) flag(s, 'lead');
  if (s.sites.church.facilities.some((x) => x.kind === 'radio' && x.status === 'running')) flag(s, 'radioHeard');
  if (s.sites.signal.status === 'entrusted') flag(s, 'signalTree');
  if (f(s, 'group') !== undefined && f(s, 'groupJoined') === undefined && s.tick >= s.heat.start && flag(s, 'groupLate')) note(s, 'group-late', 'hall');
  for (const b of BEATS) {
    let r = s.reports.find((x) => x.id === b.id);
    if (!r) {
      if (!b.when(s)) continue;
      b.onOpen?.(s);
      // Something the player already solved never becomes a chore.
      if (b.done(s)) { s.reports.push({ id: b.id, tick: s.tick, site: b.site, deadline: null, state: 'done', read: true }); continue; }
      r = { id: b.id, tick: s.tick, site: b.site, deadline: b.deadline?.(s) ?? null, state: 'open', read: false };
      s.reports.push(r); visual(s, 'report', b.site);
      if (s.tick) stops.push('report');
      continue;
    }
    if (r.state !== 'open') continue;
    if (b.missed?.(s)) { r.state = 'missed'; trust(s, -2, b.id); }
    else if (b.done(s)) { r.state = 'done'; if (b.reward !== 0) trust(s, b.reward ?? 4, b.id); stops.push('report'); }
  }
  const p = partyReady(s), m = minuteOfDay(s.tick);
  if (p.blocks && p.service && p.served && (m >= 1230 || m < 330) && flag(s, 'party')) {
    trust(s, 5, 'party'); note(s, 'party', 'church'); visual(s, 'party', 'church'); stops.push('party');
    remember(s, 'church', 'party'); remember(s, 'bluedoor', 'party'); remember(s, 'neighbors', 'party');
  }
}
