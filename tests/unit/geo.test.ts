import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { HALF, SITE_IDS, aliases, areaCentroid, district, inside, siteBuilding } from '../../src/geo/geo';
import { Nav } from '../../src/geo/nav';

const nav = new Nav(district);
describe('snapshot audit', () => {
  it('is the reviewed file, identical in the game and the legacy viewer', () => {
    for (const p of ['src/content/district.json', 'legacy/district.json'])
      expect(createHash('sha256').update(readFileSync(p)).digest('hex')).toBe(aliases.snapshotSha256);
    expect(district.buildings.length).toBe(aliases.buildings);
    expect(district.roads.length).toBe(aliases.roads);
    expect(new Set(district.buildings.map((b) => b.id)).size).toBe(858);
    expect(district.buildings.filter((b) => b.estimatedBy === 'default').length).toBe(18);
  });
  it.each(SITE_IDS)('%s still matches its reviewed outline', (id) => {
    const b = siteBuilding(id), a = aliases.sites[id];
    expect(Math.abs(b.centroid[0] - a.centroid[0])).toBeLessThan(1);
    expect(Math.abs(b.centroid[1] - a.centroid[1])).toBeLessThan(1);
    expect(Math.abs(b.area - a.area)).toBeLessThan(2);
  });
  it('stays inside the supplied square', () => {
    for (const b of district.buildings) for (const [x, y] of b.ring) expect(Math.max(Math.abs(x), Math.abs(y))).toBeLessThanOrEqual(HALF);
  });
  it('handles a concave L', () => {
    const L = [[0, 0], [4, 0], [4, 1], [1, 1], [1, 4], [0, 4]] as [number, number][];
    expect(areaCentroid(L).area).toBe(7);
    expect(inside(L, 0.5, 3)).toBe(true); expect(inside(L, 3, 3)).toBe(false);
  });
});
describe('navigation', () => {
  it('reaches every mission site both ways without entering a building', () => {
    for (const id of SITE_IDS) for (const how of ['foot', 'cart', 'truck'] as const) for (const [a, b] of [['church', id], [id, 'church']] as const) {
      const r = nav.route(nav.access[a], nav.access[b], how)!;
      expect(r, `${a}>${b} ${how}`).toBeTruthy();
      for (let i = 1; i < r.points.length; i++) for (let t = 0; t <= 1; t += 0.05) {
        const x = r.points[i - 1][0] * (1 - t) + r.points[i][0] * t, y = r.points[i - 1][1] * (1 - t) + r.points[i][1] * t;
        const hit = district.buildings.find((q) => Math.hypot(q.centroid[0] - x, q.centroid[1] - y) < 90 && inside(q.ring, x, y));
        expect(hit?.id, `${a}>${b} ${how} at ${x},${y}`).toBeUndefined();
      }
    }
  });
  it('access points are outside their own building', () => { for (const id of SITE_IDS) expect(inside(siteBuilding(id).ring, ...nav.access[id])).toBe(false); });
  it('explains an unreachable target with null', () => expect(nav.route(nav.access.church, [0, 0], 'foot')).toBeNull());
});
