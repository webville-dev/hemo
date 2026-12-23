# Assets for all six stages

You are one of three pixel artists finishing this game's art at the same time. Your task message says which part is yours. A developer is building the stages right now and loads your files by the exact names, frame sizes and frame orders below.

## Look

The client loves the finished first stage. Everything new must look like the same game:

- `demo-screens.png`: the finished first stage. This is the standard to meet.
- `asset-sheet.png` and `../web/assets/*.png`: its sprites. Use them as reference images.
- `chosen-direction.png`: where the look came from. `CAST.md`: who is who. `../design/STAGES.md`: what each stage is and how it plays.

Sunny 16-bit pixel art, dark plum outlines (#3d1230 family), cheerful faces, chunky readable shapes. Each stage has its own colours and shapes, so a glance tells you which one it is. Never gory, never clinical, no slime, no dithering, no blur. Nothing that resembles Mario's bricks, item blocks, pipes, goombas or star. Blood is dark red or bright red, never blue. Backgrounds stay paler and lower in contrast than the ground, and ground and hazards must stand out from them at once.

## How to make them

1. Design with your image generation tool (Nano Banana 3), giving it the reference images above. One subject per image, on a flat background colour that appears nowhere in the subject.
2. Turn each design into real pixel art: cut out the background, reduce to the exact size, limit the colours, clean stray pixels and broken outlines. One image pixel is one game pixel. Transparency is fully on or fully off.
3. In animations the character keeps its size, place and ground line in every frame. If generated frames drift, build them from one good drawing by moving its parts.
4. Look at every file enlarged 4x with nearest-neighbour before calling it done. Redo anything blurry, muddy, off-centre, cropped, mirrored down the middle, or with a visible seam.

The scripts in `raw/` made the first stage's files. Reuse them.

The game draws at 640x360. A ground tile is 32x32. Hemo is about 28 wide, or 44 when BIG. Frames run left to right with no gaps. Characters face right and stand on the bottom edge of their frame, unless the table says otherwise.

## Themes

A theme is a folder in `../web/assets/` with these files, all matching the first stage's files of the same name:

| File | Size | Notes |
|---|---|---|
| `sky.png` | 640x360 | Opaque |
| `far.png` | 1280x200 | Distant scenery, on the bottom of the screen. Repeats left to right with no seam |
| `near.png` | 1280x280 | Nearer scenery, on the bottom of the screen, still pale. Repeats left to right with no seam |
| `bone.png` | 256x256 | What the ground is made of. Repeats both ways. Opaque |
| `terrain.png` | 32x32, 12 frames | Edges only, transparent where `bone.png` should show: top-left corner, top A, top B, top-right corner, left wall, inside A, inside B, right wall, inside C, underside left, underside middle, underside right. The walkable top edge must be clearly lighter |
| `ledge.png` | 32x24, 3 frames | Floating ledge you can jump up through: left end, middle, right end |
| `moss.png` | 32x24, 3 frames | Small plants or decoration growing on the ground |

`veins` is a climb, so its `far.png` and `near.png` are **640x720 and repeat top to bottom** instead. `near.png` there is scenery on the left and right thirds with an open middle.

| Theme | Colours and shapes |
|---|---|
| `veins` | Tall canyon. Plum and slate-rose rock, cream valve flaps in the distance, big soft muscle pillars, dusky pink light from above |
| `heart` | Cathedral. Coral and terracotta halls, gold arches, pale tendon strings like organ pipes, warm light through round windows |
| `lungs` | Sky islands. Pale blue and mint sky, puffy clusters of air sacs like balloons, rosy net-like vessels wrapped round them. Ground is soft rosy coral with a mint-white top |
| `arteries` | Speedway. Scarlet walls banded with creamy gold elastic rings, sweeping curves, strong sense of speed to the right |
| `capillaries` | Glowing glass tunnels. Honey and amber translucent walls like stained glass, warm garden-like tissue behind them |
| `wound` | Outdoors at last. Big golden evening sky seen past a coral cliff, fibrin ropes like rigging, caramel scab crust as ground |

## Sprites

Save these in `../web/assets/`.

### Part A

Themes `veins` and `heart`, and:

| File | Frame | Frames |
|---|---|---|
| `valve.png` | 96x40 | 3: vein valve flap closed (flat, a floor you stand on, its walkable top at y=8), half open, open (both flaps hanging up and aside) |
| `valve-weak.png` | 96x40 | 3: the same, thinner with an amber rim, so you can tell it will not hold for long |
| `muscle.png` | 32x64 | 2: muscle bulging from a wall on the left edge, relaxed, squeezing. Repeats top to bottom |
| `strep.png` | 24x24 | 5: head walking 1, head walking 2, body ball 1, body ball 2, a ball popping. The game strings them into a chain |
| `neutrophil.png` | 56x44 | 4: friendly white blood cell you ride: resting, squashed on landing, stretched on take-off, in the air. Face low on the front, soft flat top to sit on |
| `door.png` | 32x96 | 3: heart valve door closed (a solid wall), half open, open (folded away at the top and bottom) |
| `pump.png` | 64x40 | 3: a pad in the heart's floor: resting, charged (pressed down and glowing), fired (sprung up) |
| `hookworm-head.png` | 48x48 | 3: boss head, mischievous: normal, mouth open, hurt. Centred in the frame |
| `hookworm-body.png` | 32x32 | 2: one round body segment, tail tip. Centred in the frame |
| `complement.png` | 36x36 | 4: the invincibility power-up: a ring of golden protein beads, turning |

### Part B

Themes `lungs`, `arteries` and `capillaries`, and:

| File | Frame | Frames |
|---|---|---|
| `balloon.png` | 64x48 | 3: air sac trampoline: breathed out (low and wrinkled), breathed in (full and round), pressed |
| `bubble.png` | 64x32 | 3: a bubble you can stand on, flat top at y=4: solid, wobbling, popping |
| `oxygen.png` | 96x96 | 2: a glowing air sac archway full of oxygen, the same spent |
| `virus.png` | 40x40 | 3: spiky virus floating 1, floating 2, popping. Its spikes must say "do not jump on me". Centred |
| `bcell.png` | 40x40 | 2: B cell friend holding Y-shaped antibodies, blinking |
| `antibody.png` | 20x20 | 2: one flying Y-shaped antibody, turning. Centred |
| `clot.png` | 96x96 | 1: a huge rolling clot, grumpy, perfectly round and centred, because the game rotates it |
| `malaria.png` | 44x36 | 4: a cheeky malaria parasite flying 1, flying 2, flying 3, popping. Centred |
| `redcell.png` | 64x32 | 3: a friendly red blood cell seen from the side that carries you on its flat top at y=4: gliding 1, gliding 2, with someone on it |

### Part C

Theme `wound`, and:

| File | Frame | Frames |
|---|---|---|
| `scab.png` | 32x32 | 3: scab tile whole, cracked, crumbling. Whole tiles join side by side |
| `platelet.png` | 32x32 | 3: a platelet waiting, waving, happily linked |
| `bridge.png` | 32x20 | 3: platelets holding hands as a bridge: left end, middle, right end. Walkable top at y=2 |
| `web.png` | 64x40 | 3: fibrin web trampoline: resting, pressed, sprung |
| `staph.png` | 48x56 | 4: a stack of golden round germs: resting, crouching, jumping, squashed |
| `staph-small.png` | 28x28 | 3: one ball of it: resting, jumping, squashed |
| `leech.png` | 32x72 | 2: a leech poking straight up out of a hole, mouth closed, mouth open |
| `mosquito.png` | 128x96 | 5: final boss, funny not frightening, facing the player, no proboscis: wings up, wings down, about to stab, stuck and dizzy, hurt. The proboscis joins at the middle of the bottom edge |
| `proboscis.png` | 16x128 | 1: its needle, pointing down |
| `stemcell.png` | 64x72 | 4: the wise old stem cell: resting, blinking, waving 1, waving 2 |
| `nursery.png` | 96x96 | 2: a landmark for the bone marrow stage: baby blood cells budding on stalks, swaying |
| `sign.png` | 64x48 | 1: a blank bone signpost. The game writes on its flat face, which must be at least 52x24 |
| `logo.png` | 360x120 | 1: the word HEMO in chunky liquid letters, transparent around it |
| `puddle.png` | 96x40 | 2: Hemo as a sad flat puddle with a face, blinking. For the Game over screen |
| `ui.png` | 16x16 | 10: gold star, empty star, padlock, pause, sound on, sound off, clock, play arrow, gear, tick |
| `map.png` | 640x360 | 1: stage select. A friendly cut-away picture of a child's whole body, arms and legs visible, with the blood's route drawn as one path linking six blank round stops of 28x28: bone marrow (thigh bone), veins (up the leg to the belly), heart, lungs, capillaries (one hand), wound (the other knee). Keep the top 40 pixels, the bottom 60 pixels and the left 200 pixels plain for text. No text in the picture |
| `map-stops.json` | | `[{"x":0,"y":0}, ...]`: the middle of the six stops, in stage order |
| `ending.png` | 640x360 | 1: the last picture. Close on a child's knee in shorts, sitting on sunny grass, with a small neat scab on it and everything well again. Keep the top 70 pixels plain for text |

## Also deliver

- `sheet-a.png`, `sheet-b.png` or `sheet-c.png` in this folder: all your sprites enlarged 3x on a plain mid-tone, labelled
- `scene-<theme>.png` in this folder for each of your themes: a 640x360 scene made only from the finished files plus the first stage's Hemo, coin and hoop, to prove they work together
- `raw/<your part>/`: the original images and your scripts

## Limits

- Write only inside `art/` and `../web/assets/`. Leave existing files in both alone, and leave the other artists' files alone.
- Use only your own image generation tool. Publish and upload nothing. Install nothing system-wide.
- Do the work yourself, without starting other agents.
- Save files as you finish them, so the developer can start using them: sprites first, then themes.
- Finish with a short message: what is done, what falls short of this brief, and what you would improve with more time.
