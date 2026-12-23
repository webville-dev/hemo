/**
 * Cuts the moments the trailer uses out of the screen recordings, at the game's own size, and finds the drop in each frame.
 * `bun trailer/clips.ts [folder]` reads the recordings from `~/Videos` unless told otherwise.
 */
import { mkdir, readdir } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";

const FROM = Bun.argv[2] ?? join(homedir(), "Videos");
const BUILD = join(import.meta.dir, "build");
const FPS = 60;
const WIDTH = 640;
const HEIGHT = 360;
/** Where the game sits in the recorded screen. */
const CROP = "crop=2812:1582:16:69";
/** The seconds each recording gives to the film. */
const TAKES = {
  marrow: { file: "screenrecording-2026-12-23_19-33-39.mp4", cuts: [[9.8, 11.4], [12.4, 14.6], [29.6, 32.2], [42.6, 51]] },
  veins: { file: "screenrecording-2026-12-23_21-31-29.mp4", cuts: [[14, 16.8], [86.6, 90.4], [128.4, 130.8], [152.6, 155.6]] },
  heart: { file: "screenrecording-2026-12-23_21-34-36.mp4", cuts: [[1.2, 4.5], [22.8, 24.4]] },
  lungs: { file: "screenrecording-2026-12-23_21-37-38.mp4", cuts: [[1.8, 3.4], [5.6, 8.2], [9, 11.6], [14.6, 19]] },
} as const;

/** The drop's body, full of oxygen and without. */
const BODIES = [[224, 24, 48, 16], [139, 15, 30, 12]] as const;
const CELL = 8;
const REACH = 28;

type Spot = { x: number; y: number };

async function cut(name: string, file: string, from: number, to: number): Promise<void> {
  const code = await Bun.spawn(
    ["ffmpeg", "-v", "error", "-y", "-ss", String(from), "-t", String(to - from), "-i", join(FROM, file), "-vf", `${CROP},scale=${WIDTH}:${HEIGHT}:flags=neighbor,fps=${FPS}`,
      "-start_number", String(Math.round(from * FPS)), join(BUILD, "clips", name, "%05d.png")],
    { stderr: "inherit" },
  ).exited;
  if (code !== 0) throw new Error(`Could not cut ${file} at ${from}`);
}

/** The middle of the drop: the densest patch of its colours, near where it last was. */
function find(pixels: Uint8Array, last: Spot | undefined): Spot | undefined {
  const isBody = (x: number, y: number) => {
    const at = (y * WIDTH + x) * 3;
    return BODIES.some(([r, g, b, off]) => Math.abs((pixels[at] ?? 0) - r) < off && Math.abs((pixels[at + 1] ?? 0) - g) < off && Math.abs((pixels[at + 2] ?? 0) - b) < off);
  };
  const columns = WIDTH / CELL;
  const rows = HEIGHT / CELL;
  const counts = new Float32Array(columns * rows);
  for (let y = 0; y < HEIGHT; y++) for (let x = 0; x < WIDTH; x++) if (isBody(x, y)) counts[Math.floor(y / CELL) * columns + Math.floor(x / CELL)]! += 1;
  let best: Spot | undefined;
  let most = 60;
  for (let row = 1; row < rows - 1; row++) {
    for (let column = 1; column < columns - 1; column++) {
      let count = 0;
      for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) count += counts[(row + dy) * columns + column + dx] ?? 0;
      const spot = { x: column * CELL + CELL / 2, y: row * CELL + CELL / 2 };
      if (last) count *= Math.exp(-Math.hypot(spot.x - last.x, spot.y - last.y) / 90);
      if (count > most) {
        most = count;
        best = spot;
      }
    }
  }
  if (!best) return undefined;
  let [x, y, count] = [0, 0, 0];
  for (let at = Math.max(0, best.y - REACH); at < Math.min(HEIGHT, best.y + REACH); at++) {
    for (let across = Math.max(0, best.x - REACH); across < Math.min(WIDTH, best.x + REACH); across++) {
      if (!isBody(across, at)) continue;
      x += across;
      y += at;
      count++;
    }
  }
  return { x: Math.round(x / count), y: Math.round(y / count) };
}

async function track(name: string): Promise<void> {
  const folder = join(BUILD, "clips", name);
  const frames = (await readdir(folder)).sort().map((file) => Number.parseInt(file, 10));
  const size = WIDTH * HEIGHT * 3;
  const reader = Bun.spawn(["ffmpeg", "-v", "error", "-pattern_type", "glob", "-i", `${folder}/*.png`, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], { stdout: "pipe", stderr: "inherit" });
  const picture = new Uint8Array(size);
  const spots: [frame: number, x: number, y: number][] = [];
  let filled = 0;
  let last: Spot | undefined;
  for await (const chunk of reader.stdout) {
    for (let at = 0; at < chunk.length; ) {
      const count = Math.min(size - filled, chunk.length - at);
      picture.set(chunk.subarray(at, at + count), filled);
      filled += count;
      at += count;
      if (filled < size) continue;
      filled = 0;
      const frame = frames[spots.length] ?? 0;
      if (spots.at(-1)?.[0] !== frame - 1) last = undefined;
      const spot = find(picture, last);
      last = spot;
      spots.push([frame, spot?.x ?? -1, spot?.y ?? -1]);
    }
  }
  if (spots.length !== frames.length) throw new Error(`Read ${spots.length} of ${frames.length} frames of ${name}`);
  await Bun.write(join(BUILD, `track-${name}.json`), JSON.stringify(spots));
  console.log(`${name}: ${spots.length} frames, the drop is in ${spots.filter(([, x]) => x >= 0).length}`);
}

await Promise.all(Object.entries(TAKES).map(async ([name, { file, cuts }]) => {
  await mkdir(join(BUILD, "clips", name), { recursive: true });
  await Promise.all(cuts.map(([from, to]) => cut(name, file, from, to)));
  await track(name);
}));
