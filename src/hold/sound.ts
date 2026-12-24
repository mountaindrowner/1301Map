import { Score, type Volumes } from './score';

/** Wind, a low hum in the dark, static and small notes are made on the spot. Music, voices and four effects are recordings, in score.ts. Nothing plays before the first click. */
export class Sound {
  score: Score | null = null; volumes: Volumes = { music: 1, voices: 1, effects: 1 }; private all!: GainNode;
  private c: AudioContext | null = null; private out!: GainNode; private wind!: GainNode; private hum!: GainNode; private noise!: AudioBuffer; private filter!: BiquadFilterNode;
  on = true;
  start() {
    if (this.c) return; try { this.c = new AudioContext(); } catch { return; }
    const c = this.c; this.all = c.createGain(); this.all.gain.value = this.on ? 1 : 0; const lid = c.createDynamicsCompressor(); lid.threshold.value = -9; lid.ratio.value = 6; this.all.connect(lid).connect(c.destination); this.out = c.createGain(); this.out.gain.value = 0.4 * this.volumes.effects; this.out.connect(this.all); this.score = new Score(c, this.all, this.volumes);
    this.noise = c.createBuffer(1, c.sampleRate * 3, c.sampleRate); const d = this.noise.getChannelData(0); let b = 0; for (let i = 0; i < d.length; i++) { b = (b + 0.03 * (Math.random() * 2 - 1)) / 1.03; d[i] = b * 3.4; }
    const n = c.createBufferSource(); n.buffer = this.noise; n.loop = true; this.filter = c.createBiquadFilter(); this.filter.type = 'bandpass'; this.filter.frequency.value = 420; this.filter.Q.value = 0.7; this.wind = c.createGain(); this.wind.gain.value = 0.2; n.connect(this.filter).connect(this.wind).connect(this.out); n.start();
    const l = c.createOscillator(), lg = c.createGain(); l.frequency.value = 0.09; lg.gain.value = 170; l.connect(lg).connect(this.filter.frequency); l.start();
    this.hum = c.createGain(); this.hum.gain.value = 0; for (const [f, g] of [[55, 0.5], [55.6, 0.4], [82.4, 0.2]]) { const o = c.createOscillator(), q = c.createGain(); o.type = 'triangle'; o.frequency.value = f; q.gain.value = g; o.connect(q).connect(this.hum); o.start(); } this.hum.connect(this.out);
  }
  set(on: boolean) { this.on = on; if (this.c) this.all.gain.setTargetAtTime(on ? 1 : 0, this.c.currentTime, 0.1); }
  mix(v: Volumes) { this.volumes = v; this.score?.volumes(v); if (this.c) this.out.gain.setTargetAtTime(0.4 * v.effects, this.c.currentTime, 0.05); }
  /** Some browsers put sound to sleep when the page is hidden. */
  wake(on: boolean) { if (this.c) void (on ? this.c.resume() : this.c.suspend()); }
  mood(night: boolean, danger: number) { if (!this.c) return; const t = this.c.currentTime; this.wind.gain.setTargetAtTime(night ? 0.34 + danger * 0.3 : 0.17, t, 1.2); this.hum.gain.setTargetAtTime(night ? 0.10 + danger * 0.16 : 0, t, 1.5); }
  private note(f: number, at = 0, len = 0.5, vol = 0.14, type: OscillatorType = 'triangle') { const c = this.c; if (!c) return; const o = c.createOscillator(), g = c.createGain(), t = c.currentTime + at; o.type = type; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0006, t + len); o.connect(g).connect(this.out); o.start(t); o.stop(t + len + 0.05); }
  private hiss(len: number, vol: number, f: number) { const c = this.c; if (!c) return; const n = c.createBufferSource(), q = c.createBiquadFilter(), g = c.createGain(), t = c.currentTime; n.buffer = this.noise; q.type = 'highpass'; q.frequency.value = f; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + len); n.connect(q).connect(g).connect(this.out); n.start(t, Math.random() * 2); n.stop(t + len); }
  play(k: 'tap' | 'found' | 'saved' | 'built' | 'feed' | 'out' | 'radio' | 'card' | 'dusk' | 'dawn' | 'won' | 'lost' | 'no') {
    const n = this.note.bind(this);
    if (k === 'tap') n(520, 0, 0.09, 0.05); if (k === 'no') n(140, 0, 0.18, 0.1, 'square'); if (k === 'found') { n(392, 0, 0.2, 0.06); n(523, 0.07, 0.25, 0.06); }
    if (k === 'saved') [392, 494, 587, 784].forEach((f, i) => n(f, i * 0.09, 0.6, 0.09)); if (k === 'built') { this.hiss(0.12, 0.7, 900); n(196, 0, 0.25, 0.14); n(294, 0.1, 0.4, 0.08); }
    if (k === 'feed') { this.hiss(0.5, 0.8, 1800); n(660, 0, 0.6, 0.1); n(990, 0.03, 0.7, 0.05); } if (k === 'out') { this.hiss(0.7, 0.9, 500); n(110, 0, 0.9, 0.2, 'sawtooth'); } if (k === 'radio') { this.hiss(1.4, 1.1, 2400); n(1240, 0.05, 0.12, 0.03, 'square'); }
    if (k === 'card') { this.hiss(0.1, 0.6, 3000); n(440, 0.05, 0.3, 0.08); n(660, 0.12, 0.4, 0.07); } if (k === 'dusk') { [220, 164.800, 110].forEach((f, i) => n(f, i * 0.55, 2.4, 0.16)); } if (k === 'dawn') [262, 330, 392, 523].forEach((f, i) => n(f, i * 0.22, 1.8, 0.08));
    if (k === 'won') [262, 330, 392, 523, 659, 784].forEach((f, i) => n(f, i * 0.28, 3, 0.1)); if (k === 'lost') [196, 185, 174.600, 130.800].forEach((f, i) => n(f, i * 0.7, 3, 0.14));
  }
}
