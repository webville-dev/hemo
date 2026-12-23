import { Actors, HOOP_LIFT, type Device } from "./actors.ts";
import { CREAM, INK, drawCentred, drawText, textWidth } from "./font.ts";
import { Foe, Mood, Phase, Speck, type GameMap, type Snapshot, type Thing } from "./game.ts";
import { TILE, drawGround, pick } from "./ground.ts";
import { Liquid, type Look } from "./liquid.ts";
import type { Sprites, ThemeName } from "./sprites.ts";
import { stageAt, themeAt } from "./stages.ts";

export const VIEW = { width: 640, height: 360 } as const;
const FAR_SPEED = 0.12;
const NEAR_SPEED = 0.3;
const LIFE_SLOTS = 3;
const SCAB_HOLDS = 0.6;
const BRIDGE_STAYS = 6.5;
const SOON = 0.5;
const SPEECH_TIME = 7;
/** The colours of a breath, a rush and a lift, each clear against its stage. */
const STREAMS: Record<string, string> = { w: "#3f8fb5", ">": "#fff0b8", i: "#ffd0dc" };
const BOSS_HITS: Record<number, number> = { [Foe.hookworm]: 3, [Foe.mosquito]: 5 };
const SPECK_COLOURS: Record<number, string> = {
  [Speck.blood]: "#d8162f", [Speck.stain]: "#b3122c", [Speck.spark]: "#ffe58a", [Speck.bubble]: "#dff7ff",
};
/** The small buttons at the top right, which `main.ts` listens to. */
export const HUD_BUTTONS = { mute: { x: 592, y: 7, size: 18 }, pause: { x: 614, y: 7, size: 18 } } as const;

export type Extras = { look: Look; device: Device; muted: boolean; counters: boolean };

/** Draws one frame of play from a snapshot of the game. */
export class Scene {
  #g: CanvasRenderingContext2D;
  #sprites: Sprites;
  #actors: Actors;
  #ground: HTMLCanvasElement | undefined;
  #map: GameMap | undefined;
  #stage = 1;
  #liquid = new Liquid();
  /** When the body last squeezed or let go, by the game's clock. */
  #turned = { pulse: false, at: -9 };

  constructor(g: CanvasRenderingContext2D, sprites: Sprites) {
    this.#g = g;
    this.#sprites = sprites;
    this.#actors = new Actors(g, sprites);
  }

  /** Paints a stage's ground once, ready for `draw`. */
  open(stage: number, map: GameMap): void {
    this.#stage = stage;
    this.#map = map;
    this.#turned = { pulse: false, at: -9 };
    this.#ground = drawGround(map, this.#sprites, (col) => themeAt(stage, col));
  }

