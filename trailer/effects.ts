import { VIEW } from "./view.ts";

export type Rgb = readonly [number, number, number];
const { width: W, height: H } = VIEW;
const TURN = Math.PI * 2;

export const BLACK: Rgb = [10, 6, 10];
export const WINE: Rgb = [58, 7, 24];
export const CRIMSON: Rgb = [200, 16, 46];
export const HOT: Rgb = [255, 45, 63];
export const BONE: Rgb = [255, 240, 207];
export const css = ([r, g, b]: Rgb) => `rgb(${r} ${g} ${b})`;

/** A steady number from 0 to 1 for a seed, so every render is the same. */
export function chance(seed: number): number {
  let mixed = Math.imul((seed * 1000) | 0, 0x9e3779b1);
  mixed = Math.imul(mixed ^ (mixed >>> 15), 0x85ebca6b);
  mixed = Math.imul(mixed ^ (mixed >>> 13), 0xc2b2ae35);
  return ((mixed ^ (mixed >>> 16)) >>> 0) / 2 ** 32;
}

/** From 0 to 1 over a stretch of time, and still outside it. */
export function along(t: number, from: number, to: number): number {
  return Math.max(0, Math.min(1, (t - from) / (to - from)));
}
export const easeOut = (p: number) => 1 - (1 - p) ** 3;
export const easeIn = (p: number) => p ** 3;
/** Overshoots its target, then settles. */
export const spring = (p: number) => (p >= 1 ? 1 : 1 - Math.exp(-6 * p) * Math.cos(p * 13));

/** An 8 by 8 ordered dither, from 0 to 1. */
const BAYER = Float32Array.from({ length: 64 }, (_, i) => {
  const x = i % 8;
  const y = i >> 3;
  let value = 0;
  for (let bit = 0; bit < 3; bit++) value |= ((((x ^ y) >> bit) & 1) << (5 - bit * 2)) | (((y >> bit) & 1) << (4 - bit * 2));
  return (value + 0.5) / 64;
});
const grain = (x: number, y: number) => BAYER[(y & 7) * 8 + (x & 7)] ?? 0;

/** Changes every pixel of the picture in place. */
function eachPixel(g: CanvasRenderingContext2D, change: (data: Uint8ClampedArray, at: number, x: number, y: number) => void): void {
  const image = g.getImageData(0, 0, W, H);
  for (let y = 0, at = 0; y < H; y++) for (let x = 0; x < W; x++, at += 4) change(image.data, at, x, y);
  g.putImageData(image, 0, 0);
}
const light = (data: Uint8ClampedArray, at: number) => ((data[at] ?? 0) * 0.3 + (data[at + 1] ?? 0) * 0.59 + (data[at + 2] ?? 0) * 0.11) / 255;

/** Redraws the picture in a few inks, with hard dots between them. */
export function inks(g: CanvasRenderingContext2D, ramp: readonly Rgb[], gain = 1, lift = 0): void {
  eachPixel(g, (data, at, x, y) => {
    const level = Math.max(0, Math.min(0.999, light(data, at) * gain + lift)) * (ramp.length - 1);
    const low = Math.floor(level);
    data.set(ramp[level - low > grain(x, y) ? low + 1 : low] ?? BLACK, at);
  });
}

/** Puts out every light but the blood, and what is nearly white. */
export function onlyBlood(g: CanvasRenderingContext2D, ramp: readonly Rgb[], gain: number): void {
  eachPixel(g, (data, at, x, y) => {
    const red = Math.max(0, (data[at] ?? 0) - (data[at + 2] ?? 0) * 0.95) / 255;
    const level = light(data, at) > 0.78 ? 0.999 : Math.min(0.72, red * gain);
    const scaled = level * (ramp.length - 1);
    const low = Math.floor(scaled);
    data.set(ramp[scaled - low > grain(x, y) ? low + 1 : low] ?? BLACK, at);
  });
}

/** Paints a shade from 0 to 1 at every pixel in a few inks. */
export function shade(g: CanvasRenderingContext2D, ramp: readonly Rgb[], level: (x: number, y: number) => number): void {
  eachPixel(g, (data, at, x, y) => {
    const value = Math.max(0, Math.min(0.999, level(x, y))) * (ramp.length - 1);
    const low = Math.floor(value);
    data.set(ramp[value - low > grain(x, y) ? low + 1 : low] ?? BLACK, at);
    data[at + 3] = 255;
  });
}

/** One frame of a blow: everything is either dark or light. */
export function impact(g: CanvasRenderingContext2D, dark: Rgb, bright: Rgb, middle = 0.5): void {
  eachPixel(g, (data, at) => data.set(light(data, at) > middle ? bright : dark, at));
}

