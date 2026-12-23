import { Film, VIEW } from "./film.ts";
import { renderScore } from "./score.ts";
import { FPS, FRAMES } from "./time.ts";

/** Frames sent to the server in one request. */
const BATCH = 20;

const ask = new URLSearchParams(location.search);
const number = (name: string, fallback: number) => Number(ask.get(name) ?? fallback);

function makeCanvas(width: number, height: number): CanvasRenderingContext2D {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  document.body.append(canvas);
  const g = canvas.getContext("2d", { willReadFrequently: true });
  if (!g) throw new Error("This browser cannot draw");
  g.imageSmoothingEnabled = false;
  return g;
}

async function send(path: string, body: BodyInit): Promise<void> {
  const response = await fetch(path, { method: "POST", body });
  if (!response.ok) throw new Error(`${path} answered ${response.status}`);
}

/** Draws frames `from` to `to` and sends them as raw pixels. */
async function film(from: number, to: number, part: string): Promise<void> {
  const stage = await Film.open();
  const g = makeCanvas(VIEW.width, VIEW.height);
  const size = VIEW.width * VIEW.height * 4;
  for (let start = from; start < to; start += BATCH) {
    const count = Math.min(BATCH, to - start);
    const batch = new Uint8Array(size * count);
    for (let i = 0; i < count; i++) {
      await stage.draw(g, start + i);
      batch.set(g.getImageData(0, 0, VIEW.width, VIEW.height).data, i * size);
    }
    await send(`/frames/${part}`, batch);
  }
}

/** Many moments on one page, to look over a stretch of the film. */
async function sheet(from: number, to: number, columns: number, rows: number): Promise<void> {
  const stage = await Film.open();
  const g = makeCanvas(VIEW.width, VIEW.height);
  const page = makeCanvas(VIEW.width * columns, VIEW.height * rows);
  for (let i = 0; i < columns * rows; i++) {
    await stage.draw(g, Math.floor(from + ((to - from) * i) / (columns * rows)));
    page.drawImage(g.canvas, (i % columns) * VIEW.width, Math.floor(i / columns) * VIEW.height);
  }
  const image = await new Promise<Blob | null>((done) => page.canvas.toBlob(done));
  if (image) await send(`/sheet/${ask.get("name") ?? "sheet"}`, image);
}

async function watch(): Promise<void> {
  const stage = await Film.open();
  const g = makeCanvas(VIEW.width, VIEW.height);
  const start = performance.now() - (number("from", 0) / FPS) * 1000;
  for (;;) {
    await new Promise(requestAnimationFrame);
    await stage.draw(g, Math.floor(((performance.now() - start) / 1000) * FPS) % FRAMES);
  }
}

try {
  const job = ask.get("job");
  if (job === "score") await send("/score", await renderScore((await Film.open()).cues));
  else if (job === "film") await film(number("from", 0), number("to", FRAMES), ask.get("part") ?? "0");
  else if (job === "sheet") await sheet(number("from", 0), number("to", FRAMES), number("columns", 4), number("rows", 6));
  else await watch();
  await send("/done", "");
} catch (error) {
  await send("/failed", error instanceof Error ? `${error.message}\n${error.stack ?? ""}` : String(error));
}
