import { CREAM, INK, drawText, textWidth } from "./font.ts";
import { Foe, Mood, type Boss, type Snapshot, type Thing } from "./game.ts";
import { TILE, pick } from "./ground.ts";
import type { Sprites, ThemeName } from "./sprites.ts";
import type { SignName } from "./stages.ts";

export const HOOP_LIFT = 58;
const SQUASHED_FOR = 0.6;
const BALL = 20;
const CLOT_RADIUS = 46;
/** Matches `NEEDLE` in `game/boss.blood`. */
const NEEDLE = 104;
const SOON = 0.5;
export const KEY_HEIGHT = 20;

export type Device = "keyboard" | "gamepad" | "touch";

const SIGNS: Record<SignName, Record<Device, readonly string[]>> = {
  move: { keyboard: ["<", ">"], gamepad: ["<", ">"], touch: ["<", ">"] },
  jump: { keyboard: ["SPACE"], gamepad: ["A"], touch: ["^"] },
  up: { keyboard: ["^"], gamepad: ["^"], touch: ["^"] },
  squeeze: { keyboard: ["|"], gamepad: ["|"], touch: ["|"] },
  squirt: { keyboard: ["|", "Y"], gamepad: ["|", "Y"], touch: ["|", "Y"] },
};

/** Draws a key cap and returns how wide it came out. */
export function drawKey(g: CanvasRenderingContext2D, label: string, x: number, y: number): number {
  const width = keyWidth(label);
  const scale = keyScale(label);
  g.fillStyle = INK;
  g.fillRect(x, y, width, KEY_HEIGHT);
  g.fillStyle = "#c98a63";
  g.fillRect(x + 1, y + 1, width - 2, KEY_HEIGHT - 2);
  g.fillStyle = CREAM;
  g.fillRect(x + 1, y + 1, width - 2, KEY_HEIGHT - 5);
  drawText(g, label, x + Math.round((width - textWidth(label, scale)) / 2), y + (scale === 2 ? 2 : 6), scale, INK, false);
  return width;
}

/** Single characters are drawn large, so arrows read from across the room. */
function keyScale(label: string): number {
  return label.length === 1 ? 2 : 1;
}

export function keyWidth(label: string): number {
  return Math.max(20, textWidth(label, keyScale(label)) + 8);
}

/** Draws everything placed on the map, one at a time. */
export class Actors {
  #g: CanvasRenderingContext2D;
  #sprites: Sprites;

  constructor(g: CanvasRenderingContext2D, sprites: Sprites) {
    this.#g = g;
    this.#sprites = sprites;
  }

