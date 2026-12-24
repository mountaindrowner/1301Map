import { aliases } from './geo/geo';
import type { State } from './sim/types';
import { hash } from './sim/world';

export const GAME_VERSION = '0.4.0';
export interface SaveFile { header: { game: string; schema: number; map: string; tick: number; saved: number; hash: string; slot: string }; state: State }

export function pack(state: State, slot: string): SaveFile {
  const copy = structuredClone(state);
  return { header: { game: GAME_VERSION, schema: copy.schema, map: aliases.snapshotSha256, tick: copy.tick, saved: Date.now(), hash: hash(copy), slot }, state: copy };
}
/** Checks a save before it can replace a running game. Never remaps homes onto a different map. */
export function verify(x: unknown): SaveFile {
  const f = x as SaveFile, s = f?.state;
  if (!f?.header || !s || !Array.isArray(s.units) || !s.sites || typeof s.tick !== 'number' || !Array.isArray(s.commands)) throw new Error('This is not a Two Miles Left save.');
  if (f.header.schema !== 1) throw new Error(`This save uses format ${f.header.schema}, which this version cannot read.`);
  if (f.header.map !== aliases.snapshotSha256) throw new Error('This save was made on a different map, so its homes would not line up. It was not loaded.');
  if (hash(s) !== f.header.hash) throw new Error('This save is damaged or was edited. It was not loaded.');
  return f;
}
const open = () => new Promise<IDBDatabase>((ok, no) => {
  const r = indexedDB.open('two-miles-left', 1);
  r.onupgradeneeded = () => r.result.createObjectStore('saves'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error);
});
async function tx<T>(mode: IDBTransactionMode, f: (s: IDBObjectStore) => IDBRequest<T>): Promise<T> {
  const db = await open();
  return new Promise((ok, no) => { const t = db.transaction('saves', mode), r = f(t.objectStore('saves')); t.oncomplete = () => { db.close(); ok(r.result); }; t.onerror = t.onabort = () => { db.close(); no(t.error); }; });
}
export async function list(): Promise<SaveFile[]> { return ((await tx('readonly', (s) => s.getAll())) as SaveFile[]).sort((a, b) => b.header.saved - a.header.saved); }
export const write = (f: SaveFile) => tx('readwrite', (s) => s.put(f, f.header.slot)).then(() => {});
/** Three rotating slots: the oldest is replaced, so the newest good save always survives a failed write. */
export async function autosave(state: State): Promise<void> {
  const have = await list(), slots = ['auto-1', 'auto-2', 'auto-3'], free = slots.find((q) => !have.some((h) => h.header.slot === q));
  await write(pack(state, free ?? have.filter((h) => h.header.slot.startsWith('auto')).at(-1)!.header.slot));
}
