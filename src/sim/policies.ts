import type { Nav } from '../geo/nav';
import { jobBlocked } from './orders';
import { command, create, step } from './step';
import type { Command, CrewId, State } from './types';
import { unit } from './world';

type Try = (s: State, free: CrewId) => Command | null;
const job = (id: string): Try => (_s, c) => ({ kind: 'job', crews: [c], job: id });
/** Commands that need no crew, attempted every tick until accepted once. */
type Office = Command[];
export interface Policy { name: string; crew: Try[]; office: Office }
const haul = (from: 'bluedoor' | 'market' | 'well', res: 'water' | 'food', n: number, vehicle: 'foot' | 'cart' = 'foot'): Try =>
  (_s, crew) => ({ kind: 'haul', crew, from, to: 'church', cargo: { [res]: n }, vehicle });
const svc = (from: any, to: any, cargo: any, vehicle: any = 'foot', back: any = {}): Command => ({ kind: 'service', from, to, cargo, vehicle, back });
const blocks: Office = [
  svc('well', 'church', { water: 8 }, 'cart'), svc('church', 'bluedoor', { food: 2, water: 2 }),
  svc('church', 'neighbors', { food: 1, water: 1 }), svc('church', 'hall', { food: 2, water: 2 }),
];

/** Three deliberately different openings. They expose broken economics; they cannot show that the game is fun. */
export const POLICIES: Policy[] = [
  { name: 'compact utilities',
    crew: [haul('bluedoor', 'water', 8), job('cart'), job('build:well:water'), job('unlock'), job('build:hall:kitchen'), job('agree-bluedoor'), job('agree-neighbors'), job('market'), job('tow'), job('build:hall:garden'), job('build:signal:generator'), haul('market', 'food', 4)],
    office: [{ kind: 'socket', mode: 'cooling' }, ...blocks, svc('hall', 'church', { food: 4 }), svc('market', 'church', { food: 4 })] },
  { name: 'neighborhood agreements',
    crew: [job('cart'), haul('bluedoor', 'water', 8), job('build:well:water'), job('entrust'), job('agree-bluedoor'), job('agree-neighbors'), job('unlock'), job('market'), job('build:hall:shelter'), haul('market', 'food', 4), job('tow'), job('build:hall:garden'), job('build:hall:kitchen')],
    office: [...blocks, svc('market', 'church', { food: 4 }), { kind: 'socket', mode: 'cooling' }] },
  { name: 'mobile recovery',
    crew: [job('cart'), haul('bluedoor', 'water', 8, 'cart'), job('build:well:water'), job('tow'), (_s, crew) => ({ kind: 'collect', crew }), job('strip'), job('market'), job('unlock'), job('build:hall:workshop'), job('agree-bluedoor'), job('agree-neighbors'), haul('market', 'food', 4), job('build:hall:garden'), job('build:hall:kitchen')],
    office: [{ kind: 'socket', mode: 'radio' }, ...blocks, svc('market', 'church', { food: 8 }, 'truck'), svc('hall', 'church', { food: 4 })] },
];

/** Once the street is standing, every plan converges on sources that never run out. Strict order: save up for the next one. */
const LASTING = ['build:hall:garden', 'build:hall:kitchen', 'build:hall:workshop', 'tow', 'build:church:solar', 'build:yard:reuse', 'build:signal:water', 'build:church:water'];
const LASTING_ROUTES: Office = [svc('hall', 'church', { food: 4 }), svc('church', 'yard', { scrap: 4 }, 'foot', { material: 4 }), svc('signal', 'church', { water: 4 })];

export function run(nav: Nav, p: Policy, until: number, onTick?: (s: State) => void, seed = 1301): State {
  const s = create(nav, seed), crew = [...p.crew], office = [...p.office];
  let lasting = false;
  while (s.tick < until) {
    if (!lasting && s.flags.party !== undefined) { lasting = true; crew.length = 0; office.push(...LASTING_ROUTES); }
    if (lasting && s.tick % 30 === 0 && s.sites.hall.facilities.some((f) => f.kind === 'kitchen' && f.status === 'running')) command(s, nav, { kind: 'contract', on: (s.sites.church.stock.food ?? 0) < 8 });
    for (const o of [...office]) if (!command(s, nav, o)) office.splice(office.indexOf(o), 1);
    for (const c of ['neighbors', 'repair'] as CrewId[]) {
      if (unit(s, c).steps.length) continue;
      for (const t of crew) { const cmd = t(s, c); if (cmd && !command(s, nav, cmd)) { crew.splice(crew.indexOf(t), 1); break; } }
      if (unit(s, c).steps.length || s.tick < 300) continue;
      const next = LASTING.find((j) => !['done', 'slots', 'entrusted', 'unsuitable'].includes(jobBlocked(s, j) ?? ''));
      const spare: Command[] = [
        { kind: 'job', crews: [c], job: 'relief' },
        ...(lasting && next ? [{ kind: 'job', crews: [c], job: next } as Command] : []),
        { kind: 'haul', crew: c, from: 'market', to: 'church', cargo: { food: 4 }, vehicle: 'foot' },
        { kind: 'haul', crew: c, from: 'market', to: 'hall', cargo: { produce: 4 }, vehicle: 'foot' },
        ...(lasting && (s.sites.church.stock.parts ?? 0) < 4 && (s.sites.hall.stock.scrap ?? 0) < 2 ? [{ kind: 'haul', crew: c, from: 'church', to: 'hall', cargo: { scrap: 4 }, vehicle: 'foot' } as Command] : []),
        { kind: 'haul', crew: c, from: 'hall', to: 'church', cargo: { parts: 1 }, vehicle: 'foot' },
        { kind: 'job', crews: [c], job: 'swap' }, ...((s.sites.church.stock.material ?? 0) < 10 ? [{ kind: 'job', crews: [c], job: 'sort' } as Command] : []),
        ...((s.sites.yard.stock.scrap ?? 0) < 8 ? [{ kind: 'job', crews: [c], job: 'scrap' } as Command] : []),
      ];
      for (const x of spare) if (!command(s, nav, x)) break;
    }
    for (const f of s.sites.church.facilities) if ((f.kind === 'cooling' || f.kind === 'radio') && f.on !== (!lasting || (f.kind === 'cooling' && s.tick < s.heat.end && s.tick > s.heat.start - 60))) command(s, nav, { kind: 'toggle', site: 'church', facility: f.id });
    for (const id of ['bluedoor', 'neighbors', 'hall'] as const) if (!s.sites[id].steward) command(s, nav, { kind: 'steward', site: id, policy: 'local' });
    step(s, nav);
    onTick?.(s);
  }
  return s;
}