  draw(t: Thing, s: Snapshot, theme: ThemeName): void {
    const g = this.#g;
    const sprites = this.#sprites;
    const { clock } = s;
    const step = (rate: number, frames: number) => Math.floor(clock * rate) % frames;
    switch (t.kind) {
      case "coin":
        if (!t.used) sprites.draw(g, "coin", Math.floor(clock * 9 + t.x / TILE) % 6, t.x - 8, t.y - 24);
        break;
      case "hoop":
        sprites.draw(g, "hoop", t.used ? 2 : 0, t.x - 18, t.y - HOOP_LIFT);
        break;
      case "bag":
        if (!t.used) sprites.stand(g, "bag", 0, t.x, t.y - 3 + 2 * Math.sin(clock * 3));
        break;
      case "star":
        if (!t.used) sprites.stand(g, "complement", step(8, 4), t.x, t.y - 2 + 3 * Math.sin(clock * 3));
        break;
      case "bcell":
        if (!t.used) sprites.stand(g, "bcell", clock % 2.7 < 0.15 ? 1 : 0, t.x, t.y - 1 + Math.sin(clock * 3));
        break;
      case "oxygen":
        sprites.stand(g, "oxygen", t.used ? 1 : 0, t.x, t.y);
        break;
      case "spring":
        sprites.stand(g, "spring", t.since < 0.07 ? 1 : t.since < 0.3 ? 2 : 0, t.x, t.y);
        break;
      case "web":
        sprites.stand(g, "web", t.since < 0.07 ? 1 : t.since < 0.3 ? 2 : 0, t.x, t.y);
        break;
      case "sac":
        sprites.stand(g, "balloon", t.since < 0.12 ? 2 : s.pulse ? 1 : 0, t.x, t.y);
        break;
      case "pump":
        sprites.stand(g, "pump", t.since < 0.3 ? 2 : !s.pulse && s.pulseLeft < SOON ? 1 : 0, t.x, t.y);
        break;
      case "bumper": {
        const kick = t.since < 0.12 ? 3 : 0;
        sprites.stand(g, "bumper", 0, t.x + kick, t.y - kick);
        break;
      }
      case "needle":
        sprites.stand(g, "needle", 0, t.x, t.y);
        break;
      case "hanging":
        sprites.turned(g, "needle", 0, t.x, t.y - 8, Math.PI);
        break;
      case "leech":
        this.#leech(t, clock);
        break;
      case "checkpoint":
        sprites.stand(g, "checkpoint", t.used ? 1 : 0, t.x, t.y);
        break;
      case "exit":
        sprites.stand(g, "exit", t.used ? 1 : 0, t.x, t.y);
        break;
      case "cell":
        sprites.draw(g, "redcell", t.since < 0.05 ? 2 : step(3, 2), t.x - 32, t.y - 32, t.vx < 0);
        break;
      case "platelet":
        sprites.stand(g, "platelet", t.used && t.since < 6 ? 2 : step(2.5, 2), t.x, t.y);
        break;
      case "neutrophil":
        if (!t.used) sprites.stand(g, "neutrophil", t.extra < -60 ? 3 : t.extra > 120 ? 2 : 0, t.x, t.y);
        break;
      case "sickle": {
        const frame = t.used ? 2 + step(4, 2) : clock % 2.6 < 0.15 ? 1 : 0;
        sprites.stand(g, "sickle", frame, t.x, t.y - (t.used ? 0 : 3 + 2 * Math.sin(clock * 2.2)));
        break;
      }
      case "clot":
        if (t.extra === 1 || t.used) sprites.turned(g, "clot", 0, t.x, t.y - CLOT_RADIUS, t.x / CLOT_RADIUS);
        break;
      case "germ": case "strep": case "staph": case "coccus": case "virus": case "malaria":
        this.#germ(t, clock);
        break;
      case "moss":
        sprites.piece(g, theme, "moss", pick(Math.floor(t.x / TILE), 1, 3), t.x - 16, t.y - 24);
        break;
      case "stemCell":
        sprites.stand(g, "stemcell", clock % 5 < 2.4 ? 2 + step(4, 2) : clock % 3.3 < 0.15 ? 1 : 0, t.x, t.y);
        break;
      case "nursery":
        sprites.stand(g, "nursery", step(1.6, 2), t.x, t.y);
        break;
      case "waterfall": case "sign":
        break;
    }
  }

  sign(t: Thing, name: SignName, device: Device): void {
    const g = this.#g;
    this.#sprites.stand(g, "sign", 0, t.x, t.y);
    const labels = SIGNS[name][device];
    const gap = 3;
    const width = labels.reduce((sum, label) => sum + keyWidth(label) + gap, -gap);
    let x = Math.round(t.x - width / 2);
    for (const label of labels) {
      // The last picture on the antibody sign is what comes out, not a key.
      if (label === "Y") this.#sprites.draw(g, "antibody", 0, x, t.y - 43);
      else drawKey(g, label, x, Math.round(t.y - 43));
      x += keyWidth(label) + gap;
    }
  }

