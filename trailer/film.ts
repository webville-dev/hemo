import { drawText, textWidth } from "../web/src/font.ts";
import type { GameEvent } from "../web/src/game.ts";
import { LOOKS } from "../web/src/looks.ts";
import { Sprites, type SheetName, type ThemeName } from "../web/src/sprites.ts";
import {
  BLACK, BONE, CRIMSON, HOT, Texture, WINE, along, blob, chance, css, dots, drain, drips, easeIn, easeOut, ground, impact, inks, mirrors, onlyBlood, rays, rush, shade, split, spring, tunnel, type Rgb,
} from "./effects.ts";
import { Clips, Replay, show, type ClipName, type Take } from "./footage.ts";
import { Face, Hemo } from "./hemo.ts";
import { caption, drawWord, type PaintName } from "./lettering.ts";
import type { Cue } from "./score.ts";
import { BEAT, FPS, LENGTH, PART } from "./time.ts";
import { VIEW } from "./view.ts";

export { VIEW };
const { width: W, height: H } = VIEW;
const MID = { x: W / 2, y: H / 2 };
const RAMP = [BLACK, WINE, CRIMSON, HOT, BONE] as const;
const DARK_RAMP = [BLACK, WINE, CRIMSON, BONE] as const;
/** Frames in one beat. */
const FRAMES_PER_BEAT = BEAT * FPS;

type Sound = readonly [beat: number, sound: Cue["sound"], volume?: number];
/** A piece of play: a recorded clip by name, or a stage number to have the game draw a saved run. */
type Cut = { source: ClipName | 3 | 4 | 5 | 6; start: number; zoom?: number; sideways?: number; down?: number; speed?: number; hits?: readonly number[]; sounds?: readonly Sound[] };
type Shot = {
  from: number;
  to: number;
  /** `b` is beats and `f` is frames since the shot began. */
  draw: (g: CanvasRenderingContext2D, b: number, f: number) => void | Promise<void>;
  sounds?: readonly Sound[];
};

const VERBS: readonly (Cut & { word: string; beats: number })[] = [
  { word: "BOUNCE", beats: 4, source: "marrow", start: 43.78, hits: [0, 3.05], sounds: [[0, "sprung"], [3.05, "sprung"]] },
  { word: "GET BIG", beats: 3, source: "marrow", start: 13.12, hits: [1, 2], sounds: [[1, "hoop"], [2, "grew"]] },
  { word: "STOMP", beats: 3, source: "marrow", start: 30.7, hits: [0], sounds: [[0, "squashed", 1.4]] },
  { word: "FLY", beats: 3, source: "veins", start: 15.35, hits: [1], sounds: [[1, "hoop"]] },
  { word: "RIDE", beats: 3, source: "veins", start: 88.05, hits: [1], sounds: [[1, "mounted"]] },
];

type Place = { name: string; theme: ThemeName; paint: PaintName; dark: Rgb; cuts: readonly [Cut, Cut] };
const PLACES: readonly Place[] = [
  { name: "BONE MARROW", theme: "marrow", paint: "bone", dark: [44, 10, 40], cuts: [
    { source: "marrow", start: 10.25, hits: [1], sounds: [[1, "hoop"]] },
    { source: "marrow", start: 49.3, sideways: 30, hits: [1], sounds: [[1, "splat", 0.5]] },
  ] },
  { name: "VEINS", theme: "veins", paint: "bone", dark: [38, 8, 44], cuts: [
    { source: "veins", start: 129.08, hits: [1], sounds: [[1, "hoop"]] },
    { source: "veins", start: 153.62, down: 16, hits: [1], sounds: [[1, "rescued"]] },
  ] },
  { name: "HEART", theme: "heart", paint: "gold", dark: [52, 8, 20], cuts: [
    { source: "heart", start: 3.27, hits: [1], sounds: [[0.9, "sprung"], [1.55, "hoop"]] },
    { source: "heart", start: 23.07, hits: [1], sounds: [[1, "squashed", 1.4]] },
  ] },
  { name: "LUNGS", theme: "lungs", paint: "blood", dark: [14, 30, 66], cuts: [
    { source: "lungs", start: 6.3, sideways: 40, hits: [2], sounds: [[0.3, "whoosh"], [2, "hoop"]] },
    { source: 4, start: 16.72, sideways: 60, hits: [0.3, 2.9] },
  ] },
  { name: "CAPILLARIES", theme: "capillaries", paint: "gold", dark: [30, 6, 34], cuts: [
    { source: 5, start: 1.2, zoom: 1 },
    { source: 5, start: 36.2, hits: [1] },
  ] },
  { name: "THE WOUND", theme: "wound", paint: "blood", dark: [16, 14, 44], cuts: [
    { source: 6, start: 1.3, sideways: 40, hits: [2.5] },
    { source: 6, start: 5.9, sideways: 40, hits: [0.2, 1.5] },
  ] },
];

type Part = { name: string; line: string; beats: number; sheet: SheetName; frames: readonly number[]; scale: number; back: Rgb; dot: Rgb; paint: PaintName };
const CAST: readonly Part[] = [
  { name: "NEUTROPHIL", line: "VERY SOFT. PLEASE RIDE.", beats: 3, sheet: "neutrophil", frames: [0, 1, 2, 3], scale: 5, back: [255, 150, 168], dot: [255, 190, 196], paint: "bone" },
  { name: "SICKLE CELL", line: "FREE THEM.", beats: 3, sheet: "sickle", frames: [0, 1], scale: 5, back: [34, 120, 130], dot: [70, 176, 172], paint: "bone" },
  { name: "BACILLUS", line: "WALKS. THAT'S IT.", beats: 3, sheet: "bacillus", frames: [0, 1, 2, 3], scale: 5, back: [92, 30, 110], dot: [132, 52, 140], paint: "gold" },
  { name: "STREP", line: "NEVER ALONE.", beats: 3, sheet: "strep", frames: [0, 1], scale: 5, back: [236, 120, 44], dot: [255, 172, 70], paint: "bone" },
  { name: "MALARIA", line: "SWAPS LEFT AND RIGHT.", beats: 3, sheet: "malaria", frames: [0, 1, 2, 1], scale: 6, back: [250, 206, 92], dot: [255, 232, 150], paint: "blood" },
  { name: "VIRUS", line: "NO.", beats: 1, sheet: "virus", frames: [0, 1], scale: 6, back: [16, 6, 24], dot: [92, 30, 130], paint: "blood" },
];