  draw(s: Snapshot, shake: number, extras: Extras): void {
    const g = this.#g;
    if (!this.#ground || !this.#map) return;
    if (s.pulse !== this.#turned.pulse) this.#turned = { pulse: s.pulse, at: s.clock };
    const cameraX = Math.round(s.cameraX + shake * Math.sin(s.clock * 90));
    const cameraY = Math.round(s.cameraY + shake * Math.cos(s.clock * 70));
    this.#backdrop(s, cameraX, cameraY);
    g.save();
    g.translate(-cameraX, -cameraY);
    const seen = s.things.filter((t) => t.x > cameraX - 90 && t.x < cameraX + VIEW.width + 90 && t.y > cameraY - 60 && t.y < cameraY + VIEW.height + 130);
    this.#streams(s, cameraX, cameraY);
    for (const t of seen) if (t.kind === "waterfall") this.#waterfall(t, s.clock);
    g.drawImage(this.#ground, cameraX, cameraY, VIEW.width, VIEW.height, cameraX, cameraY, VIEW.width, VIEW.height);
    this.#changingTiles(s, cameraX, cameraY);
    this.#specks(s, true);
    let sign = 0;
    for (const t of s.things) {
      if (t.kind !== "sign") continue;
      const name = stageAt(this.#stage).signs[sign++];
      if (name && seen.includes(t)) this.#actors.sign(t, name, extras.device);
    }
    for (const t of seen) this.#actors.draw(t, s, themeAt(this.#stage, Math.floor(t.x / TILE)));
    this.#actors.boss(s.boss, s.clock);
    if (s.phase === Phase.playing || s.phase === Phase.won) this.#drop(s, extras.look);
    for (const shot of s.shots) this.#sprites.draw(g, "antibody", Math.floor(s.clock * 14) % 2, shot.x - 10, shot.y - 10, shot.vx < 0);
    for (const t of seen) if (t.kind === "hoop") this.#sprites.draw(g, "hoop", t.used ? 3 : 1, t.x - 18, t.y - HOOP_LIFT);
    this.#specks(s, false);
    this.#speech(s);
    g.restore();
    if (extras.counters) this.#counters(s, extras.muted);
  }

  #backdrop(s: Snapshot, cameraX: number, cameraY: number): void {
    const g = this.#g;
    const theme = themeAt(this.#stage, Math.floor((cameraX + VIEW.width / 2) / TILE));
    g.drawImage(this.#sprites.picture(theme, "sky"), 0, 0);
    this.#layer(theme, "far", FAR_SPEED, cameraX, cameraY);
    const cells = theme === "marrow" || theme === "wound" ? 3 : 5;
    for (let i = 0; i < cells; i++) {
      const span = VIEW.width + 160;
      const x = (((i * 197 + s.clock * (5 + i * 2) - cameraX * 0.2) % span) + span) % span - 80;
      this.#sprites.draw(g, "cells", i % 3, x, 28 + ((i * 61) % 110) + 4 * Math.sin(s.clock * 0.8 + i));
    }
    this.#layer(theme, "near", NEAR_SPEED, cameraX, cameraY);
  }

  #layer(theme: ThemeName, part: "far" | "near", speed: number, cameraX: number, cameraY: number): void {
    const g = this.#g;
    const image = this.#sprites.picture(theme, part);
    if (image.height > VIEW.height) {
      const start = -Math.round((cameraY * speed) % image.height);
      for (let y = start; y < VIEW.height; y += image.height) g.drawImage(image, Math.round((VIEW.width - image.width) / 2 - (cameraX - 160) * speed * 0.3), y);
      return;
    }
    const y = VIEW.height - image.height + Math.round(Math.max(-20, Math.min(40, (88 - cameraY) * speed)));
    for (let x = -Math.round((cameraX * speed) % image.width); x < VIEW.width; x += image.width) g.drawImage(image, x, y);
  }

  /** The moving blood and air: faint while the body rests, so its paths can be read, and strong while it squeezes. */
  #streams(s: Snapshot, cameraX: number, cameraY: number): void {
    const g = this.#g;
    const map = this.#map;
    if (!map) return;
    const strong = s.pulse;
    const soon = !s.pulse && s.pulseLeft < SOON;
    for (let row = Math.floor(cameraY / TILE); row <= (cameraY + VIEW.height) / TILE; row++) {
      for (let col = Math.floor(cameraX / TILE); col <= (cameraX + VIEW.width) / TILE; col++) {
        const zone = map.zone(col, row);
        if (zone === ".") continue;
        const x = col * TILE;
        const y = row * TILE;
        if (zone === "i") this.#muscles(map, col, row, strong || soon);
        const seed = pick(col, row, 64);
        g.fillStyle = STREAMS[zone] ?? CREAM;
        g.globalAlpha = strong ? 0.2 : soon ? 0.13 : 0.07;
        g.fillRect(x, y, TILE, TILE);
        g.globalAlpha = strong ? 0.95 : soon ? 0.6 : 0.35;
        const run = (s.clock * (strong ? (zone === "w" ? 150 : 330) : 24) + seed) % TILE;
        const length = strong ? (zone === ">" ? 22 : 14) : 5;
        if (zone === "i") g.fillRect(x + (seed % 28) + 2, Math.round(y + TILE - run), 2, length);
        else {
          const wave = zone === "w" ? Math.round(3 * Math.sin((x + run) * 0.09)) : 0;
          g.fillRect(Math.round(x + run), y + (seed % 26) + 3 + wave, length, 2);
        }
        g.globalAlpha = 1;
      }
    }
  }

  #muscles(map: GameMap, col: number, row: number, tight: boolean): void {
    if (row % 2 !== 0) return;
    if (map.letter(col - 1, row) === "#") this.#sprites.draw(this.#g, "muscle", tight ? 1 : 0, col * TILE, row * TILE);
    if (map.letter(col + 1, row) === "#") this.#sprites.draw(this.#g, "muscle", tight ? 1 : 0, col * TILE, row * TILE, true);
  }

  #changingTiles(s: Snapshot, cameraX: number, cameraY: number): void {
    const map = this.#map;
    if (!map) return;
    const since = s.clock - this.#turned.at;
    const g = this.#g;
    for (let row = Math.floor(cameraY / TILE) - 3; row <= (cameraY + VIEW.height) / TILE; row++) {
      for (let col = Math.floor(cameraX / TILE) - 3; col <= (cameraX + VIEW.width) / TILE; col++) {
        const letter = map.letter(col, row);
        // Outside the map everything reads as ground.
        if (letter === "#" || letter === "." || col < 0 || row < 0) continue;
        const x = col * TILE;
        const y = row * TILE;
        const wear = s.wear.get(row * map.width + col) ?? 0;
        const first = map.letter(col - 1, row) !== letter;
        if (letter === "=" && first) {
          const under = Math.abs(s.x - (x + 48)) < 56 && s.y > y - 34 && s.y < y + 70;
          this.#sprites.draw(g, "valve", under && s.vy < -40 ? 2 : under && !s.grounded && s.vy < 60 ? 1 : 0, x, y - 8);
        } else if (letter === "v" && first) {
          const shake = !s.pulse && s.pulseLeft < SOON ? Math.sin(s.clock * 60) : 0;
          this.#sprites.draw(g, "valveWeak", s.pulse ? 2 : s.pulseLeft < SOON || since < 0.1 ? 1 : 0, x + shake, y - 8);
        } else if (letter === "u" && first) {
          if (!s.pulse) this.#sprites.draw(g, "bubble", s.pulseLeft < SOON + 0.2 ? 1 : 0, x, y - 4 + Math.sin(s.clock * 2 + col));
          else if (since < 0.2) this.#sprites.draw(g, "bubble", 2, x, y - 4);
        } else if (letter === "_" && wear > 0 && wear <= BRIDGE_STAYS) {
          const frame = map.letter(col - 1, row) !== "_" ? 0 : map.letter(col + 1, row) !== "_" ? 2 : 1;
          const tremble = wear < 1.3 ? Math.sin(s.clock * 50 + col) : 0;
          this.#sprites.draw(g, "bridge", frame, x, y - 2 + tremble);
        } else if (letter === "D" && map.letter(col, row - 1) !== "D") {
          this.#sprites.draw(g, "door", wear > 0 ? (since < 0.08 ? 1 : 2) : since < 0.08 ? 1 : 0, x, y);
        } else if (letter === "%" && wear <= SCAB_HOLDS) {
          this.#sprites.draw(g, "scab", wear === 0 ? 0 : wear < 0.3 ? 1 : 2, x + (wear > 0 ? Math.sin(s.clock * 70 + col) : 0), y);
        }
      }
    }
  }

  #waterfall(t: Thing, clock: number): void {
    const frame = Math.floor(clock * 10) % 4;
    for (let y = t.y - 96; y > -96; y -= 96) this.#sprites.draw(this.#g, "waterfall", frame, t.x - 24, y);
    this.#sprites.stand(this.#g, "splash", frame, t.x, t.y + 4);
  }