/** Pulls the red and the blue of the picture apart. */
export function split(g: CanvasRenderingContext2D, by: number): void {
  if (by === 0) return;
  const before = g.getImageData(0, 0, W, H).data;
  eachPixel(g, (data, at, x) => {
    data[at] = before[at + (Math.max(0, Math.min(W - 1, x + by)) - x) * 4] ?? 0;
    data[at + 2] = before[at + (Math.max(0, Math.min(W - 1, x - by)) - x) * 4 + 2] ?? 0;
  });
}

/** Wedges of light turning around a point. */
export function rays(g: CanvasRenderingContext2D, x: number, y: number, count: number, turn: number, colour: Rgb): void {
  g.fillStyle = css(colour);
  for (let i = 0; i < count; i++) {
    const from = turn + (i / count) * TURN;
    const to = from + TURN / count / 2;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(from) * 900, y + Math.sin(from) * 900);
    g.lineTo(x + Math.cos(to) * 900, y + Math.sin(to) * 900);
    g.fill();
  }
}

/** Ink lines that rush toward a point, as in a comic. */
export function rush(g: CanvasRenderingContext2D, x: number, y: number, frame: number, clear: number, colour: Rgb, count = 56): void {
  g.fillStyle = css(colour);
  for (let i = 0; i < count; i++) {
    const seed = i + Math.floor(frame / 2) * 97;
    const turn = ((i + chance(seed)) / count) * TURN;
    const start = clear * (0.85 + chance(seed + 5) * 0.9);
    const half = 0.004 + chance(seed + 9) * 0.017;
    g.beginPath();
    g.moveTo(x + Math.cos(turn) * start, y + Math.sin(turn) * start);
    g.lineTo(x + Math.cos(turn - half) * 900, y + Math.sin(turn - half) * 900);
    g.lineTo(x + Math.cos(turn + half) * 900, y + Math.sin(turn + half) * 900);
    g.fill();
  }
}

/** A round drop of paint. */
export function blob(g: CanvasRenderingContext2D, x: number, y: number, radius: number, colour: Rgb): void {
  g.fillStyle = css(colour);
  const size = Math.max(1, Math.round(radius));
  for (let dy = -size; dy <= size; dy++) {
    const half = Math.round(Math.sqrt(size * size + size * 0.6 - dy * dy));
    if (half > 0 || dy === 0) g.fillRect(Math.round(x) - half, Math.round(y) + dy, half * 2 + 1, 1);
  }
}

/** Printed dots that grow across the picture. */
export function dots(g: CanvasRenderingContext2D, colour: Rgb, size: (x: number, y: number) => number, gap = 12): void {
  g.fillStyle = css(colour);
  for (let row = 0; row * gap * 0.5 <= H + gap; row++) {
    for (let x = row % 2 ? gap / 2 : 0; x <= W + gap; x += gap) {
      const y = row * gap * 0.5;
      const radius = Math.round(size(x, y) * gap * 0.55);
      if (radius < 1) continue;
      for (let dy = -radius; dy <= radius; dy++) {
        const half = Math.round(Math.sqrt(radius * radius - dy * dy));
        g.fillRect(x - half, y + dy, half * 2 + 1, 1);
      }
    }
  }
}

/** Blood runs down over the picture until `p` reaches 1. */
export function drips(g: CanvasRenderingContext2D, p: number): void {
  if (p <= 0) return;
  for (let x = -6, i = 0; x < W; i++) {
    const wide = 14 + Math.floor(chance(i * 3 + 1) * 30);
    const slow = 0.5 + 0.5 * Math.sin(i * 0.9) * chance(i + 70);
    const long = Math.round((p * 1.75 - slow * 0.55) * (H + 30));
    const round = wide / 2;
    for (let pass = 0; long > 0 && pass < 3; pass++) {
      // The dark edge first, then the body, then the shadow side.
      const inset = pass === 0 ? -2 : 0;
      g.fillStyle = pass === 0 ? "rgb(74 12 38)" : pass === 1 ? "rgb(224 24 48)" : "rgb(150 12 40)";
      const left = pass === 2 ? x + Math.round(wide * 0.72) : x + inset;
      const right = x + wide - inset;
      for (let dy = 0; dy < round - inset; dy++) {
        const cut = Math.round(round - inset - Math.sqrt(Math.max(0, (round - inset) ** 2 - dy * dy)));
        const from = Math.max(left, x + inset + cut);
        if (right - cut > from) g.fillRect(from, long + dy, right - cut - from, 1);
      }
      g.fillRect(left, 0, right - left, long);
    }
    if (long > 34) {
      g.fillStyle = "rgb(255 150 150)";
      g.fillRect(x + 4, long - 30, 3, 20);
      g.fillRect(x + 4, long - 6, 3, 4);
    }
    x += wide;
  }
}

