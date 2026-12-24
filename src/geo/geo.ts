import raw from '../content/district.json';
import aliases from '../content/aliases.json';

export type EN = readonly [east: number, north: number];
export interface Building { id: string; ring: EN[]; height: number; estimatedBy: string; area: number; centroid: EN }
export interface Road { id: number; name: string; width: number; points: EN[] }
export interface District { origin: EN; buildings: Building[]; roads: Road[] }

/** Half-width of the supplied snapshot, metres. */
export const HALF = 550;
/** Two miles, as a radius from the church. */
export const HORIZON_M = 3218.688;

export function areaCentroid(r: readonly EN[]): { area: number; centroid: EN } {
  let a = 0, x = 0, y = 0;
  for (let i = 0; i < r.length; i++) {
    const [p, q] = r[i], [s, t] = r[(i + 1) % r.length], c = p * t - s * q;
    a += c; x += (p + s) * c; y += (q + t) * c;
  }
  return { area: Math.abs(a / 2), centroid: [x / (3 * a), y / (3 * a)] };
}

export function inside(r: readonly EN[], x: number, y: number): boolean {
  let hit = false;
  for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
    const [ax, ay] = r[i], [bx, by] = r[j];
    if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) hit = !hit;
  }
  return hit;
}

export function segDist(x: number, y: number, a: EN, b: EN): number {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = dx * dx + dy * dy;
  const t = l ? Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / l)) : 0;
  return Math.hypot(x - a[0] - t * dx, y - a[1] - t * dy);
}

const data = raw as unknown as { origin: EN; buildings: Omit<Building, 'area' | 'centroid'>[]; roads: Road[] };
export const district: District = {
  origin: data.origin,
  roads: data.roads,
  buildings: data.buildings.map((b) => ({ ...b, ...areaCentroid(b.ring) })),
};
export const buildingById = new Map(district.buildings.map((b) => [b.id, b]));

export type SiteId = keyof typeof aliases.sites;
export const SITE_IDS = Object.keys(aliases.sites) as SiteId[];
export const siteBuilding = (id: SiteId): Building => {
  const b = buildingById.get(aliases.sites[id].key);
  if (!b) throw new Error(`Snapshot is missing ${id}`);
  return b;
};
export const siteByBuilding = new Map(SITE_IDS.map((s) => [aliases.sites[s].key, s]));
export { aliases };
