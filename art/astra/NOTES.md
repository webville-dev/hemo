# Three ways to bounce

I’d start with **Air Sacs**. At phone size, you can follow the drop’s gaze through the hoop and see exactly where to bounce for the blood bag. The shape of the lungs gives the level its character while leaving the centre clear for play.

## 1. Air Sacs

Pearl-like air sacs frame a patch of blue sky, and the drop stretches to a translucent point that pinches off into two beads. The oxygen hoop gives you a Bounce target, while the spring below turns a missed jump into a second chance at a Mario-style growth pickup. For WebGL, bake the lung branches into two scrolling layers, render the cushions and germ into sprite sheets, and deform a small textured mesh for the drop so its highlight stays round as the tail stretches.

**Palette** · Sky `#70CAFD` · Lung `#F66C90` · Blood `#E01623` · Spring `#42C7A7` · Gold `#FAD33D` · Germ `#502E66`

## 2. Marrow Falls

Porous bone makes a sunlit canyon, with the pale lip of each step picked out against the red falls. Mario’s split paths give you a choice between the platelet shortcut to a growth flask and three coins guarded by bacteria below. On a 356 × 160 Canvas grid, draw reusable bone tiles and a looping waterfall, then animate the drop from a squat puddle to a taut whip with two pixels of spray and scale the scene up 4× with nearest-neighbour sampling.

**Palette** · Sky `#FDCCAE` · Bone `#FEF3CB` · Amber `#FDC656` · Blood `#DF221F` · Distant arches `#D58CAE` · Shadow `#393150`

## 3. Pulse Sprint

A heartbeat trace, racing stripes and a stopwatch turn the vein into a time trial. Carry speed up the curved wall and through the striped hoop as in Bounce, then jump for the antibody above the germ or stay low to save time. Draw the track from the same curves used for collision, split the hoop into front and back sprites, and taper the drop’s red wake along its last few positions so beads break free at takeoff.

**Palette** · Blue `#000AD9` · Navy `#050C52` · Mint `#3BF9B9` · Ivory `#FCF7E7` · Yellow `#FCEF03` · Blood `#FB1717`

## Production notes

I used the built-in image generation tool for all three gameplay concepts and ImageMagick to size the PNGs to 1424 × 640. I checked each export at full size and at 700 pixels wide. The rendering approaches above describe how to build the art for play.

<details>
<summary>Image generation prompts</summary>

### Air Sacs

Generate a single extra-wide 2.225:1 edge-to-edge screenshot of an original polished, joyful 2.5D console platform video game, a level called Air Sacs high in the lungs. Actual gameplay frame, absolutely side-on orthographic locked camera, everything on one horizontal gameplay plane. Clean premium real time 3D rendering, sunny sky-blue lighting, tactile satin and luminous polished gelatin, exquisitely crisp highlights and soft contact shadows. Bright, generous airy composition. No clay or handcraft textures. No text except HUD. No borrowed characters or franchise imagery.

At x=27%, halfway up the screen, the sole player bounces up and to the right. A memorable juicy, vivid cherry-red blood droplet character about 14% of the screen HEIGHT. Round fat ball leading on the right, flowing elastic point pulled back towards lower left, with two separate little red beads flicking off behind. Two cute vertical black button eyes and a confident smile, no limbs, brilliant broad white specular glint and ruby shading. Clean sky around it. Just below at x=34% on the edge of the starting ground an enemy, a chunky snarling purple round germ with short purple studs, mean eyes and tiny stomping purple feet. 

Design an inviting playable jump across a real bottomless gap. Left and right edges are cropped through land. Playable ground is made of tightly packed shiny coral pink inflated lung lobules topped by a thick unbroken, smooth, pale buttery peach horizontal cushion on each ledge. Starting ledge fills left 38% at 74% down. A floating, thick, horizontal mint lozenge trampoline with a crisp white upward chevron sits in the gap at 53% across, 61% down. Across to the right, a taller broad bank of lobules begins at 68% across and continues to edge, its flat top 67% down. A second, raised floating mint cushion high above the far bank holds an unmistakable small white and red medical blood bag powerup with a white plus and tiny golden glints. About six bright chunky shiny gold coins, each with a diamond stamp, precisely spaced in a graceful ballistic arc from just ahead of hero towards the trampoline and onwards. A single big suspended hollow gold racing hoop with cyan fittings in the path above the spring, large enough to jump through. Plenty of visual breathing room, only one obvious path and raised bonus ledge. 

The background is a softly receding aqua blue sky with airy white haze, oversized pale pink branching bronchial tubes ending in bunches of translucent pearl-like alveoli, and a couple tiny pale out of focus red blood cell discs drifting in deep distance for scale. Keep distant details low contrast. In the upper left corner only, a neat tiny HUD of three red heart pips with white rims, then a gold coin and bold white dark-edged digits “24”. Inset it 8% from the top. No other UI, no captions, no signage, no frames, no mockup. Bright, extremely readable at a small size, a screen you want to play.

### Marrow Falls

