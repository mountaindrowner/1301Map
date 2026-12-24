import { district } from '../geo/geo';
import { GAME_VERSION } from '../save';
import { M, type State, tablaFor } from './sim';

const B = district.buildings;
/** Saves only load on the map they were made on. Most of the white is all or nothing, so it is stored as runs of value and length, with nothing rounded. */
export const packSave = (s: State) => { const runs: number[] = []; for (const w of s.white) { if (runs.length && runs[runs.length - 2] === w) runs[runs.length - 1]++; else runs.push(w, 1); } return JSON.stringify({ game: GAME_VERSION, map: B.length, s: { ...s, white: runs } }); };
export function readSave(t: string | null): State | null {
  if (!t) return null;
  try {
    const f = JSON.parse(t), runs: unknown = f.s?.white; if (f.map !== B.length || (f.s?.v !== 1 && f.s?.v !== 2) || !Array.isArray(runs)) return null;
    const white: number[] = []; for (let i = 0; i < runs.length; i += 2) { if (!Number.isFinite(runs[i]) || !(runs[i + 1] > 0) || white.length + runs[i + 1] > M * M) return null; for (let n = 0; n < runs[i + 1]; n++) white.push(runs[i]); }
    return white.length === M * M ? upgrade({ ...f.s, white }) : null;
  } catch { return null; }
}
/** Version 1 games started before roles, kinds of night, the bell and the tabla. They carry on with all of them. */
function upgrade(s: State): State {
  if ((s.v as number) === 2) return s;
  return { ...s, v: 2, tally: { ...s.tally, guided: 0, fed: 0 }, role: null, name: '', kind: 'wall', call: null, rung: false, bell: 0, dog: false, after: false, tabla: tablaFor(s.seed), today: { streets: {}, searched: 0, saved: 0, built: 0 }, log: [] };
}
