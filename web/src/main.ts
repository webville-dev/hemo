import { App } from "./app.ts";
import { Game } from "./game.ts";
import { VIEW } from "./scene.ts";
import { Sprites } from "./sprites.ts";

function element<T extends Element>(selector: string, type: new () => T): T {
  const found = document.querySelector(selector);
  if (!(found instanceof type)) throw new Error(`The page is missing ${selector}`);
  return found;
}

async function start(): Promise<void> {
  const screen = element("#screen", HTMLCanvasElement);
  const loading = element("#loading", HTMLProgressElement);
  const page = document.createElement("canvas");
  page.width = VIEW.width;
  page.height = VIEW.height;
  const g = page.getContext("2d");
  const out = screen.getContext("2d");
  if (!g || !out) throw new Error("This browser cannot draw the game");

  const fit = () => {
    const scale = Math.min(innerWidth / VIEW.width, innerHeight / VIEW.height);
    // Enlarge by whole pixels first, then let the browser shrink to fit, so every pixel looks the same size.
    const whole = Math.max(1, Math.ceil(scale * devicePixelRatio));
    screen.width = VIEW.width * whole;
    screen.height = VIEW.height * whole;
    screen.style.width = `${VIEW.width * scale}px`;
    screen.style.height = `${VIEW.height * scale}px`;
  };
  addEventListener("resize", fit);
  fit();

  const [game, sprites] = await Promise.all([Game.load(), Sprites.load((share) => { loading.value = share; })]);
  loading.remove();
  const app = new App(game, g, screen, sprites, element("#status", HTMLElement), element("#touch", HTMLElement));

  let before = performance.now();
  const frame = (now: number) => {
    app.frame((now - before) / 1000);
    before = now;
    out.imageSmoothingEnabled = false;
    out.drawImage(page, 0, 0, screen.width, screen.height);
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

start().catch((error: unknown) => {
  console.error(error);
  const message = document.createElement("p");
  message.style.cssText = "position:fixed;inset:auto 0 40%;text-align:center;color:#fff0cf;font:18px system-ui";
  message.textContent = "The game could not start. Reload the page to try again.";
  document.body.append(message);
});
