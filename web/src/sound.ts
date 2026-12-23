import type { GameEvent } from "./game.ts";

export type Note = { wave: OscillatorType; from: number; to: number; length: number; volume: number; wait?: number };

const tune = (wave: OscillatorType, notes: readonly number[], gap: number, length: number, volume: number): Note[] =>
  notes.map((hz, i) => ({ wave, from: hz, to: hz, length, volume, wait: i * gap }));

export const SOUNDS: Partial<Record<GameEvent | "move" | "choose" | "star", readonly Note[]>> = {
  move: [{ wave: "square", from: 520, to: 560, length: 0.05, volume: 0.05 }],
  choose: tune("square", [523, 784], 0.06, 0.1, 0.07),
  star: tune("triangle", [784, 988, 1319], 0.05, 0.16, 0.2),
  jumped: [{ wave: "square", from: 210, to: 520, length: 0.13, volume: 0.09 }],
  landed: [{ wave: "sine", from: 170, to: 70, length: 0.1, volume: 0.22 }],
  coin: [{ wave: "square", from: 990, to: 990, length: 0.05, volume: 0.07 }, { wave: "square", from: 1320, to: 1320, length: 0.12, volume: 0.07, wait: 0.05 }],
  hoop: tune("triangle", [523, 659, 784, 1047], 0.06, 0.14, 0.2),
  grew: [262, 330, 392, 523, 659].map((hz, i) => ({ wave: "square", from: hz, to: hz * 1.05, length: 0.1, volume: 0.09, wait: i * 0.07 })),
  hurt: [{ wave: "sawtooth", from: 420, to: 90, length: 0.32, volume: 0.13 }],
  died: [{ wave: "sawtooth", from: 520, to: 60, length: 0.7, volume: 0.14 }],
  over: tune("triangle", [392, 370, 349, 262], 0.22, 0.3, 0.2),
  sprung: [{ wave: "triangle", from: 160, to: 900, length: 0.26, volume: 0.28 }],
  bumped: [{ wave: "triangle", from: 700, to: 240, length: 0.12, volume: 0.26 }, { wave: "square", from: 240, to: 640, length: 0.14, volume: 0.07, wait: 0.08 }],
  squashed: [{ wave: "square", from: 330, to: 80, length: 0.14, volume: 0.12 }],
  rescued: tune("sine", [523, 784, 1047, 1319], 0.09, 0.22, 0.2),
  checkpoint: [{ wave: "triangle", from: 440, to: 440, length: 0.12, volume: 0.2 }, { wave: "triangle", from: 660, to: 660, length: 0.24, volume: 0.2, wait: 0.12 }],
  opened: [392, 523, 659, 784].map((hz, i) => ({ wave: "square", from: hz, to: hz, length: 0.2, volume: 0.08, wait: 0.3 + i * 0.1 })),
  locked: [{ wave: "square", from: 150, to: 130, length: 0.16, volume: 0.1 }],
  won: [523, 659, 784, 1047, 784, 1047].map((hz, i) => ({ wave: "square", from: hz, to: hz, length: i === 5 ? 0.5 : 0.13, volume: 0.09, wait: i * 0.13 })),
  squirted: [{ wave: "sine", from: 900, to: 300, length: 0.12, volume: 0.18 }],
  cracked: [{ wave: "sawtooth", from: 190, to: 70, length: 0.09, volume: 0.08 }, { wave: "sawtooth", from: 150, to: 50, length: 0.1, volume: 0.07, wait: 0.1 }],
  linked: tune("triangle", [440, 554, 659, 880], 0.07, 0.1, 0.18),
  oxygen: tune("triangle", [392, 494, 587, 784, 988, 1175], 0.08, 0.3, 0.2),
  starred: tune("square", [659, 784, 988, 1319, 1568], 0.06, 0.12, 0.08),
  armed: tune("triangle", [587, 880, 1175], 0.07, 0.15, 0.2),
  dizzy: [{ wave: "sine", from: 700, to: 260, length: 0.5, volume: 0.18 }, { wave: "sine", from: 260, to: 620, length: 0.4, volume: 0.14, wait: 0.4 }],
  jammed: [{ wave: "sawtooth", from: 110, to: 34, length: 0.6, volume: 0.2 }],
  bossWoke: [{ wave: "sawtooth", from: 80, to: 130, length: 0.5, volume: 0.14 }, { wave: "sawtooth", from: 80, to: 65, length: 0.5, volume: 0.14, wait: 0.45 }],
  bossHit: [{ wave: "square", from: 500, to: 90, length: 0.25, volume: 0.13 }],
  bossBeaten: tune("square", [392, 523, 659, 784, 1047, 1319], 0.1, 0.24, 0.09),
  mounted: [{ wave: "triangle", from: 300, to: 620, length: 0.18, volume: 0.24 }],
};

/** Short chip sounds made in the browser. Silent until the first press, as browsers require. */
export class Sound {
  /** From 0 to 1 each. */
  volume = { sounds: 0.8, music: 0.6 };
  muted = false;
  #audio: AudioContext | undefined;

  wake(): void {
    this.#audio ??= new AudioContext();
    if (this.#audio.state === "suspended") void this.#audio.resume();
  }

  sleep(): void {
    if (this.#audio?.state === "running") void this.#audio.suspend();
  }

  /** The audio clock, or undefined while nothing can be heard yet. */
  get now(): number | undefined {
    return this.#audio?.state === "running" ? this.#audio.currentTime : undefined;
  }

  play(name: keyof typeof SOUNDS): void {
    if (!this.#audio || this.muted) return;
    for (const note of SOUNDS[name] ?? []) this.note(note, this.#audio.currentTime + (note.wait ?? 0), this.volume.sounds);
  }

  /** Plays one note at a time on the audio clock. */
  note(note: Note, start: number, share: number): void {
    const audio = this.#audio;
    const volume = note.volume * share;
    if (!audio || this.muted || volume <= 0.0002) return;
    const tone = audio.createOscillator();
    const loudness = audio.createGain();
    tone.type = note.wave;
    tone.frequency.setValueAtTime(note.from, start);
    tone.frequency.exponentialRampToValueAtTime(note.to, start + note.length);
    loudness.gain.setValueAtTime(volume, start);
    loudness.gain.exponentialRampToValueAtTime(0.0001, start + note.length);
    tone.connect(loudness).connect(audio.destination);
    tone.start(start);
    tone.stop(start + note.length);
  }
}
