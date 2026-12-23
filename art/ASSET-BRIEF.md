# Assets for the bone marrow demo level

You are the pixel artist. Make the finished, game-ready sprites for one level. A developer is building the level right now and will load your files by the exact names and sizes below.

## Look

Match `chosen-direction.png` in this folder. The client picked it after rejecting nine others, so stay close to it: sunlit 16-bit pixel art, apricot sky, porous honey-coloured bone with a pale walkable edge, dark plum outlines, cheerful characters. `CAST.md` lists who is who. No dithering, no blur, no gradients with hundreds of colours, nothing that resembles Mario's bricks, item blocks, pipes, goombas or star.

## How to make them

1. Design with your image generation tool (Nano Banana 3), using `chosen-direction.png` as the reference image so everything matches. Ask for one subject per image, on a flat background colour that appears nowhere in the subject, so it can be removed cleanly.
2. Turn each design into real pixel art. Generated "pixel art" is not on a true grid, so cut out the background, reduce it to the exact size below, limit it to a shared palette of about 48 colours, and clean up stray pixels and broken outlines. One image pixel must be one game pixel. Transparency is fully on or fully off.
3. For animations, keep the character the same size, in the same place, and on the same ground line in every frame. If generated frames drift, build the frames from one good drawing by moving its parts.
4. Look at every file enlarged 4x with nearest-neighbour before calling it done. Redo anything blurry, muddy, off-centre or cropped.

## Files

Save into `../web/assets/`. PNG with transparency, at exactly these sizes. Frames run left to right with no gaps. Characters face right and stand on the bottom edge of their frame.

The game draws at 640x360 and scales up, and a ground tile is 32x32. Hemo's body is about 28 wide, or 44 when BIG.

**Characters**

| File | Frame size | Frames |
|---|---|---|
| `bacillus.png` | 48x36 | 5: walk 1, walk 2, walk 3, walk 4, squashed flat |
| `sickle.png` | 48x48 | 4: in bubble, in bubble blinking, free and happy, free and happy bouncing |
| `face.png` | 22x14 | 6: calm, blink, happy, excited (jumping), scared (falling), hurt |
| `face-big.png` | 34x22 | the same 6, for BIG |

Hemo's body is **not** a sprite: the game draws it as a real liquid that changes shape, and puts the face on top. So the face files hold only two eyes and a mouth on transparency, as in `chosen-direction.png`, readable on bright red.

**Things**

| File | Frame size | Frames |
|---|---|---|
| `coin.png` | 16x16 | 6: one full spin of an iron coin |
| `hoop.png` | 36x84 | 4: gold far half, gold near half, blue far half, blue near half |
| `bag.png` | 28x34 | 1: blood bag power-up |
| `spring.png` | 64x40 | 3: platelet pad at rest, pressed down, sprung up |
| `bumper.png` | 32x32 | 1: striped triangle filling the lower-left half of the tile, right angle at the bottom left |
| `needle.png` | 24x48 | 1: upright needle hazard |
| `checkpoint.png` | 32x64 | 2: drip stand with an empty bag, with a full red bag |
| `exit.png` | 64x96 | 2: heart valve doorway closed, open |
| `icons.png` | 16x16 | 5: life, lost life, hoop, coin, sickle cell |

The two halves of a hoop share one frame position, so drawing far then near gives a whole hoop, and Hemo passes between them. The far half is the left side of the ring and the near half is the right side.

**Ground**

| File | Frame size | Frames |
|---|---|---|
| `terrain.png` | 32x32 | 12: top-left corner, top A, top B, top-right corner, left wall, inside A, inside B, right wall, inside C, underside left, underside middle, underside right |
| `bone.png` | 256x256 | 1: the crater pattern, tiling both ways. The game draws it first, then `terrain.png` over it, so terrain frames hold only the edges |
| `ledge.png` | 32x24 | 3: left end, middle, right end of a floating platelet ledge |
| `moss.png` | 32x24 | 3: teal moss tufts, attached at the bottom edge |

Tiles must join without visible seams in any order: top A beside top B, inside A above inside C, and so on. The pale walkable edge sits at the very top of the top tiles.

**Background**

| File | Size | Notes |
|---|---|---|
| `sky.png` | 640x360 | Apricot sky with cream clouds. Opaque |
| `far.png` | 1280x200 | Distant mesas and the winding blood river, sits on the bottom of the screen. Repeats left to right with no seam |
| `near.png` | 1280x280 | Pale lavender bone arches, sits on the bottom of the screen. Repeats left to right with no seam |
| `cells.png` | 64x48, 3 frames | Drifting red blood cells: large, medium, small |
| `waterfall.png` | 48x96, 4 frames | Falling blood. Repeats top to bottom, and loops |
| `splash.png` | 64x24, 4 frames | Foam at the foot of the waterfall |

Backgrounds must stay paler and lower in contrast than the ground and characters.

## Also deliver

- `../web/assets/palette.png`: the shared palette, one pixel per colour
- `raw/`: the original generated images and any scripts you wrote
- `asset-sheet.png` in this folder: every sprite enlarged 3x on a plain mid-tone background, labelled
- `asset-scene.png` in this folder: a 640x360 scene assembled only from the finished files, enlarged 2x, to prove they work together

## Limits

- Write only inside this `art/` folder and `../web/assets/`. Leave everything else in the project alone. Install nothing system-wide.
- Use only your own image generation tool. Do not publish or upload anything anywhere else.
- Do the work yourself, without starting other agents.
- Save files as you finish them, characters first, so the developer can start using them.
- Finish with a short message: what is done, anything that fell short of this brief, and what you would improve with more time.
