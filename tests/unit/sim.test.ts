import { describe, expect, it } from 'vitest';
import { newFacility, preview, planFor } from '../../src/sim/orders';
import { command, create, step } from '../../src/sim/step';
import { forecast, staffed } from '../../src/sim/economy';
import type { Command, State } from '../../src/sim/types';
import { available, balance, fit, fits, households, need, power, space, sum, unit } from '../../src/sim/world';
import { conserved, nav } from './helpers';

const ok = (s: State, c: Command) => expect(command(s, nav, c)).toBeNull();
const go = (s: State, n: number) => { for (let i = 0; i < n; i++) step(s, nav); };
const until = (s: State, f: () => boolean, max = 600) => { let i = 0; while (!f()) { step(s, nav); if (++i > max) throw new Error('timed out'); } };
const fetch: Command = { kind: 'haul', crew: 'neighbors', from: 'bluedoor', to: 'church', cargo: { water: 8 }, vehicle: 'foot' };

describe('gate 1: one trip', () => {
  it('collects eight water and delivers it exactly once', () => {
    const s = create(nav); s.vehicles.cart = 1; // fixture advantage: Gate 1 only
    ok(s, { ...fetch, vehicle: 'cart' } as Command);
    until(s, () => !unit(s, 'neighbors').steps.length);
    expect(s.sites.church.stock.water).toBe(20); expect(s.sites.bluedoor.stock.water ?? 0).toBe(0);
    go(s, 30); expect(s.sites.church.stock.water).toBe(20); conserved(s);
  });
  it('first four units arrive within 12 game minutes and 90 real seconds', () => {
    const s = create(nav); ok(s, fetch);
    until(s, () => (s.sites.church.stock.water ?? 0) > 12);
    expect(s.sites.church.stock.water).toBe(16);
    expect(s.tick).toBeLessThanOrEqual(12); expect((s.tick / balance.clock.slowRate) * 60).toBeLessThanOrEqual(90);
  });
  it('previews the finish time it then achieves', () => {
    const s = create(nav), p = preview(s, nav, fetch); ok(s, fetch);
    until(s, () => !unit(s, 'neighbors').steps.length);
    expect(Math.abs(s.tick - p.done)).toBeLessThanOrEqual(1);
  });
});

describe('dispatch', () => {
  it('two crews cannot reserve the same crate, and a double click sends one order', () => {
    const s = create(nav); ok(s, fetch);
    expect(command(s, nav, { ...fetch, crew: 'repair' } as Command)).toBe('reserved');
    expect(command(s, nav, fetch)).toBe('busy');
    expect(command(s, nav, { kind: 'cancel', crew: 'neighbors' }, 1)).toBe('duplicate-command');
  });
  it('cancel before pickup frees the reservation; after pickup the load walks home', () => {
    const s = create(nav); ok(s, fetch); go(s, 1); ok(s, { kind: 'cancel', crew: 'neighbors' });
    expect(available(s, 'bluedoor').water).toBe(8);
    until(s, () => !unit(s, 'neighbors').steps.length); ok(s, fetch);
    until(s, () => sum(unit(s, 'neighbors').carry) > 0); ok(s, { kind: 'cancel', crew: 'neighbors' });
    until(s, () => !unit(s, 'neighbors').steps.length);
    expect(s.sites.church.stock.water).toBe(16); expect(s.sites.bluedoor.stock.water).toBe(4); conserved(s);
  });
  it('building inputs are staged, returned on cancel and spent once work starts', () => {
    const s = create(nav); ok(s, { kind: 'job', crews: ['repair'], job: 'cart' }); until(s, () => s.flags.lead !== undefined && !unit(s, 'repair').steps.length);
    const job: Command = { kind: 'job', crews: ['repair'], job: 'build:well:water' };
    ok(s, job); expect(s.sites.church.stock.material).toBe(7); conserved(s);
    ok(s, { kind: 'cancel', crew: 'repair' }); expect(s.sites.church.stock.material).toBe(10); conserved(s);
    until(s, () => !unit(s, 'repair').steps.length); ok(s, job); until(s, () => !!s.jobs['build:well:water']?.started); go(s, 2);
    ok(s, { kind: 'cancel', crew: 'repair' }); expect(s.sites.church.stock.material).toBe(7); conserved(s);
    // Progress survives: finishing it costs nothing more.
    expect(planFor(s, nav, job).cost).toEqual({});
  });
  it('queues up to two further orders', () => {
    const s = create(nav); ok(s, fetch);
    const cart: Command = { kind: 'job', crews: ['neighbors'], job: 'cart', queue: true };
    ok(s, cart); ok(s, { kind: 'haul', crew: 'neighbors', from: 'church', to: 'bluedoor', cargo: { food: 1 }, vehicle: 'foot', queue: true });
    expect(command(s, nav, cart)).toBe('queue-full');
    until(s, () => s.vehicles.cart === 1);
  });
});

