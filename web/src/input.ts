import type { Device } from "./actors.ts";
import { Button } from "./game.ts";

export type Action = "up" | "down" | "left" | "right" | "ok" | "back" | "pause" | "mute" | "restart";

const HELD: Record<string, number> = {
  ArrowLeft: Button.left, KeyA: Button.left,
  ArrowRight: Button.right, KeyD: Button.right,
  ArrowUp: Button.jump, KeyW: Button.jump, Space: Button.jump, KeyZ: Button.jump,
  ArrowDown: Button.down, KeyS: Button.down, KeyX: Button.down, ShiftLeft: Button.down, ShiftRight: Button.down,
};
const ACTIONS: Record<string, Action> = {
  ArrowUp: "up", KeyW: "up", ArrowDown: "down", KeyS: "down", ArrowLeft: "left", KeyA: "left", ArrowRight: "right", KeyD: "right",
  Space: "ok", Enter: "ok", KeyZ: "ok", Escape: "pause", KeyP: "pause", Backspace: "back", KeyM: "mute", KeyR: "restart",
};
const TOUCH: Record<string, number> = { left: Button.left, right: Button.right, jump: Button.jump, down: Button.down };
/** Standard gamepad buttons and what they do in menus. */
const PAD_ACTIONS: readonly (readonly [number, Action])[] = [[12, "up"], [13, "down"], [14, "left"], [15, "right"], [0, "ok"], [1, "back"], [9, "pause"]];
const STICK_DEAD_ZONE = 0.35;
const STICK_MENU_ZONE = 0.6;

type Handlers = {
  /** A press, once each time. */
  act: (action: Action) => void;
  /** A click or tap at a point of the canvas, from 0 to 1 each way. Says whether something was there. */
  point: (x: number, y: number) => boolean;
  /** The mouse moved over the canvas. */
  hover: (x: number, y: number) => void;
};

/** The buttons held right now and the presses made, from keys, mouse, touch or a gamepad. */
export class Input {
  /** What the player used last, which decides the buttons that signs and menus show. */
  device: Device;
  #handlers: Handlers;
  #screen: HTMLCanvasElement;
  #keys = new Set<string>();
  #touches = new Map<number, number>();
  #padBefore = new Set<Action>();
  #buttons = [...document.querySelectorAll<HTMLButtonElement>("#touch button")];

  constructor(screen: HTMLCanvasElement, handlers: Handlers) {
    this.#screen = screen;
    this.#handlers = handlers;
    this.device = matchMedia("(hover: none) and (pointer: coarse)").matches ? "touch" : "keyboard";
    addEventListener("keydown", (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.code in HELD || e.code in ACTIONS) e.preventDefault();
      if (e.repeat) return;
      this.device = "keyboard";
      this.#keys.add(e.code);
      const action = ACTIONS[e.code];
      if (action) handlers.act(action);
    });
    addEventListener("keyup", (e) => this.#keys.delete(e.code));
    addEventListener("blur", () => this.release());
    addEventListener("pointerdown", (e) => {
      if (e.pointerType !== "mouse") this.device = "touch";
      const [x, y] = this.#place(e);
      // A tap on something in a menu must not also press the game's buttons.
      if (handlers.point(x, y) || e.pointerType === "mouse") return;
      this.#hold(e);
    });
    addEventListener("pointermove", (e) => {
      if (e.pointerType === "mouse") handlers.hover(...this.#place(e));
      else if (this.#touches.has(e.pointerId)) this.#hold(e);
    });
    for (const type of ["pointerup", "pointercancel"] as const) {
      addEventListener(type, (e) => {
        this.#touches.delete(e.pointerId);
        this.#showTouches();
      });
    }
    addEventListener("contextmenu", (e) => e.preventDefault());
  }

  release(): void {
    this.#keys.clear();
    this.#touches.clear();
    this.#showTouches();
  }

  held(): number {
    let held = this.#gamepad();
    for (const code of this.#keys) held |= HELD[code] ?? 0;
    for (const button of this.#touches.values()) held |= button;
    return held;
  }

  /** Browsers only report gamepads when asked, so this must run every frame. */
  poll(): void {
    const now = new Set<Action>();
    for (const pad of navigator.getGamepads()) {
      if (!pad) continue;
      for (const [button, action] of PAD_ACTIONS) if (pad.buttons[button]?.pressed) now.add(action);
      const across = pad.axes[0] ?? 0;
      const down = pad.axes[1] ?? 0;
      if (Math.abs(across) > STICK_MENU_ZONE) now.add(across < 0 ? "left" : "right");
      if (Math.abs(down) > STICK_MENU_ZONE) now.add(down < 0 ? "up" : "down");
    }
    for (const action of now) {
      if (this.#padBefore.has(action)) continue;
      this.device = "gamepad";
      this.#handlers.act(action);
    }
    this.#padBefore = now;
  }

  #place(e: PointerEvent): [number, number] {
    const box = this.#screen.getBoundingClientRect();
    return [(e.clientX - box.left) / box.width, (e.clientY - box.top) / box.height];
  }

  #hold(e: PointerEvent): void {
    // Sliding a thumb from one arrow to the other should switch direction.
    const over = document.elementFromPoint(e.clientX, e.clientY)?.closest<HTMLElement>("[data-button]")?.dataset.button;
    this.#touches.set(e.pointerId, over ? TOUCH[over] ?? 0 : 0);
    this.#showTouches();
  }

  #gamepad(): number {
    let held = 0;
    for (const pad of navigator.getGamepads()) {
      if (!pad) continue;
      const across = pad.axes[0] ?? 0;
      const down = pad.axes[1] ?? 0;
      if (across < -STICK_DEAD_ZONE || pad.buttons[14]?.pressed) held |= Button.left;
      if (across > STICK_DEAD_ZONE || pad.buttons[15]?.pressed) held |= Button.right;
      if (down > STICK_MENU_ZONE || pad.buttons[13]?.pressed || pad.buttons[2]?.pressed) held |= Button.down;
      if (pad.buttons[0]?.pressed || pad.buttons[1]?.pressed) held |= Button.jump;
    }
    return held;
  }

  #showTouches(): void {
    const held = [...this.#touches.values()].reduce((all, button) => all | button, 0);
    for (const button of this.#buttons) button.classList.toggle("held", (held & (TOUCH[button.dataset.button ?? ""] ?? 0)) !== 0);
  }
}
