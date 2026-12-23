import { drawText, textWidth } from "../web/src/font.ts";

type Rgb = readonly [number, number, number];
/** The tones of a letter, from its lit top to the block it is cut from. */
type Paint = { shine: Rgb; light: Rgb; body: Rgb; deep: Rgb; block: Rgb; edge: Rgb };

export const PAINTS = {
  blood: { shine: [255, 236, 228], light: [255, 84, 92], body: [224, 24, 48], deep: [150, 12, 40], block: [74, 8, 34], edge: [30, 4, 18] },
  bone: { shine: [255, 255, 255], light: [255, 250, 232], body: [255, 240, 207], deep: [232, 190, 140], block: [150, 40, 60], edge: [40, 6, 26] },
  gold: { shine: [255, 255, 240], light: [255, 238, 150], body: [255, 201, 46], deep: [232, 132, 18], block: [130, 44, 14], edge: [46, 8, 20] },
} as const satisfies Record<string, Paint>;
export type PaintName = keyof typeof PAINTS;

type Mask = { width: number; height: number; on: Uint8Array };

/** Doubles a mask and rounds its steps, so small letters grow smooth instead of blocky. */
function double({ width, height, on }: Mask): Mask {
  const at = (x: number, y: number) => (x < 0 || y < 0 || x >= width || y >= height ? 0 : on[y * width + x] ?? 0);
  const out = new Uint8Array(width * height * 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const here = at(x, y);
      const [up, right, left, down] = [at(x, y - 1), at(x + 1, y), at(x - 1, y), at(x, y + 1)];
      const row = y * 2 * width * 2 + x * 2;
      out[row] = left === up && left !== down && up !== right ? up : here;
      out[row + 1] = up === right && up !== left && right !== down ? right : here;
      out[row + width * 2] = down === left && down !== right && left !== up ? left : here;
      out[row + width * 2 + 1] = right === down && right !== up && down !== left ? right : here;
    }
  }
  return { width: width * 2, height: height * 2, on: out };
}

/** Room around the letters for their outline, block and drips. */
const MARGIN = 24;

function maskOf(text: string, size: number, drips: boolean): Mask {
  const small = new OffscreenCanvas(textWidth(text) + 2, 9);
  const g = small.getContext("2d");
  if (!g) throw new Error("This browser cannot draw");
  drawText(g as unknown as CanvasRenderingContext2D, text, 1, 1, 1, "#fff", false);
  const pixels = g.getImageData(0, 0, small.width, small.height).data;
  let mask: Mask = { width: small.width, height: small.height, on: Uint8Array.from({ length: small.width * small.height }, (_, i) => ((pixels[i * 4 + 3] ?? 0) > 0 ? 1 : 0)) };
  for (let grown = 1; grown < size; grown *= 2) mask = double(mask);
  const width = mask.width + MARGIN * 2;
  const height = mask.height + MARGIN * 2;
  const on = new Uint8Array(width * height);
  // The game's letters are one dot thick, which is too thin at this size.
  const bold = size >= 4 ? Math.round(size / 4) : 0;
  const thin = mask.on;
  if (bold > 0) mask = { ...mask, on: Uint8Array.from(thin, (_, i) => {
    const x = i % mask.width;
    const y = Math.floor(i / mask.width);
    for (let dy = -bold; dy <= bold; dy++) for (let dx = -bold; dx <= bold; dx++) {
      if (Math.abs(dx) + Math.abs(dy) <= bold * 1.5 && x + dx >= 0 && x + dx < mask.width && y + dy >= 0 && y + dy < mask.height && thin[(y + dy) * mask.width + x + dx] === 1) return 1;
    }
    return 0;
  }) };
  for (let y = 0; y < mask.height; y++) on.set(mask.on.subarray(y * mask.width, (y + 1) * mask.width), (y + MARGIN) * width + MARGIN);
  // Smoothing rounds a D until it reads as an O, so its flat side is squared off again.
  [...text.toUpperCase()].forEach((char, i) => {
    if (char !== "D") return;
    const left = MARGIN + (1 + i * 6) * size - bold;
    for (const top of [MARGIN + size - bold, MARGIN + 7 * size - bold]) {
      for (let y = top; y < top + size + bold * 2; y++) on.fill(1, y * width + left, y * width + left + size + bold * 2);
    }
  });
  if (drips) {
    // Blood gathers under some of the strokes and hangs there.
    const wide = Math.max(2, size >> 1);
    for (let x = MARGIN, i = 0; x < width - MARGIN; x += wide + 1, i++) {
      if ((i * 7919) % 11 > 2) continue;
      let y = height - 1;
      while (y > 0 && on[y * width + x + (wide >> 1)] === 0) y--;
      if (y < MARGIN + mask.height * 0.6) continue;
      const long = 3 + ((i * 31) % Math.min(MARGIN - 8, size * 1.6));
      for (let dy = 0; dy < long; dy++) for (let dx = 0; dx < wide; dx++) if (dy < long - 1 || (dx > 0 && dx < wide - 1)) on[(y + dy) * width + x + dx] = 1;
    }
  }
  return { width, height, on };
}

