/** A 5x7 pixel font. Each number is one row, with the leftmost pixel in the highest of five bits. */
const GLYPHS: Record<string, readonly number[]> = {
  A: [14, 17, 17, 31, 17, 17, 17], B: [30, 17, 17, 30, 17, 17, 30], C: [14, 17, 16, 16, 16, 17, 14], D: [30, 17, 17, 17, 17, 17, 30],
  E: [31, 16, 16, 30, 16, 16, 31], F: [31, 16, 16, 30, 16, 16, 16], G: [14, 17, 16, 23, 17, 17, 14], H: [17, 17, 17, 31, 17, 17, 17],
  I: [14, 4, 4, 4, 4, 4, 14], J: [7, 2, 2, 2, 2, 18, 12], K: [17, 18, 20, 24, 20, 18, 17], L: [16, 16, 16, 16, 16, 16, 31],
  M: [17, 27, 21, 21, 17, 17, 17], N: [17, 25, 21, 19, 17, 17, 17], O: [14, 17, 17, 17, 17, 17, 14], P: [30, 17, 17, 30, 16, 16, 16],
  Q: [14, 17, 17, 17, 21, 18, 13], R: [30, 17, 17, 30, 20, 18, 17], S: [15, 16, 16, 14, 1, 1, 30], T: [31, 4, 4, 4, 4, 4, 4],
  U: [17, 17, 17, 17, 17, 17, 14], V: [17, 17, 17, 17, 17, 10, 4], W: [17, 17, 17, 21, 21, 27, 17], X: [17, 17, 10, 4, 10, 17, 17],
  Y: [17, 17, 10, 4, 4, 4, 4], Z: [31, 1, 2, 4, 8, 16, 31],
  0: [14, 17, 19, 21, 25, 17, 14], 1: [4, 12, 4, 4, 4, 4, 14], 2: [14, 17, 1, 6, 8, 16, 31], 3: [30, 1, 1, 14, 1, 1, 30],
  4: [2, 6, 10, 18, 31, 2, 2], 5: [31, 16, 30, 1, 1, 17, 14], 6: [6, 8, 16, 30, 17, 17, 14], 7: [31, 1, 2, 4, 8, 8, 8],
  8: [14, 17, 17, 14, 17, 17, 14], 9: [14, 17, 17, 15, 1, 2, 12],
  "/": [1, 1, 2, 4, 8, 16, 16], "!": [4, 4, 4, 4, 4, 0, 4], "?": [14, 17, 1, 6, 4, 0, 4], ".": [0, 0, 0, 0, 0, 0, 4],
  ",": [0, 0, 0, 0, 0, 4, 8], "'": [4, 4, 0, 0, 0, 0, 0], ":": [0, 4, 0, 0, 0, 4, 0], "-": [0, 0, 0, 14, 0, 0, 0], "+": [0, 4, 4, 31, 4, 4, 0],
  "%": [25, 26, 2, 4, 8, 11, 19],
  // Arrows for the control signs.
  "<": [0, 4, 8, 31, 8, 4, 0], ">": [0, 4, 2, 31, 2, 4, 0], "^": [0, 4, 14, 21, 4, 4, 0], "|": [0, 4, 4, 21, 14, 4, 0],
};
const ADVANCE = 6;

export const INK = "#3d1230";
export const CREAM = "#fff0cf";

export function textWidth(text: string, scale = 1): number {
  return (text.length * ADVANCE - 1) * scale;
}

/** Draws capitals, with a one-pixel outline that lets them read on any background unless `outlined` is false. */
export function drawText(g: CanvasRenderingContext2D, text: string, x: number, y: number, scale = 1, fill = CREAM, outlined = true): void {
  const pixels: [number, number][] = [];
  [...text.toUpperCase()].forEach((char, i) => {
    GLYPHS[char]?.forEach((row, dy) => {
      for (let dx = 0; dx < 5; dx++) if ((row >> (4 - dx)) & 1) pixels.push([x + (i * ADVANCE + dx) * scale, y + dy * scale]);
    });
  });
  g.fillStyle = INK;
  if (outlined) for (const [px, py] of pixels) g.fillRect(px - scale, py - scale, scale * 3, scale * 3);
  g.fillStyle = fill;
  for (const [px, py] of pixels) g.fillRect(px, py, scale, scale);
}

export function drawCentred(g: CanvasRenderingContext2D, text: string, y: number, scale = 1, fill = CREAM): void {
  drawText(g, text, Math.round((g.canvas.width - textWidth(text, scale)) / 2), y, scale, fill);
}
