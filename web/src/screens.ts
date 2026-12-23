import { drawKey, keyWidth, type Device } from "./actors.ts";
import stops from "../assets/map-stops.json";
import { CREAM, INK, drawCentred, drawText, textWidth } from "./font.ts";
import { LOOKS } from "./looks.ts";
import { Liquid } from "./liquid.ts";
import { countStars, starsFor, type Run, type Save } from "./save.ts";
import type { Sprites } from "./sprites.ts";
import { STAGES, stageAt } from "./stages.ts";

type G = CanvasRenderingContext2D;
const GOLD = "#ffd34d";
export const RED = "#ff4a55";
const STOP_REACH = 20;
const TEXT_LEFT = 14;

export function time(seconds: number): string {
  return `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, "0")}`;
}

export function shade(g: G, strength = 0.5): void {
  g.fillStyle = `rgb(58 16 48 / ${strength})`;
  g.fillRect(0, 0, g.canvas.width, g.canvas.height);
}

export function panel(g: G, x: number, y: number, width: number, height: number): void {
  g.fillStyle = INK;
  g.fillRect(x, y, width, height);
  g.fillStyle = "#c98a63";
  g.fillRect(x + 2, y + 2, width - 4, height - 4);
  g.fillStyle = "#ffe9c6";
  g.fillRect(x + 4, y + 4, width - 8, height - 8);
}

function plain(g: G, text: string, x: number, y: number, scale = 1): void {
  drawText(g, text, x, y, scale, INK, false);
}

/** A resting drop, for the menus. */
const rest = Array.from({ length: 32 }, (_, i) => ({ x: Math.cos((i / 32) * Math.PI * 2), y: Math.sin((i / 32) * Math.PI * 2) }));
const liquid = new Liquid();
export function drawHemo(g: G, sprites: Sprites, x: number, y: number, look: number, clock: number): void {
  const wobble = Math.sin(clock * 5) * 0.06;
  liquid.draw(g, rest.map((p) => ({ x: p.x * 14 * (1 - wobble), y: p.y * 14 * (1 + wobble) })), x, y, 14, false, (LOOKS[look] ?? LOOKS[0]!).look, true);
  sprites.draw(g, "face", clock % 3 < 0.12 ? 1 : 2, x - 8, y - 7);
}