export type Word = { canvas: OffscreenCanvas; width: number; height: number };
const made = new Map<string, Word>();

/** Letters `size` pixels to the dot (4, 8 or 16), shaded like the blood they are made of. */
export function word(text: string, size: 2 | 4 | 8 | 16, paint: PaintName = "blood"): Word {
  const key = `${text}/${size}/${paint}`;
  const ready = made.get(key);
  if (ready) return ready;
  const { width, height, on } = maskOf(text, size, paint === "blood" && size > 4);
  const tone = PAINTS[paint];
  const canvas = new OffscreenCanvas(width, height);
  const g = canvas.getContext("2d");
  if (!g) throw new Error("This browser cannot draw");
  const image = g.createImageData(width, height);
  const filled = (x: number, y: number) => x >= 0 && y >= 0 && x < width && y < height && on[y * width + x] === 1;
  const put = (x: number, y: number, colour: Rgb) => {
    if (x >= 0 && y >= 0 && x < width && y < height) image.data.set([...colour, 255], (y * width + x) * 4);
  };
  const depth = Math.max(2, size >> 1);
  const line = size >= 8 ? 2 : 1;
  const each = (paintAt: (x: number, y: number) => void) => {
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) if (filled(x, y)) paintAt(x, y);
  };
  each((x, y) => {
    for (let dy = -line; dy <= line + depth; dy++) for (let dx = -line; dx <= line; dx++) put(x + dx, y + dy, tone.edge);
  });
  each((x, y) => {
    for (let dy = 1; dy <= depth; dy++) put(x, y + dy, tone.block);
  });
  const lit = Math.max(1, size >> 2);
  each((x, y) => {
    const down = (y - MARGIN) / (height - MARGIN * 2);
    let colour: Rgb = down > 0.62 ? tone.deep : tone.body;
    if (!filled(x, y - lit) || !filled(x - lit, y)) colour = tone.light;
    if (size >= 8 && filled(x, y - lit) && !filled(x, y - lit * 2) && filled(x - lit, y) && !filled(x - lit * 4, y)) colour = tone.shine;
    if (!filled(x, y + lit) || !filled(x + lit, y)) colour = tone.deep;
    put(x, y, colour);
  });
  g.putImageData(image, 0, 0);
  const done = { canvas, width, height };
  made.set(key, done);
  return done;
}

type Place = { size?: 2 | 4 | 8 | 16; paint?: PaintName; zoom?: number; turn?: number };

/** Draws a word with its middle at a point. */
export function drawWord(g: CanvasRenderingContext2D, text: string, x: number, y: number, { size = 8, paint = "blood", zoom = 1, turn = 0 }: Place = {}): void {
  const { canvas, width, height } = word(text, size, paint);
  g.save();
  g.translate(Math.round(x), Math.round(y));
  if (turn !== 0) g.rotate(turn);
  g.scale(zoom, zoom);
  g.drawImage(canvas, -Math.round(width / 2), -Math.round(height / 2));
  g.restore();
}

/** A small caption with its middle at `x`. */
export function caption(g: CanvasRenderingContext2D, text: string, x: number, y: number, scale = 2, fill = "#fff0cf"): void {
  drawText(g, text, Math.round(x - textWidth(text, scale) / 2), Math.round(y), scale, fill);
}
