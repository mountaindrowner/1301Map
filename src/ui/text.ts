import en from '../content/en.json';
import type { SiteId } from '../geo/geo';
import { type Inv, type Report, RESOURCES, type Resource } from '../sim/types';
import { minuteOfDay, sum } from '../sim/world';

export const tr = en as any;
export const esc = (x: unknown) => String(x).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
export const siteName = (id: SiteId | string): string => tr.sites[id]?.[0] ?? id;
export function fill(t: string, v: Record<string, unknown> = {}): string {
  return t.replace(/\{(\w+)\}/g, (_, k) => { const x = v[k]; if (['from', 'to', 'site'].includes(k)) return siteName(String(x)); if (k === 'resource') return tr.res[String(x)] ?? x; if (k === 'facility') return tr.facility[String(x)]?.[0] ?? x; if (k === 'why') return tr.error[String(x)] ?? x; return String(x ?? ''); });
}
export const err = (code: string, v?: Record<string, unknown>) => fill(tr.error[code] ?? code, v);
export const hhmm = (tick: number) => { const m = minuteOfDay(tick); return `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
export const dur = (m: number) => (m < 60 ? `${m} min` : `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ''}`);
export const inv = (i: Inv, none = 'nothing') => (sum(i) ? RESOURCES.filter((r) => i[r]).map((r) => `${i[r]} ${tr.res[r]}`).join(', ') : none);
export const resName = (r: Resource): string => tr.res[r];
export const jobName = (id: string): string => (id.startsWith('build:') ? tr.facility[id.split(':')[2]][0] : tr.job[id][0]);
export const jobText = (id: string): string => (id.startsWith('build:') ? tr.facility[id.split(':')[2]][1] : tr.job[id][1]);
export const reportText = (r: Report) => { const [title, who, line, ask] = tr.report[r.id]; return { title, who, line, ask } as Record<string, string>; };
