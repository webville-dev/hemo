type Point = { x: number; y: number };
type Colour = readonly [number, number, number];

const SIZE = 160;
const SHINE: Colour = [255, 244, 236];
const FLASH: Colour = [255, 226, 160];
/** How much darker blood is before it picks up oxygen. */
const WITHOUT_OXYGEN = 0.62;

/** The colours of a drop, from its outline to its lit edge. */
export type Look = { outline: Colour; deep: Colour; body: Colour; light: Colour };

function darker([r, g, b]: Colour): Colour {
  return [Math.round(r * WITHOUT_OXYGEN), Math.round(g * WITHOUT_OXYGEN), Math.round(b * WITHOUT_OXYGEN)];
}

/** Rounds a ring of points by cutting its corners twice. */
function smooth(ring: readonly Point[]): Point[] {
  let points = [...ring];
  for (let pass = 0; pass < 2; pass++) {
    points = points.flatMap((a, i) => {
      const b = points[(i + 1) % points.length] ?? a;
      return [{ x: a.x * 0.75 + b.x * 0.25, y: a.y * 0.75 + b.y * 0.25 }, { x: a.x * 0.25 + b.x * 0.75, y: a.y * 0.25 + b.y * 0.75 }];
    });
  }
  return points;
}

/** Draws the drop's body as shaded pixels, so it matches the sprites whatever shape it takes. */
export class Liquid {
  #canvas = new OffscreenCanvas(SIZE, SIZE);
  #inside = new Uint8Array(SIZE * SIZE);

  draw(g: CanvasRenderingContext2D, skin: readonly Point[], x: number, y: number, radius: number, flash: boolean, look: Look, bright: boolean): void {
    const context = this.#canvas.getContext("2d");
    if (!context) return;
    this.#fill(smooth(skin));
    const deep = bright ? look.deep : darker(look.deep);
    const body = bright ? look.body : darker(look.body);
    const light = bright ? look.light : darker(look.light);
    const image = context.createImageData(SIZE, SIZE);
    const inside = (px: number, py: number) => this.#inside[py * SIZE + px] === 1;
    // The shadow side is what a copy moved up and left leaves uncovered.
    const shade = Math.round(radius * 0.24);
    const shineX = SIZE / 2 - radius * 0.36;
    const shineY = SIZE / 2 - radius * 0.52;
    for (let py = 2; py < SIZE - 2; py++) {
      for (let px = 2; px < SIZE - 2; px++) {
        if (!inside(px, py)) continue;
        const edge = !inside(px - 1, py) || !inside(px + 1, py) || !inside(px, py - 1) || !inside(px, py + 1);
        const across = (px - shineX) / (radius * 0.3);
        const down = (py - shineY) / (radius * 0.16);
        let colour = body;
        if (edge) colour = look.outline;
        else if (flash) colour = FLASH;
        else if ((across + down * 0.35) ** 2 + down ** 2 < 1) colour = SHINE;
        else if (py + shade >= SIZE || px + shade >= SIZE || !inside(px + Math.round(shade * 0.6), py + shade)) colour = deep;
        else if (!inside(px - 2, py - 2) || !inside(px, py - 2)) colour = light;
        image.data.set([...colour, 255], (py * SIZE + px) * 4);
      }
    }
    context.putImageData(image, 0, 0);
    g.drawImage(this.#canvas, Math.round(x) - SIZE / 2, Math.round(y) - SIZE / 2);
  }

  #fill(points: readonly Point[]): void {
    this.#inside.fill(0);
    for (let row = 0; row < SIZE; row++) {
      const y = row + 0.5 - SIZE / 2;
      const crossings: number[] = [];
      points.forEach((a, i) => {
        const b = points[(i + 1) % points.length] ?? a;
        if (a.y <= y !== b.y <= y) crossings.push(a.x + ((y - a.y) / (b.y - a.y)) * (b.x - a.x));
      });
      crossings.sort((a, b) => a - b);
      for (let i = 0; i + 1 < crossings.length; i += 2) {
        const from = Math.max(0, Math.round((crossings[i] ?? 0) + SIZE / 2));
        const to = Math.min(SIZE, Math.round((crossings[i + 1] ?? 0) + SIZE / 2));
        this.#inside.fill(1, row * SIZE + from, row * SIZE + Math.max(from, to));
      }
    }
  }
}
