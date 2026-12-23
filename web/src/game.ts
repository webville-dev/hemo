import wasmUrl from "./hemo.wasm" with { type: "file" };

/** The layout here mirrors `game/page.blood`; change both together. */
const HEAD = 48;
const SIZES = { thing: 7, bit: 5, shot: 3, tile: 2, part: 3 } as const;
const SNAPSHOT_NUMBERS = 8192;
const MAP_BYTES = 32768;
export const STEP = 1 / 120;

export const Button = { left: 1, right: 2, jump: 4, down: 8 } as const;
export const Phase = { playing: 0, dead: 1, won: 2, over: 3 } as const;
export const Speck = { blood: 0, stain: 1, spark: 2, bubble: 3 } as const;
export const Foe = { nobody: 0, hookworm: 1, mosquito: 2 } as const;
export const Mood = { asleep: 0, waiting: 1, warning: 2, striking: 3, stuck: 4, leaving: 5, beaten: 6 } as const;

const EVENTS = [
  "jumped", "landed", "coin", "hoop", "grew", "hurt",
  "died", "sprung", "bumped", "squashed", "rescued", "checkpoint",
  "opened", "locked", "won", "over", "squirted", "cracked",
  "linked", "oxygen", "starred", "armed", "dizzy", "jammed",
  "bossWoke", "bossHit", "bossBeaten", "mounted", "pulseOn", "pulseOff",
] as const;
export type GameEvent = (typeof EVENTS)[number];

const KINDS = [
  "coin", "hoop", "bag", "spring", "bumper", "needle",
  "checkpoint", "exit", "germ", "sickle", "moss", "waterfall",
  "hanging", "web", "pump", "sac", "cell", "neutrophil",
  "star", "bcell", "oxygen", "platelet", "strep", "staph",
  "coccus", "virus", "malaria", "leech", "clot", "stemCell",
  "nursery", "sign",
] as const;
export type Kind = (typeof KINDS)[number];

/** `extra` is the balls left in a chain, how far a leech is out, or how fast something is falling. */
export type Thing = { kind: Kind; x: number; y: number; used: boolean; since: number; vx: number; extra: number };
export type Bit = { kind: number; x: number; y: number; size: number; life: number };
export type Shot = { x: number; y: number; vx: number };
export type Boss = {
  foe: number; mood: number; x: number; y: number; ground: number; hits: number; since: number; sore: number; from: number;
  parts: { x: number; y: number; shown: boolean }[];
};
export type Snapshot = {
  cameraX: number; cameraY: number; x: number; y: number; radius: number; left: boolean; face: number; big: boolean;
  phase: number; phaseTime: number; lives: number; iron: number; hoops: number; hoopsTotal: number; rescued: number; clock: number;
  safe: number; grounded: boolean; vx: number; vy: number;
  flat: boolean; riding: boolean; armed: boolean; star: number; dizzy: number; bright: boolean; pulse: boolean; pulseLeft: number;
  ironTotal: number; rescuedTotal: number; tall: number; stage: number;
  skin: { x: number; y: number }[]; things: Thing[]; bits: Bit[]; shots: Shot[]; boss: Boss;
  /** Seconds of wear by tile, for scabs, bridges and doors. */
  wear: Map<number, number>;
};
export type GameMap = {
  width: number; height: number;
  letter: (col: number, row: number) => string;
  /** The moving blood or air in a tile: `i` up, `w` a breath, `>` a rush, or `.`. */
  zone: (col: number, row: number) => string;
};

type Exports = {
  memory: WebAssembly.Memory;
  blood_alloc: (bytes: number, align: number) => number;
  hemo_open: (stage: number) => bigint;
  hemo_close: (handle: bigint) => number;
  hemo_step: (handle: bigint, held: number) => number;
  hemo_read: (handle: bigint, out: number, length: number) => number;
  hemo_map: (handle: bigint, out: number, length: number) => number;
};

function isExports(value: WebAssembly.Exports): value is WebAssembly.Exports & Exports {
  return value.memory instanceof WebAssembly.Memory
    && ["blood_alloc", "hemo_open", "hemo_close", "hemo_step", "hemo_read", "hemo_map"].every((name) => typeof value[name] === "function");
}

/** The Blood game, loaded from WebAssembly. One stage is open at a time. */
export class Game {
  map: GameMap;
  #wasm: Exports;
  #handle: bigint;
  #out: number;
  #letters: number;

  private constructor(wasm: Exports) {
    this.#wasm = wasm;
    this.#out = this.#reserve(SNAPSHOT_NUMBERS * 4);
    this.#letters = this.#reserve(MAP_BYTES);
    this.#handle = wasm.hemo_open(1);
    this.map = this.#readMap();
  }

