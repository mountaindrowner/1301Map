import * as T from 'three';
import { HALF } from '../geo/geo';

/** One picture of where lamplight falls, shared by every surface, so hundreds of lamps cost one texture read. */
export const LAMP_N = 275;
export const lampData = new Uint8Array(LAMP_N * LAMP_N * 4);
export const lampTex = new T.DataTexture(lampData, LAMP_N, LAMP_N); lampTex.magFilter = lampTex.minFilter = T.LinearFilter; lampTex.needsUpdate = true;
export const lampPower = { value: 0 };

type Shader = Parameters<T.Material['onBeforeCompile']>[0];
/** Adds lamplight to a standard material. `key` keeps three.js from sharing one compiled shader between different patches. */
export function glow<M extends T.Material>(m: M, key: string, more?: (s: Shader) => void): M {
  m.customProgramCacheKey = () => key;
  m.onBeforeCompile = (s) => {
    more?.(s); s.uniforms.uLamp = { value: lampTex }; s.uniforms.uLampPower = lampPower;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vLamp;varying float vLampY;').replace('#include <begin_vertex>', `#include <begin_vertex>
vec4 lw=vec4(transformed,1.);
#ifdef USE_INSTANCING
lw=instanceMatrix*lw;
#endif
lw=modelMatrix*lw;vLamp=vec2(lw.x,-lw.z)/${(2 * HALF).toFixed(1)}+.5;vLampY=lw.y;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vLamp;varying float vLampY;uniform sampler2D uLamp;uniform float uLampPower;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nfloat lampHere=texture2D(uLamp,vLamp).r*uLampPower*smoothstep(16.,2.,vLampY);totalEmissiveRadiance+=diffuseColor.rgb*mix(vec3(1.,.40,.11),vec3(1.,.72,.38),lampHere)*lampHere*1.35;');
  };
  return m;
}
/** Paints soft pools. Where lights overlap the brighter one wins, with a little added. */
export function paintLamps(ls: { at: readonly [number, number]; r: number; k: number }[]) {
  const f = new Float32Array(LAMP_N * LAMP_N), c = (2 * HALF) / LAMP_N;
  for (const l of ls) { const R = l.r * 1.12, i0 = Math.max(0, Math.floor((l.at[0] - R + HALF) / c)), i1 = Math.min(LAMP_N - 1, Math.ceil((l.at[0] + R + HALF) / c)), j0 = Math.max(0, Math.floor((l.at[1] - R + HALF) / c)), j1 = Math.min(LAMP_N - 1, Math.ceil((l.at[1] + R + HALF) / c));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = Math.hypot((i + 0.5) * c - HALF - l.at[0], (j + 0.5) * c - HALF - l.at[1]) / R; if (d >= 1) continue; const v = l.k * (0.16 * Math.min(1, (1 - d) * 7) + 0.84 * (1 - d) ** 2.1), o = j * LAMP_N + i; f[o] = Math.max(f[o], v) + Math.min(f[o], v) * 0.3; } }
  for (let i = 0; i < f.length; i++) lampData[i * 4] = Math.min(255, f[i] * 255);
  lampTex.needsUpdate = true;
}