/** The picture of the body, with one stop for each stage. */
export function drawMap(g: G, sprites: Sprites, save: Save, chosen: number, clock: number): void {
  sprites.draw(g, "map", 0, 0, 0);
  drawText(g, "STAGES", TEXT_LEFT, 14, 3);
  stops.forEach((stop, i) => {
    const stage = i + 1;
    const open = stage <= save.opened;
    const best = save.best(stage);
    const { x, y } = stop;
    if (stage === chosen) {
      g.fillStyle = Math.floor(clock * 4) % 2 ? CREAM : GOLD;
      g.beginPath();
      g.arc(x, y, 17, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = INK;
    g.beginPath();
    g.arc(x, y, 14, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = !open ? "#a08a94" : best ? "#e0203a" : "#f6b52e";
    g.beginPath();
    g.arc(x, y, 12, 0, Math.PI * 2);
    g.fill();
    if (open) drawText(g, String(stage), x - 4, y - 7, 2, CREAM, false);
    else sprites.draw(g, "ui", 2, x - 8, y - 8);
    const stars = countStars(best);
    for (let k = 0; k < stars; k++) {
      g.fillStyle = INK;
      g.fillRect(x - stars * 4 + k * 8, y + 14, 7, 7);
      g.fillStyle = GOLD;
      g.fillRect(x - stars * 4 + k * 8 + 1, y + 15, 5, 5);
    }
  });
  const at = stops[chosen - 1];
  if (at) drawHemo(g, sprites, at.x, at.y - 30 + 2 * Math.sin(clock * 4), save.look, clock);

  const best = save.best(chosen);
  panel(g, 10, 48, 186, 142);
  plain(g, `STAGE ${chosen}`, 24, 62);
  plain(g, stageAt(chosen).name, 24, 76, textWidth(stageAt(chosen).name, 2) > 160 ? 1 : 2);
  drawStars(g, sprites, 24, 100, best);
  if (best) {
    plain(g, `BEST TIME  ${time(best.time)}`, 24, 150);
    plain(g, `MOST IRON  ${best.mostIron}`, 24, 164);
  }
}

export function stopAt(x: number, y: number): number | undefined {
  const i = stops.findIndex((stop) => Math.hypot(stop.x - x, stop.y - y) <= STOP_REACH);
  return i < 0 ? undefined : i + 1;
}

function drawStars(g: G, sprites: Sprites, x: number, y: number, best: { rescued: boolean; iron: boolean; unharmed: boolean } | undefined): void {
  const rows = [["RESCUE EVERYONE", best?.rescued], ["COLLECT MOST IRON", best?.iron], ["LOSE NO LIVES", best?.unharmed]] as const;
  rows.forEach(([label, earned], i) => {
    sprites.draw(g, "ui", earned ? 0 : 1, x, y + i * 16 - 4);
    plain(g, label, x + 22, y + i * 16);
  });
}

type Row = { does: string; keys: Record<Device, readonly string[]> };
const CONTROLS: readonly Row[] = [
  { does: "MOVE", keys: { keyboard: ["<", ">"], gamepad: ["<", ">"], touch: ["<", ">"] } },
  { does: "JUMP. HOLD TO GO HIGHER", keys: { keyboard: ["SPACE", "^"], gamepad: ["A"], touch: ["^"] } },
  { does: "SQUEEZE FLAT", keys: { keyboard: ["|"], gamepad: ["|", "X"], touch: ["|"] } },
  { does: "SQUIRT AN ANTIBODY, WITH A B CELL", keys: { keyboard: ["|"], gamepad: ["|", "X"], touch: ["|"] } },
  { does: "PAUSE", keys: { keyboard: ["P", "ESC"], gamepad: ["START"], touch: ["TOP RIGHT"] } },
  { does: "START THE STAGE AGAIN", keys: { keyboard: ["R"], gamepad: [], touch: [] } },
  { does: "SOUND ON OR OFF", keys: { keyboard: ["M"], gamepad: [], touch: ["TOP RIGHT"] } },
];

export function drawControls(g: G, device: Device): void {
  shade(g, 0.55);
  drawCentred(g, "CONTROLS", 34, 4);
  panel(g, 110, 80, 420, 206);
  CONTROLS.filter((row) => row.keys[device].length > 0).forEach((row, i) => {
    const y = 97 + i * 25;
    const keys = row.keys[device];
    let x = 236 - keys.reduce((sum, key) => sum + keyWidth(key) + 4, 0);
    for (const key of keys) x += drawKey(g, key, x, y - 6) + 4;
    plain(g, row.does, 252, y);
  });
}

/** Counts up to the results over the first moments of the screen. */
export function drawResults(g: G, sprites: Sprites, run: Run, record: boolean, shown: number): number {
  shade(g, 0.5);
  drawCentred(g, "STAGE CLEAR!", 34, 4);
  panel(g, 170, 78, 300, 142);
  const stars = starsFor(run);
  const rows = [
    { icon: ["icons", 4] as const, label: "RESCUED", value: `${run.rescued}/${run.rescuedTotal}`, star: stars.rescued },
    { icon: ["icons", 3] as const, label: "IRON", value: `${run.iron}/${run.ironTotal}`, star: stars.iron },
    { icon: ["icons", 0] as const, label: run.unharmed ? "NO LIVES LOST" : "LIVES LOST", value: "", star: stars.unharmed },
  ];
  let popped = 0;
  rows.forEach((row, i) => {
    const y = 92 + i * 28;
    if (shown < 0.35 + i * 0.4) return;
    sprites.draw(g, row.icon[0], row.icon[1], 188, y);
    plain(g, row.label, 214, y + 5);
    plain(g, row.value, 400 - textWidth(row.value), y + 5);
    sprites.draw(g, "ui", row.star ? 0 : 1, 430, y);
    if (row.star) popped++;
  });
  sprites.draw(g, "ui", 6, 188, 182);
  plain(g, `TIME ${time(run.time)}`, 214, 187);
  if (record) plain(g, "NEW BEST!", 440 - textWidth("NEW BEST!"), 187);
  return popped;
}

export function drawEnding(g: G, sprites: Sprites, save: Save, shown: number): void {
  sprites.draw(g, "ending", 0, 0, 0);
  drawCentred(g, shown < 3 ? "ALL BETTER." : "THANK YOU, HEMO!", 24, 4);
  if (shown > 4) drawCentred(g, `${save.stars} OF ${STAGES.length * 3} STARS   ${save.iron} IRON`, 330, 2);
}
