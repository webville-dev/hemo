import type { Device } from "./actors.ts";
import { drawCentred, drawText } from "./font.ts";
import { Button, Phase, STEP, type Game, type GameEvent, type Snapshot } from "./game.ts";
import { Input, type Action } from "./input.ts";
import { LOOKS } from "./looks.ts";
import { Menu, type Item } from "./menu.ts";
import { Music, type TuneName } from "./music.ts";
import { LOUDEST, Save, type Run, type TouchButtons } from "./save.ts";
import { HUD_BUTTONS, Scene, VIEW } from "./scene.ts";
import { RED, drawControls, drawEnding, drawHemo, drawMap, drawResults, panel, shade, stopAt } from "./screens.ts";
import { Sound } from "./sound.ts";
import type { Sprites } from "./sprites.ts";
import { STAGES, stageAt } from "./stages.ts";

const LONGEST_FRAME = 0.1;
const NOTICE_TIME = 1.8;
const TITLE_CARD_TIME = 2.2;
/** How long the winning or losing moment plays before its screen comes up. */
const WON_WAIT = 1.4;
const OVER_WAIT = 0.9;
/** Seconds between the heart's squeezes, before and after it quickens. Matches `rhythm` in `game/world.blood`. */
const HEART_BAR = 1.8;
const HEART_BAR_QUICK = HEART_BAR / 1.3;
const HEART = 3;
const CAPILLARIES_FROM = 96 * 32;
const SHAKES: Partial<Record<GameEvent, number>> = { hurt: 5, died: 7, bumped: 2, squashed: 2, jammed: 9, bossHit: 5, bossBeaten: 8, bossWoke: 4 };
const SPOKEN: Partial<Record<GameEvent, string>> = {
  grew: "You are big", hurt: "Hit", died: "You lost a life", rescued: "Sickle cell rescued. Extra life",
  checkpoint: "Checkpoint", opened: "The exit is open", won: "Stage clear", over: "Game over",
  armed: "You can squirt antibodies", starred: "Nothing can hurt you for ten seconds", oxygen: "You picked up oxygen",
  dizzy: "Left and right are swapped", bossWoke: "Something is coming", bossBeaten: "You won the fight",
};
const TUNES: readonly TuneName[] = ["marrow", "veins", "heart", "lungs", "arteries", "wound"];

type Screen = "title" | "map" | "looks" | "controls" | "settings" | "erase" | "play" | "paused" | "results" | "over" | "ending";

/** The screens each one goes back to. */
const OPENED_FROM: Partial<Record<Screen, readonly Screen[]>> = {
  controls: ["title", "paused"], settings: ["title", "paused"], looks: ["title"], erase: ["settings"],
};

/** Everything around the stages: menus, the map, saving, and turning presses into play. */
export class App {
  #game: Game;
  #g: CanvasRenderingContext2D;
  #sprites: Sprites;
  #scene: Scene;
  #save = new Save();
  #sound = new Sound();
  #music = new Music(this.#sound);
  #input: Input;
  #status: HTMLElement;
  #touch: HTMLElement;
  #calm = matchMedia("(prefers-reduced-motion: reduce)");

  #screen: Screen = "title";
  /** Where Controls and Settings go back to. */
  #behind: Screen = "title";
  #menu: Menu | undefined;
  /** The row last used on the screens that open others, so coming back lands on it. */
  #rows = new Map<Screen, number>();
  #shown = 0;
  #clock = 0;

  #stage = 1;
  #state: Snapshot;
  #owed = 0;
  #shake = 0;
  #unharmed = true;
  #quick = false;
  #notice = { text: "", left: 0 };
  #run: Run | undefined;
  #record = false;
  #popped = 0;
  // The press that starts or restarts a stage should not also jump.
  #ignoreJump = false;