  static async load(): Promise<Game> {
    const response = await fetch(wasmUrl);
    if (!response.ok) throw new Error(`Could not load the game: ${response.status}`);
    const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
    if (!isExports(instance.exports)) throw new Error("The game file is out of date. Run `bun run build:game`.");
    return new Game(instance.exports);
  }

  /** Starts a stage from its beginning. */
  open(stage: number): void {
    this.#wasm.hemo_close(this.#handle);
    this.#handle = this.#wasm.hemo_open(stage);
    this.map = this.#readMap();
  }

  step(held: number): GameEvent[] {
    const bits = this.#wasm.hemo_step(this.#handle, held);
    return bits === 0 ? [] : EVENTS.filter((_, i) => (bits >>> i) & 1);
  }

  read(): Snapshot {
    const used = this.#wasm.hemo_read(this.#handle, this.#out, SNAPSHOT_NUMBERS);
    if (used === 0) throw new Error("The game has more to draw than the page made room for");
    const n = new Float32Array(this.#wasm.memory.buffer, this.#out, used);
    const at = (i: number) => n[i] ?? 0;
    const is = (i: number) => at(i) === 1;
    let next = HEAD;
    const take = <T>(count: number, size: number, make: (start: number) => T): T[] => {
      const start = next;
      next += count * size;
      return Array.from({ length: count }, (_, i) => make(start + i * size));
    };
    return {
      cameraX: at(0), cameraY: at(1), x: at(2), y: at(3), radius: at(4), left: is(5), face: at(6), big: is(7),
      phase: at(8), phaseTime: at(9), lives: at(10), iron: at(11), hoops: at(12), hoopsTotal: at(13), rescued: at(14), clock: at(15),
      safe: at(16), grounded: is(17), vx: at(18), vy: at(19),
      flat: is(24), riding: is(25), armed: is(26), star: at(27), dizzy: at(28), bright: is(29), pulse: is(30), pulseLeft: at(31),
      ironTotal: at(32), rescuedTotal: at(33), tall: at(46), stage: at(47),
      skin: take(at(20), 2, (i) => ({ x: at(i), y: at(i + 1) })),
      things: take(at(21), SIZES.thing, (i) => ({
        kind: KINDS[at(i)] ?? "moss", x: at(i + 1), y: at(i + 2), used: is(i + 3), since: at(i + 4), vx: at(i + 5), extra: at(i + 6),
      })),
      bits: take(at(22), SIZES.bit, (i) => ({ kind: at(i), x: at(i + 1), y: at(i + 2), size: at(i + 3), life: at(i + 4) })),
      shots: take(at(34), SIZES.shot, (i) => ({ x: at(i), y: at(i + 1), vx: at(i + 2) })),
      wear: new Map(take(at(35), SIZES.tile, (i) => [at(i), at(i + 1)] as const)),
      boss: {
        foe: at(37), mood: at(38), x: at(39), y: at(40), ground: at(41), hits: at(42), since: at(43), sore: at(44), from: at(45),
        parts: take(at(36), SIZES.part, (i) => ({ x: at(i), y: at(i + 1), shown: is(i + 2) })),
      },
    };
  }

  #reserve(bytes: number): number {
    const at = this.#wasm.blood_alloc(bytes, 16) >>> 0;
    if (at === 0) throw new Error("The game ran out of memory");
    return at;
  }

  #readMap(): GameMap {
    new Uint8Array(this.#wasm.memory.buffer, this.#letters, MAP_BYTES).fill(0);
    const width = this.#wasm.hemo_map(this.#handle, this.#letters, MAP_BYTES);
    const both = new TextDecoder().decode(new Uint8Array(this.#wasm.memory.buffer, this.#letters, MAP_BYTES)).replace(/\0+$/, "");
    if (width === 0 || both === "") throw new Error("The stage's map is larger than the page made room for");
    const letters = both.slice(0, both.length / 2);
    const zones = both.slice(both.length / 2);
    const height = letters.length / width;
    const inside = (col: number, row: number) => col >= 0 && col < width && row >= 0 && row < height;
    return {
      width,
      height,
      // Ground carries on past the sides and under the level, so its edges draw as solid.
      letter: (col, row) => (col < 0 || col >= width ? "#" : row < 0 ? "." : letters[Math.min(row, height - 1) * width + col] ?? "."),
      zone: (col, row) => (inside(col, row) ? zones[row * width + col] ?? "." : "."),
    };
  }
}
