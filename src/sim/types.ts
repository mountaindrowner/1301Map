import type { EN, SiteId } from '../geo/geo';
import type { Travel } from '../geo/nav';

export type Resource = 'water' | 'food' | 'produce' | 'material' | 'parts' | 'fuel' | 'care' | 'scrap';
export const RESOURCES: Resource[] = ['water', 'food', 'produce', 'material', 'parts', 'fuel', 'care', 'scrap'];
export type Inv = Partial<Record<Resource, number>>;
export type FacilityKind = 'cooling' | 'radio' | 'water' | 'shelter' | 'kitchen' | 'workshop' | 'garden' | 'generator' | 'solar' | 'reuse';
export type CrewId = 'neighbors' | 'repair';
export type Policy = 'local' | 'share';

export interface Facility {
  id: string; kind: FacilityKind; on: boolean;
  /** Minutes of real service toward the next batch. */
  progress: number;
  readyAt: number;
  /** Temporary supply that does not use the shared grid. */
  ownPowerUntil: number;
  tank: number;
  status: 'running' | 'starting' | 'off' | 'staff' | 'power' | 'input' | 'full' | 'fuel' | 'night';
  made: number;
  /** Hand-cranked at a reduced rate because the grid cannot carry it. */
  manual: boolean;
}
export type SiteStatus = 'unknown' | 'observed' | 'surveyed' | 'recovered' | 'online' | 'entrusted';
export interface Site {
  id: SiteId; status: SiteStatus; stock: Inv; households: number; berths: number;
  facilities: Facility[];
  misses: number; supplied: number;
  /** Percent of need met at the last settlement. */
  fill: number;
  /** Newcomers bring enough to get through one settlement. */
  coveredUntil: number;
  relief: Inv;
  steward: Policy | null;
  scar: boolean;
  history: { tick: number; key: string }[];
}
export type Step =
  | { k: 'go'; site: SiteId; via?: EN[] }
  | { k: 'take'; vehicle: 'cart' | 'truck' }
  | { k: 'load'; site: SiteId; cargo: Inv }
  | { k: 'loadall'; site: SiteId }
  | { k: 'board'; site: SiteId }
  | { k: 'unload'; site: SiteId }
  | { k: 'work'; job: string }
  | { k: 'release' };
export interface Unit {
  id: string; kind: 'crew' | 'porter';
  pos: EN; site: SiteId | null;
  steps: Step[];
  /** Minutes spent in the current step. */
  t: number;
  path: EN[] | null; pathCm: number; doneCm: number;
  carry: Inv; people: number;
  vehicle: Travel;
  order: string | null;
  /** Where the current load was picked up. */
  from: SiteId | null;
  blocked: 'full' | 'route' | null;
  /** Up to two further orders behind the current one. */
  queue: Command[];
}
export interface Service {
  id: string; from: SiteId; to: SiteId; cargo: Inv; back: Inv; vehicle: Travel;
  active: boolean; trips: number; delivered: number; created: number;
  state: 'running' | 'waiting' | 'staff'; replaces: boolean;
}
export interface JobState { progress: number; started: boolean; staged: Inv; done: boolean; byHand?: boolean }
export interface Report { id: string; tick: number; site: SiteId; deadline: number | null; state: 'open' | 'done' | 'missed'; read: boolean }
export interface LogLine { tick: number; key: string; site: SiteId | null; vars: Record<string, string | number> }
export interface VisualEvent { n: number; tick: number; kind: string; site: SiteId | null }
export interface Settlement {
  tick: number;
  rows: { site: SiteId; households: number; need: Inv; got: Inv; covered: boolean }[];
  ok: boolean;
}
export type Command =
  | { kind: 'job'; crews: CrewId[]; job: string; via?: EN[]; queue?: boolean; collect?: boolean }
  | { kind: 'haul'; crew: CrewId; from: SiteId; to: SiteId; cargo: Inv; vehicle: Travel; via?: EN[]; queue?: boolean }
  | { kind: 'collect'; crew: CrewId }
  | { kind: 'cancel'; crew: CrewId }
  | { kind: 'socket'; mode: 'cooling' | 'radio' }
  | { kind: 'convert'; to: FacilityKind }
  | { kind: 'toggle'; site: SiteId; facility: string }
  | { kind: 'priority'; id: string; dir: 1 | -1 }
  | { kind: 'service'; from: SiteId; to: SiteId; cargo: Inv; back?: Inv; vehicle: Travel }
  | { kind: 'service-end'; id: string }
  | { kind: 'steward'; site: SiteId; policy: Policy }
  | { kind: 'contract'; on: boolean }
  | { kind: 'read'; report: string };
export interface Logged { id: number; tick: number; cmd: Command }

export interface State {
  schema: 1; seed: number; tick: number;
  commands: Logged[];
  sites: Record<SiteId, Site>;
  units: Unit[];
  services: Service[];
  jobs: Record<string, JobState>;
  vehicles: { cart: number; truck: number };
  truckCm: number;
  /** Order in which facilities claim labour and power. */
  priority: string[];
  tank: number;
  trust: number; trustLog: { tick: number; delta: number; key: string }[];
  flags: Record<string, number>;
  heat: { start: number; end: number; settled: boolean };
  reports: Report[];
  log: LogLine[];
  events: VisualEvent[]; eventSeq: number;
  settlement: Settlement | null;
  hauls: Record<string, number>;
  ledger: Record<'made' | 'used', Inv>;
  nextId: number;
}