  constructor(game: Game, g: CanvasRenderingContext2D, screen: HTMLCanvasElement, sprites: Sprites, status: HTMLElement, touch: HTMLElement) {
    this.#game = game;
    this.#g = g;
    this.#sprites = sprites;
    this.#scene = new Scene(g, sprites);
    this.#status = status;
    this.#touch = touch;
    this.#scene.open(1, game.map);
    this.#state = game.read();
    this.#input = new Input(screen, {
      act: (action) => this.#act(action),
      point: (x, y) => this.#point(x * VIEW.width, y * VIEW.height),
      hover: (x, y) => this.#hover(x * VIEW.width, y * VIEW.height),
    });
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) return;
      if (this.#screen === "play") this.#show("paused");
      this.#sound.sleep();
    });
    this.#applySettings();
    this.#show("title");
  }

  frame(passed: number): void {
    const step = Math.min(passed, LONGEST_FRAME);
    this.#clock += step;
    this.#shown += step;
    this.#input.poll();
    if (this.#screen === "play" || this.#screen === "results" || this.#screen === "over") this.#play(step);
    this.#music.update();
    this.#draw();
  }

  // Moving between screens

  #show(screen: Screen): void {
    const from = this.#screen;
    if (this.#menu) this.#rows.set(from, this.#menu.focus);
    this.#screen = screen;
    this.#shown = 0;
    this.#menu = this.#menuFor(screen);
    if (this.#menu && OPENED_FROM[from]?.includes(screen)) this.#menu.focus = this.#rows.get(screen) ?? 0;
    this.#showTouchButtons();
    this.#music.play(this.#tuneFor(screen));
    this.#announce();
  }

  #open(screen: "controls" | "settings"): void {
    this.#behind = this.#screen;
    this.#show(screen);
  }

  #start(stage: number): void {
    this.#stage = stage;
    this.#game.open(stage);
    this.#scene.open(stage, this.#game.map);
    this.#state = this.#game.read();
    this.#owed = 0;
    this.#shake = 0;
    this.#unharmed = true;
    this.#quick = false;
    this.#notice.left = 0;
    this.#run = undefined;
    this.#ignoreJump = true;
    this.#show("play");
  }

  /** Back to the title, with the marrow behind it again. */
  #title(): void {
    if (this.#stage !== 1 || this.#screen !== "title") {
      this.#stage = 1;
      this.#game.open(1);
      this.#scene.open(1, this.#game.map);
      this.#state = this.#game.read();
    }
    this.#show("title");
  }

  #menuFor(screen: Screen): Menu | undefined {
    const go = (label: string, choose: () => void): Item => ({ label: () => label, choose });
    const back = go("BACK", () => this.#back());
    switch (screen) {
      case "title": {
        const begun = this.#save.opened > 1 || this.#save.best(1) !== undefined;
        return new Menu([
          go(begun ? "CONTINUE" : "PLAY", () => (begun ? this.#toMap() : this.#start(1))),
          ...(begun ? [go("LOOKS", () => this.#show("looks"))] : []),
          go("CONTROLS", () => this.#open("controls")),
          go("SETTINGS", () => this.#open("settings")),
        ], begun ? 206 : 220);
      }
      case "paused":
        return new Menu([
          go("RESUME", () => this.#resume()),
          go("RESTART STAGE", () => this.#start(this.#stage)),
          go("CONTROLS", () => this.#open("controls")),
          go("SETTINGS", () => this.#open("settings")),
          go("STAGES", () => this.#toMap()),
        ], 136);
      case "results": {
        const last = this.#stage === STAGES.length;
        return new Menu([
          last ? go("THE END", () => this.#show("ending")) : go("NEXT STAGE", () => this.#start(this.#stage + 1)),
          go("PLAY AGAIN", () => this.#start(this.#stage)),
          go("STAGES", () => this.#toMap()),
        ], 234);
      }
      case "over":
        return new Menu([go("TRY AGAIN", () => this.#start(this.#stage)), go("STAGES", () => this.#toMap())], 222);
      case "ending":
        return undefined;
      case "controls":
        return new Menu([back], 304);
      case "looks": {
        const menu = new Menu([...LOOKS.map((look, i): Item => ({
          label: () => (this.#save.iron >= look.iron ? look.name : `${look.iron} IRON`),
          choose: () => { if (this.#save.iron >= look.iron) this.#save.look = i; else this.#sound.play("locked"); },
        })), back], 118, 230);
        menu.focus = this.#save.look;
        return menu;
      }
      case "settings": {
        const { settings } = this.#save;
        const level = (name: string, key: "music" | "sounds"): Item => ({
          label: () => `${name}  ${settings[key] === 0 ? "OFF" : settings[key]}`,
          turn: (by) => { settings[key] = Math.max(0, Math.min(LOUDEST, settings[key] + by)); this.#applySettings(); },
        });
        const touches: readonly TouchButtons[] = ["auto", "on", "off"];
        return new Menu([
          level("MUSIC", "music"),
          level("SOUNDS", "sounds"),
          { label: () => `SCREEN SHAKE  ${settings.shake ? "ON" : "OFF"}`, turn: () => { settings.shake = !settings.shake; this.#applySettings(); } },
          {
            label: () => `TOUCH BUTTONS  ${settings.touch}`,
            turn: (by) => { settings.touch = touches[(touches.indexOf(settings.touch) + by + touches.length) % touches.length] ?? "auto"; this.#applySettings(); },
          },
          go("FULL SCREEN", () => this.#fullScreen()),
          go("ERASE PROGRESS", () => this.#show("erase")),
          back,
        ], 104, 320, 220);
      }
      case "erase": {
        const menu = new Menu([
          go("ERASE", () => { this.#save.erase(); this.#behind = "title"; this.#title(); }),
          go("KEEP", () => this.#show("settings")),
        ], 190);
        menu.focus = 1;
        return menu;
      }
      case "map":
        return new Menu([go("PLAY", () => this.#start(this.#stage)), go("BACK", () => this.#title())], 204, 111, 170);
      case "play":
        return undefined;
    }
  }

  #toMap(): void {
    this.#stage = Math.min(this.#screen === "title" ? this.#save.opened : this.#stage, this.#save.opened);
    this.#show("map");
  }

  #resume(): void {
    this.#ignoreJump = true;
    this.#show("play");
    this.#shown = TITLE_CARD_TIME;
  }

  #back(): void {
    switch (this.#screen) {
      case "controls": case "settings": this.#show(this.#behind); break;
      case "erase": this.#show("settings"); break;
      case "looks": case "map": case "ending": this.#title(); break;
      case "paused": this.#resume(); break;
      case "over": case "results": this.#toMap(); break;
      case "title": case "play": break;
    }
  }

  // Presses

  #act(action: Action): void {
    this.#sound.wake();
    if (action === "mute") { this.#mute(); return; }
    if (this.#screen === "play") {
      if (action === "pause") this.#show("paused");
      if (action === "restart") this.#start(this.#stage);
      return;
    }
    if (action === "pause" || action === "back") { this.#sound.play("move"); this.#back(); return; }
    if (this.#screen === "ending") {
      if (action === "ok" && this.#shown > 1) this.#title();
      return;
    }
    if (this.#screen === "map" && (action === "left" || action === "right")) { this.#choose(this.#stage + (action === "right" ? 1 : -1)); return; }
    if (!this.#ready()) return;
    if (this.#menu?.act(action)) {
      this.#sound.play(action === "ok" ? "choose" : "move");
      this.#announce();
    }
  }

  /** The results and Game over wait a moment, so a held jump does not skip them. */
  #ready(): boolean {
    return (this.#screen !== "results" && this.#screen !== "over") || this.#shown > 0.4;
  }

  #choose(stage: number): void {
    if (stage < 1 || stage > this.#save.opened) { this.#sound.play("locked"); return; }
    this.#stage = stage;
    this.#sound.play("move");
    this.#announce();
  }

  #point(x: number, y: number): boolean {
    this.#sound.wake();
    if (this.#screen === "play") {
      for (const [name, button] of Object.entries(HUD_BUTTONS)) {
        if (x < button.x - 4 || x > button.x + button.size + 4 || y > button.y + button.size + 8) continue;
        if (name === "pause") this.#show("paused");
        else this.#mute();
        return true;
      }
      return false;
    }
    if (this.#screen === "ending") { if (this.#shown > 1) this.#title(); return true; }
    if (this.#screen === "map") {
      const stage = stopAt(x, y);
      if (stage !== undefined) {
        // A second tap on the same stop plays it.
        if (stage === this.#stage) this.#start(stage);
        else this.#choose(stage);
        return true;
      }
    }
    if (this.#ready() && this.#menu?.point(x, y)) this.#sound.play("choose");
    return true;
  }

  #hover(x: number, y: number): void {
    const row = this.#menu?.at(x, y);
    if (this.#menu && row !== undefined) this.#menu.focus = row;
  }

  #mute(): void {
    this.#save.settings.muted = !this.#save.settings.muted;
    this.#applySettings();
  }

  #fullScreen(): void {
    const change = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    change.catch((error: unknown) => console.warn("The browser refused to change full screen", error));
  }

  #applySettings(): void {
    const { settings } = this.#save;
    this.#sound.muted = settings.muted;
    this.#sound.volume.music = settings.music / LOUDEST;
    this.#sound.volume.sounds = settings.sounds / LOUDEST;
    this.#save.keep();
    this.#showTouchButtons();
  }

  #showTouchButtons(): void {
    const { touch } = this.#save.settings;
    const wanted = touch === "on" || (touch === "auto" && this.#input.device === "touch");
    this.#touch.hidden = !(wanted && this.#screen === "play");
  }

  // Play

  #play(passed: number): void {
    this.#owed += passed;
    let held = this.#screen === "play" ? this.#input.held() : 0;
    if ((held & Button.jump) === 0) this.#ignoreJump = false;
    if (this.#ignoreJump) held &= ~Button.jump;
    const events = new Set<GameEvent>();
    while (this.#owed >= STEP) {
      for (const event of this.#game.step(held)) events.add(event);
      this.#owed -= STEP;
    }
    this.#state = this.#game.read();
    for (const event of events) this.#react(event);
    this.#shake = Math.max(0, this.#shake - passed * 18);
    this.#notice.left = Math.max(0, this.#notice.left - passed);
    if (this.#screen !== "play") return;
    if (this.#touch.hidden === (this.#input.device === "touch")) this.#showTouchButtons();
    this.#music.play(this.#tuneFor("play"));
    if (this.#state.phase === Phase.won && this.#state.phaseTime > WON_WAIT) this.#show("results");
    if (this.#state.phase === Phase.over && this.#state.phaseTime > OVER_WAIT) this.#show("over");
  }

  #tuneFor(screen: Screen): TuneName | undefined {
    if (screen === "over" || screen === "results") return undefined;
    if (screen === "play" || screen === "paused" || ((screen === "controls" || screen === "settings") && this.#behind === "paused")) {
      const { boss, x, phase } = this.#state;
      if (phase === Phase.won || phase === Phase.over) return undefined;
      const fighting = boss.foe !== 0 && boss.mood > 0 && boss.mood < 6;
      // The heart keeps its own beat even in the fight.
      if (fighting && this.#stage !== HEART) return "boss";
      if (this.#stage === 5 && x > CAPILLARIES_FROM) return "capillaries";
      return TUNES[this.#stage - 1];
    }
    return "title";
  }

  #react(event: GameEvent): void {
    const now = this.#state;
    this.#sound.play(event);
    if (this.#save.settings.shake && !this.#calm.matches) this.#shake = Math.max(this.#shake, SHAKES[event] ?? 0);
    const spoken = SPOKEN[event];
    if (spoken) this.#status.textContent = spoken;
    const say = (text: string) => { this.#notice = { text, left: NOTICE_TIME }; };
    switch (event) {
      case "died": this.#unharmed = false; break;
      case "opened": say("THE EXIT IS OPEN"); break;
      case "rescued": say("RESCUED! EXTRA LIFE"); break;
      case "oxygen": say("OXYGEN!"); break;
      case "starred": say("UNSTOPPABLE!"); break;
      case "armed": say("ANTIBODIES!"); break;
      case "dizzy": say("DIZZY!"); break;
      case "checkpoint": if (this.#stage === HEART) this.#quick = true; break;
      case "pulseOn": this.#music.pulse(this.#quick ? HEART_BAR_QUICK : HEART_BAR); break;
      case "locked": {
        const missing = now.hoopsTotal - now.hoops;
        say(missing > 0 ? `${missing} HOOP${missing === 1 ? "" : "S"} LEFT` : `BEAT THE ${stageAt(this.#stage).boss ?? "BOSS"} FIRST`);
        break;
      }
      case "won":
        this.#run = {
          iron: now.iron, ironTotal: now.ironTotal, rescued: now.rescued, rescuedTotal: now.rescuedTotal,
          time: now.clock - now.phaseTime, unharmed: this.#unharmed,
        };
        this.#popped = 0;
        this.#record = this.#save.finish(this.#stage, this.#run);
        break;
    }
  }

  /** Tells screen readers what is in focus. */
  #announce(): void {
    if (this.#screen === "play") { this.#status.textContent = `Stage ${this.#stage}: ${stageAt(this.#stage).name.toLowerCase()}`; return; }
    const focused = this.#menu?.focused?.label().toLowerCase() ?? "";
    this.#status.textContent = this.#screen === "map" ? `Stage ${this.#stage}: ${stageAt(this.#stage).name.toLowerCase()}. ${focused}` : focused;
  }

  // Drawing

  #draw(): void {
    const g = this.#g;
    const device: Device = this.#input.device;
    const world = (counters: boolean) => this.#scene.draw(
      // Coins would show through the words on the title.
      counters ? this.#state : { ...this.#state, clock: this.#clock, things: this.#state.things.filter((t) => t.kind !== "coin" && t.kind !== "stemCell" && t.kind !== "sign") },
      this.#shake,
      { look: (LOOKS[this.#save.look] ?? LOOKS[0]!).look, device, muted: this.#save.settings.muted, counters },
    );
    const playing = this.#screen === "play" || this.#screen === "paused" || this.#screen === "results" || this.#screen === "over" || this.#behindPlay();
    if (this.#screen === "map") drawMap(g, this.#sprites, this.#save, this.#stage, this.#clock);
    else if (this.#screen === "ending") drawEnding(g, this.#sprites, this.#save, this.#shown);
    else world(playing);

    switch (this.#screen) {
      case "title":
        this.#sprites.draw(g, "logo", 0, 140, 62 + 3 * Math.sin(this.#clock * 1.6));
        break;
      case "play": this.#overPlay(); break;
      case "paused":
        shade(g);
        drawCentred(g, "PAUSED", 80, 5);
        break;
      case "over":
        shade(g, 0.6);
        drawCentred(g, "GAME OVER", 86, 5, RED);
        this.#sprites.draw(g, "puddle", this.#clock % 2.6 < 0.15 ? 1 : 0, 272, 158);
        break;
      case "results": {
        if (!this.#run) break;
        const popped = drawResults(g, this.#sprites, this.#run, this.#record, this.#shown);
        if (popped > this.#popped) this.#sound.play("star");
        this.#popped = popped;
        break;
      }
      case "controls": drawControls(g, device); break;
      case "settings":
        shade(g, 0.55);
        drawCentred(g, "SETTINGS", 48, 4);
        break;
      case "erase":
        shade(g, 0.65);
        drawCentred(g, "ERASE PROGRESS?", 90, 3);
        drawCentred(g, "EVERY STAGE, STAR AND LOOK STARTS OVER.", 136);
        break;
      case "looks": {
        shade(g, 0.55);
        drawCentred(g, "LOOKS", 40, 4);
        drawCentred(g, `${this.#save.iron} IRON COLLECTED`, 84);
        panel(g, 366, 118, 110, 98);
        g.save();
        g.translate(421, 168);
        g.scale(2, 2);
        g.imageSmoothingEnabled = false;
        const focus = this.#menu?.focus ?? 0;
        drawHemo(g, this.#sprites, 0, 0, focus < LOOKS.length ? focus : this.#save.look, this.#clock);
        g.restore();
        if (focus < LOOKS.length) this.#sprites.draw(g, "ui", focus === this.#save.look ? 9 : this.#save.iron < (LOOKS[focus]?.iron ?? 0) ? 2 : 7, 413, 196);
        break;
      }
      case "map": case "ending": break;
    }
    if (this.#screen !== "results" || this.#shown > 1.6) this.#menu?.draw(g, this.#sprites, this.#clock);
  }

  #behindPlay(): boolean {
    return (this.#screen === "controls" || this.#screen === "settings" || this.#screen === "erase") && this.#behind === "paused";
  }

  #overPlay(): void {
    const g = this.#g;
    if (this.#shown < TITLE_CARD_TIME) {
      const slide = Math.max(0, 1 - this.#shown * 5) * -80 + Math.max(0, this.#shown - TITLE_CARD_TIME + 0.25) * -400;
      drawCentred(g, `STAGE ${this.#stage}`, Math.round(96 + slide), 2);
      drawCentred(g, stageAt(this.#stage).name, Math.round(120 + slide), 4);
    } else if (this.#notice.left > 0) drawCentred(g, this.#notice.text, 66, 2);
    if (this.#state.dizzy > 0) drawText(g, "< >", 304, 90, 2, "#d9a6ff");
  }
}
