import { Game, STEP, type GameEvent, type Snapshot } from "../web/src/game.ts";
import { LOOKS } from "../web/src/looks.ts";
import { Scene } from "../web/src/scene.ts";
import type { Sprites } from "../web/src/sprites.ts";
import { FPS } from "./time.ts";
import { VIEW } from "./view.ts";

type Point = { x: number; y: number };
/** One picture of play, and where the drop is in it. */
export type Take = { image: CanvasImageSource; drop: Point };

const middle: Point = { x: VIEW.width / 2, y: VIEW.height / 2 };
/** Frames on each side that steady the camera. */
const STEADY = 14;

/** The drop's path, evened out so a close camera does not shake with every bounce. */
function steady(path: ReadonlyMap<number, Point>, frame: number): Point {
  let x = 0;
  let y = 0;
  let count = 0;
  for (let i = frame - STEADY; i <= frame + STEADY; i++) {
    const at = path.get(i);
    if (!at) continue;
    x += at.x;
    y += at.y;
    count++;
  }
  return count === 0 ? middle : { x: x / count, y: y / count };
}

export type ClipName = "marrow" | "veins" | "heart" | "lungs";

/** Recorded play, one picture per frame. */
export class Clips {
  #paths = new Map<string, Map<number, Point>>();
  #loaded = new Map<string, Promise<ImageBitmap>>();

  static async open(): Promise<Clips> {
    const clips = new Clips();
    for (const name of ["marrow", "veins", "heart", "lungs"]) {
      const rows: unknown = await (await fetch(`/build/track-${name}.json`)).json();
      const path = new Map<number, Point>();
      if (Array.isArray(rows)) for (const [frame, x, y] of rows) if (x >= 0) path.set(frame, { x, y });
      clips.#paths.set(name, path);
    }
    return clips;
  }

  async at(name: ClipName, seconds: number): Promise<Take> {
    const frame = Math.round(seconds * FPS);
    const key = `${name}/${String(frame).padStart(5, "0")}`;
    let image = this.#loaded.get(key);
    if (!image) {
      image = fetch(`/build/clips/${key}.png`).then(async (response) => {
        if (!response.ok) throw new Error(`There is no recorded frame ${key}`);
        return createImageBitmap(await response.blob());
      });
      this.#loaded.set(key, image);
      // Only the newest frames are kept.
      const oldest = this.#loaded.keys().next().value;
      if (this.#loaded.size > 90 && oldest) this.#loaded.delete(oldest);
    }
    return { image: await image, drop: steady(this.#paths.get(name) ?? new Map(), frame) };
  }
}

type Run = { hold: number; presses: number[] };

/** Play drawn by the game itself, from the buttons of a saved run. */
export class Replay {
  #game: Game;
  #scene: Scene;
  #canvas: HTMLCanvasElement;
  #run: Run;
  #stage: number;
  #step = 0;
  #path = new Map<number, Point>();
  /** What happened, by seconds of play. */
  readonly events: { at: number; event: GameEvent }[] = [];

  private constructor(game: Game, sprites: Sprites, stage: number, run: Run) {
    this.#canvas = document.createElement("canvas");
    this.#canvas.width = VIEW.width;
    this.#canvas.height = VIEW.height;
    const g = this.#canvas.getContext("2d");
    if (!g) throw new Error("This browser cannot draw");
    this.#game = game;
    this.#scene = new Scene(g, sprites);
    this.#run = run;
    this.#stage = stage;
    this.#start();
    const last = run.presses.length * run.hold;
    while (this.#step < last) {
      for (const event of this.#advance()) this.events.push({ at: this.#step * STEP, event });
      if (this.#step % 2 === 0) {
        const s = game.read();
        this.#path.set(this.#step / 2, { x: s.x - s.cameraX, y: s.y - s.cameraY });
      }
    }
    this.#start();
  }

  static async open(sprites: Sprites, stage: number): Promise<Replay> {
    const run: Run = await (await fetch(`/runs/run${stage}.json`)).json();
    return new Replay(await Game.load(), sprites, stage, run);
  }

  #start(): void {
    this.#game.open(this.#stage);
    this.#scene.open(this.#stage, this.#game.map);
    this.#step = 0;
  }

  #advance(): GameEvent[] {
    const held = this.#run.presses[Math.floor(this.#step / this.#run.hold)] ?? 0;
    this.#step++;
    return this.#game.step(held);
  }

  at(seconds: number, change: (s: Snapshot) => void = () => {}): Take & { play: Snapshot } {
    const step = Math.round(seconds / STEP);
    if (step < this.#step) this.#start();
    while (this.#step < step) this.#advance();
    const play = this.#game.read();
    change(play);
    this.#scene.draw(play, 0, { look: LOOKS[0]!.look, device: "keyboard", muted: false, counters: false });
    return { image: this.#canvas, drop: steady(this.#path, Math.round(step / 2)), play };
  }
}

/** Fills the picture with a part of a take around a point. Whole-number zooms keep every pixel square. */
export function show(g: CanvasRenderingContext2D, take: Take, zoom = 2, focus: Point = take.drop, sideways = 0, down = 0): void {
  const width = VIEW.width / zoom;
  const height = VIEW.height / zoom;
  // The counters sit in the top strip, so a close view stays below it.
  const top = zoom > 1 ? 30 : 0;
  const x = Math.round(Math.max(0, Math.min(VIEW.width - width, focus.x - width / 2 + sideways)));
  const y = Math.round(Math.max(Math.min(top, VIEW.height - height), Math.min(VIEW.height - height, focus.y - height / 2 + down)));
  g.drawImage(take.image, x, y, width, height, 0, 0, VIEW.width, VIEW.height);
}