/** A square picture that can be sampled past its edges. */
export class Texture {
  #data: Uint8ClampedArray;
  #size: number;
  constructor(image: CanvasImageSource, size = 256) {
    const canvas = new OffscreenCanvas(size, size);
    const g = canvas.getContext("2d");
    if (!g) throw new Error("This browser cannot draw");
    g.drawImage(image, 0, 0, size, size);
    this.#data = g.getImageData(0, 0, size, size).data;
    this.#size = size;
  }
  /** Copies one texel, or `dark` where the dither says so. */
  copy(to: Uint8ClampedArray, at: number, u: number, v: number, lit: boolean, dark: Rgb): void {
    if (!lit) {
      to.set(dark, at);
      return;
    }
    const mask = this.#size - 1;
    const from = ((Math.floor(v) & mask) * this.#size + (Math.floor(u) & mask)) * 4;
    to[at] = this.#data[from] ?? 0;
    to[at + 1] = this.#data[from + 1] ?? 0;
    to[at + 2] = this.#data[from + 2] ?? 0;
  }
}

/** A flight down the inside of a vessel, lined with a stage's own ground. */
export function tunnel(g: CanvasRenderingContext2D, lining: Texture, depth: number, turn: number, x0: number, y0: number, dark: Rgb): void {
  eachPixel(g, (data, at, x, y) => {
    const dx = x - x0;
    const dy = (y - y0) * 1.15;
    const far = Math.hypot(dx, dy) + 0.01;
    const bump = 1 + 0.05 * Math.sin(Math.atan2(dy, dx) * 5 + depth * 0.02);
    const v = (9000 * bump) / far + depth;
    const u = ((Math.atan2(dy, dx) + turn + 40 / far) / TURN) * 768;
    lining.copy(data, at, u, v, far / 150 - 0.12 > grain(x, y), dark);
    data[at + 3] = 255;
  });
}

/** A floor that runs to the horizon. Only the part below `horizon` is painted. */
export function ground(g: CanvasRenderingContext2D, floor: Texture, horizon: number, ahead: number, side: number, dark: Rgb, tilt = 0): void {
  eachPixel(g, (data, at, x, y) => {
    const below = y - horizon - (x - W / 2) * tilt;
    if (below < 1) return;
    const far = 14000 / below;
    floor.copy(data, at, ((x - W / 2) * far) / 220 + side, far + ahead, below / 46 > grain(x, y), dark);
    data[at + 3] = 255;
  });
}

/** Folds the picture into a turning ring of mirrors. */
export function mirrors(g: CanvasRenderingContext2D, folds: number, turn: number, zoom: number, slide: number): void {
  const before = g.getImageData(0, 0, W, H).data;
  const wedge = TURN / folds;
  eachPixel(g, (data, at, x, y) => {
    const dx = x - W / 2;
    const dy = y - H / 2;
    const far = Math.hypot(dx, dy) * zoom;
    let angle = (((Math.atan2(dy, dx) + turn) % wedge) + wedge) % wedge;
    if (angle > wedge / 2) angle = wedge - angle;
    const u = Math.abs(((Math.round(W / 2 + Math.cos(angle + slide) * far) % (W * 2)) + W * 2) % (W * 2) - W);
    const v = Math.abs(((Math.round(H / 2 + Math.sin(angle + slide) * far) % (H * 2)) + H * 2) % (H * 2) - H);
    const from = (Math.min(H - 1, v) * W + Math.min(W - 1, u)) * 4;
    data[at] = before[from] ?? 0;
    data[at + 1] = before[from + 1] ?? 0;
    data[at + 2] = before[from + 2] ?? 0;
  });
}

/** Everything winds down a drain at the middle. At 1 only the drain is left. */
export function drain(g: CanvasRenderingContext2D, amount: number, dark: Rgb): void {
  const before = g.getImageData(0, 0, W, H).data;
  const reach = 420 * (1 - amount) + 1;
  eachPixel(g, (data, at, x, y) => {
    const dx = x - W / 2;
    const dy = y - H / 2;
    const far = Math.hypot(dx, dy);
    const source = (far / reach) ** (1 - amount * 0.45) * 420;
    const angle = Math.atan2(dy, dx) + amount * 5 * Math.log(1 + reach / (far + 4));
    const u = Math.round(W / 2 + Math.cos(angle) * source);
    const v = Math.round(H / 2 + Math.sin(angle) * source);
    if (u < 0 || v < 0 || u >= W || v >= H || far > reach) {
      data.set(dark, at);
      return;
    }
    const from = (v * W + u) * 4;
    data[at] = before[from] ?? 0;
    data[at + 1] = before[from + 1] ?? 0;
    data[at + 2] = before[from + 2] ?? 0;
  });
}