  #germ(t: Thing, clock: number): void {
    const g = this.#g;
    const sprites = this.#sprites;
    if (t.used && t.since > SQUASHED_FOR) return;
    const back = t.vx < 0;
    const bob = Math.floor(clock * 8);
    switch (t.kind) {
      case "germ":
        sprites.stand(g, "bacillus", t.used ? 4 : bob % 4, t.x, t.y, back);
        break;
      case "strep": {
        if (t.used) { sprites.stand(g, "strep", 4, t.x, t.y); break; }
        const way = back ? -1 : 1;
        for (let i = t.extra - 1; i >= 0; i--) {
          const x = t.x + way * ((t.extra - 1) / 2 - i) * BALL;
          const lift = Math.max(0, Math.sin(clock * 9 - i * 1.1)) * 2;
          sprites.stand(g, "strep", (i === 0 ? 0 : 2) + ((bob + i) % 2), x, t.y - lift, back);
        }
        // The ball it just lost.
        if (t.since < 0.3) sprites.stand(g, "strep", 4, t.x - way * (t.extra / 2 + 0.5) * BALL, t.y);
        break;
      }
      case "staph":
        sprites.stand(g, "staph", t.used ? 3 : t.extra !== 0 ? 2 : t.since > 0.65 ? 1 : 0, t.x, t.y, back);
        break;
      case "coccus":
        sprites.stand(g, "staphSmall", t.used ? 2 : t.extra !== 0 ? 1 : 0, t.x, t.y, back);
        break;
      case "virus":
        sprites.draw(g, "virus", t.used ? 2 : bob % 6 < 3 ? 0 : 1, t.x - 20, t.y - 36);
        break;
      case "malaria":
        sprites.draw(g, "malaria", t.used ? 3 : bob % 3, t.x - 22, t.y - 34, back);
        break;
    }
  }

  #leech(t: Thing, clock: number): void {
    const g = this.#g;
    // Its hole shows all the time, so it never comes as a surprise.
    g.fillStyle = INK;
    g.fillRect(Math.round(t.x) - 13, t.y - 1, 26, 4);
    if (t.extra <= 0) return;
    g.save();
    g.beginPath();
    g.rect(t.x - 24, t.y - 90, 48, 91);
    g.clip();
    this.#sprites.stand(g, "leech", Math.floor(clock * 5) % 2, t.x, t.y + 72 * (1 - t.extra));
    g.restore();
  }

  boss(b: Boss, clock: number): void {
    if (b.foe === Foe.nobody || b.mood === Mood.asleep) return;
    if (b.foe === Foe.hookworm) this.#hookworm(b, clock);
    else this.#mosquito(b, clock);
  }

  #hookworm(b: Boss, clock: number): void {
    const g = this.#g;
    g.save();
    g.beginPath();
    g.rect(b.x - 1000, b.ground - 400, 2000, 401);
    g.clip();
    for (let i = b.parts.length - 1; i >= 0; i--) {
      const part = b.parts[i];
      if (!part?.shown) continue;
      const ahead = b.parts[i - 1];
      const behind = b.parts[i + 1];
      const [from, to] = ahead?.shown ? [part, ahead] : behind?.shown ? [behind, part] : [part, part];
      const back = b.x < b.from;
      const angle = Math.atan2(to.y - from.y, Math.abs(to.x - from.x)) * (back ? -1 : 1);
      if (i > 0) this.#sprites.turned(g, "wormBody", i === b.parts.length - 1 ? 1 : 0, part.x, part.y, angle, back);
      else this.#sprites.turned(g, "wormHead", b.sore < 0.7 ? 2 : Math.floor(clock * 5) % 2, part.x, part.y, angle, back);
    }
    g.restore();
  }

  #mosquito(b: Boss, clock: number): void {
    const g = this.#g;
    if (b.mood === Mood.beaten && b.since > 2.2) return;
    const fall = b.mood === Mood.beaten ? -320 * b.since + 420 * b.since * b.since : 0;
    const shake = b.mood === Mood.warning ? 2 * Math.sin(clock * 80) : b.mood === Mood.stuck ? Math.sin(clock * 24) : 0;
    const x = b.x + shake;
    const y = b.y + fall;
    if (b.mood !== Mood.beaten) {
      g.save();
      g.beginPath();
      g.rect(x - 20, y - 60, 40, b.ground + 5 - (y - 60));
      g.clip();
      this.#sprites.draw(g, "proboscis", 0, x - 8, y + NEEDLE - 128);
      g.restore();
    }
    const flap = Math.floor(clock * 22) % 2;
    const frame = b.sore < 0.6 || b.mood === Mood.beaten ? 4 : b.mood === Mood.stuck ? 3 : b.mood === Mood.warning || b.mood === Mood.striking ? 2 : flap;
    this.#sprites.stand(g, "mosquito", frame, x, y);
  }
}
