# Art Directions — Hematology 2D Platformer

**Production method:** Drawn with code (HTML5 Canvas 2D — pixel-buffer plotting for Direction 1, layered vector/shader gradients and `Path2D` outlines for Direction 2, procedural gouache dabs, hatching, and paper grain for Direction 3) and rendered with headless `chromium` at `1424×640`.

## Diagnosis of Prior Rejected Rounds

The nine rejected images looked like dioramas, textbook diagrams, or gloomy caves rather than pick-up-and-play platformers. Almost all of them sat a static teardrop on a flat floor in a cramped tube, missing the bright daylight clarity, modular block-and-pipe architecture, elevation changes, jump-arc collectibles, and kinetic rebound feel that define *Nokia Bounce* and *Super Mario*. All three directions below restore crisp figure-ground contrast, distinct walkable platforms, readable hazards, and mid-motion liquid physics.

---

## 1. 16-Bit Alveoli World (`1-pixel-alveoli.png`)

- **The look:** Sunlit 16-bit SNES/GBA pixel art built on a strict `356×160` logical grid scaled cleanly `4×` with nearest-neighbor rendering and zero muddy dithering. A cool stepped cerulean-aqua sky and soft pastel alveolar hills push the background away so the ruby-red hero, golden hoops, and coral-capped marrow bricks pop instantly even at 700px wide. Dark plum-maroon (`#3D0512` / `#5A162C`) colored outlines keep every sprite jewel-toned and inviting rather than harsh.
- **What it takes from Bounce and Mario:** From *Super Mario World*, it borrows `16×16` modular tilecraft, rounded parallax hills with pore spots, a flanged teal-and-brass heart-valve warp pipe, floating brick rows with a bumped golden `+` item block, and a clean parabola of Iron (`Fe`) coins guiding the jump. From *Nokia Bounce*, it takes the striped elastic bounce pad, recessed metallic syringe-needle spikes, and tall vertical Oxygen (`O₂`) hoops that shift from gold to cool translucent blue once passed through.
- **How the hero shows it is liquid:** The drop is caught mid-flight bursting through an Oxygen Hoop, stretching diagonally along its velocity vector with a plump leading ball and a tapering, wobbling tail. A curved trail of smaller splash droplets arcs back to a wet crimson puddle left on the compressed bounce pad, while a bright white specular crescent and backlit cherry belly signal translucent fluid rather than solid rubber.
- **Main colours:**
  - Ruby Hero: `#E81532`, `#FF3852`, `#96071E`
  - Oxygen Sky: `#47B5E3`, `#8BDDF8`, `#D9F8FF`
  - Endothelial Cap & Marrow Bricks: `#E85370`, `#E8C391`, `#D97B59`
  - Oxygen Hoops, Coins & Platelets: `#FFC82E`, `#F7B93E`, `#8EE7FA`
  - Valve Pipe & B-Cell: `#26A496`, `#2A88E0`
  - Enemies (Staph / Strep): `#F8BE2E`, `#7732B3`
- **How to make it for a real game:** Author `16×16` autotiled terrain sheets, 6–8 frame squash/stretch/splash hero animations, and compact enemy/item sprite atlases in Aseprite using a shared 32–48 colour master palette per stage. Render the game onto a low-resolution offscreen canvas (`356×160` or `426×240`) and upscale with `imageSmoothingEnabled = false`; drive trail droplets and hoop sparkles from the Blood physics engine's velocity and impact impulses.

---

## 2. Ruby Bounce Deluxe (`2-glossy-marrow.png`)