  #drop(s: Snapshot, look: Look): void {
    const g = this.#g;
    const flash = (s.safe > 0 && Math.floor(s.safe * 12) % 2 === 1) || (s.star > 0 && Math.floor(s.star * (s.star < 2 ? 14 : 7)) % 2 === 1);
    // Riding lifts Hemo onto the neutrophil's back.
    const seat = s.riding ? (s.big ? 34 : 27) : 0;
    const y = s.y - seat;
    if (s.riding) this.#sprites.stand(g, "neutrophil", s.vy < -300 ? 2 : s.vy > 250 ? 1 : 3, s.x, s.y + s.tall, s.left);
    this.#liquid.draw(g, s.skin, s.x, y, s.big ? 22 : 14, flash, look, s.bright);
    const [width, height] = s.big ? [34, 22] : [22, 14];
    const lean = s.left ? -1 : 1;
    const lift = Math.max(-1, Math.min(1, s.vy / 500));
    const radius = s.big ? 22 : 14;
    // The face rides on the liquid, so it dips and sways with the skin.
    const swayX = s.skin.reduce((sum, p) => sum + p.x, 0) / s.skin.length;
    const swayY = s.skin.reduce((sum, p) => sum + p.y, 0) / s.skin.length;
    const faceX = s.x + swayX * 0.7 - width / 2 + lean * radius * 0.22;
    const faceY = y + swayY * 0.7 - height / 2 + (s.flat ? 0 : lift * radius * 0.18);
    this.#sprites.draw(g, s.big ? "faceBig" : "face", s.face, faceX, faceY, s.left);
    if (s.armed) this.#sprites.draw(g, "antibody", 0, s.x - lean * (radius + 10) - 10, y - radius - 8 + 2 * Math.sin(s.clock * 4), s.left);
    if (s.star > 0) this.#circling(s.x, y, radius + 12, 6, s.clock * 5, "#ffd34d", 3);
    if (s.dizzy > 0) this.#circling(s.x, y - radius - 6, 14, 3, s.clock * 7, "#b57be0", 3, 0.35);
  }

  /** Beads going round a point; `squash` flattens their circle. */
  #circling(x: number, y: number, reach: number, count: number, turn: number, colour: string, size: number, squash = 1): void {
    const g = this.#g;
    for (let i = 0; i < count; i++) {
      const a = turn + (i / count) * Math.PI * 2;
      const px = Math.round(x + Math.cos(a) * reach - size / 2);
      const py = Math.round(y + Math.sin(a) * reach * squash - size / 2);
      g.fillStyle = INK;
      g.fillRect(px - 1, py - 1, size + 2, size + 2);
      g.fillStyle = colour;
      g.fillRect(px, py, size, size);
    }
  }

  #specks(s: Snapshot, stains: boolean): void {
    const g = this.#g;
    for (const b of s.bits) {
      if ((b.kind === Speck.stain) !== stains) continue;
      const size = Math.max(1, Math.round(b.size));
      const x = Math.round(b.x);
      const y = Math.round(b.y);
      g.fillStyle = SPECK_COLOURS[b.kind] ?? CREAM;
      if (b.kind === Speck.stain) {
        // Marks dry up by getting thinner.
        g.fillRect(x - size, y, Math.max(1, Math.round(size * 2 * Math.min(1, b.life / 2))), 2);
      } else if (b.kind === Speck.spark) {
        g.fillRect(x - size, y, size * 2 + 1, 1);
        g.fillRect(x, y - size, 1, size * 2 + 1);
      } else g.fillRect(x - Math.floor(size / 2), y - Math.floor(size / 2), size, size);
    }
  }

  /** The stem cell sends Hemo off, which is all the story there is. */
  #speech(s: Snapshot): void {
    const speaker = s.things.find((t) => t.kind === "stemCell");
    if (!speaker || s.clock > SPEECH_TIME || Math.abs(s.x - speaker.x) > 260) return;
    const lines = ["SOMEONE HAS A CUT!", "HURRY, HEMO!"];
    const width = Math.max(...lines.map((line) => textWidth(line))) + 14;
    const x = Math.round(speaker.x - 24);
    const y = speaker.y - 116;
    const g = this.#g;
    g.fillStyle = INK;
    g.fillRect(x, y, width, 32);
    g.fillRect(x + 18, y + 32, 8, 5);
    g.fillStyle = CREAM;
    g.fillRect(x + 1, y + 1, width - 2, 30);
    g.fillRect(x + 19, y + 30, 6, 5);
    lines.forEach((line, i) => drawText(g, line, x + 7, y + 7 + i * 12, 1, INK, false));
  }

  #counters(s: Snapshot, muted: boolean): void {
    const g = this.#g;
    const slots = Math.max(LIFE_SLOTS, s.lives);
    for (let i = 0; i < slots; i++) this.#sprites.draw(g, "icons", i < s.lives ? 0 : 1, 10 + i * 18, 8);
    if (s.big) {
      const x = 16 + slots * 18;
      g.fillStyle = INK;
      g.fillRect(x, 8, 29, 15);
      g.fillStyle = "#f6b52e";
      g.fillRect(x + 1, 9, 27, 13);
      drawText(g, "BIG", x + 6, 12, 1);
    }
    this.#sprites.draw(g, "icons", 2, 246, 8);
    drawText(g, `${s.hoops}/${s.hoopsTotal}`, 266, 9, 2);
    this.#sprites.draw(g, "icons", 3, 322, 8);
    drawText(g, String(s.iron), 342, 9, 2);
    this.#sprites.draw(g, "icons", 4, 386, 8);
    drawText(g, `${s.rescued}/${s.rescuedTotal}`, 406, 9, 2);
    this.#sprites.draw(g, "ui", muted ? 5 : 4, HUD_BUTTONS.mute.x, HUD_BUTTONS.mute.y);
    this.#sprites.draw(g, "ui", 3, HUD_BUTTONS.pause.x, HUD_BUTTONS.pause.y);
    const b = s.boss;
    const name = stageAt(this.#stage).boss;
    if (!name || b.foe === Foe.nobody || b.mood === Mood.asleep || b.mood === Mood.beaten) return;
    const total = BOSS_HITS[b.foe] ?? 0;
    drawCentred(g, name, 32, 1);
    for (let i = 0; i < total; i++) this.#sprites.draw(g, "icons", i < b.hits ? 0 : 1, VIEW.width / 2 - total * 9 + i * 18, 42);
  }
}
