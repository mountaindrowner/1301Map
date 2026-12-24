import type { Nav } from '../geo/nav';
import { apply } from './orders';
import { allocate, heat, produce, settle } from './economy';
import { story } from './story';
import { moveUnits } from './units';
import { newWorld } from './world';
import type { Command, Logged, State } from './types';

/** Validate and apply one order. Accepted orders are logged so a session can be replayed exactly. */
export function command(s: State, nav: Nav, cmd: Command, id = s.commands.length + 1): string | null {
  if (s.commands.some((c) => c.id === id)) return 'duplicate-command';
  const why = apply(s, nav, structuredClone(cmd));
  if (!why) s.commands.push({ id, tick: s.tick, cmd: structuredClone(cmd) });
  return why;
}

/** One game minute. Returns the reasons a "skip to next decision" should stop here. */
export function step(s: State, nav: Nav): string[] {
  const stops: string[] = [];
  s.tick++;
  moveUnits(s, nav, stops);
  allocate(s, stops);
  produce(s);
  heat(s, stops);
  settle(s, stops);
  story(s, stops);
  return stops;
}
export function create(nav: Nav, seed?: number): State { const s = newWorld(nav, seed); story(s, []); return s; }

export function replay(nav: Nav, seed: number, log: Logged[], until: number): State {
  const s = create(nav, seed);
  for (let i = 0; ;) {
    while (i < log.length && log[i].tick === s.tick) { const why = command(s, nav, log[i].cmd, log[i].id); if (why) throw new Error(`replay diverged at ${s.tick}: ${why}`); i++; }
    if (s.tick >= until) return s;
    step(s, nav);
  }
}
