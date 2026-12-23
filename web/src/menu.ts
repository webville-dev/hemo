import { CREAM, INK, drawText, textWidth } from "./font.ts";
import type { Action } from "./input.ts";
import type { Sprites } from "./sprites.ts";

const RED = "#e0203a";
const WIDTH = 188;
const HEIGHT = 21;
const GAP = 5;

export type Item = {
  label: () => string;
  /** Chosen with Space, Enter, a click or a tap. */
  choose?: () => void;
  /** Turned down or up with left and right. */
  turn?: (by: -1 | 1) => void;
};

/** A column of buttons that works the same with keys, a gamepad, a mouse or a finger. */
export class Menu {
  items: readonly Item[];
  focus = 0;
  #top: number;
  #x: number;
  #width: number;

  constructor(items: readonly Item[], top: number, x = 320, width = WIDTH) {
    this.items = items;
    this.#top = top;
    this.#x = x;
    this.#width = width;
  }

  get focused(): Item | undefined { return this.items[this.focus]; }

  /** Says whether the press did something. */
  act(action: Action): boolean {
    const item = this.focused;
    if (action === "up" || action === "down") {
      this.focus = (this.focus + (action === "down" ? 1 : -1) + this.items.length) % this.items.length;
      return true;
    }
    if ((action === "left" || action === "right") && item?.turn) {
      item.turn(action === "left" ? -1 : 1);
      return true;
    }
    if (action !== "ok" || !item) return false;
    if (item.choose) item.choose();
    else item.turn?.(1);
    return true;
  }

  /** The button under a point, if any. */
  at(x: number, y: number): number | undefined {
    const row = this.items.findIndex((_, i) => Math.abs(x - this.#x) <= this.#width / 2 && y >= this.#y(i) - GAP / 2 && y < this.#y(i) + HEIGHT + GAP / 2);
    return row < 0 ? undefined : row;
  }

  point(x: number, y: number): boolean {
    const row = this.at(x, y);
    if (row === undefined) return false;
    this.focus = row;
    const item = this.items[row];
    // On something that turns, the left half turns it down and the right half up.
    if (item?.turn && !item.choose) item.turn(x < this.#x ? -1 : 1);
    else item?.choose?.();
    return true;
  }

  draw(g: CanvasRenderingContext2D, sprites: Sprites, clock: number): void {
    const left = Math.round(this.#x - this.#width / 2);
    this.items.forEach((item, i) => {
      const y = this.#y(i);
      const on = i === this.focus;
      g.fillStyle = INK;
      g.fillRect(left, y, this.#width, HEIGHT);
      g.fillStyle = on ? RED : "#f3dcb4";
      g.fillRect(left + 2, y + 2, this.#width - 4, HEIGHT - 4);
      g.fillStyle = on ? "#ff6a70" : CREAM;
      g.fillRect(left + 2, y + 2, this.#width - 4, 3);
      const label = item.label();
      const x = Math.round(this.#x - textWidth(label) / 2);
      drawText(g, label, x, y + 8, 1, on ? CREAM : INK, false);
      if (item.turn) {
        drawText(g, "<", left + 8, y + 8, 1, on ? CREAM : INK, false);
        drawText(g, ">", left + this.#width - 13, y + 8, 1, on ? CREAM : INK, false);
      }
      if (on) sprites.draw(g, "icons", 0, left - 20 + 2 * Math.sin(clock * 6), y + 2);
    });
  }

  #y(i: number): number { return this.#top + i * (HEIGHT + GAP); }
}