/** One beat each, fast. */
const RAPID: readonly Cut[] = [
  { source: "marrow", start: 31.7, sounds: [[0.35, "squashed"]] },
  { source: "heart", start: 3.6, sounds: [[0, "sprung"]] },
  { source: 4, start: 17.72 },
  { source: "veins", start: 129.35, sounds: [[0.25, "hoop"]] },
  { source: 5, start: 36.5 },
  { source: "lungs", start: 6.95, sounds: [[0.25, "hoop"]] },
  { source: 6, start: 6.35 },
  { source: "marrow", start: 47.05, sounds: [[0.3, "hoop"]] },
];

const WORLDS: readonly ThemeName[] = ["marrow", "heart", "lungs", "wound"];
const CHASERS: readonly { sheet: SheetName; frames: number; x: number; lift: number }[] = [
  { sheet: "clot", frames: 1, x: 0, lift: 0 }, { sheet: "bacillus", frames: 4, x: -1.25, lift: 0 }, { sheet: "staph", frames: 3, x: 1.2, lift: 0 },
  { sheet: "malaria", frames: 3, x: -0.75, lift: 60 }, { sheet: "virus", frames: 2, x: 0.8, lift: 48 }, { sheet: "neutrophil", frames: 4, x: 1.9, lift: 0 }, { sheet: "strep", frames: 2, x: -1.9, lift: 0 },
];

/** Where each letter of the logo begins and ends. */
const BUTTON = { x: 132, y: 164, width: 376, height: 40 } as const;
const LOGO = { width: 360, height: 120, letters: [[0, 117], [117, 172], [172, 247], [247, 360]] } as const;
const KANA = [
  ["..#....", ".#.#...", "#...#..", ".....#.", "......#"],
  [".#####.", "...#...", "#######", "...#...", "...#...", "...####"],
] as const;

/** Sounds the game would drown a trailer in are left out, and the rest are kept low. */
const HEARD: Partial<Record<GameEvent, number>> = {
  hoop: 1, sprung: 1, grew: 1, squashed: 1.2, squirted: 0.8, cracked: 1, linked: 1, starred: 0.8, bossHit: 1.3, bossBeaten: 1, jumped: 0.4, bumped: 0.7,
};

function flash(g: CanvasRenderingContext2D, colour: Rgb, share: number): void {
  if (share <= 0) return;
  g.globalAlpha = Math.min(1, share);
  g.fillStyle = css(colour);
  g.fillRect(0, 0, W, H);
  g.globalAlpha = 1;
}

function clear(g: CanvasRenderingContext2D, colour: Rgb): void {
  g.fillStyle = css(colour);
  g.fillRect(0, 0, W, H);
}

/** Moves the finished picture, for a blow that shakes the camera. */
function jolt(g: CanvasRenderingContext2D, amount: number, frame: number): void {
  const x = Math.round(amount * (chance(frame) - 0.5) * 2);
  const y = Math.round(amount * (chance(frame + 50) - 0.5) * 2);
  if (x !== 0 || y !== 0) g.drawImage(g.canvas, x, y);
}

/** One heartbeat as a trace: flat, a small rise, a spike, a dip, a slow wave. */
function pulse(at: number): number {
  const bump = (middle: number, wide: number, high: number) => high * Math.exp(-(((at - middle) / wide) ** 2));
  return bump(-0.17, 0.035, 9) - bump(-0.035, 0.012, 14) + bump(0, 0.013, 92) - bump(0.04, 0.015, 30) + bump(0.22, 0.05, 16);
}

export class Film {
  readonly cues: Cue[] = [];
  #sprites: Sprites;
  #clips: Clips;
  #runs: ReadonlyMap<number, Replay>;
  #hemo: Hemo;
  #shots: Shot[] = [];
  #linings = new Map<ThemeName, Texture>();
  #logo: HTMLCanvasElement;

  private constructor(sprites: Sprites, clips: Clips, runs: ReadonlyMap<number, Replay>) {
    this.#sprites = sprites;
    this.#clips = clips;
    this.#runs = runs;
    this.#hemo = new Hemo(sprites);
    this.#logo = document.createElement("canvas");
    this.#logo.width = LOGO.width;
    this.#logo.height = LOGO.height;
    const g = this.#logo.getContext("2d");
    if (g) sprites.draw(g, "logo", 0, 0, 0);
    this.#write();
    for (const shot of this.#shots) for (const [beat, sound, volume] of shot.sounds ?? []) this.cues.push({ beat: shot.from + beat, sound, volume });
  }

  static async open(): Promise<Film> {
    const sprites = await Sprites.load(() => {});
    const runs = await Promise.all([3, 4, 5, 6].map(async (stage) => [stage, await Replay.open(sprites, stage)] as const));
    return new Film(sprites, await Clips.open(), new Map(runs));
  }

  async draw(g: CanvasRenderingContext2D, frame: number): Promise<void> {
    const beat = Math.min(LENGTH, (frame + 0.001) / FRAMES_PER_BEAT);
    const shot = this.#shots.find(({ from, to }) => beat >= from && beat < to);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalAlpha = 1;
    g.imageSmoothingEnabled = false;
    if (!shot) {
      clear(g, BLACK);
      return;
    }
    await shot.draw(g, beat - shot.from, frame - Math.ceil(shot.from * FRAMES_PER_BEAT - 0.001));
  }

  #add(from: number, beats: number, draw: Shot["draw"], sounds: readonly Sound[] = []): void {
    this.#shots.push({ from, to: from + beats, draw, sounds });
  }

