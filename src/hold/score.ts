/** Recorded music, voices and effects. Everything is inside the game file; a track is only decoded while it is in use, because a decoded one takes about 28 MB. */
const FILES = import.meta.glob('./audio/**/*.mp3', { eager: true, query: '?inline', import: 'default' }) as Record<string, string>;
export type Track = 'title' | 'day' | 'road' | 'night' | 'danger' | 'dawn' | 'won';
/** Loops are exact numbers of beats at 84 to the minute (danger is 126, three beats to every two), so any two can overlap in time. */
const LOOP: Partial<Record<Track, number>> = { day: 80, road: 68.5714, night: 80, danger: 57.1429 };
const PAD = 0.25, BAR = (60 / 84) * 8;
export interface Volumes { music: number; voices: number; effects: number }
interface Playing { track: Track; src: AudioBufferSourceNode; gain: GainNode; level: number; at: number }

export class Score {
  private music: GainNode; private voices: GainNode; private effects: GainNode; private tone: BiquadFilterNode; private thin: BiquadFilterNode;
  private bufs = new Map<string, Promise<AudioBuffer>>(); private live: Playing[] = []; private want: Track | null = null; private speech: AudioBufferSourceNode | null = null; private sfx = new Set<AudioBufferSourceNode>(); private hushed = false; private risk = 0;
  constructor(private c: AudioContext, out: AudioNode, private vol: Volumes) {
    const g = (to: AudioNode) => { const n = c.createGain(); n.connect(to); return n; };
    this.voices = g(out); this.effects = g(out); this.music = g(out);
    this.tone = c.createBiquadFilter(); this.tone.type = 'lowpass'; this.tone.frequency.value = 18000; this.tone.connect(this.music);
    this.thin = c.createBiquadFilter(); this.thin.type = 'highpass'; this.thin.frequency.value = 10; this.thin.connect(this.tone); this.volumes(vol);
  }
  volumes(v: Volumes) { this.vol = v; const t = this.c.currentTime; this.voices.gain.setTargetAtTime(v.voices, t, 0.05); this.effects.gain.setTargetAtTime(v.effects * 0.7, t, 0.05); this.duck(); }
  private duck() { this.music.gain.setTargetAtTime(this.vol.music * 0.62 * (this.speech ? 0.42 : 1), this.c.currentTime, this.speech ? 0.12 : 0.6); }
  private load(key: string): Promise<AudioBuffer> {
    let p = this.bufs.get(key); if (p) return p;
    const data = FILES[`./audio/${key}.mp3`]; if (!data) return Promise.reject(new Error(`no sound called ${key}`));
    p = (async () => { let raw: ArrayBuffer; if (data.startsWith('data:')) { const s = atob(data.slice(data.indexOf(',') + 1)), b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i); raw = b.buffer; } else raw = await (await fetch(data)).arrayBuffer(); return this.c.decodeAudioData(raw); })();
    this.bufs.set(key, p); p.catch(() => this.bufs.delete(key)); return p;
  }
  private drop() { const keep = new Set<string>([...this.live.map((p) => p.track), ...(this.want === 'night' ? ['danger'] : []), ...(this.want ? [this.want] : [])].map((t) => `music/${t}`)); for (const k of this.bufs.keys()) if (k.startsWith('music/') && !keep.has(k)) this.bufs.delete(k); }
  private begin(track: Track, buf: AudioBuffer, at: number, level: number, fade: number, skip = 0) {
    const src = this.c.createBufferSource(), gain = this.c.createGain(), len = LOOP[track]; src.buffer = buf; if (len) { src.loop = true; src.loopStart = PAD; src.loopEnd = PAD + len; }
    gain.gain.setValueAtTime(0, at); gain.gain.linearRampToValueAtTime(level, at + fade); src.connect(gain).connect(this.thin); src.start(at, len ? PAD : skip); const p: Playing = { track, src, gain, level, at }; this.live.push(p);
    src.onended = () => { this.live = this.live.filter((q) => q !== p); this.drop(); }; return p;
  }
  private end(p: Playing, at: number, fade: number) { p.gain.gain.cancelScheduledValues(at); p.gain.gain.setTargetAtTime(0, at, fade / 3); try { p.src.stop(at + fade * 1.7); } catch { /* already stopped */ } }
  /** Changes the music. Loops hand over on a bar line; one-off pieces start at once. */
  async scene(track: Track | null, o: { fade?: number; level?: number; skip?: number } = {}) {
    if (track === this.want) return; this.want = track; const fade = o.fade ?? 1.6;
    if (!track) { for (const p of this.live) this.end(p, this.c.currentTime, fade); return; }
    let buf: AudioBuffer, second: AudioBuffer | null = null; try { [buf, second] = await Promise.all([this.load(`music/${track}`), track === 'night' ? this.load('music/danger') : Promise.resolve(null)]); } catch { return; }
    if (this.want !== track) return; const now = this.c.currentTime + 0.05, old = this.live.find((p) => LOOP[p.track]); let at = now;
    if (old && LOOP[track] && old.at < now) at = old.at + Math.ceil((now - old.at) / BAR) * BAR;
    for (const p of this.live) this.end(p, at, fade); this.begin(track, buf, at, o.level ?? 1, LOOP[track] ? 0.5 : 0.05, o.skip ?? 0);
    if (second) { this.risk = 0; this.begin('danger', second, at, 0, 0.01); } this.drop();
  }
  /** 0 calm, 1 about to lose a light. Both night tracks run together all night, so this can move at any moment and stay in time. */
  danger(k: number) {
    if (this.want !== 'night') return; const to = k > 0.62 ? 1 : k < 0.4 ? 0 : this.risk; const t = this.c.currentTime; if (to === this.risk || this.live.some((p) => p.track === 'danger' && p.at > t)) return; this.risk = to;
    for (const p of this.live) { if (p.track === 'danger') { p.gain.gain.cancelScheduledValues(t); p.gain.gain.setTargetAtTime(to, t, 0.5); } if (p.track === 'night') { p.gain.gain.cancelScheduledValues(t); p.gain.gain.setTargetAtTime(to ? 0.12 : 1, t, 0.7); } }
  }
  /** Muffled while the game is paused, as if through a wall. */
  muffle(on: boolean) { if (on === this.hushed) return; this.hushed = on; this.tone.frequency.setTargetAtTime(on ? 520 : 18000, this.c.currentTime, 0.18); }
  /** Thin and small, like a car radio. */
  radio(on: boolean) { this.thin.frequency.setTargetAtTime(on ? 420 : 10, this.c.currentTime, 0.05); this.tone.frequency.setTargetAtTime(on ? 3200 : 18000, this.c.currentTime, 0.05); this.hushed = false; }
  async voice(id: string) {
    this.quiet(); let buf: AudioBuffer; const token = {}; this.saying = token; try { buf = await this.load(`voice/${id}`); } catch { return; } this.bufs.delete(`voice/${id}`); if (this.saying !== token) return;
    const s = this.c.createBufferSource(); s.buffer = buf; s.connect(this.voices); this.speech = s; this.duck(); s.onended = () => { if (this.speech === s) { this.speech = null; this.duck(); } }; s.start();
  }
  private saying: object | null = null;
  quiet() { this.saying = null; const s = this.speech; this.speech = null; try { s?.stop(); } catch { /* not started */ } this.duck(); }
  async effect(name: 'white' | 'bell' | 'evening' | 'bus', level = 1) { let buf: AudioBuffer; try { buf = await this.load(`sfx/${name}`); } catch { return; } const s = this.c.createBufferSource(), g = this.c.createGain(); g.gain.value = level; s.buffer = buf; s.connect(g).connect(this.effects); this.sfx.add(s); s.onended = () => this.sfx.delete(s); s.start(); }
  stopEffects() { for (const s of this.sfx) try { s.stop(); } catch { /* done */ } }
  /** What is sounding now, for tests. */
  get now() { return { want: this.want, live: this.live.map((p) => p.track), speaking: !!this.speech, held: [...this.bufs.keys()] }; }
}
export const SOUND_FILES = Object.keys(FILES);
