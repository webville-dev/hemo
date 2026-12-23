import { SOUNDS } from "../web/src/sound.ts";
import { BAR, BEAT, LENGTH, PART } from "./time.ts";

const RATE = 48000;
const SECONDS = LENGTH * BEAT;
const SEMITONES: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const F_MAJOR = [5, 7, 9, 10, 0, 2, 4];

/** A sound from the game, at a beat. */
export type Cue = { beat: number; sound: keyof typeof SOUNDS | "splat" | "boom" | "tick" | "beep" | "whoosh" | "suck" | "fall"; volume?: number };

/** "Bb4" or "C#6" as a midi number. */
function midi(name: string): number {
  const [, letter = "C", sign = "", octave = "4"] = /^([A-G])([#b]?)(-?\d)$/.exec(name) ?? [];
  return (SEMITONES[letter] ?? 0) + (sign === "#" ? 1 : sign === "b" ? -1 : 0) + (Number(octave) + 1) * 12;
}
const hertz = (note: number) => 440 * 2 ** ((note - 69) / 12);

/** The next note down the F major scale, twice: a third below. */
function thirdBelow(note: number): number {
  let left = 2;
  let at = note;
  while (left > 0) if (F_MAJOR.includes(--at % 12)) left--;
  return at;
}

type Tune = readonly (readonly [start16: number, length16: number, note: string])[];
const CHORUS: readonly { root: string; chord: readonly string[]; tune: Tune }[] = [
  { root: "Bb1", chord: ["Bb3", "D4", "F4"], tune: [[0, 3, "F5"], [3, 3, "D5"], [6, 2, "F5"], [8, 4, "G5"], [12, 2, "F5"], [14, 2, "D5"]] },
  { root: "C2", chord: ["C4", "E4", "G4"], tune: [[0, 3, "E5"], [3, 3, "C5"], [6, 2, "E5"], [8, 6, "G5"], [14, 2, "A5"]] },
  { root: "A1", chord: ["A3", "C4", "E4"], tune: [[0, 6, "A5"], [6, 2, "G5"], [8, 3, "E5"], [11, 3, "C5"], [14, 2, "D5"]] },
  { root: "D2", chord: ["A3", "D4", "F4"], tune: [[0, 10, "D5"], [10, 2, "A4"], [12, 2, "C5"], [14, 2, "D5"]] },
  { root: "Bb1", chord: ["Bb3", "D4", "F4"], tune: [[0, 3, "F5"], [3, 3, "D5"], [6, 2, "F5"], [8, 4, "Bb5"], [12, 2, "A5"], [14, 2, "F5"]] },
  { root: "C2", chord: ["C4", "E4", "G4"], tune: [[0, 3, "G5"], [3, 3, "E5"], [6, 2, "G5"], [8, 4, "C6"], [12, 4, "Bb5"]] },
  { root: "A1", chord: ["A3", "C#4", "G4"], tune: [[0, 4, "A5"], [4, 2, "G5"], [6, 2, "A5"], [8, 4, "C#6"], [12, 4, "E6"]] },
  { root: "D2", chord: ["A3", "D4", "F4"], tune: [[0, 12, "D6"], [12, 2, "C6"], [14, 2, "A5"]] },
];

/** The instruments, each a few oscillators and some noise. */
class Band {
  #audio: OfflineAudioContext;
  #out: GainNode;
  #ducked: GainNode;
  #drums: GainNode;
  #room: GainNode;
  #echo: GainNode;
  #guitars: [GainNode, GainNode];
  #noise: AudioBuffer;
  #pulse: PeriodicWave;

  constructor(audio: OfflineAudioContext) {
    this.#audio = audio;
    this.#out = new GainNode(audio, { gain: 0.5 });
    const glue = new DynamicsCompressorNode(audio, { threshold: -14, ratio: 3, attack: 0.006, release: 0.12 });
    this.#out.connect(glue).connect(audio.destination);
    this.#drums = new GainNode(audio, { gain: 1.5 });
    this.#drums.connect(this.#out);
    this.#ducked = new GainNode(audio);
    this.#ducked.connect(this.#out);
    this.#noise = this.#hiss(2.5, () => 1);
    const room = new ConvolverNode(audio, { buffer: this.#hiss(1.8, (at) => Math.exp(-at * 4.2)) });
    this.#room = new GainNode(audio, { gain: 1 });
    this.#room.connect(room).connect(new GainNode(audio, { gain: 0.5 })).connect(this.#out);
    this.#echo = new GainNode(audio, { gain: 0.26 });
    const delay = new DelayNode(audio, { delayTime: BEAT * 0.75 });
    const again = new GainNode(audio, { gain: 0.36 });
    this.#echo.connect(delay).connect(this.#ducked);
    delay.connect(again).connect(delay);
    this.#guitars = [this.#amplifier(-0.75), this.#amplifier(0.75)];
    const real = new Float32Array(24);
    const imaginary = Float32Array.from({ length: 24 }, (_, n) => (n === 0 ? 0 : (2 / (n * Math.PI)) * Math.sin(n * Math.PI * 0.25)));
    this.#pulse = audio.createPeriodicWave(real, imaginary);
  }

  #hiss(seconds: number, shape: (at: number) => number): AudioBuffer {
    const buffer = this.#audio.createBuffer(2, seconds * RATE, RATE);
    let seed = 7;
    for (const channel of [0, 1]) {
      const data = buffer.getChannelData(channel);
      for (let i = 0; i < data.length; i++) {
        seed = (seed * 16807) % 2147483647;
        data[i] = ((seed / 2147483647) * 2 - 1) * shape(i / RATE);
      }
    }
    return buffer;
  }

  #amplifier(side: number): GainNode {
    const audio = this.#audio;
    const input = new GainNode(audio, { gain: 1.6 });
    const curve = Float32Array.from({ length: 2049 }, (_, i) => Math.tanh(((i - 1024) / 1024) * 5));
    const drive = new WaveShaperNode(audio, { curve, oversample: "4x" });
    input
      .connect(new BiquadFilterNode(audio, { type: "highpass", frequency: 90 }))
      .connect(drive)
      .connect(new BiquadFilterNode(audio, { type: "peaking", frequency: 1900, Q: 0.8, gain: 4 }))
      .connect(new BiquadFilterNode(audio, { type: "lowpass", frequency: 4300, Q: 0.6 }))
      .connect(new StereoPannerNode(audio, { pan: side }))
      .connect(new GainNode(audio, { gain: 0.15 }))
      .connect(this.#ducked);
    return input;
  }

  /** A gain that opens fast, falls to `hold`, and closes at the end of the note. */
  #envelope(start: number, length: number, volume: number, hold = 0.7, attack = 0.004, release = 0.05): GainNode {
    const gain = new GainNode(this.#audio, { gain: 0 });
    gain.gain.setValueAtTime(0, start);
    gain.gain.linearRampToValueAtTime(volume, start + attack);
    gain.gain.setTargetAtTime(volume * hold, start + attack, 0.08);
    gain.gain.setTargetAtTime(0, start + Math.max(attack, length - release * 0.5), release * 0.4);
    return gain;
  }

  #tone(type: OscillatorType | "pulse", note: number, start: number, length: number, to: AudioNode, detune = 0): OscillatorNode {
    const tone = new OscillatorNode(this.#audio, { frequency: hertz(note), detune });
    if (type === "pulse") tone.setPeriodicWave(this.#pulse);
    else tone.type = type;
    tone.connect(to);
    tone.start(start);
    tone.stop(start + length + 0.3);
    return tone;
  }

  #burst(start: number, length: number, volume: number, filter: BiquadFilterOptions, send = 0): BiquadFilterNode {
    const source = new AudioBufferSourceNode(this.#audio, { buffer: this.#noise, loop: true });
    const shape = new BiquadFilterNode(this.#audio, filter);
    const gain = new GainNode(this.#audio, { gain: 0 });
    gain.gain.setValueAtTime(volume, start);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + length);
    source.connect(shape).connect(gain).connect(this.#drums);
    if (send > 0) gain.connect(new GainNode(this.#audio, { gain: send })).connect(this.#room);
    source.start(start, (start * 0.37) % 1);
    source.stop(start + length);
    return shape;
  }

  #thump(start: number, from: number, to: number, length: number, volume: number, bend = 0.05): void {
    const tone = new OscillatorNode(this.#audio, { frequency: from });
    tone.frequency.setValueAtTime(from, start);
    tone.frequency.exponentialRampToValueAtTime(to, start + bend);
    const gain = new GainNode(this.#audio, { gain: 0 });
    gain.gain.setValueAtTime(volume, start);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + length);
    tone.connect(gain).connect(this.#drums);
    tone.start(start);
    tone.stop(start + length);
  }

  kick(beat: number, volume = 1): void {
    const at = beat * BEAT;
    this.#thump(at, 170, 46, 0.26, 1.05 * volume);
    this.#burst(at, 0.012, 0.35 * volume, { type: "highpass", frequency: 3000 });
    // Everything else makes room for the kick.
    this.#ducked.gain.setValueAtTime(1 - 0.5 * volume, at);
    this.#ducked.gain.linearRampToValueAtTime(1, at + 0.13);
  }

  snare(beat: number, volume = 1): void {
    const at = beat * BEAT;
    this.#thump(at, 260, 165, 0.12, 0.5 * volume, 0.03);
    this.#burst(at, 0.2, 0.62 * volume, { type: "bandpass", frequency: 2300, Q: 0.5 }, 0.35);
    this.#burst(at, 0.05, 0.3 * volume, { type: "highpass", frequency: 6000 });
  }

  clap(beat: number, volume = 1): void {
    for (const late of [0, 0.012, 0.025]) this.#burst(beat * BEAT + late, 0.09, 0.4 * volume, { type: "bandpass", frequency: 1500, Q: 1.1 }, 0.4);
  }

  hat(beat: number, volume = 1, open = false): void {
    this.#burst(beat * BEAT, open ? 0.24 : 0.045, 0.2 * volume, { type: "highpass", frequency: 8200 });
  }

  crash(beat: number, volume = 1): void {
    this.#burst(beat * BEAT, 1.9, 0.36 * volume, { type: "highpass", frequency: 4200 }, 0.3);
    this.#burst(beat * BEAT, 0.7, 0.2 * volume, { type: "bandpass", frequency: 3000, Q: 0.6 });
  }

  tom(beat: number, pitch: number, volume = 1): void {
    this.#thump(beat * BEAT, pitch * 1.7, pitch, 0.3, 0.75 * volume, 0.07);
  }

  /** One heartbeat: two soft knocks. */
  heart(beat: number, volume = 1): void {
    this.#thump(beat * BEAT, 88, 42, 0.24, 1.2 * volume, 0.09);
    this.#thump((beat + 0.55) * BEAT, 74, 38, 0.3, 0.85 * volume, 0.1);
  }

  bass(beat: number, length: number, note: number, volume = 1, slap = false): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const low = new BiquadFilterNode(this.#audio, { type: "lowpass", Q: slap ? 6 : 2 });
    low.frequency.setValueAtTime(slap ? 3200 : 1300, at);
    low.frequency.exponentialRampToValueAtTime(slap ? 420 : 380, at + 0.14);
    const gain = this.#envelope(at, seconds, 0.16 * volume, 0.75);
    low.connect(gain).connect(this.#ducked);
    this.#tone("sawtooth", note, at, seconds, low);
    this.#tone("square", note, at, seconds, low, 6);
    this.#tone("sine", note, at, seconds, gain);
  }

  /** A power chord: root, fifth and octave into both amplifiers. */
  guitar(beat: number, length: number, note: number, volume = 1, muted = false): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    for (const [side, amplifier] of this.#guitars.entries()) {
      const gain = this.#envelope(at, seconds, 0.34 * volume, muted ? 0.15 : 0.9, 0.003, muted ? 0.03 : 0.06);
      const pick = new BiquadFilterNode(this.#audio, { type: "lowpass", frequency: muted ? 900 : 5000 });
      gain.connect(pick).connect(amplifier);
      for (const step of [0, 7, 12]) this.#tone("sawtooth", note + step, at, seconds, gain, side === 0 ? -7 : 8);
    }
  }

  lead(beat: number, length: number, note: number, volume = 1, thin = false): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const gain = this.#envelope(at, seconds, 0.28 * volume, 0.8, 0.006, 0.07);
    gain.connect(this.#ducked);
    gain.connect(this.#echo);
    gain.connect(new GainNode(this.#audio, { gain: 0.3 })).connect(this.#room);
    const tones = [this.#tone("pulse", note, at, seconds, gain, -5)];
    if (!thin) tones.push(this.#tone("pulse", note, at, seconds, gain, 7), this.#tone("triangle", note - 12, at, seconds, gain));
    if (seconds > 0.3) {
      const wobble = new OscillatorNode(this.#audio, { frequency: 5.8 });
      const depth = new GainNode(this.#audio, { gain: 0 });
      depth.gain.setValueAtTime(0, at + 0.15);
      depth.gain.linearRampToValueAtTime(20, at + 0.4);
      wobble.connect(depth);
      for (const tone of tones) depth.connect(tone.detune);
      wobble.start(at);
      wobble.stop(at + seconds + 0.3);
    }
  }

  /** Quick chip notes that run through a chord. */
  arp(beat: number, length: number, chord: readonly number[], step = 0.25, volume = 1): void {
    const count = Math.round(length / step);
    for (let i = 0; i < count; i++) {
      const note = (chord[i % chord.length] ?? 60) + 12 * (1 + (Math.floor(i / chord.length) % 2));
      const at = (beat + i * step) * BEAT;
      const gain = this.#envelope(at, step * BEAT * 0.8, 0.24 * volume, 0.4);
      gain.connect(new StereoPannerNode(this.#audio, { pan: i % 2 ? 0.55 : -0.55 })).connect(this.#ducked);
      this.#tone("pulse", note, at, step * BEAT, gain);
    }
  }

  strings(beat: number, length: number, chord: readonly number[], volume = 1, bright = 2200): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const gain = this.#envelope(at, seconds, 0.06 * volume, 1, 0.07, 0.2);
    const low = new BiquadFilterNode(this.#audio, { type: "lowpass", frequency: bright });
    gain.connect(low).connect(this.#ducked);
    low.connect(new GainNode(this.#audio, { gain: 0.5 })).connect(this.#room);
    for (const note of chord) for (const detune of [-11, 9]) this.#tone("sawtooth", note, at, seconds, gain, detune);
  }

  /** Voices singing "ah": a rough tone through the shape of a mouth. */
  choir(beat: number, length: number, chord: readonly number[], volume = 1): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const gain = this.#envelope(at, seconds, 0.24 * volume, 1, 0.05, 0.25);
    for (const [frequency, share] of [[730, 1], [1090, 0.5], [2440, 0.22]] as const) {
      const vowel = new BiquadFilterNode(this.#audio, { type: "bandpass", frequency, Q: 7 });
      const level = new GainNode(this.#audio, { gain: share });
      gain.connect(vowel).connect(level).connect(this.#ducked);
      level.connect(this.#room);
    }
    for (const note of chord) for (const detune of [-14, 3, 12]) this.#tone("sawtooth", note, at, seconds, gain, detune);
  }

  organ(beat: number, length: number, note: number, volume = 1): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const gain = this.#envelope(at, seconds, 0.075 * volume, 1, 0.01, 0.06);
    gain.connect(this.#ducked);
    gain.connect(this.#room);
    for (const step of [-12, 0, 7, 12, 19, 24]) this.#tone("sine", note + step, at, seconds, gain, step);
    this.#tone("square", note, at, seconds, new GainNode(this.#audio, { gain: 0.18 }).connect(gain) as GainNode);
  }

  /** A struck bone or bell: short and hollow, or long and shining. */
  bell(beat: number, note: number, volume = 1, ring = 0.9): void {
    const at = beat * BEAT;
    for (const [times, share, fade] of [[1, 1, 1], [3.98, 0.32, 0.35], [9.1, 0.1, 0.12]] as const) {
      const tone = new OscillatorNode(this.#audio, { frequency: hertz(note) * times });
      const gain = new GainNode(this.#audio, { gain: 0 });
      gain.gain.setValueAtTime(0.2 * volume * share, at);
      gain.gain.exponentialRampToValueAtTime(0.0001, at + ring * fade);
      tone.connect(gain).connect(this.#out);
      gain.connect(new GainNode(this.#audio, { gain: 0.6 })).connect(this.#room);
      tone.start(at);
      tone.stop(at + ring * fade);
    }
  }

  /** A whole orchestra hitting one chord. */
  hit(beat: number, chord: readonly number[], volume = 1, length = 0.9): void {
    const at = beat * BEAT;
    const gain = this.#envelope(at, length * BEAT, 0.085 * volume, 0.5, 0.002, 0.12);
    gain.connect(this.#out);
    gain.connect(this.#room);
    for (const note of chord) for (const step of [-24, -12, 0, 12]) this.#tone("sawtooth", note + step, at, length * BEAT, gain, step / 2);
    this.#burst(at, 0.16, 0.4 * volume, { type: "bandpass", frequency: 900, Q: 0.6 }, 0.5);
  }

  /** Noise that climbs into the next part. */
  rise(beat: number, length: number, volume = 1): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const source = new AudioBufferSourceNode(this.#audio, { buffer: this.#noise, loop: true });
    const shape = new BiquadFilterNode(this.#audio, { type: "bandpass", Q: 1.6 });
    shape.frequency.setValueAtTime(400, at);
    shape.frequency.exponentialRampToValueAtTime(8000, at + seconds);
    const gain = new GainNode(this.#audio, { gain: 0 });
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(0.4 * volume, at + seconds);
    source.connect(shape).connect(gain).connect(this.#out);
    source.start(at);
    source.stop(at + seconds);
  }

  roll(beat: number, length: number, volume = 1): void {
    const count = length * 8;
    for (let i = 0; i < count; i++) this.snare(beat + i / 8, volume * (0.2 + 0.6 * (i / count)));
  }

  /** A slow breath in or out. */
  breath(beat: number, length: number, volume = 1): void {
    const at = beat * BEAT;
    const seconds = length * BEAT;
    const source = new AudioBufferSourceNode(this.#audio, { buffer: this.#noise, loop: true });
    const shape = new BiquadFilterNode(this.#audio, { type: "bandpass", frequency: 1100, Q: 0.7 });
    const gain = new GainNode(this.#audio, { gain: 0 });
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.linearRampToValueAtTime(0.13 * volume, at + seconds * 0.5);
    gain.gain.linearRampToValueAtTime(0.0001, at + seconds);
    source.connect(shape).connect(gain).connect(this.#out);
    source.start(at);
    source.stop(at + seconds);
  }
}

/** The tune with the whole band behind it, from one bar of `CHORUS` to the next. */
function chorus(band: Band, beat: number, bars: readonly number[], up: number, full: boolean): void {
  bars.forEach((index, i) => {
    const bar = CHORUS[index];
    if (!bar) return;
    const at = beat + i * BAR;
    const root = midi(bar.root) + up;
    const chord = bar.chord.map((note) => midi(note) + up);
    const last = i === bars.length - 1;
    for (const [start, length, note] of bar.tune) {
      band.lead(at + start / 4, length / 4, midi(note) + up, 1.15);
      band.lead(at + start / 4, length / 4, (index === 6 ? midi(note) - 4 : thirdBelow(midi(note))) + up, full ? 0.6 : 0.4, true);
      if (full) band.bell(at + start / 4, midi(note) + up + 12, 0.9, 0.5);
    }
    band.strings(at, 4, chord.map((note) => note + 12), full ? 1.1 : 0.8, 3200);
    if (full) band.choir(at, 4, chord, 0.8);
    band.arp(at, 4, chord, 0.25, full ? 1 : 0.75);
    for (const [start, length] of [[0, 1.5], [1.5, 1.5], [3, 1]] as const) band.guitar(at + start, length, root + 12, 0.95);
    for (let i = 0; i < 8; i++) band.bass(at + i / 2, 0.45, root + (i % 4 === 3 ? 12 : 0), 0.95);
    for (const kick of full ? [0, 0.75, 1.5, 2, 2.75, 3.5] : [0, 1.5, 2, 3.5]) band.kick(at + kick);
    for (const snare of [1, 3]) band.snare(at + snare);
    for (let i = 0; i < 8; i++) band.hat(at + i / 2, i % 2 ? 1 : 0.7, i % 2 === 1 && full);
    if (i % 4 === 0) band.crash(at);
    if (last || i % 4 === 3) for (const [k, pitch] of [190, 190, 150, 110].entries()) band.tom(at + 3 + k / 4, pitch, 0.8);
  });
}

/** Two bars for each stage, each played the way that place sounds. */
function stages(band: Band, from: number): void {
  const notes = (...names: string[]) => names.map(midi);
  const card = (at: number, chord: number[]) => {
    band.hit(at, chord, 0.9);
    band.crash(at, 0.6);
    band.kick(at);
  };

  // Bone marrow: a xylophone of bones.
  let at = from;
  card(at, notes("D4", "F4", "A4"));
  for (const [i, name] of ["D5", "F5", "A5", "D6", "C6", "A5", "F5", "A5", "Bb5", "F5", "D5", "F5", "Bb5", "A5", "G5", "F5"].entries()) band.bell(at + i / 2, midi(name), 1.3, 0.22);
  for (let i = 0; i < 8; i++) {
    band.bass(at + i, 0.4, midi(i < 4 ? "D2" : "Bb1"), 1);
    band.bass(at + i + 0.5, 0.3, midi(i < 4 ? "A2" : "F2"), 0.7);
    if (i > 0) band.kick(at + i, 0.8);
    band.hat(at + i + 0.5, 1, true);
    if (i % 2) band.clap(at + i);
  }

  // Veins: slap bass.
  at += 8;
  card(at, notes("G3", "Bb3", "D4"));
  for (const [start, name] of [[0, "G1"], [0.75, "G2"], [1, "F2"], [1.5, "G2"], [2.25, "G1"], [2.75, "Bb1"], [3, "B1"], [3.5, "G2"], [4, "C2"], [4.75, "C3"], [5, "Bb2"], [5.5, "C3"], [6.25, "C2"], [6.75, "E2"], [7, "G2"], [7.5, "C3"]] as const) band.bass(at + start, 0.22, midi(name), 1.25, true);
  for (let i = 0; i < 8; i++) {
    if (i > 0 && i % 2 === 0) band.kick(at + i);
    if (i % 2) band.snare(at + i, 0.9);
    for (const late of [0, 0.25, 0.5, 0.75]) band.hat(at + i + late, late === 0.5 ? 1 : 0.55);
  }
  for (const start of [1.5, 2.75, 5.5, 6.75]) band.hit(at + start, start < 4 ? notes("D4", "F4", "Bb4") : notes("E4", "G4", "Bb4"), 0.45, 0.25);

  // Heart: a pipe organ over two knocks.
  at += 8;
  card(at, notes("D3", "F3", "A3"));
  for (const [start, length, name] of [[0, 1.5, "D5"], [1.5, 0.25, "E5"], [1.75, 0.25, "F5"], [2, 1, "A5"], [3, 0.5, "G5"], [3.5, 0.5, "F5"], [4, 1.5, "E5"], [5.5, 0.25, "F5"], [5.75, 0.25, "G5"], [6, 1, "C#5"], [7, 1, "A4"]] as const) band.organ(at + start, length, midi(name), 1.1);
  for (const [start, chord] of [[0, notes("D3", "A3", "D4", "F4")], [4, notes("A2", "E3", "C#4", "G4")]] as const) for (const note of chord) band.organ(at + start, 3.9, note, 0.55);
  for (let i = 0; i < 4; i++) {
    band.kick(at + i * 2, 1);
    band.kick(at + i * 2 + 0.5, 0.75);
    band.tom(at + i * 2 + 1.5, 90, 0.7);
    band.bass(at + i * 2, 0.8, midi(i < 2 ? "D1" : "A1"), 1);
  }

  // Lungs: everything opens up and breathes.
  at += 8;
  card(at, notes("Bb3", "D4", "F4"));
  band.strings(at, 4, notes("Bb3", "D4", "F4", "A4", "C5"), 1.3, 2600);
  band.strings(at + 4, 4, notes("C4", "E4", "G4", "Bb4", "D5"), 1.3, 3200);
  band.choir(at, 8, notes("F4", "C5"), 0.7);
  for (let i = 0; i < 4; i++) band.breath(at + i * 2, 2, i % 2 ? 1 : 0.7);
  for (const [i, name] of ["F5", "A5", "C6", "F6", "E6", "C6", "G5", "Bb5", "E6", "G6"].entries()) band.bell(at + i * 0.75, midi(name), 0.7, 1.2);
  band.snare(at + 4, 0.9);
  band.bass(at, 3.8, midi("Bb1"), 0.8);
  band.bass(at + 4, 3.8, midi("C2"), 0.8);

  // Capillaries: something huge is right behind.
  at += 8;
  card(at, notes("D4", "F4", "Ab4"));
  for (let i = 0; i < 32; i++) {
    const beat = at + i / 4;
    band.bass(beat, 0.2, midi(i < 16 ? "D2" : "Eb2") + (i % 4 === 2 ? 12 : 0), 1);
    if (i % 2 === 0) band.kick(beat, i % 4 ? 0.7 : 0.95);
    else band.hat(beat, 0.8);
    if (i % 4 === 2) band.snare(beat, 0.75);
  }
  for (let i = 0; i < 8; i++) band.lead(at + i, 0.45, midi(i % 2 ? "Ab5" : "D5") + (i >= 4 ? 1 : 0), 0.7, true);

  // The wound: guitars, and a climb to the end.
  at += 8;
  card(at, notes("G3", "Bb3", "D4"));
  for (const [start, length, name] of [[0, 1.5, "G2"], [1.5, 1.5, "Bb2"], [3, 1, "C3"], [4, 1.5, "A2"], [5.5, 1.5, "C#3"], [7, 1, "E3"]] as const) {
    band.guitar(at + start, length, midi(name), 1);
    band.bass(at + start, length, midi(name) - 12, 1);
  }
  band.strings(at, 4, notes("G4", "Bb4", "D5"), 1);
  band.strings(at + 4, 4, notes("A4", "C#5", "G5"), 1.2);
  for (const kick of [1.5, 2, 3.5, 4, 5.5]) band.kick(at + kick);
  for (const snare of [1, 3, 5]) band.snare(at + snare);
  band.roll(at + 6, 1.75, 1);
  band.rise(at + 4, 3.9, 0.8);
}

/** Everyone gets three beats, in a sneaking walk. The last one gets a single beat. */
function cast(band: Band, from: number): void {
  const walk = ["D2", "F2", "G2", "G#2", "A2", "C3", "B2", "Bb2", "A2", "G2", "F2", "E2", "D2", "F2", "A2"];
  for (const [i, name] of walk.entries()) {
    band.bass(from + i, 0.7, midi(name), 1.05);
    band.hat(from + i, 0.8);
    band.hat(from + i + 0.66, 0.6);
    if (i % 2) band.clap(from + i, 0.8);
  }
  for (const [i, reply] of [["A4", "C5", "D5"], ["D5", "C5", "G#4"], ["F4", "F4", "F4"], ["D5", "F5", "A5"], ["Eb5", "D5", "A4"]].entries()) {
    const at = from + i * 3;
    band.hit(at, [midi("D4"), midi("F4"), midi("C5")], 0.75, 0.35);
    band.kick(at);
    for (const [k, name] of reply.entries()) band.bell(at + 1 + k * 0.66, midi(name), 1.2, 0.25);
  }
  band.hit(from + 15, [midi("D3"), midi("Eb3"), midi("Ab3")], 1.2, 0.8);
  band.kick(from + 15);
}

function bosses(band: Band, from: number): void {
  const riff = [[0, 0], [0.5, 0], [0.75, 0], [1, 1], [1.5, 0], [2, 3], [2.5, 1], [3, 0], [3.25, 0], [3.5, 6]] as const;
  for (let bar = 0; bar < 4; bar++) {
    const at = from + bar * BAR;
    const root = midi("D2") + (bar >= 2 ? 3 : 0);
    for (const [start, step] of riff) {
      const muted = step === 0;
      band.guitar(at + start, muted ? 0.22 : 0.45, root + step, 1.1, muted);
      band.bass(at + start, muted ? 0.22 : 0.45, root - 12 + step, 1);
    }
    for (const kick of [0, 0.5, 0.75, 2.5, 3, 3.25]) band.kick(at + kick);
    band.snare(at + 2, 1.15);
    for (let i = 0; i < 4; i++) band.hat(at + i, 1, true);
    band.choir(at, 3.9, [root + 24, root + 25, root + 31], 0.9);
    if (bar % 2 === 0) {
      band.crash(at);
      band.hit(at, [root + 12, root + 13, root + 18], 1.1, 1.5);
    }
  }
  for (const [i, pitch] of [170, 150, 130, 110, 100, 90].entries()) band.tom(from + 14.5 + i / 4, pitch, 0.9);
}

/** The tune again, small and out of breath. */
function losing(band: Band, from: number): void {
  for (const [start, name] of [[0, "D5"], [1, "Bb4"], [2, "D5"], [2.75, "Eb5"], [4, "C5"], [5, "A4"], [6, "Bb4"], [7, "F#4"]] as const) {
    band.bell(from + start, midi(name) + 12, 1.1, 0.8);
    band.bell(from + start + 0.03, midi(name), 0.6, 0.9);
  }
  band.strings(from, 4, [midi("G3"), midi("Bb3"), midi("D4")], 1.2, 1300);
  band.strings(from + 4, 8, [midi("Eb3"), midi("A3"), midi("C4"), midi("F#4")], 1.3, 1700);
  for (let i = 0; i < 12; i++) band.bass(from + i, 0.5, midi(i < 4 ? "G1" : "D1"), 0.7);
  for (const beat of [0, 2, 4, 6, 8, 10]) band.kick(from + beat, 0.8);
  for (const beat of [1, 3, 5, 7, 9]) band.clap(from + beat, 0.5);
}

function writeSong(band: Band): void {
  for (let beat = 0; beat < 12; beat += 2) band.heart(beat, 0.75 + beat * 0.02);
  band.strings(0, 11.8, [midi("D2"), midi("A2")], 1.1, 420);
  for (const [beat, name] of [[4, "D5"], [4.75, "F5"], [5.5, "A5"], [6.5, "G5"], [8, "D5"], [8.75, "Bb5"], [9.5, "A5"], [10.25, "C#6"]] as const) band.bell(beat, midi(name), 0.5, 1.4);
  band.rise(9.5, 1.5, 0.12);

  band.hit(PART.title, [midi("Bb3"), midi("D4"), midi("F4")], 1.2, 1.5);
  chorus(band, PART.title, [0, 1, 2, 3, 6, 7], 0, false);
  band.roll(PART.stages - 1, 1, 0.8);
  stages(band, PART.stages);
  cast(band, PART.cast);
  bosses(band, PART.bosses);
  losing(band, PART.losing);

  band.heart(PART.frozen, 0.8);
  band.heart(PART.frozen + 2, 0.95);
  band.strings(PART.frozen, 3.4, [midi("D6"), midi("E6")], 0.35, 5000);
  band.rise(PART.frozen + 3, 1, 1);

  band.hit(PART.again, [midi("C4"), midi("E4"), midi("G4")], 1.4, 1.5);
  chorus(band, PART.again, [0, 1, 2, 3, 4, 5, 6, 7], 2, true);
  // The last two bars run twice as fast.
  for (let i = 0; i < 12; i++) band.kick(PART.end - 8 + i / 2 + 0.25, 0.6);
  band.roll(PART.end - 4, 2.75, 0.7);

  const end = PART.end;
  band.crash(end, 1.2);
  band.kick(end);
  band.hit(end, [midi("G3"), midi("B3"), midi("D4")], 1.3, 3);
  band.guitar(end, 5, midi("G2"), 0.9);
  band.bass(end, 5, midi("G1"), 1);
  band.strings(end, 7, [midi("G4"), midi("A4"), midi("D5"), midi("B5")], 1.1, 2600);
  band.choir(end, 5, [midi("G4"), midi("B4"), midi("D5")], 0.8);
  for (const [i, name] of ["G5", "B5", "D6", "A6", "G6", "D6", "B5", "A5", "G5"].entries()) band.bell(end + i * 0.5, midi(name), 0.6 - i * 0.04, 1.6);
  band.heart(end + 6, 0.8);
  band.heart(end + 8, 0.7);
}

/** Slows the music to a stop, as when a finger lands on a record. */
function stopTape(music: AudioBuffer, from: number, length: number, silentUntil: number): void {
  const start = Math.round(from * BEAT * RATE);
  const count = Math.round(length * BEAT * RATE);
  const until = Math.round(silentUntil * BEAT * RATE);
  for (let channel = 0; channel < music.numberOfChannels; channel++) {
    const data = music.getChannelData(channel);
    const before = data.slice(start, start + count);
    for (let i = 0; i < until - start; i++) {
      const share = Math.min(1, i / count);
      // The speed falls evenly to nothing, so the place on the tape is its running total.
      const place = count * (share - (share * share) / 2);
      const at = Math.floor(place);
      const value = (before[at] ?? 0) + ((before[at + 1] ?? 0) - (before[at] ?? 0)) * (place - at);
      data[start + i] = i < count ? value * Math.min(1, (1 - share) * 6) : 0;
    }
  }
}

/** Cuts the music dead for a moment, so the next hit lands harder. */
function hush(music: AudioBuffer, from: number, to: number): void {
  const fade = 480;
  const start = Math.round(from * BEAT * RATE);
  for (let channel = 0; channel < music.numberOfChannels; channel++) {
    const data = music.getChannelData(channel);
    for (let i = start; i < to * BEAT * RATE; i++) data[i] = (data[i] ?? 0) * Math.max(0, 1 - (i - start) / fade);
  }
}

/** The game's own sounds, and a few that only the trailer needs. */
function playCue(audio: OfflineAudioContext, noise: AudioBuffer, cue: Cue): void {
  const at = cue.beat * BEAT;
  const volume = cue.volume ?? 1;
  const slide = (type: OscillatorType, from: number, to: number, length: number, level: number, wait = 0) => {
    const start = at + wait;
    const tone = new OscillatorNode(audio, { type, frequency: from });
    tone.frequency.setValueAtTime(from, start);
    tone.frequency.exponentialRampToValueAtTime(to, start + length);
    const gain = new GainNode(audio, { gain: 0 });
    gain.gain.setValueAtTime(level * volume, start);
    gain.gain.exponentialRampToValueAtTime(0.0001, start + length);
    tone.connect(gain).connect(audio.destination);
    tone.start(start);
    tone.stop(start + length);
  };
  const hiss = (from: number, to: number, length: number, level: number, swell: boolean) => {
    const source = new AudioBufferSourceNode(audio, { buffer: noise, loop: true });
    const shape = new BiquadFilterNode(audio, { type: "bandpass", Q: 1.2 });
    shape.frequency.setValueAtTime(from, at);
    shape.frequency.exponentialRampToValueAtTime(to, at + length);
    const gain = new GainNode(audio, { gain: 0 });
    gain.gain.setValueAtTime(swell ? 0.0001 : level * volume, at);
    gain.gain.exponentialRampToValueAtTime(swell ? level * volume : 0.0001, at + length);
    source.connect(shape).connect(gain).connect(audio.destination);
    source.start(at, (at * 0.71) % 1);
    source.stop(at + length);
  };
  switch (cue.sound) {
    case "splat":
      hiss(1600, 160, 0.32, 0.9, false);
      slide("sine", 190, 45, 0.3, 0.8);
      break;
    case "boom":
      hiss(900, 60, 0.8, 0.8, false);
      slide("sine", 120, 28, 1.1, 0.9);
      break;
    case "tick":
      hiss(5200, 3800, 0.02, 0.35, false);
      break;
    case "beep":
      slide("sine", 1046, 1040, 0.09, 0.09);
      break;
    case "whoosh":
      hiss(500, 5200, 0.22, 0.4, true);
      break;
    case "suck":
      hiss(300, 7000, BEAT * 3, 0.7, true);
      slide("sawtooth", 900, 60, BEAT * 3, 0.1);
      break;
    case "fall":
      slide("sine", 1500, 240, BEAT, 0.12);
      break;
    default:
      for (const note of SOUNDS[cue.sound] ?? []) slide(note.wave, note.from, note.to, note.length, note.volume, note.wait);
  }
}

/** Keeps loud peaks below full scale without a hard edge. */
function soften(value: number): number {
  const size = Math.abs(value);
  return size < 0.7 ? value : Math.sign(value) * (0.7 + 0.28 * Math.tanh((size - 0.7) / 0.28));
}

function toWav(left: Float32Array, right: Float32Array): ArrayBuffer {
  const header = 44;
  const view = new DataView(new ArrayBuffer(header + left.length * 4));
  const text = (at: number, value: string) => [...value].forEach((char, i) => view.setUint8(at + i, char.charCodeAt(0)));
  text(0, "RIFF");
  view.setUint32(4, 36 + left.length * 4, true);
  text(8, "WAVEfmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 2, true);
  view.setUint32(24, RATE, true);
  view.setUint32(28, RATE * 4, true);
  view.setUint16(32, 4, true);
  view.setUint16(34, 16, true);
  text(36, "data");
  view.setUint32(40, left.length * 4, true);
  for (let i = 0; i < left.length; i++) {
    view.setInt16(header + i * 4, soften(left[i] ?? 0) * 32767, true);
    view.setInt16(header + i * 4 + 2, soften(right[i] ?? 0) * 32767, true);
  }
  return view.buffer;
}

/** The music and every sound effect, mixed to one file. */
export async function renderScore(cues: readonly Cue[]): Promise<ArrayBuffer> {
  const samples = Math.ceil(SECONDS * RATE);
  const stage = new OfflineAudioContext(2, samples, RATE);
  writeSong(new Band(stage));
  const music = await stage.startRendering();
  stopTape(music, PART.over, 2, PART.frozen);
  hush(music, PART.end - 0.8, PART.end);

  const booth = new OfflineAudioContext(2, samples, RATE);
  const noise = booth.createBuffer(1, RATE * 2, RATE);
  noise.getChannelData(0).forEach((_, i, data) => (data[i] = Math.sin(i * 12.9898 + (i % 977) * 78.233) * 43758.5453 % 1));
  for (const cue of cues) playCue(booth, noise, cue);
  const sounds = await booth.startRendering();

  const mixed = [0, 1].map((channel) => {
    const effects = sounds.getChannelData(channel);
    return music.getChannelData(channel).map((value, i) => value * 0.62 + (effects[i] ?? 0) * 0.85);
  });
  const fade = RATE * 0.8;
  for (const data of mixed) for (let i = 0; i < fade; i++) data[data.length - 1 - i] = (data[data.length - 1 - i] ?? 0) * (i / fade);
  return toWav(mixed[0] ?? new Float32Array(), mixed[1] ?? new Float32Array());
}