describe('services', () => {
  it('24 households eat 12 and drink 12; settlement order matches the opening balance check', () => {
    expect(need(24)).toEqual({ food: 12, water: 12 });
    const s = create(nav); ok(s, fetch); go(s, 360);
    // 12 + 8 recovered - 6 drunk, 18 - 6 eaten.
    expect(s.settlement?.ok).toBe(true); expect(s.sites.church.stock.water).toBe(14); expect(s.sites.church.stock.food).toBe(12); conserved(s);
  });
  it('3 W cannot carry two 2 W loads, and priority decides which one waits', () => {
    const s = create(nav); s.sites.church.households = 40;
    newFacility(s, 'cooling', 'church'); newFacility(s, 'radio', 'church'); go(s, 1);
    const st = () => Object.fromEntries(s.sites.church.facilities.map((f) => [f.kind, f.status]));
    expect(st()).toEqual({ cooling: 'running', radio: 'power' }); expect(power(s)).toEqual({ supply: 3, used: 2 });
    ok(s, { kind: 'priority', id: 'radio@church', dir: -1 }); go(s, 1);
    expect(st()).toEqual({ cooling: 'power', radio: 'running' });
  });
  it('a powered pump yields 12 an interval and a cranked one 6', () => {
    for (const [tank, n] of [[1e6, 12], [0, 6]]) {
      const s = create(nav); s.tank = tank; delete s.sites.church.stock.fuel;
      newFacility(s, 'water', 'well'); go(s, 360); expect(s.sites.well.stock.water).toBe(n);
    }
  });
  it('building stock can never crowd out drinking water', () => {
    const s = create(nav); s.sites.church.stock = { material: 48, water: 0 };
    expect(command(s, nav, { kind: 'haul', crew: 'repair', from: 'bluedoor', to: 'church', cargo: { water: 8 }, vehicle: 'foot' })).toBeNull();
    s.sites.bluedoor.stock.material = 4;
    expect(command(s, nav, { kind: 'haul', crew: 'neighbors', from: 'bluedoor', to: 'church', cargo: { material: 4 }, vehicle: 'foot' })).toBe('full');
  });
  it('a hall full of produce still leaves the cook room, and the garden stops first', () => {
    const s = create(nav), hall = s.sites.hall; hall.stock = { produce: 68, water: 12 };
    expect(fits(space(s, 'hall'), { food: 1 }), 'no room before cooking').toBe(false);
    expect(fits(space(s, 'hall', true, { produce: 2 }), { food: 2 }), 'ingredients make room as they are used').toBe(true);
    hall.stock = { produce: 20, water: 11 };
    expect(fits(space(s, 'hall'), { produce: 2 }), 'garden rests').toBe(false); expect(fits(space(s, 'hall'), { food: 6 }), 'kitchen works').toBe(true);
    hall.stock = {}; const sp = space(s, 'hall'); fit(sp, 'water', 500); expect(fit(sp, 'food', 500), 'water cannot take the food shelf').toBe(12);
  });
  it('a shelf full of scrap can always be sorted into building material', () => {
    const s = create(nav); s.flags.lead = 0; s.sites.church.stock = { scrap: 48 };
    expect(command(s, nav, { kind: 'job', crews: ['neighbors'], job: 'sort' })).toBeNull(); for (let i = 0; i < 80; i++) step(s, nav);
    expect(s.sites.church.stock.material).toBe(2); expect(s.sites.church.stock.scrap).toBe(45);
  });
  it('a missed delivery is forecast before it hurts', () => {
    const s = create(nav); s.sites.church.stock.water = 0; const f = forecast(s);
    expect(f.short).toBe(true); expect(f.rows[0].short).toEqual({ water: 6 });
  });
});

describe('fail forward', () => {
  it('no parts still brings the truck home, only slower', () => {
    const s = create(nav); go(s, 131); s.sites.church.stock.parts = 0; s.ledger.used.parts = 4;
    ok(s, { kind: 'job', crews: ['repair'], job: 'tow' }); until(s, () => s.vehicles.truck === 1);
    until(s, () => !unit(s, 'repair').steps.length); expect(s.sites.church.stock.parts).toBe(2); conserved(s);
  });
  it('missing the group changes the agreement instead of deleting them', () => {
    const s = create(nav); ok(s, { kind: 'job', crews: ['repair'], job: 'cart' }); go(s, 160);
    expect(s.reports.find((r) => r.id === 'group')?.state).toBe('missed');
    ok(s, { kind: 'job', crews: ['repair'], job: 'unlock' }); until(s, () => s.flags.unlocked !== undefined && !unit(s, 'repair').steps.length);
    expect(households(s)).toBe(12);
    ok(s, { kind: 'job', crews: ['neighbors'], job: 'terms' }); until(s, () => s.flags.groupOwn !== undefined); expect(households(s)).toBe(18);
  });
  it('total neglect for five days never removes people or the way back', () => {
    const s = create(nav); go(s, 7200);
    expect(households(s)).toBe(12); expect(staffed(s).total).toBeGreaterThanOrEqual(2);
    ok(s, { kind: 'job', crews: ['neighbors'], job: 'relief' }); ok(s, { kind: 'job', crews: ['repair'], job: 'cart' });
    until(s, () => s.vehicles.cart === 1); conserved(s);
  });
});