- **The look:** High-resolution, candy-glossy 2.5D arcade art in the spirit of *Bounce Tales HD* and *Super Mario Bros. Wonder*. Warm sunlit honey-apricot light shafts and receding porous trabecular vaults frame chunky sculpted ivory-bone platforms with glossy coral caps, rich specular rim highlights, and clean mahogany-tinted contours (`#5C2220`). Every gameplay element—active hazards, coiled platelet springs, collectible hoops, enemies, and a friendly Sickle Cell waiting for rescue—reads as a tactile toy you want to bounce around.
- **What it takes from Bounce and Mario:** From *Nokia Bounce*, it pulls multi-tier corridor geometry with an upper-left overhang, iconic 45° red-and-gold diagonal rubber bumpers on both floor and ceiling, a big powered-up hero state (`BIG`), a spring-loaded launch pit, waxy cholesterol thorns + chrome needle hazards, and 3D tilted pass-through hoops. From *Super Mario*, it takes bumped floating `+` item blocks, a sweeping coin-guided trajectory, a patrolling segmented Strep chain, a winged Paratroopa-style Malaria enemy, and an instantly readable friendly NPC (Sickle Cell in a rescue bubble).
- **How the hero shows it is liquid:** Shown in its powered-up `BIG` state mid-rebound off a flexing Platelet Clot trampoline, the hero stretches upward along a soft metaball silhouette while a crown of glossy crimson droplets erupts from a wet red puddle on the dipped cushion below. Subsurface translucent shading—a glowing backlit coral-pink caustic core inside a deep ruby rim plus window-like wet specular highlights—makes it read unmistakably as heavy, glossy liquid.
- **Main colours:**
  - Translucent Ruby Hero: `#F01836`, `#FF5E74`, `#7D0419`
  - Marrow Atrium Sky: `#FFE4A8`, `#FFF5DC`, `#F3CD99`
  - Sculpted Bone & Coral Cap: `#F0D1A6`, `#E6425C`, `#5C2220`
  - Platelet Springs & Hoops: `#FFC538`, `#68E8FA`, `#FFE37A`
  - Pathogens & Rescue Cue: `#9B42DB`, `#1AB896`, `#30DB8B`
- **How to make it for a real game:** Build modular vector/SVG tiles and character parts (or pre-rendered 2× PNG sprite sheets from Figma/Illustrator/Blender-2.5D) for platforms, springs, hoops, and enemies. Render the hero dynamically on Canvas 2D or a lightweight WebGL fragment shader using a 2D metaball / spring-mass contour driven directly by the Blood physics body, layering a procedural caustic gradient and fixed-angle specular highlight so squash, stretch, and splash droplets stay buttery-smooth at 60 fps.

---

## 3. Heart Valve Storybook (`3-gouache-valves.png`)

- **The look:** Warm hand-painted gouache and expressive Japanese ink-cel animation inspired by *Yoshi's Island* and *Wario Land: Shake It!*. A breezy celadon-mint and cream sky, distant misty heart-valve aqueduct arches, rushing turquoise plasma rapids, and subtle cold-press paper grain give the world artisanal warmth without sacrificing arcade readability. Bold dark-indigo brush-pen outlines (`#24182E`), hard two-tone cel shading, and light shadow hatching separate foreground characters sharply from the painterly backdrops.
- **What it takes from Bounce and Mario:** From *Super Mario* / *Yoshi's Island*, it draws a crimson-and-brass valve pipe, chunky stone-masonry islands with cilia grass tufts, bobbing river rafts over rapids, a smiling 5-pointed Complement Cascade invincibility star, ranged B-Cell projectile combat (Y-antibodies with cel motion trails), and a charismatic hovering Mosquito mini-boss. From *Nokia Bounce*, it keeps the bright brass-and-aqua pass-through Oxygen hoops, crisp arc-to-platform leaping rhythm, and liquid buoyancy over the plasma stream.
- **How the hero shows it is liquid:** Rather than using smooth airbrush gradients, the drop communicates fluid energy through hand-drawn anime/cel liquid effects: a sharp scarlet crown splash left behind on the bobbing Platelet raft, arcing airborne tear droplets with white speed-lines, a stretched teardrop vault pose, and crisp hard-edged white specular streaks across its two-tone crimson body.
- **Main colours:**
  - Cel Scarlet Hero: `#F02238`, `#FF5C66`, `#A80D29`
  - Celadon Sky & Plasma Rapids: `#A5DED5`, `#EAF7EC`, `#33A8B0`
  - Terracotta Masonry & Cilia Cap: `#D47B63`, `#F29F3D`, `#24182E`
  - Brass Hoops, Star & Rafts: `#F7C23B`, `#F5BD47`, `#7EE8E0`
  - B-Cell & Mosquito Boss: `#5BBDF5`, `#4B4469`, `#F26B7A`
- **How to make it for a real game:** Paint looping parallax skies, aqueducts, and modular masonry tiles in Procreate or Krita, then export sprite sheets for hand-drawn hero poses, cel splash bursts, Y-antibodies, and enemies (frame-by-frame on 2s at 12–15 fps for authentic animation feel). Composite a single seamless low-opacity cold-press paper grain texture over the canvas in `multiply` mode, and tint or distort the hero's pre-inked cel frames with Blood-engine velocity squash-and-stretch transforms.