  /** The running order. */
  #write(): void {
    this.#add(PART.intro, 12, (g, b) => this.#trace(g, b), [
      ...[0, 2, 4, 6, 8].map((beat) => [beat, "beep"] as const), ...typing(4, "SOMEONE HAS A CUT."), ...typing(8, "THE BODY SENT ITS BEST."), [11, "fall"],
    ]);
    this.#add(PART.splat, 4, (g, b, f) => this.#arrival(g, b, f), [[0, "splat", 1.3], [2, "bumped", 0.5], [2.6, "coin", 0.8]]);
    this.#add(PART.title, 8, (g, b, f) => this.#title(g, b, f), [[0, "boom"], [3, "sprung", 0.7], [4, "sprung", 0.7], [5, "sprung", 0.7], [6, "sprung", 0.7], [7.2, "whoosh"]]);

    let at: number = PART.verbs;
    for (const verb of VERBS) {
      this.#add(at, verb.beats, (g, b, f) => this.#verb(g, verb, b, f), this.#soundsOf(verb, verb.beats));
      at += verb.beats;
    }
    PLACES.forEach((place, i) => {
      const from = PART.stages + i * 8;
      this.#add(from, 2, (g, b, f) => this.#card(g, place, i + 1, b, f), [[0, "splat", 0.6]]);
      place.cuts.forEach((cut, k) => this.#add(from + 2 + k * 3, 3, (g, b, f) => this.#play(g, cut, b, f, k === 1 ? 3 : undefined), this.#soundsOf(cut, 3)));
    });
    at = PART.cast;
    CAST.forEach((part, i) => {
      this.#add(at, part.beats, (g, b, f) => this.#introduce(g, part, i, b, f), part.beats > 1 ? [[0.95, "tick"], [1.05, "tick"], [1.15, "tick"]] : [[0, "locked", 2]]);
      at += part.beats;
    });

    const worm: Cut = { source: 3, start: 42.41, hits: [2] };
    const biter: Cut = { source: 6, start: 33.69, hits: [2] };
    this.#add(PART.bosses, 3, (g, b, f) => this.#boss(g, "HOOKWORM", "UNINVITED.", b, f), [[0, "bossWoke", 1.3], [2, "boom", 0.7]]);
    this.#add(PART.bosses + 3, 5, (g, b, f) => this.#fight(g, worm, b, f), this.#soundsOf(worm, 5));
    this.#add(PART.bosses + 8, 3, (g, b, f) => this.#boss(g, "MOSQUITO", "THIRSTY.", b, f), [[0, "bossWoke", 1.3], [2, "boom", 0.7]]);
    this.#add(PART.bosses + 11, 5, (g, b, f) => this.#fight(g, biter, b, f), this.#soundsOf(biter, 5));

    this.#add(PART.losing, 2, (g, b) => {
      clear(g, BLACK);
      if (b < 1.85) drawWord(g, "IT DID NOT GO WELL.", MID.x, MID.y, { size: 4, paint: "bone" });
    });
    [2.27, 10.62, 15.27].forEach((start, i) =>
      this.#add(PART.losing + 2 + i * 2, 2, (g, b, f) => this.#death(g, start, i + 1, b, f), [[1.55, "died", 1.2]]));
    this.#add(PART.over, 4, (g, b) => this.#over(g, b), [[0.4, "over", 1.2]]);
    this.#add(PART.frozen, 4, (g, b, f) => this.#frozen(g, b, f), [[3, "choose", 1.6]]);

    this.#add(PART.again, 8, (g, b, f) => this.#chase(g, b, f), [[0, "boom"], [2, "whoosh", 0.7], [4, "whoosh", 0.7], [6, "whoosh", 0.7]]);
    this.#add(PART.again + 8, 2, (g, b, f) => this.#six(g, b, f), [[0, "splat", 0.6]]);
    this.#add(PART.again + 10, 2, (g, b, f) => this.#two(g, b, f), [[0, "splat", 0.6]]);
    this.#add(PART.again + 12, 2, (g, b, f) => this.#one(g, b, f), [[0, "splat", 0.9]]);
    RAPID.forEach((cut, i) => this.#add(PART.again + 14 + i, 1, (g, b, f) => this.#rapid(g, cut, i, b, f), this.#soundsOf(cut, 1)));
    const wormEnds: Cut = { source: 3, start: 49.69, hits: [0.5] };
    const biterEnds: Cut = { source: 6, start: 44.83, hits: [0.5] };
    this.#add(PART.again + 22, 2, (g, b, f) => this.#fight(g, wormEnds, b, f), this.#soundsOf(wormEnds, 2));
    this.#add(PART.again + 24, 2, (g, b, f) => this.#fight(g, biterEnds, b, f), this.#soundsOf(biterEnds, 2));
    this.#add(PART.again + 26, 6, (g, b, f) => this.#spin(g, b, f), [[2.3, "suck", 0.8], [5.4, "fall", 0.7]]);
    this.#add(PART.end, LENGTH - PART.end, (g, b, f) => this.#ending(g, b, f), [[0, "splat", 1.2], [0, "boom"], [2, "coin", 0.6]]);
  }

  /** The sounds written for a cut, or the ones the game itself made. */
  #soundsOf(cut: Cut, beats: number): readonly Sound[] {
    if (typeof cut.source === "string") return cut.sounds ?? [];
    const speed = (cut.speed ?? 1) * BEAT;
    return (this.#runs.get(cut.source)?.events ?? []).flatMap(({ at, event }) => {
      const beat = (at - cut.start) / speed;
      const volume = HEARD[event];
      return volume !== undefined && beat >= 0 && beat < beats ? [[beat, event, volume] as const] : [];
    });
  }

  async #take(cut: Cut, b: number): Promise<Take> {
    const seconds = cut.start + b * BEAT * (cut.speed ?? 1);
    if (typeof cut.source === "string") return this.#clips.at(cut.source, seconds);
    const run = this.#runs.get(cut.source);
    if (!run) throw new Error(`There is no run for stage ${cut.source}`);
    return run.at(seconds);
  }

  #lining(theme: ThemeName): Texture {
    const ready = this.#linings.get(theme);
    if (ready) return ready;
    const made = new Texture(this.#sprites.picture(theme, "bone"));
    this.#linings.set(theme, made);
    return made;
  }

  // The opening, in black and red dots.

  #trace(g: CanvasRenderingContext2D, b: number): void {
    const since = b < 10 ? (b % 2) * BEAT : 9;
    const glow = Math.exp(-since * 5) * 0.55 + 0.1;
    shade(g, [BLACK, WINE, CRIMSON], (x, y) => glow * Math.exp(-(((x - 440) / 330) ** 2) - ((y - 190) / 120) ** 2) * 0.8);
    const head = 440;
    const speed = 213;
    const line = 190;
    let last = line;
    for (let x = 0; x <= head; x++) {
      const then = b * BEAT - (head - x) / speed;
      const nearest = Math.min(8, Math.max(0, Math.round(then / BEAT / 2) * 2)) * BEAT;
      const y = Math.round(line - (then < -0.3 ? 0 : pulse(then - nearest)));
      const age = (head - x) / head;
      g.fillStyle = css(age > 0.7 ? WINE : age > 0.35 ? CRIMSON : HOT);
      if (age < 0.85 || x % 3 > 0) g.fillRect(x, Math.min(y, last), 2, Math.abs(y - last) + 2);
      last = y;
    }
    // At the end the point of the trace grows heavy, hangs, and falls.
    const heavy = along(b, 9.6, 11);
    const fall = b > 11 ? ((b - 11) * BEAT) ** 2 * 1700 : 0;
    if (heavy > 0) this.#hemo.draw(g, head, last + 6 + heavy * 26 + fall, { radius: 4 + easeOut(heavy) * 18, tail: 0.5 + heavy * 1.1, face: b > 10.6 ? Face.shocked : Face.blink, clock: b });
    else {
      g.fillStyle = css(BONE);
      g.fillRect(head - 2, last - 2, 6, 6);
    }
    for (const [from, text] of [[4, "SOMEONE HAS A CUT."], [8, "THE BODY SENT ITS BEST."]] as const) {
      if (b < from || b >= from + 3.7) continue;
      const shown = Math.min(text.length, Math.floor((b - from) * 14) + 1);
      caption(g, text.slice(0, shown).padEnd(text.length), MID.x, 286, 3);
    }
  }

  #arrival(g: CanvasRenderingContext2D, b: number, f: number): void {
    const s = b * BEAT;
    const floor = 318;
    shade(g, [BLACK, WINE, CRIMSON], (x, y) => (y > floor ? 0.3 - (y - floor) / 200 : 0.16 * Math.exp(-(((x - 320) / 260) ** 2) - ((y - 200) / 150) ** 2)));
    if (f < 3) rush(g, MID.x, floor - 20, f, 170, BONE, 40);
    for (let i = 0; i < 46; i++) {
      const out = (chance(i) - 0.5) * 900;
      const up = 260 + chance(i + 90) * 520;
      const x = MID.x + out * s;
      const y = floor - 10 - up * s + 1300 * s * s;
      if (y > floor) continue;
      const size = 3 + Math.floor(chance(i + 7) * 7);
      g.fillStyle = css(i % 3 ? CRIMSON : HOT);
      g.fillRect(Math.round(x), Math.round(y), size, size);
    }
    const tall = 1 - 0.74 * Math.exp(-s * 4.6) * Math.cos(s * 15);
    const wide = Math.min(2.3, 1 / Math.max(0.34, tall) ** 0.75);
    const scale = 5;
    const radius = 25;
    const awake = b >= 2;
    const face = !awake ? Face.squeezed : b > 3.05 && b < 3.2 ? Face.blink : Face.looking;
    this.#hemo.draw(g, MID.x, floor - radius * tall * scale + 6, { scale, radius, tall, wide, face, wobble: 0.03 * Math.exp(-s), clock: s });
    if (b >= 2.6) caption(g, "...HI.", 512, 96, 3);
  }

  // The title.

  #writeLogo(g: CanvasRenderingContext2D, x: number, y: number, zoom: number, dips: readonly number[] = []): void {
    LOGO.letters.forEach(([from, to], i) => {
      const dip = dips[i] ?? 0;
      g.drawImage(this.#logo, from, 0, to - from, LOGO.height, Math.round(x + (from - LOGO.width / 2) * zoom), Math.round(y + dip - (LOGO.height / 2) * zoom), Math.ceil((to - from) * zoom), Math.round(LOGO.height * zoom));
    });
  }

  #kana(g: CanvasRenderingContext2D, x: number, y: number, dot: number, colour: Rgb): void {
    g.fillStyle = css(colour);
    KANA.forEach((rows, i) => rows.forEach((row, dy) => [...row].forEach((on, dx) => {
      if (on === "#") g.fillRect(Math.round(x + dx * dot), Math.round(y + (dy + i * 7) * dot), dot, dot);
    })));
  }

  #title(g: CanvasRenderingContext2D, b: number, f: number): void {
    const beat = b % 1;
    clear(g, [255, 214, 166]);
    rays(g, MID.x, 176, 18, b * 0.12, [255, 238, 206]);
    dots(g, [236, 112, 124], (_, y) => Math.max(0, y / H - 0.5) * 1.7);
    dots(g, [255, 176, 150], (_, y) => Math.max(0, 0.36 - y / H) * 1.3);
    for (let i = 0; i < 16; i++) {
      const p = (chance(i) + b * (0.1 + chance(i + 3) * 0.12)) % 1;
      const turn = chance(i + 20) * Math.PI * 2;
      this.#sprites.turned(g, "cells", i % 3, MID.x + Math.cos(turn) * p * 460, 176 + Math.sin(turn) * p * 330, b + i);
    }
    const kana = Math.round(easeOut(along(b, 0.7, 1.3)) * 44);
    this.#kana(g, kana - 38, 118, 5, [200, 16, 46]);
    this.#kana(g, W - kana + 3, 118, 5, [200, 16, 46]);

    const slam = f < 9 ? 1 + 4.2 * (1 - easeOut(f / 9)) : 1 + 0.05 * Math.exp(-beat * 5);
    const zoom = slam * 2;
    // Hemo hops along its own name, one letter to a beat.
    const hop = b - 3;
    const spots = [-198, -72, 58, 202];
    const dips = spots.map((_, i) => (hop >= i ? 16 * Math.exp(-(hop - i) * 4) * Math.cos((hop - i) * 11) : 0));
    this.#writeLogo(g, MID.x, 226, zoom, dips);
    if (hop > -1 && hop < 3.999) {
      const leg = Math.floor(hop);
      const p = hop - leg;
      const from = leg < 0 ? -420 : (spots[leg] ?? 0);
      const to = spots[leg + 1] ?? 0;
      const land = Math.exp(-p * 9);
      if (leg < 3) this.#hemo.draw(g, MID.x + from + (to - from) * p, 100 - 66 * 4 * p * (1 - p) + (leg < 0 ? 0 : land * 10), { radius: 24, tall: 1 - 0.4 * land + 0.25 * p * (1 - land), wide: 1 + 0.35 * land - 0.12 * p, face: p < 0.7 ? Face.thrilled : Face.looking, clock: b });
      else {
        // Off the last letter and straight at the viewer.
        const near = easeIn(p);
        this.#hemo.draw(g, MID.x + 202 * (1 - p), 100 - 60 * p + near * 140, { radius: 24, scale: 1 + Math.round(near * 48) / 4, face: Face.thrilled, clock: b });
      }
    } else if (hop >= 3.999) clear(g, [224, 24, 48]);
    for (let i = 0; f < 34 && i < 70; i++) {
      const turn = chance(i) * Math.PI * 2;
      const far = (60 + chance(i + 9) * 560) * easeOut(f / 34);
      const size = Math.ceil((2 + chance(i + 4) * 9) * (1 - f / 34));
      g.fillStyle = i % 4 ? "rgb(120 6 30)" : "rgb(255 236 228)";
      g.fillRect(Math.round(MID.x + Math.cos(turn) * far), Math.round(190 + Math.sin(turn) * far * 0.7), size, size);
    }
    if (f < 3) impact(g, CRIMSON, BONE, 0.35);
    if (f < 20) jolt(g, 9 * (1 - f / 20), f);
  }

  // Play.

  #blow(g: CanvasRenderingContext2D, hits: readonly number[] | undefined, b: number, f: number, inner = 190): void {
    for (const hit of hits ?? []) {
      const since = Math.round((b - hit) * FRAMES_PER_BEAT);
      if (since < 0 || since > 9) continue;
      if (since < 7) rush(g, MID.x, MID.y, f, inner + since * 14, BONE, 44);
      split(g, Math.round(5 * (1 - since / 9)));
      jolt(g, 7 * (1 - since / 9), f);
    }
  }

  async #play(g: CanvasRenderingContext2D, cut: Cut, b: number, f: number, wipeBy?: number): Promise<void> {
    show(g, await this.#take(cut, b), cut.zoom ?? 2, undefined, cut.sideways, cut.down);
    this.#blow(g, cut.hits, b, f);
    if (wipeBy !== undefined) drips(g, along(b, wipeBy - 0.7, wipeBy));
  }

  async #verb(g: CanvasRenderingContext2D, verb: Cut & { word: string; beats: number }, b: number, f: number): Promise<void> {
    show(g, await this.#take(verb, b));
    this.#blow(g, verb.hits, b, f);
    if (f < 3) impact(g, [224, 24, 48], BONE, 0.62);
    const away = easeIn(along(b, 0.62, 1));
    if (away >= 1) drawWord(g, verb.word, 22 + verb.word.length * 12, 326, { size: 4, paint: "bone" });
    else {
      const zoom = f < 6 ? 1 + 1.6 * (1 - easeOut(f / 6)) : 1 - away * 0.75;
      drawWord(g, verb.word, MID.x + (22 + verb.word.length * 12 - MID.x) * away, MID.y + (326 - MID.y) * away, { size: verb.word.length > 6 ? 8 : 16, paint: "bone", zoom: zoom * (verb.word.length > 6 ? 1.75 : 1), turn: -0.05 * (1 - away) });
    }
    if (f < 10) jolt(g, 8 * (1 - f / 10), f);
  }

  #card(g: CanvasRenderingContext2D, place: Place, number: number, b: number, f: number): void {
    const x = MID.x + 46 * Math.sin(b * 2 + number);
    const y = 116 + 14 * Math.cos(b * 2.3 + number);
    tunnel(g, this.#lining(place.theme), b * 40 + easeIn(b / 2) * 70, b * 0.22 * (number % 2 ? 1 : -1), x, y, place.dark);
    const p = b / 2;
    this.#hemo.draw(g, x, y + 6 * Math.sin(b * 9), { radius: 24, scale: 2, face: p < 0.5 ? Face.shocked : Face.thrilled, turn: b * 3.4 * (number % 2 ? 1 : -1), wobble: 0.07, clock: b });
    const inward = spring(along(b, 0, 0.9));
    drawWord(g, place.name, MID.x - (1 - inward) * 680 * (number % 2 ? 1 : -1), 282, { size: 8, paint: place.paint });
    caption(g, `STAGE ${number}`, MID.x + (1 - inward) * 680 * (number % 2 ? 1 : -1), 218, 3);
    if (number === 1 && f < 4) flash(g, [224, 24, 48], 1 - f * 0.25);
  }

  // The cast.

  #introduce(g: CanvasRenderingContext2D, part: Part, index: number, b: number, f: number): void {
    const side = index % 2 ? 1 : -1;
    clear(g, part.back);
    dots(g, part.dot, (x, y) => 0.95 - Math.hypot(x - MID.x, y - 140) / 330, 16);
    if (part.beats === 1) rays(g, MID.x, 140, 14, b * 0.4, part.dot);
    if (f < 10) rush(g, MID.x, 140, f, 160 + f * 16, BLACK, 40);
    g.fillStyle = css(BLACK);
    g.beginPath();
    g.moveTo(0, 246 - side * 8);
    g.lineTo(W, 246 + side * 8);
    g.lineTo(W, H);
    g.lineTo(0, H);
    g.fill();
    const slide = part.beats === 1 ? 0 : (1 - spring(along(b, 0, 0.8))) * 560 * side;
    const frame = part.frames[Math.floor(b * 4) % part.frames.length] ?? 0;
    const bounce = Math.abs(Math.sin(b * Math.PI)) * 10;
    const balls = part.sheet === "strep" ? 4 : 1;
    for (let i = balls - 1; i >= 0; i--) {
      const x = MID.x + slide + (i - (balls - 1) / 2) * 104;
      const y = 134 - (balls > 1 ? Math.abs(Math.sin(b * Math.PI + i * 0.7)) * 22 : bounce);
      g.save();
      g.translate(Math.round(x), Math.round(y));
      g.scale(part.scale, part.scale);
      this.#sprites.turned(g, part.sheet, balls > 1 && i > 0 ? 2 + (Math.floor(b * 4) % 2) : frame, 0, 0, part.beats === 1 ? Math.sin(b * 30) * 0.08 : 0);
      g.restore();
    }
    drawWord(g, part.name, MID.x - slide, 282, { size: 8, paint: part.paint });
    if (b >= 1 || part.beats === 1) caption(g, part.line, MID.x, 328, 3);
    if (part.beats === 1 && f < 3) impact(g, BONE, BLACK, 0.3);
    if (f < 3 && part.beats > 1) flash(g, BONE, 0.8 - f * 0.25);
    if (f < 8) jolt(g, 6 * (1 - f / 8), f);
  }

  // The bosses, by lightning.

  #boss(g: CanvasRenderingContext2D, name: string, line: string, b: number, f: number): void {
    const s = b * BEAT;
    clear(g, [70, 40, 60]);
    rays(g, MID.x, 150, 12, 0.3, [120, 60, 80]);
    const worm = name === "HOOKWORM";
    const near = 1 + b * 0.05;
    g.save();
    g.translate(MID.x, worm ? 128 : 118);
    g.scale(near, near);
    if (worm) {
      for (let i = 9; i >= 1; i--) {
        g.save();
        g.translate(Math.round(-40 + i * 58), Math.round(6 + 40 * Math.sin(i * 0.8 - s * 6)));
        g.scale(3, 3);
        this.#sprites.turned(g, "wormBody", i === 9 ? 1 : 0, 0, 0, 0.5 * Math.cos(i * 0.8 - s * 6), true);
        g.restore();
      }
      g.save();
      g.translate(-64, Math.round(6 + 14 * Math.sin(-s * 6)));
      g.scale(5, 5);
      this.#sprites.turned(g, "wormHead", b > 2 ? 1 : 0, 0, 0, 0, true);
      g.restore();
    } else {
      g.save();
      g.scale(3, 3);
      this.#sprites.draw(g, "proboscis", 0, -8, 10);
      this.#sprites.draw(g, "mosquito", b > 1.9 ? 2 : Math.floor(s * 22) % 2, -64, -52 + Math.round(2 * Math.sin(s * 9)));
      g.restore();
    }
    g.restore();
    // Only the eyes catch the light at first; each flash shows the rest.
    const flashes = [0.95, 2].reduce((sum, at) => sum + (b >= at ? Math.exp(-(b - at) * (at === 2 ? 0.6 : 7)) : 0), 0);
    if (b < 0.95) {
      impact(g, BLACK, HOT, worm ? 0.6 : 0.76);
      const [left, top, right, bottom] = worm ? [168, 96, 292, 152] : [272, 162, 368, 212];
      g.fillStyle = css(BLACK);
      g.fillRect(0, 0, W, top);
      g.fillRect(0, bottom, W, H - bottom);
      g.fillRect(0, top, left, bottom - top);
      g.fillRect(right, top, W - right, bottom - top);
    } else inks(g, RAMP, 0.85 + flashes * 0.7, -0.08);
    const since = Math.floor((b - 2) * FRAMES_PER_BEAT);
    if (since >= 0) {
      const zoom = since < 6 ? 1 + 2 * (1 - easeOut(since / 6)) : 1;
      drawWord(g, name, MID.x, 290, { size: 8, paint: "bone", zoom });
      if (since >= 7) caption(g, line, MID.x, 332, 3);
      if (since < 2) impact(g, BONE, BLACK, 0.3);
      jolt(g, Math.max(0, 9 * (1 - since / 10)), f);
    }
  }

  async #fight(g: CanvasRenderingContext2D, cut: Cut, b: number, f: number): Promise<void> {
    if (typeof cut.source === "string") return;
    const run = this.#runs.get(cut.source);
    if (!run) return;
    // The blow itself holds for a few frames, then runs on.
    const hit = cut.hits?.[0] ?? 0;
    const held = 0.3;
    const played = b < hit ? b : Math.max(hit, b - held);
    const take = run.at(cut.start + played * BEAT);
    const { play } = take;
    const boss = { x: play.boss.x - play.cameraX, y: play.boss.y - play.cameraY - 20 };
    show(g, take, 2, { x: take.drop.x * 0.55 + boss.x * 0.45, y: take.drop.y * 0.6 + boss.y * 0.4 });
    const since = Math.round((b - hit) * FRAMES_PER_BEAT);
    if (cut.source === 3 && since >= 0 && since < 5) impact(g, CRIMSON, BONE, 0.38);
    this.#blow(g, cut.hits, b, f, 150);
  }

  // Losing.

  async #death(g: CanvasRenderingContext2D, start: number, count: number, b: number, f: number): Promise<void> {
    show(g, await this.#clips.at("lungs", start + b * BEAT), 2, undefined, 20);
    inks(g, RAMP, 0.86, -0.12);
    drawWord(g, `TRY ${count}`, 508, 312, { size: 8, paint: "bone", zoom: f < 5 ? 1 + (5 - f) * 0.3 : 1 });
  }

  async #over(g: CanvasRenderingContext2D, b: number): Promise<void> {
    // The picture stops with the music.
    const { image } = await this.#clips.at("lungs", 17.15 + Math.min(b, 1.5) * BEAT);
    show(g, { image, drop: MID }, 1);
    if (b < 0.25) flash(g, BLACK, 1 - b * 4);
    const slow = along(b, 0, 2);
    if (b < 2) split(g, Math.round(slow * 6 * (Math.floor(b * 8) % 2)));
    if (b > 2) onlyBlood(g, DARK_RAMP, 1);
  }

  async #frozen(g: CanvasRenderingContext2D, b: number, f: number): Promise<void> {
    const { image } = await this.#clips.at("lungs", 17.8);
    show(g, { image, drop: MID }, 2, { x: 320, y: 230 });
    const since = (b % 2) * BEAT;
    const beating = b < 3 ? Math.exp(-since * 6) * 0.18 : 0;
    const pressed = b >= 3;
    onlyBlood(g, DARK_RAMP, 0.9 + beating * 4);
    if (pressed) {
      g.fillStyle = css(BONE);
      g.fillRect(BUTTON.x, BUTTON.y, BUTTON.width, BUTTON.height);
      drawText(g, "TRY AGAIN", MID.x - textWidth("TRY AGAIN", 2) / 2, BUTTON.y + 12, 2, css(CRIMSON), false);
    }
    // Beads of blood hang still in the air while the view creeps past them.
    for (let i = 0; i < 30; i++) {
      const near = 0.4 + chance(i + 2) * 1.6;
      const x = ((chance(i) * 760 - b * 9 * near + 760) % 760) - 60;
      const y = chance(i + 60) * 330;
      if (Math.abs(x - 320) < 150 && y > 120) continue;
      const size = 1 + near * 4.5;
      blob(g, x, y, size + 1, BLACK);
      blob(g, x, y, size, near > 1.2 ? HOT : CRIMSON);
      if (size > 4) blob(g, x - size * 0.35, y - size * 0.35, 1, BONE);
    }
    flash(g, BONE, along(b, 3.5, 4));
  }

  // Again, and everything at once.

  #chase(g: CanvasRenderingContext2D, b: number, f: number): void {
    const world = WORLDS[Math.floor(b / 2) % WORLDS.length] ?? "marrow";
    const s = b * BEAT;
    const tilt = 0.16 * Math.sin(b * 0.8);
    const horizon = 142;
    g.drawImage(this.#sprites.picture(world, "sky"), 0, -90);
    const far = this.#sprites.picture(world, "far");
    for (let x = -((s * 60) % far.width); x < W; x += far.width) g.drawImage(far, Math.round(x), horizon - far.height + 46);
    ground(g, this.#lining(world), horizon, s * 620, Math.sin(b * 0.9) * 120, world === "lungs" ? [120, 60, 110] : [44, 10, 40], tilt);
    // Coins and hoops rush past from behind the viewer into the distance.
    const things = Array.from({ length: 12 }, (_, i) => ({ i, far: ((i / 12 + s * 0.55) % 1) }));
    for (const { i, far: p } of things.sort((one, other) => other.far - one.far)) {
      const size = 0.35 + 4.2 * (1 - p) ** 2.4;
      const x = MID.x + (i % 2 ? 1 : -1) * (30 + 330 * (1 - p) ** 1.6);
      g.save();
      g.translate(Math.round(x), Math.round(horizon + 14 + 215 * (1 - p) ** 2.2 + (x - MID.x) * tilt));
      g.scale(size, size);
      if (i % 3 === 0) this.#sprites.stand(g, "hoop", 1, 0, 0);
      else this.#sprites.stand(g, "coin", Math.floor(s * 12 + i) % 4, 0, 0);
      g.restore();
    }
    const gain = easeOut(along(b, 0.4, 3));
    for (const [i, { sheet, frames, x, lift }] of [...CHASERS.entries()].reverse()) {
      const size = (sheet === "clot" ? 1.9 : 1.5) * gain;
      const hop = lift > 0 ? lift + 10 * Math.sin(s * 8 + i) : 22 * Math.abs(Math.sin(s * 9 + i * 1.3));
      const at = MID.x + x * 145;
      g.save();
      g.translate(Math.round(at), Math.round(horizon + 12 + 64 * gain - hop + (at - MID.x) * tilt));
      g.scale(size, size);
      if (sheet === "clot") {
        g.translate(0, -44);
        this.#sprites.turned(g, sheet, 0, 0, 0, s * 5);
      } else this.#sprites.stand(g, sheet, (Math.floor(s * 12) + i) % frames, 0, 0);
      g.restore();
    }
    const beat = b % 1;
    const up = 4 * beat * (1 - beat);
    const land = Math.exp(-beat * 9);
    const look = LOOKS[Math.floor(b) % LOOKS.length]?.look;
    const x = MID.x + 90 * Math.sin(b * 1.1);
    g.fillStyle = "rgb(30 4 18 / 0.45)";
    g.beginPath();
    g.ellipse(x, 330 + (x - MID.x) * tilt, 62 - up * 22, 10, 0, 0, Math.PI * 2);
    g.fill();
    this.#hemo.draw(g, x, 268 - up * 78 + land * 16 + (x - MID.x) * tilt, { scale: 3, radius: 23, tall: 1 - 0.36 * land + 0.14 * up, wide: 1 + 0.34 * land - 0.08 * up, face: b < 1 ? Face.thrilled : beat < 0.5 ? Face.thrilled : Face.shocked, look, clock: s, turn: tilt * 0.8 });
    const entered = Math.round((b % 2) * FRAMES_PER_BEAT);
    if (b < 1.4) drawWord(g, "AGAIN!", MID.x, 90, { size: 16, paint: "gold", zoom: f < 7 ? 1 + 2 * (1 - easeOut(f / 7)) : 1 - 0.9 * easeIn(along(b, 1.1, 1.4)), turn: -0.05 });
    if (entered < 7) rush(g, MID.x, horizon, f, 170 + entered * 20, BONE, 50);
    if (entered < 3) impact(g, [224, 24, 48], BONE, 0.55);
    if (entered < 9) split(g, 6 - Math.round(entered * 0.66));
  }

  async #six(g: CanvasRenderingContext2D, b: number, f: number): Promise<void> {
    const cuts: readonly Cut[] = [
      { source: "marrow", start: 10.5 }, { source: "veins", start: 15.5 }, { source: "heart", start: 23.2 },
      { source: 4, start: 17.2 }, { source: 5, start: 1.9 }, { source: 6, start: 6 },
    ];
    clear(g, BLACK);
    const width = 212;
    const height = 178;
    for (const [i, cut] of cuts.entries()) {
      const come = easeOut(along(b, i * 0.07, i * 0.07 + 0.3));
      const take = await this.#take(cut, b);
      const column = i % 3;
      const below = i > 2;
      const x = Math.max(0, Math.min(W - width, Math.round(take.drop.x - width / 2)));
      const y = Math.max(30, Math.min(H - height, Math.round(take.drop.y - height / 2)));
      g.drawImage(take.image, x, y, width, height, column * 214, Math.round((below ? 181 : 1) + (1 - come) * (below ? 200 : -200)), width, height);
    }
    this.#slogan(g, "SIX STAGES", b, f, "bone");
  }

  async #two(g: CanvasRenderingContext2D, b: number, f: number): Promise<void> {
    const [worm, biter] = [this.#runs.get(3), this.#runs.get(6)];
    if (!worm || !biter) return;
    clear(g, BLACK);
    for (const [run, start, left] of [[worm, 46.6, true], [biter, 39.6, false]] as const) {
      const take = run.at(start + b * BEAT);
      const { play } = take;
      g.save();
      g.beginPath();
      const lean = 46;
      const gap = Math.round((1 - easeOut(along(b, 0, 0.35))) * 380);
      if (left) for (const [x, y] of [[0, 0], [MID.x + lean - 2, 0], [MID.x - lean - 2, H], [0, H]] as const) g.lineTo(x - gap, y);
      else for (const [x, y] of [[W, 0], [MID.x + lean + 2, 0], [MID.x - lean + 2, H], [W, H]] as const) g.lineTo(x + gap, y);
      g.clip();
      g.translate((left ? -150 : 150) + (left ? -gap : gap), 0);
      show(g, take, 2, { x: play.boss.x - play.cameraX, y: play.boss.y - play.cameraY - 10 });
      g.restore();
    }
    this.#slogan(g, "TWO BOSSES", b, f, "gold");
  }

  #one(g: CanvasRenderingContext2D, b: number, f: number): void {
    clear(g, [255, 201, 46]);
    rays(g, MID.x, MID.y, 16, b * 0.3, [255, 226, 130]);
    dots(g, [240, 140, 30], (x, y) => Math.hypot(x - MID.x, y - MID.y) / 420 - 0.35, 14);
    const settle = Math.exp(-b * 3) * Math.cos(b * 12);
    this.#hemo.draw(g, MID.x, 146, { scale: 5, radius: 24, tall: 1 - 0.35 * settle, wide: 1 + 0.35 * settle, face: b > 1.1 && b < 1.3 ? Face.blink : b < 1.1 ? Face.looking : Face.happy, clock: b * BEAT });
    this.#slogan(g, "ONE DROP", b, f, "blood", 300);
  }

  #slogan(g: CanvasRenderingContext2D, text: string, b: number, f: number, paint: PaintName, y: number = MID.y): void {
    drawWord(g, text, MID.x, y, { size: 8, paint, zoom: f < 7 ? 1 + 2.4 * (1 - easeOut(f / 7)) : 1 + 0.06 * Math.exp(-(b % 1) * 6), turn: -0.03 });
    if (f < 2) impact(g, BONE, BLACK, 0.45);
    if (f < 12) jolt(g, 9 * (1 - f / 12), f);
  }

  async #rapid(g: CanvasRenderingContext2D, cut: Cut, index: number, b: number, f: number): Promise<void> {
    show(g, await this.#take(cut, b));
    if (f < 2) impact(g, index % 2 ? BLACK : [224, 24, 48], BONE, 0.6);
    else if (f < 9) {
      rush(g, MID.x, MID.y, f, 165 + f * 12, index % 2 ? BONE : BLACK, 48);
      split(g, 5 - Math.round(f / 2));
    }
    if (f < 6) jolt(g, 7 * (1 - f / 6), f);
  }

  /** The whole body folded into mirrors, then down the drain. */
  #spin(g: CanvasRenderingContext2D, b: number, f: number): void {
    const beat = b % 1;
    const gone = easeIn(along(b, 2.4, 5.2));
    if (gone >= 1) {
      clear(g, BLACK);
      const fall = along(b, 5.4, 6);
      this.#hemo.draw(g, MID.x, MID.y + fall * fall * 260, { radius: 9 + 3 * fall, tail: 0.3 + fall, face: Face.shocked, clock: b });
      return;
    }
    const world = WORLDS[Math.floor(b) % WORLDS.length] ?? "marrow";
    const lining = this.#sprites.picture(world, "bone");
    for (let x = -Math.round((b * 60) % 256); x < W; x += 256) for (let y = -Math.round((b * 40) % 256); y < H; y += 256) g.drawImage(lining, x, y);
    for (let i = 0; i < 26; i++) {
      const { sheet, frames } = CHASERS[i % CHASERS.length] ?? CHASERS[0]!;
      const turn = i * 2.4 + b * 0.5;
      const far = 40 + i * 12;
      g.save();
      g.translate(Math.round(MID.x + Math.cos(turn) * far), Math.round(MID.y + Math.sin(turn) * far));
      if (sheet !== "clot") g.scale(2, 2);
      this.#sprites.turned(g, sheet, Math.floor(b * 5 + i) % frames, 0, 0, b * 1.5 + i);
      g.restore();
    }
    mirrors(g, 6 + 2 * Math.floor(b), b * 0.5, 0.8 + 0.25 * Math.exp(-beat * 4), b * 0.35);
    if (beat < 0.12 && b < 3.5) impact(g, CRIMSON, BONE, 0.55);
    if (gone < 0.35) this.#hemo.draw(g, MID.x, MID.y, { scale: 3, radius: 24, face: Face.thrilled, look: LOOKS[Math.floor(b * 2) % LOOKS.length]?.look, wobble: 0.08, turn: b * 2, clock: b });
    if (gone > 0) drain(g, gone, BLACK);
    if (beat < 0.3) split(g, 5);
    if (f < 3) flash(g, BONE, 0.7);
  }

  // The end.

  #ending(g: CanvasRenderingContext2D, b: number, f: number): void {
    const thump = [0, 6, 8].reduce((sum, at) => sum + (b >= at ? Math.exp(-(b - at) * 3.2) : 0), 0);
    if (b >= 10.6) {
      clear(g, BLACK);
      return;
    }
    shade(g, [BLACK, WINE, CRIMSON], (x, y) => (0.2 + thump * 0.4) * Math.exp(-(((x - 320) / 300) ** 2) - ((y - 170) / 150) ** 2));
    for (let i = 0; i < 90; i++) {
      const turn = chance(i) * Math.PI * 2;
      const far = (70 + chance(i + 9) * 330) * easeOut(along(f, 0, 16));
      const size = 1 + chance(i + 4) ** 3 * 15;
      const x = MID.x + Math.cos(turn) * far * 1.15;
      const y = 140 + Math.sin(turn) * far * 0.66;
      const colour: Rgb = i % 3 ? [120, 10, 34] : [176, 16, 42];
      blob(g, x, y, size, colour);
      // Each splash trails away from the middle, and the heavy ones run down.
      for (let k = 1; k < 5; k++) blob(g, x + Math.cos(turn) * k * size * 1.1, y + Math.sin(turn) * k * size * 0.7, size * (0.7 - k * 0.15), colour);
      if (size > 5) for (let run = along(b, 0.5, 9) * chance(i + 30) * 70; run > 0; run -= 2) blob(g, x, y + run, size * 0.3, colour);
    }
    const slam = f < 9 ? 1 + 4 * (1 - easeOut(f / 9)) : 1 + 0.04 * thump;
    this.#writeLogo(g, MID.x, 126, 2 * slam);
    if (b >= 2) {
      const line = "A PLATFORMER WRITTEN IN BLOOD.";
      caption(g, line.slice(0, Math.floor((b - 2) * 16) + 1).padEnd(line.length), MID.x, 256, 3);
    }
    const drop = along(b, 1, 1.5);
    if (drop > 0) {
      const land = b > 1.5 ? Math.exp(-(b - 1.5) * 3) * Math.cos((b - 1.5) * 9) : 0;
      const asleep = b > 9.6;
      const face = asleep || (b > 4 && b < 4.2) || (b > 7 && b < 7.2) ? Face.blink : b < 5 ? Face.happy : Face.looking;
      this.#hemo.draw(g, MID.x, 318 - (1 - drop * drop) * 380 + land * 9, { radius: 22, tall: 1 - 0.35 * land, wide: 1 + 0.35 * land, tail: b < 1.5 ? 0.6 : 0, face, wobble: 0.02 + 0.03 * thump, clock: b * BEAT });
    }
    if (f < 3) impact(g, CRIMSON, BONE, 0.35);
    if (f < 18) jolt(g, 9 * (1 - f / 18), f);
  }
}

/** A tick for every other letter as a line is typed. */
function typing(from: number, text: string): Sound[] {
  return [...text].flatMap((char, i) => (char !== " " && i % 2 === 0 ? [[from + i / 14, "tick", 0.7] as const] : []));
}
