# Hemo

A 2D platformer about a drop of blood on its way to heal a cut, somewhere between Nokia's *Bounce* and *Super Mario*. The rules and physics are written in [Blood](https://github.com/anomalyco/blood) and run in the browser as WebAssembly.

![The title screen, with Hemo waiting in the bone marrow](docs/title.webp)

[Trailer](#trailer) · [The stages](#the-stages) · [How to play](#how-to-play) · [Run it](#run-it) · [How it is built](#how-it-is-built) · [Work on it](#work-on-it)

## Trailer

[![Hemo running from a blood clot and a crowd of germs](docs/trailer.webp)](https://github.com/webville-dev/hemo/releases/download/trailer/hemo-launch-trailer-1080p.mp4)

Click the picture to get the video: 67 seconds, with sound, 95 MB.

## The stages

Someone has a cut. Hemo is born in the bone marrow and has to reach it, picking up oxygen on the way. The stages follow the route blood really takes.

| 1. Bone marrow | 2. Veins |
|---|---|
| ![Hemo jumping through a hoop above the marrow](docs/marrow.webp) | ![Hemo riding a white blood cell up a vein](docs/veins.webp) |
| Rolling hills. Learn to move, jump and get BIG. | A climb past valves that shut under you. |
| **3. Heart** | **4. Lungs** |
| ![Hemo running through doors that open on the heartbeat](docs/heart.webp) | ![Hemo crossing a gap on bubbles](docs/lungs.webp) |
| Doors and pads that move on the heartbeat. | Wind that breathes in and out, and the first oxygen. |
| **5. Arteries to capillaries** | **6. The wound** |
| ![A rolling clot chasing Hemo downhill](docs/arteries.webp) | ![Hemo jumping at a tower of staph](docs/wound.webp) |
| A chase, then gaps you have to squeeze through. | Everything at once, on platelets and cracking scabs. |

Two of them end with a boss:

| Hookworm, in the heart | Mosquito, at the wound |
|---|---|
| ![The hookworm arching over Hemo](docs/hookworm.webp) | ![Hemo landing on the mosquito while its needle is stuck](docs/mosquito.webp) |

## How to play

Go through every hoop to open the exit, then reach it. Land on most germs to squash them.

| | Keyboard | Gamepad |
|---|---|---|
| Move | Arrows, or A and D | D-pad or left stick |
| Jump, hold to go higher | Space, Up, W or Z | A or B |
| Squeeze flat, or squirt an antibody | Down, S, X or Shift | Down or X |
| Pause | P or Esc | Start |
| Start the stage again | R | |
| Sound on or off | M | |

On a phone or tablet, buttons appear on the screen.

What you find on the way:

- **Blood bag:** makes you BIG. You jump higher and survive a hit, but no longer fit through narrow gaps.
- **B cell:** gives you antibodies to squirt at viruses, which you can't land on.
- **Complement:** ten seconds of bursting every germ you touch.
- **Neutrophil:** a bouncy white blood cell you can ride.
- **Sickle cells:** trapped in bubbles. They are never enemies. Free one for an extra life.
- **Iron:** adds up over the whole game and opens new colors for Hemo.

You have three lives a stage, and each stage has three stars: rescue everyone, collect most of the iron, and lose no lives. Progress is saved in your browser.

| Map | Looks |
|---|---|
| ![The stages on a map of the body](docs/map.webp) | ![Choosing a color for Hemo](docs/looks.webp) |

## Run it

You need Linux or macOS, [Bun](https://bun.sh) and [Blood](https://github.com/anomalyco/blood#install). Blood fetches the version this project uses, 0.0.19, by itself. Only Linux has been tried.

```sh
git clone https://github.com/webville-dev/hemo && cd hemo
bun install
bun run dev
```

Then open http://localhost:4310.

`bun run build` writes the finished game to `dist/`, as plain files any web server can host.

## How it is built

Blood decides everything that happens; TypeScript shows it.

| | Written in | What it does |
|---|---|---|
| `game/` | Blood | Movement, the liquid body, enemies, bosses, stages, lives and checkpoints, 120 steps a second |
| `web/` | TypeScript | Drawing on a 640×360 canvas, menus, sound, music, saving and input |

- **No engine.** The page has no game library or other runtime package. `scripts/build-game` compiles `game/` to one WebAssembly file of about 85 KB, and the page calls it directly.
- **Hemo is a real liquid.** The body is a ring of points on springs with pressure inside, so it squashes, stretches and splashes by itself instead of playing drawn frames.
- **Stages are text.** Each file in `game/stages/` is a map you can read and edit.
- **The sound is code.** Every effect and all the music are made in the browser, with no audio files.
- **The art is AI-generated**, then cut down to pixels and a fixed palette by the scripts in `art/raw/`.

### What is where

```text
game/            the rules, in Blood
  stages/        one map for each stage
web/             the page that draws and plays it
  assets/        the finished sprites
art/             the cast, the art briefs, the original pictures and the scripts that cut them
design/          the stage design and the research behind it
trailer/         the trailer, also drawn in code
scripts/         the WebAssembly build and the stage solver
docs/            the pictures on this page
```

[design/STAGES.md](design/STAGES.md) explains every stage, and [art/CAST.md](art/CAST.md) everyone in it.

## Work on it

```sh
bun run test         # checks, lints and tests the Blood code
bun run typecheck    # checks the TypeScript
bun run build:game   # only the WebAssembly
```

After changing a stage, check that it can still be finished. The solver plays it by searching for button presses:

```sh
bun run build:game && bun scripts/solve.js 3    # a stage from 1 to 6
```

`bun run trailer` makes the trailer. It needs `ffmpeg`, `chromium` and the screen recordings named in `trailer/clips.ts`, which are too large to keep here, so it doesn't run from a fresh copy.
