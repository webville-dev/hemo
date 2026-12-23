import { INK } from "./font.ts";
import type { GameMap } from "./game.ts";
import type { Sprites, ThemeName } from "./sprites.ts";

export const TILE = 32;
const PATTERN = 256;
/** How far a low ceiling hangs into its tile, as in `game/level.blood`. */
const LOW = 18;

/** A steady pick from `count` for a tile, so the ground varies without flickering. */
export function pick(col: number, row: number, count: number): number {
  return Math.abs((col * 73856093) ^ (row * 19349663)) % count;
}

type Open = { top: boolean; bottom: boolean; left: boolean; right: boolean };

function terrainFrame(open: Open, col: number, row: number): number {
  if (open.top) return open.left ? 0 : open.right ? 3 : 1 + pick(col, row, 2);
  if (open.bottom) return open.left ? 9 : open.right ? 11 : 10;
  if (open.left) return 4;
  return open.right ? 7 : [5, 6, 8][pick(col, row, 3)] ?? 5;
}

/** Clears the ground that shows outside a tile's painted edge, on the sides that face open air. */
function trim(ground: ImageData, edge: ImageData, open: Open): void {
  const side = (at: (line: number, depth: number) => number) => {
    for (let line = 0; line < TILE; line++) {
      let depth = 0;
      while (depth < TILE && edge.data[at(line, depth) * 4 + 3] === 0) depth++;
      if (depth === TILE) continue;
      for (let i = 0; i < depth; i++) ground.data[at(line, i) * 4 + 3] = 0;
    }
  };
  if (open.top) side((line, depth) => depth * TILE + line);
  if (open.bottom) side((line, depth) => (TILE - 1 - depth) * TILE + line);
  if (open.left) side((line, depth) => line * TILE + depth);
  if (open.right) side((line, depth) => line * TILE + TILE - 1 - depth);
}

/** Paints one tile of solid ground onto `scratch`: the large pattern, cut to shape, with the edge over it. */
function paintEdges(scratch: CanvasRenderingContext2D, sprites: Sprites, theme: ThemeName, open: Open, col: number, row: number): void {
  const frame = terrainFrame(open, col, row);
  scratch.clearRect(0, 0, TILE, TILE);
  sprites.piece(scratch, theme, "terrain", frame, 0, 0);
  const edge = scratch.getImageData(0, 0, TILE, TILE);
  scratch.drawImage(sprites.picture(theme, "bone"), -((col * TILE) % PATTERN), -((row * TILE) % PATTERN));
  const ground = scratch.getImageData(0, 0, TILE, TILE);
  trim(ground, edge, open);
  scratch.putImageData(ground, 0, 0);
  sprites.piece(scratch, theme, "terrain", frame, 0, 0);
}

/**
 * Paints one tile of solid ground onto `tile`. The edge pictures only have one open side of each pair, so ground that
 * is one tile thick is put together from two halves.
 */
function paintTile(tile: CanvasRenderingContext2D, scratch: CanvasRenderingContext2D, sprites: Sprites, theme: ThemeName, open: Open, col: number, row: number): void {
  const half = TILE / 2;
  tile.clearRect(0, 0, TILE, TILE);
  const downs = open.top && open.bottom ? [{ y: 0, tall: half, bottom: false }, { y: half, tall: half, top: false }] : [{ y: 0, tall: TILE }];
  const acrosses = open.left && open.right ? [{ x: 0, wide: half, right: false }, { x: half, wide: half, left: false }] : [{ x: 0, wide: TILE }];
  for (const { y, tall, ...upDown } of downs) {
    for (const { x, wide, ...leftRight } of acrosses) {
      paintEdges(scratch, sprites, theme, { ...open, ...upDown, ...leftRight }, col, row);
      tile.drawImage(scratch.canvas, x, y, wide, tall, x, y, wide, tall);
    }
  }
}

/** Lets the ground before a change of theme reach into the first tile after it, with a wavy border. */
function drawBorder(g: CanvasRenderingContext2D, tile: CanvasRenderingContext2D, x: number, y: number): void {
  tile.save();
  tile.globalCompositeOperation = "source-atop";
  tile.fillStyle = INK;
  for (let line = 0; line < TILE; line++) {
    const wide = Math.round(14 + 6 * Math.sin((y + line) * 0.09) + 3 * Math.sin((y + line) * 0.31));
    tile.fillRect(wide, line, 2, 1);
    g.drawImage(tile.canvas, 0, line, wide + 2, 1, x, y + line, wide + 2, 1);
  }
  tile.restore();
}

function smallCanvas(): CanvasRenderingContext2D {
  const canvas = document.createElement("canvas");
  canvas.width = TILE;
  canvas.height = TILE;
  const g = canvas.getContext("2d", { willReadFrequently: true });
  if (!g) throw new Error("This browser cannot draw the game");
  return g;
}

/** Draws everything on the map that never moves onto one canvas. */
export function drawGround(map: GameMap, sprites: Sprites, themeOf: (col: number) => ThemeName): HTMLCanvasElement {
  const canvas = document.createElement("canvas");
  canvas.width = map.width * TILE;
  canvas.height = map.height * TILE;
  const g = canvas.getContext("2d");
  const tile = smallCanvas();
  const scratch = smallCanvas();
  if (!g) throw new Error("This browser cannot draw the game");
  const solid = (col: number, row: number) => "#T".includes(map.letter(col, row));
  for (let row = 0; row < map.height; row++) {
    for (let col = 0; col < map.width; col++) {
      const letter = map.letter(col, row);
      const theme = themeOf(col);
      if (letter === "#") {
        const open = { top: !solid(col, row - 1), bottom: map.letter(col, row + 1) !== "#" && map.letter(col, row + 1) !== "T", left: map.letter(col - 1, row) !== "#", right: map.letter(col + 1, row) !== "#" };
        paintTile(tile, scratch, sprites, theme, open, col, row);
        g.drawImage(tile.canvas, col * TILE, row * TILE);
        const before = themeOf(Math.max(0, col - 1));
        if (before !== theme && !open.left) {
          paintTile(tile, scratch, sprites, before, open, col, row);
          drawBorder(g, tile, col * TILE, row * TILE);
        }
      } else if (letter === "T") {
        // A low ceiling is the bottom of a tile, hung from the top of this one.
        const open = { top: false, bottom: true, left: !solid(col - 1, row), right: !solid(col + 1, row) };
        paintTile(tile, scratch, sprites, theme, open, col, row);
        g.drawImage(tile.canvas, 0, TILE - LOW, TILE, LOW, col * TILE, row * TILE, TILE, LOW);
      } else if (letter === "-") {
        const frame = map.letter(col - 1, row) !== "-" ? 0 : map.letter(col + 1, row) !== "-" ? 2 : 1;
        sprites.piece(g, theme, "ledge", frame, col * TILE, row * TILE);
      }
    }
  }
  return canvas;
}
