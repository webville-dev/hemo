import type { Sound } from "./sound.ts";

/** Steps of a scale above its first note, in semitones. */
const MAJOR = [0, 2, 4, 5, 7, 9, 11];
const MINOR = [0, 2, 3, 5, 7, 8, 10];
const DORIAN = [0, 2, 3, 5, 7, 9, 10];
const LYDIAN = [0, 2, 4, 6, 7, 9, 11];

/**
 * A tune is one bar per chord. The lead holds one letter per half beat: a digit is a step of the scale above the chord, and `.` is a rest.
 * Drums use `k` for a kick, `h` for a hat and `s` for a snare.
 */
type Tune = { beats: number; root: number; scale: readonly number[]; chords: readonly number[]; lead: readonly string[]; bass: string; drums: string; wave: OscillatorType };

const TUNES = {
  title: { beats: 104, root: 60, scale: MAJOR, chords: [0, 3, 4, 0], lead: ["2.4.7.4.", "2.4.6.4.", "4.2.0.2.", "4...2..."], bass: "0...4...", drums: "k.h.k.h.", wave: "triangle" },
  marrow: { beats: 126, root: 62, scale: MAJOR, chords: [0, 5, 3, 4, 0, 5, 3, 0], lead: ["4.42.4.7", "4.2.0.2.", "2.24.2.0", "2.4.6.4.", "7.74.2.4", "4.2.4.2.", "0.24.7.4", "2.0.0..."], bass: "0.4.0.4.", drums: "k.hsk.hs", wave: "square" },
  veins: { beats: 100, root: 57, scale: DORIAN, chords: [0, 3, 0, 6, 0, 3, 4, 0], lead: ["0.2.4...", "4.2.3.2.", "0.2.4.7.", "4.2.....", "7.6.4...", "2.4.2.0.", "2.2.4.2.", "0......."], bass: "0..0..4.", drums: "k...s.h.", wave: "triangle" },
  // The heart keeps its own time: one bar for every beat of the stage.
  heart: { beats: 0, root: 55, scale: MINOR, chords: [0, 0, 5, 6, 0, 0, 3, 4], lead: ["0.4.2.0.", "0.4.7.4.", "2.4.2.0.", "2.1.2.4.", "7.4.2.4.", "7.6.4.2.", "0.2.4.2.", "4.2.1.2."], bass: "00..0.0.", drums: "k.h.h.kk", wave: "square" },
  lungs: { beats: 92, root: 65, scale: LYDIAN, chords: [0, 1, 0, 4, 5, 1, 4, 0], lead: ["4...7...", "6.4.2...", "2.4.7.6.", "4.......", "4...2.4.", "6...4...", "2.0.2.4.", "0......."], bass: "0...4...", drums: "h.h.h.h.", wave: "sine" },
  arteries: { beats: 168, root: 57, scale: MINOR, chords: [0, 0, 5, 6, 0, 0, 3, 4], lead: ["0024.420", "0024.747", "2.4.2.00", "2.4.6.42", "7.74.420", "0.24.747", "2.2.0.24", "4.4.2.1."], bass: "00440044", drums: "khshkhsh", wave: "square" },
  capillaries: { beats: 108, root: 64, scale: DORIAN, chords: [0, 3, 0, 4], lead: ["0..2..4.", "2..4..2.", "4..2..0.", "1..2...."], bass: "0.......", drums: "h..h..h.", wave: "triangle" },
  wound: { beats: 138, root: 60, scale: MAJOR, chords: [5, 3, 0, 4, 5, 3, 4, 0], lead: ["4.4.2.4.", "7.4.2.4.", "4.2.0.24", "6.4.2...", "7.7.4.7.", "6.4.2.4.", "2.4.6.8.", "7......."], bass: "0.0.4.0.", drums: "k.hsk.hs", wave: "square" },
  boss: { beats: 160, root: 52, scale: MINOR, chords: [0, 0, 1, 0, 0, 0, 5, 4], lead: ["0.0.2.3.", "4.3.2.0.", "0.0.2.3.", "2.0.....", "7.6.4.3.", "4.3.2.0.", "2.3.4.2.", "1.1.2.1."], bass: "00000000", drums: "khshkhss", wave: "sawtooth" },
} as const satisfies Record<string, Tune>;
export type TuneName = keyof typeof TUNES;

const STEPS = 8;
/** How far ahead notes are handed to the browser, in seconds. */
const AHEAD = 0.25;

function pitch(tune: Tune, step: number): number {
  const octave = Math.floor(step / tune.scale.length);
  const semitone = tune.scale[step - octave * tune.scale.length] ?? 0;
  return 440 * 2 ** ((tune.root + semitone + octave * 12 - 69) / 12);
}

/** Plays a looping chip tune a few notes ahead of the audio clock. */
export class Music {
  #sound: Sound;
  #name: TuneName | undefined;
  #bar = 0;
  #step = 0;
  #next = 0;

  constructor(sound: Sound) {
    this.#sound = sound;
  }

  /** Changes the tune, or stops with `undefined`. The same tune carries on. */
  play(name: TuneName | undefined): void {
    if (name === this.#name) return;
    this.#name = name;
    this.#bar = 0;
    this.#step = 0;
    this.#next = 0;
  }

  /** Call every frame. */
  update(): void {
    const now = this.#sound.now;
    if (now === undefined || !this.#name) return;
    const tune: Tune = TUNES[this.#name];
    if (tune.beats === 0) return;
    const length = 30 / tune.beats;
    // After a pause, start again from here instead of catching up.
    if (this.#next < now - 0.1) this.#next = now + 0.05;
    while (this.#next < now + AHEAD) {
      this.#sing(tune, this.#next, length);
      this.#next += length;
    }
  }

  /** The heart squeezed: plays one bar that lasts until it does again. */
  pulse(seconds: number): void {
    const now = this.#sound.now;
    if (now === undefined || this.#name !== "heart") return;
    for (let i = 0; i < STEPS; i++) this.#sing(TUNES.heart, now + (i * seconds) / STEPS, seconds / STEPS);
  }

  #sing(tune: Tune, at: number, length: number): void {
    const bar = this.#bar % tune.chords.length;
    const chord = tune.chords[bar] ?? 0;
    const volume = this.#sound.volume.music;
    const play = (wave: OscillatorType, hz: number, held: number, loud: number, to = hz) => this.#sound.note({ wave, from: hz, to, length: held, volume: loud }, at, volume);
    const lead = tune.lead[bar % tune.lead.length]?.[this.#step];
    if (lead && lead !== ".") play(tune.wave, pitch(tune, chord + Number(lead)), length * 1.7, tune.wave === "square" || tune.wave === "sawtooth" ? 0.045 : 0.12);
    const bass = tune.bass[this.#step];
    if (bass && bass !== ".") play("triangle", pitch(tune, chord + Number(bass)) / 4, length * 1.5, 0.17);
    const drum = tune.drums[this.#step];
    if (drum === "k") play("sine", 130, 0.12, 0.24, 42);
    if (drum === "s") play("sawtooth", 320, 0.05, 0.04, 90);
    if (drum === "h") play("square", 5200, 0.02, 0.012, 7400);
    if (++this.#step < STEPS) return;
    this.#step = 0;
    this.#bar++;
  }
}