One finished actual gameplay screenshot from a gorgeous original true 16-bit pixel art side-scrolling action platformer. Very wide 2.225:1 landscape full bleed rectangular frame. Art-directed like the best Japanese arcade pixel games of the 1990s, precise chunky square pixel clusters and immaculate small expressive sprite animation, masterful use of limited colour ramps, coloured outlines catching sunlight, authored repeat tiles, no gradients, NO dithering, no scanlines, no soft effects, no vector illustration. High key golden afternoon. An original stage set in the red bone marrow reimagined as a sunlit canyon of spongy bone and waterfalls of flowing blood. The skyline in the far distance has majestic peach and lavender porous bone arches against a soft pale apricot sky with horizontal cream pixel clouds, salmon mesas and a distant, little winding red river. Low contrast background, spacious clear sky around action. A few giant biconcave red blood cells drift in the distance like blimps. Barely any tiny clutter. 

Compose a precise PLATFORM GAME level that takes advantage of two paths. Orthographic strict side view, camera pulled back so a character is only 11% of frame HEIGHT. Chunky honey-coloured ivory porous bone terrain with a strong bright cream walkable top edge and rich amber, ochre and deep burnt sienna open honeycomb cavities below; lush little accents of dark teal moss along a few edges. On the left a high cliff comes in from the left edge, its flat top 58% down. A broad low walkable canyon floor in the middle 83% down and ascending large bone steps to the right edge. A bridge of three separate evenly spaced floating golden platelet ledges with dark indigo undersides makes a tempting UPPER shortcut across the canyon. Don't fill in the air under the shortcut. Bright red ribbon of blood pours in a vertical waterfall down a gap in the background at the far RIGHT.

Action: one vivid scarlet blood droplet mascot near x=26% y=42%, jumping right off the cliff. One elastic ball of liquid with a whipping red tail stretching back to two small detached red pixels of spray; a bold white glint, dark wine pixel outline, two determined oval eyes gazing right, no limbs. Strong silhouette against very pale sky. A trail of evenly spaced golden spinning rimmed coins traces the high jump along the platelet shortcut. On the last floating platform is a sparkling white power-up satchel of blood, red fill and a white plus. On the low path two clearly dangerous original electric-green, bristly, scowling bacillus enemies with dark outlines and little stomping feet, spaced apart, guard a cache of three coins. Separate readable sprites. Tiny, perfect retro HUD inset at upper left, three red pixel hearts and a gold coin sprite followed by cream numbers “× 032” with dark indigo pixel outlines. Nothing else written anywhere. No franchise assets or famous characters. No border, no title, no labels, no collage. Make it inviting and playful, highly legible at 700 pixels wide.

### Pulse Sprint

Produce ONE ultra-wide landscape 2.225:1 actual run-and-jump game screenshot, full bleed. An art-directed supergraphic Japanese arcade game about a SPEEDING BALL OF BLOOD in a vein. Striking minimal SCREEN PRINT VECTOR design, a very crisp high-design modern 2D arcade platformer. Flat opaque spot inks, clean sharp geometry, dynamic severe diagonal speed slashes, huge fields of intense royal ultramarine BLUE, snowy ivory, bright aquamarine track faces, near-black navy shadows, a touch of lemon yellow. Vermilion reserved for player. Very restrained, NO gradients, no textures, no glow, no 3D, no outlines around everything, no pastel, no scenery illustration or buildings. Bold simplified forms like a beautiful 1968 Japanese sports pictogram. Deep ultramarine blue playfield with an enormous low contrast lighter blue graphic of a single heartbeat zigzag running horizontally behind the course like a watermark and a couple of oversized tonal blue red blood cell disc shapes drifting in the background. Clean designer negative space.

Gameplay is the whole composition. Side-on, orthographic view, a kinetic time trial. Across the bottom a single sweeping thick ski-jump shaped vessel-wall track, swooping down from the left then sharply up to a launch lip a third across, ends abruptly at a deep gap. A separate high flat receiving bank about two thirds across screen continues out the right edge. Both tracks have broad continuous ivory top stripe, mint body and flat dark navy undersides that extend to the bottom of frame, inset navy racing chevrons pointing right. A floating slim ivory and mint dash platform in the gap near bottom as a recovery route. Two obvious white triangular spike teeth on a stretch of the right bank near the edge. 

Hero frozen in mid-air leaping right off the ramp, x=36% y=48%. A single ICONIC blazing vermilion-red ball of blood with a white crescent shine, two small vertical dark eyes and NO limbs, an elastic taper of fluid and three bright red satellite beads trailing diagonally down-left back to takeoff. Its diameter 13% of screen height. Thin white contour on player. Ahead a BIG vertical hollow golden yellow oxygen hoop with angled dark navy bands at x=54% y=38%, clear opening twice the size of hero. Three small solid yellow diamond-shaped collectible iron tokens lead up to hoop on a jump arc and three more lead down to the landing, with rhythmic even spacing. A single fierce acid yellow and black spiked virus enemy with a black mask and white angry slits patrols the top of right bank. A floating ivory ledge high above the right bank supports a conspicuous power-up, a mint circle containing a bold white Y-shaped antibody, tiny four-point glints around it. Make the landings clear. 

Tiny tasteful condensed italic racing HUD in upper left, comfortably inset from top, three miniature red drop life symbols then a small yellow diamond and digits '018' in ivory. Upper right a small ivory digital stopwatch icon with the time '0:42'. Absolutely NO other lettering, no words, no logos or branding, no border, no mockup, no captions. Bright and extremely legible even at thumbnail size. All original characters and level design.

</details>
