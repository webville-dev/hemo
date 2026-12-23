import { STAGES } from "./stages.ts";

const KEY = "hemo";
export const LOUDEST = 5;
/** The share of a stage's iron that earns its star. */
const IRON_STAR = 0.8;

export type Best = { rescued: boolean; iron: boolean; unharmed: boolean; mostIron: number; mostRescued: number; time: number };
export type TouchButtons = "auto" | "on" | "off";
export type Settings = { music: number; sounds: number; muted: boolean; shake: boolean; touch: TouchButtons };
type Saved = { opened: number; best: Record<number, Best>; look: number; finished: boolean; settings: Settings };
export type Run = { iron: number; ironTotal: number; rescued: number; rescuedTotal: number; time: number; unharmed: boolean };

function fresh(): Saved {
  return { opened: 1, best: {}, look: 0, finished: false, settings: { music: 3, sounds: 4, muted: false, shake: true, touch: "auto" } };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function within(value: unknown, low: number, high: number, otherwise: number): number {
  return typeof value === "number" && value >= low && value <= high ? value : otherwise;
}

/** Reads a save made by any version, keeping only what makes sense. */
function understand(raw: unknown): Saved {
  const saved = fresh();
  if (!isRecord(raw)) return saved;
  saved.opened = Math.floor(within(raw.opened, 1, STAGES.length, 1));
  saved.look = Math.floor(within(raw.look, 0, 99, 0));
  saved.finished = raw.finished === true;
  if (isRecord(raw.settings)) {
    const { music, sounds, muted, shake, touch } = raw.settings;
    saved.settings = {
      music: within(music, 0, LOUDEST, saved.settings.music),
      sounds: within(sounds, 0, LOUDEST, saved.settings.sounds),
      muted: muted === true,
      shake: shake !== false,
      touch: touch === "on" || touch === "off" ? touch : "auto",
    };
  }
  if (isRecord(raw.best)) {
    for (let stage = 1; stage <= STAGES.length; stage++) {
      const best = raw.best[stage];
      if (!isRecord(best)) continue;
      saved.best[stage] = {
        rescued: best.rescued === true, iron: best.iron === true, unharmed: best.unharmed === true,
        mostIron: within(best.mostIron, 0, 999, 0), mostRescued: within(best.mostRescued, 0, 99, 0), time: within(best.time, 0, 1e6, 0),
      };
    }
  }
  return saved;
}

export function starsFor(run: Run): { rescued: boolean; iron: boolean; unharmed: boolean } {
  return { rescued: run.rescued >= run.rescuedTotal, iron: run.iron >= run.ironTotal * IRON_STAR, unharmed: run.unharmed };
}

export function countStars(best: { rescued: boolean; iron: boolean; unharmed: boolean } | undefined): number {
  return best ? Number(best.rescued) + Number(best.iron) + Number(best.unharmed) : 0;
}

/** Progress and settings, kept in this browser. Without storage they last until the page closes. */
export class Save {
  #data: Saved;

  constructor() {
    let raw: unknown;
    try {
      raw = JSON.parse(localStorage.getItem(KEY) ?? "null");
    } catch (error) {
      console.warn("Could not read the saved game, so a new one was started", error);
    }
    this.#data = understand(raw);
  }

  get opened(): number { return this.#data.opened; }
  get finished(): boolean { return this.#data.finished; }
  get settings(): Settings { return this.#data.settings; }
  get look(): number { return this.#data.look; }
  set look(look: number) {
    this.#data.look = look;
    this.keep();
  }

  best(stage: number): Best | undefined { return this.#data.best[stage]; }
  /** The most iron ever collected in each stage, added up. */
  get iron(): number { return Object.values(this.#data.best).reduce((sum, best) => sum + best.mostIron, 0); }
  get stars(): number { return Object.values(this.#data.best).reduce((sum, best) => sum + countStars(best), 0); }

  /** Adds a finished run, opens the next stage, and says whether the time was a record. */
  finish(stage: number, run: Run): boolean {
    const stars = starsFor(run);
    const before = this.#data.best[stage];
    const record = before !== undefined && run.time < before.time;
    this.#data.best[stage] = {
      rescued: stars.rescued || before?.rescued === true,
      iron: stars.iron || before?.iron === true,
      unharmed: stars.unharmed || before?.unharmed === true,
      mostIron: Math.max(run.iron, before?.mostIron ?? 0),
      mostRescued: Math.max(run.rescued, before?.mostRescued ?? 0),
      time: before ? Math.min(run.time, before.time) : run.time,
    };
    this.#data.opened = Math.max(this.#data.opened, Math.min(stage + 1, STAGES.length));
    if (stage === STAGES.length) this.#data.finished = true;
    this.keep();
    return record;
  }

  /** Forgets all progress but keeps the settings. */
  erase(): void {
    this.#data = { ...fresh(), settings: this.#data.settings };
    this.keep();
  }

  keep(): void {
    try {
      localStorage.setItem(KEY, JSON.stringify(this.#data));
    } catch (error) {
      console.warn("Could not save the game", error);
    }
  }
}
