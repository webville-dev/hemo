import { Liquid, type Look } from "../web/src/liquid.ts";
import { LOOKS } from "../web/src/looks.ts";
import type { Sprites } from "../web/src/sprites.ts";

export const Face = { looking: 0, blink: 1, happy: 2, thrilled: 3, shocked: 4, squeezed: 5 } as const;
export type Pose = {
  /** Whole screen pixels to each pixel of the drop. */
  scale?: number;
  radius?: number;
  wide?: number;
  tall?: number;
  /** How far its top is pulled out, as in a falling drop. */
  tail?: number;
  wobble?: number;
  face?: number;
  look?: Look;
  turn?: number;
  clock?: number;
};
const POINTS = 32;
const PAGE = 160;

export const RUBY: Look = LOOKS[0]?.look ?? { outline: [74, 12, 38], deep: [150, 12, 40], body: [224, 24, 48], light: [255, 84, 92] };

/** Draws the drop at any size, with the same liquid and faces as in the game. */
export class Hemo {
  #liquid = new Liquid();
  #sprites: Sprites;
  #page = document.createElement("canvas");
  #g: CanvasRenderingContext2D;

  constructor(sprites: Sprites) {
    this.#sprites = sprites;
    this.#page.width = this.#page.height = PAGE;
    const g = this.#page.getContext("2d");
    if (!g) throw new Error("This browser cannot draw");
    this.#g = g;
  }

  draw(g: CanvasRenderingContext2D, x: number, y: number, pose: Pose = {}): void {
    const { scale = 1, radius = 24, wide = 1, tall = 1, tail = 0, wobble = 0.03, face = Face.looking, look = RUBY, turn = 0, clock = 0 } = pose;
    const skin = Array.from({ length: POINTS }, (_, i) => {
      const angle = (i / POINTS) * Math.PI * 2;
      const wave = 1 + wobble * Math.sin(angle * 3 + clock * 9) + wobble * 0.6 * Math.sin(angle * 2 - clock * 7);
      const top = Math.max(0, -Math.sin(angle)) ** 5;
      return { x: Math.cos(angle) * radius * wide * wave * (1 - top * Math.min(0.9, tail)), y: Math.sin(angle) * radius * tall * wave - top * tail * radius };
    });
    this.#g.clearRect(0, 0, PAGE, PAGE);
    this.#liquid.draw(this.#g, skin, PAGE / 2, PAGE / 2, radius * Math.min(wide, tall), false, look, true);
    this.#sprites.draw(this.#g, "faceBig", face, PAGE / 2 - 17 + radius * 0.12, PAGE / 2 - 11 + (tail > 0.3 ? radius * 0.2 : 0));
    g.save();
    g.translate(Math.round(x), Math.round(y));
    if (turn !== 0) g.rotate(turn);
    g.scale(scale, scale);
    g.drawImage(this.#page, -PAGE / 2, -PAGE / 2);
    g.restore();
  }
}
