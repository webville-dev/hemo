# Research: Body Biology as Stages & Menus for a Small Web Platformer

Context: This report is for **Hemo** (working name), a sunny, friendly pixel-art web platformer in the family of Nokia's *Bounce* and *Super Mario*, played with keyboard, gamepad, or touch. The existing demo level (`bone marrow`) already has a porous ochre bone-cliff look, a peach sky with floating red blood cells, a blood waterfall, 5 golden hoops (oxygen rings), spinning iron coins, a blood bag that makes Hemo BIG, springs, needles, a walking bacillus, a trapped sickle cell friend to rescue, a checkpoint, 3 drop lives, and a golden arched exit ([BRIEF.md](../../art/BRIEF.md), [CAST.md](../../art/CAST.md), [demo-screens.png](../../art/demo-screens.png)).

> **Note on labels:** Every real-world biological or game fact links to its verified source. Game mechanics, visual interpretations, fun ratings, stage rankings, and menu recommendations are **my own design ideas and judgments** based on those facts and the existing demo. Where a specific claim or URL could not be directly verified, I say so plainly.

---

# Part A — Stages from the Body

## 1. Games and Shows Set Inside the Body

Looking at earlier media set inside the body shows a clear split between what players and viewers love and what feels tired, confusing, or off-putting.

| Title | Medium / Format | What Worked | What Felt Samey or Off-Putting | Takeaway for Hemo *(my judgment)* |
|---|---|---|---|---|
| ***Once Upon a Time... Life*** (*Il était une fois... la vie*, 1986–1987) | Educational animated TV series ([Wikipedia](https://en.wikipedia.org/wiki/Once_Upon_a_Time..._Life)) | Turns organs into distinct towns and cells into specialized workers led by wise mentors. Widely praised for making physiology easy for children to follow while staying broadly accurate ([Wikipedia](https://en.wikipedia.org/wiki/Once_Upon_a_Time..._Life)). | Traditional educational pace; relies heavily on exposition compared with modern action shows. | Borrowing its "every organ is a different, readable neighbourhood" structure works far better for a Mario-style world map than generic red tunnels. |
| ***Osmosis Jones*** (2001) | Live-action/animated buddy-cop film ([Kansas Dept. of Health PDF](https://kic.kdheks.gov/Download_PDFS/TTVlE0/705653/Questions%20Over%20Osmosis%20Jones.pdf)) | Energetic "City of Frank" metaphor gave the body a bold architectural identity and earned a lasting cult following despite mixed launch reviews ([Kansas Dept. of Health PDF](https://kic.kdheks.gov/Download_PDFS/TTVlE0/705653/Questions%20Over%20Osmosis%20Jones.pdf)). | Gross-out live-action bodily-function humour alienated critics and some viewers ([Kansas Dept. of Health PDF](https://kic.kdheks.gov/Download_PDFS/TTVlE0/705653/Questions%20Over%20Osmosis%20Jones.pdf)). | Keep the playful civic energy (cells with jobs), skip all gross-out humour and mucus/slime aesthetics. |
| ***Cells at Work!*** (*Hataraku Saibō*, manga 2015 / anime 2018) | Action-comedy manga & anime ([AIPT review](https://aiptcomics.com/2017/01/03/cells-at-work-vol-1-review/)) | Strong silhouettes and memorable cell jobs: clumsy red blood cell couriers carrying oxygen boxes, tactical white blood cells, and kid-like platelet crews sealing wounds ([AIPT review](https://aiptcomics.com/2017/01/03/cells-at-work-vol-1-review/)). Praised for pairing accurate biology with lively storytelling. | *Note:* I could not independently verify an educator-survey link here, though general fan/review reception is strongly positive. | Giving each cell type one unmistakable visual job (platelets building bridges, RBCs riding flows, neutrophils bouncing) makes gameplay readable without text. |
| ***Dr. Mario*** (1990) | Falling-block puzzle game *(factual context from search summaries; no direct canonical link verified)* | Abstracted microbes into bright, friendly primary-coloured viruses inside a clean bottle—timeless clarity, zero gore, catchy music. | Purely abstract; no real anatomy or journey through the body. | Proof that sunny, toy-like colours beat clinical realism for microbes. |
| ***Mario & Luigi: Bowser's Inside Story*** (2009) | Turn-based RPG with 2D inside-body segments ([Metacritic](https://www.metacritic.com/game/mario-and-luigi-bowsers-inside-story/), [Eurogamer review](https://www.eurogamer.net/mario-and-luigi-bowsers-inside-story-review)) | Acclaimed (Metacritic 90) for treating body areas as colourful, comedic Mario play spaces where internal actions (stimulating muscles, poking nerves) have instant, funny physical effects ([Eurogamer review](https://www.eurogamer.net/mario-and-luigi-bowsers-inside-story-review)). | Fantasy-first anatomy (not medically educational). | The gold standard for *tone*: bouncy, cartoonish, brightly lit organs that still look like a Nintendo platformer. |
| ***Rayman Origins* / *Legends*** ("My Heartburn's for You") | 2D platformer inside a dragon's belly ([RaymanPC Wiki](https://www.raymanpc.com/wiki/en/El_Stomacho)) | High-stakes platforming inside *El Stomacho* with acid pools, heat, and a frantic escape—shows how internal hazards can feel thrilling rather than gory ([RaymanPC Wiki](https://www.raymanpc.com/wiki/en/El_Stomacho)). | One-off stomach trope ("acid + fleshy walls"), not a blood/circulatory theme. | Great inspiration for a climax/escape sequence (e.g., sealing a wound or riding a heartbeat surge), not for the whole game's palette. |
| ***Kirby*** series | 2D platformers | *Verification note:* Players often joke/theorize that Kirby's stomach is a pocket dimension, not an anatomical organ. I could not confirm a canonical *Kirby* level themed around real blood biology. | — | Not a direct biology reference, though *Kirby*'s bright silhouettes and gentle first-level pacing are useful tonal benchmarks. |
| ***MicroBot*** (EA, 2010–2011) | Twin-stick shooter in the bloodstream ([IGN review](https://www.ign.com/articles/2011/01/08/microbot-review-2), [GameSpot review](https://www.gamespot.com/reviews/microbot-review/1900-6286024/)) | Vibrant visuals and creative ship upgrades ([IGN review](https://www.ign.com/articles/2011/01/08/microbot-review-2)). | Mixed reviews: action felt **repetitive** ([GameSpot review](https://www.gamespot.com/reviews/microbot-review/1900-6286024/)), and **simulated fluid current resistance** frustrated players trying to dodge precisely into walls ([IGN review](https://www.ign.com/articles/2011/01/08/microbot-review-2)). | **Big warning for Hemo:** pushing/current mechanics are fun only when predictable and rhythmic (like a timed heartbeat gust). Unpredictable drag that ruins precision jumps kills platformer feel. |
| ***Microcosm*** (Psygnosis, 1993) | 3D FMV rail shooter *(historical release info from search summary; Wikipedia link returned 404 during verification)* | Early sci-fi spectacle of flying inside a bloodstream tunnel. | Confined to monotonous "fly down a red tube" corridors. | Avoid making multiple stages look like the same red tunnel with slightly different lighting. |
| ***Nano Assault*** (Shin'en, 2011) | Twin-stick/rail shooter on 3DS & Wii U ([Nintendo Life review](https://www.nintendolife.com/reviews/3ds/nano_assault)) | Varied level geometry by framing cells as *Super Mario Galaxy*-style rotating spheres alongside tunnel sections ([Nintendo Life review](https://www.nintendolife.com/reviews/3ds/nano_assault)). | Still leans on sci-fi neon/glowing microscopic aesthetics rather than sunny platforming. | Geometry variety (open hills, vertical shafts, narrow tunnels, bouncy arenas) matters as much as palette variety. |
| ***Trauma Center*** (Atlus, 2005+) | Touch/motion surgical action game ([Wikipedia](https://en.wikipedia.org/wiki/Trauma_Center_(video_game_series))) | Crisp, urgent tool feedback made organs feel tactile and high-stakes. | Melodramatic sci-fi parasites and famously punishing difficulty spikes; surgical/clinical tone (blood pooling, incisions) is the opposite of Hemo's sunny mood. | Skip clinical/surgical imagery completely—keep Hemo joyful and non-gory, as specified in [BRIEF.md](../../art/BRIEF.md). |
| ***Bio Menace*** (Apogee, 1993) | DOS run-and-gun platformer ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/BioMenace)) | Classic punchy side-scrolling platformer feel. | *Correction:* Despite the name, it is about sci-fi mutants and bioweapons in city streets—not set inside the body ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/BioMenace)). | Not an inside-the-body reference. |

### Key Lessons for Hemo *(my judgment)*
1. **Every stage needs a different colour story and shape language.** A common trap in inside-the-body games is repeating dark red tunnels. The existing bone marrow demo nails this by using *warm ochre/yellow porous bone* against a *peach sky* ([demo-screens.png](../../art/demo-screens.png)).
2. **Fluid physics must empower, not frustrate.** *MicroBot*'s reviews show players hate fighting mushy current resistance ([IGN](https://www.ign.com/articles/2011/01/08/microbot-review-2)). Keep Hemo's core rolling/bouncing crisp and predictable, and make blood currents clearly telegraphed (bubbles, pulse lines, sound beat).
3. **Personify cell jobs, skip gross-out.** Follow *Once Upon a Time... Life*, *Cells at Work!*, and *Bowser's Inside Story*: whimsical architecture and friendly biology, never mucus or surgical gore.

---

## 2. The Real Journey of Blood — Stage-by-Stage Ideas

Below are **13 real locations/states** in blood biology. For each: the verified science, what the player could **SEE** (sunny, non-gory), what it could **DO** as a mechanic (*my own idea*), and a **Fun Rating (1–5)** for a *Bounce*/*Mario*-style platformer.

### 1. Bone Marrow *(Stage 1 — already exists)*
- **What really happens:** Spongy (trabecular) bone has a honeycomb network of struts filled with marrow. Red bone marrow is where **hematopoiesis** happens—hematopoietic stem cells continuously produce red blood cells, white blood cells, and platelets ([NCBI Bookshelf NBK534246](https://www.ncbi.nlm.nih.gov/books/NBK534246/); [NCBI MeSH: Bone Marrow](https://www.ncbi.nlm.nih.gov/sites/entrez?Db=mesh&Cmd=DetailsSearch&Term=%22Bone%20Marrow%22%5BMeSH+Terms%5D)).
- **What you could SEE:** Already established in [demo-screens.png](../../art/demo-screens.png): warm ochre Swiss-cheese bone cliffs, pale peach sky, distant pink arches, floating red cells, crimson waterfall, golden exit arch. Add the wise old Stem Cell mentor near the start as planned in [CAST.md](../../art/CAST.md).
- **Game mechanic *(my idea)*:** Gentle onboarding playground: roll across bone hills, jump through 5 oxygen rings, grab a blood bag to turn BIG (bounces higher, survives 1 hit), rescue a trapped sickle cell, squash a bacillus.
- **Fun rating:** **4 / 5** — Warm, unmistakable "World 1-1" home base. Right now it feels a little generic; adding one signature "cell nursery" landmark (giant budding blood cells on stalks or a bouncy stem-cell cushion) would make it unmistakably marrow.

### 2. Veins
- **What really happens:** Veins return oxygen-poor (dark red) blood back toward the heart under **much lower pressure** than arteries. Medium and large veins (especially in legs) use **one-way valves** so blood cannot fall backward, plus the **skeletal muscle pump** (surrounding leg muscles squeeze veins upward as you move) ([Cleveland Clinic](https://my.clevelandclinic.org/health/body/23360-veins); [CV Physiology](https://cvphysiology.com/cardiac-function/cf018)).
- **What you could SEE:** A tall, **vertical climbing canyon**! Sunlit plum-and-slate-rose walls (note: avoid bright blue blood—see Section 3 for the myth; veins can look muted lavender-rose *outside* while blood inside stays deep cherry/burgundy). Giant ivory-cream swinging valve flaps jut out like drawbridges. Background silhouettes of muscle pillars gently flexing.
- **Game mechanic *(my idea)*:** **One-way valve gates & muscle-pump lifts.**
  - Bounce *up* through a valve flap and it flips open, then snaps shut beneath you—becoming a **safe floor** so you never lose hard-earned height!
  - Every few seconds, flexing wall muscles squeeze the corridor into an upward geyser lift that boosts Hemo to the next landing.
  - Because venous blood is low-pressure, movement is calm and bouncy—great for vertical *Bounce*-style precision jumping and floating puzzles.
- **Fun rating:** **5 / 5** — Natural, joyful, zero-text mechanic! Everyone immediately understands a one-way trapdoor floor.

### 3. Heart Valves and Chambers
- **What really happens:** The heart has **four chambers** (right/left atria on top, right/left ventricles on bottom) separated by a septum wall and **four one-way valves** (tricuspid, pulmonary, mitral, aortic). The **cardiac cycle** alternates between **diastole** (relax/fill) and **systole** (squeeze/pump); closing AV valves make the *"lub"* sound, closing semilunar valves make *"dub"* ([NHLBI](https://www.nhlbi.nih.gov/health/heart/blood-flow); [NCBI Bookshelf NBK459327](https://www.ncbi.nlm.nih.gov/books/NBK459327/)).
- **What you could SEE:** A grand, sunlit **coral-pink and terracotta cathedral** with four huge vaulted chambers, stained-glass-like tendon strings (chordae tendineae), golden glowing valve arches, and deep crimson vs. bright scarlet liquid pools clearly separating the right (oxygen-poor) and left (oxygen-rich) sides.
- **Game mechanic *(my idea)*:** **Rhythm platforming on the *lub-dub* beat.**
  - The music *literally is* the heartbeat. On *"lub"* (AV valves close), lower launch pads charge; on *"dub"* (semilunar valves open), huge piston-like pumps launch Hemo between chambers.
  - Players can time jumps with the beat for extra bounce height (never punishing instant-death timing—missing the beat just means waiting 1 second for the next pump!).
  - Entering the left side after the lungs visually brightens Hemo's colour and gives a crisp speed/bounce sparkle.
- **Fun rating:** **5 / 5** — Unforgettable centerpiece stage; audio, art, and mechanics all teach the real biology at once.

### 4. Lungs (Alveoli)
- **What really happens:** Inhaled air fills millions of tiny, grape-like air sacs called **alveoli**. Oxygen passes through thin alveolar walls into surrounding capillaries and binds to iron-rich **hemoglobin** inside red blood cells, while carbon dioxide leaves the blood to be exhaled ([NHLBI](https://www.nhlbi.nih.gov/health/lungs/respiratory-system)). Oxygen-rich blood is **bright cherry-red**; oxygen-poor blood is **dark red**—never blue ([Cleveland Clinic](https://health.clevelandclinic.org/what-color-is-blood)).
- **What you could SEE:** **Sky islands!** Bright pastel sky-blue and mint air sacs floating like giant sunlit clouds/clusters of translucent balloons wrapped in rosy coral net bridges (capillaries). Swirling silver-white wind currents breathe **in** and **out** in slow, scenic waves. Tiny fizzing CO₂ bubbles drift upward while golden O₂ sparkles fall in.
- **Game mechanic *(my idea)*:** **Inhale/exhale wind cycles & oxygen-colour charge.**
  - On *inhale*, gentle tailwinds carry Hemo across cloud gaps and inflate alveolar balloon-trampolines to huge bounce height. On *exhale*, headwinds push softly and lift CO₂ bubbles you can bounce off as stepping stones.
  - Passing through glowing **oxygen rings** turns Hemo from **dark burgundy → bright cherry-red** and fills a crisp visual glow (bigger jump shimmer, temporary dash/float boost, or powering up oxygen gates).
- **Fun rating:** **5 / 5** — Massive visual contrast from bone marrow and heart! Gives the game its breezy, sunlit *Super Mario* sky-world feel while staying 100% hematology-accurate.

### 5. Arteries
- **What really happens:** Large arteries (like the aorta) carry oxygen-rich, bright red blood *away* from the heart under high pressure. Their thick, elastin-rich walls expand during systole and passively recoil during diastole (**Windkessel effect**), smoothing sharp heartbeat spikes into a continuous pulsing forward flow ([NCBI Bookshelf NBK57139](https://www.ncbi.nlm.nih.gov/books/NBK57139/)).
- **What you could SEE:** A fast, bright **scarlet-and-gold speedway**—broad sunlit curved highways made of creamy-gold elastic bands wrapped around smooth coral-red arches. Speed stripes and bright pulsing waves ripple visibly down the floor from left to right. Cholesterol plaques could appear as goofy, crunchy butter-yellow speed bumps/boulders (matching [BRIEF.md](../../art/BRIEF.md))!
- **Game mechanic *(my idea)*:** **High-speed rolling & elastic pulse waves.**
  - Classic *Sonic*/highway momentum level: roll fast downhill, launch off **elastic wall trampolines** that visibly bulge inward when you slam them and recoil to catapult you forward (the Windkessel effect turned into a trampoline!).
  - Periodic bright **pulse waves** roll smoothly along the highway; surf the crest for a thrilling speed boost! Keep them predictable and visually glowing so they feel exciting, never annoying like *MicroBot*'s random drag.
- **Fun rating:** **4.5 / 5** — Pure arcade joy. Gives the game a fast horizontal counterpoint to Veins (vertical) and Lungs (floaty).

### 6. Capillaries
- **What really happens:** Capillaries are the tiniest blood vessels—a single layer of endothelial cells, often **narrower (about 3–6 µm) than a resting red blood cell (~7–8 µm)**. Because red cells have flexible membranes, they **deform/fold into parachute shapes and squeeze through single file** to deliver oxygen efficiently without clogging ([NCBI Bookshelf NBK53443](https://www.ncbi.nlm.nih.gov/books/NBK53443/); [PMC6873820](https://pmc.ncbi.nlm.nih.gov/articles/PMC6873820/)).
- **What you could SEE:** A **sunlit stained-glass maze**! Delicate translucent cream-and-honeycomb walls where you can see warm amber tissue gardens outside receiving golden oxygen sparkles. Friendly fellow red blood cells visibly squish like jelly beans in cute single-file lines ahead of you.
- **Game mechanic *(my idea)*:** **Liquid squash-and-squeeze puzzles!** *(Directly plays to Hemo's core identity as a liquid drop!)*
  - Normal Hemo can **squeeze/stretch** through ultra-narrow capillary cracks where **BIG Hemo** (after a blood bag) gets comically wedged and has to take the high route or give up oxygen/size—just like *Bounce*'s small-ball vs. big-ball ring puzzles!
  - Hold a button (or drop into a slot) to flatten like a pancake/parachute and glide through single-file pipes while dropping off tiny oxygen orbs at glowing "tissue doors" to open the exit.
- **Fun rating:** **5 / 5** — Possibly the single cleverest biology-to-game-mechanic match in the entire game!

### 7. Spleen
- **What really happens:** The spleen has two main regions: **red pulp** (mechanical blood filter full of narrow cords/sinusoids and macrophages that catch and recycle old, stiff red blood cells after roughly **120 days**) and **white pulp** (lymphoid immune hub making antibodies and fighting blood-borne microbes). It also stores platelets ([NCBI Bookshelf NBK537307](https://www.ncbi.nlm.nih.gov/books/NBK537307/)).
- **What you could SEE:** A **warm plum-and-cream filter bazaar / obstacle castle**—red-pulp woven lattice screens like sunlit terracotta trellises, paired with crisp ivory-white lantern domes (white pulp) where cheerful B cells hand out Y-shaped antibody shots. Giant friendly-but-strict **Macrophage** guards patrol slowly with wide searching eyes.
- **Game mechanic *(my idea)*:** **Stealth/agility filter + Boss arena!**
  - Squeeze flexibly through red-pulp sieve screens that trap stiff/chipped dummy obstacles. (Avoid turning sickle cells into hazards here—see Section 3.)
  - In the white-pulp shrine, meet a B cell to earn Y-shaped antibodies ([CAST.md](../../art/CAST.md))!
  - Boss idea from [CAST.md](../../art/CAST.md): a playful, cartoonish **Macrophage** that tries to scoop up anything moving too slowly—dodge its sweep, prove you're young and bouncy by rebounding off platelet pads, and ring the exit bell (no need to "kill" a friendly body organ cell—outrunning or passing its inspection fits the biology even better!).
- **Fun rating:** **4.5 / 5** — Rich visual contrast and a hilarious, memorable "pass the quality inspector" boss premise.

### 8. Liver
- **What really happens:** The liver filters huge volumes of nutrient-rich blood arriving from the digestive tract, houses resident **Kupffer cells** (macrophages that engulf debris and bacteria), breaks down old hemoglobin into **bilirubin** (sent to bile), stores recycled **iron as ferritin**, and manufactures **clotting factors** (like fibrinogen and prothrombin) ([PMC7611037](https://pmc.ncbi.nlm.nih.gov/articles/PMC7611037/); [NCBI Bookshelf NBK482419](https://www.ncbi.nlm.nih.gov/books/NBK482419/)).
- **What you could SEE:** A cozy, bustling **warm copper-amber & honey-gold workshop** (hepatocyte hexagonal decks stacked like a giant sunlit beehive), copper conveyor pipes carrying shiny iron-ferritin coins, and golden-green bile slide chutes tucked safely below.
- **Game mechanic *(my idea)*:** **Nutrient/iron conveyor factory & Kupffer bounce gates.**
  - Moving hexagonal tile platforms, bonus iron-coin vaults, and friendly Kupffer sweepers that clear chasing bacteria off the deck if you lure germs past them.
  - Grab glowing clotting-factor crates to activate bridges for a finale puzzle.
- **Fun rating:** **3.5 / 5** — Fun factory theme, *but* overlaps visually a bit with Bone Marrow's warm ochre/amber palette and risks reminding players of the rejected "1920s body factory" direction in [BRIEF.md](../../art/BRIEF.md). Better as a bonus level or DLC than one of the first 6 stages.

### 9. Kidney
- **What really happens:** Microscopic **nephrons** filter blood at the **glomerulus**, keeping blood cells and large proteins inside while letting water, ions, and wastes pass out. Specialized kidney cells also sense **hypoxia** (low oxygen) and release **erythropoietin (EPO)**, the hormone that travels to bone marrow to tell it to make more red blood cells ([Cleveland Clinic](https://my.clevelandclinic.org/health/articles/24407-erythropoiesis)).
- **What you could SEE:** A crisp **jade-teal, sandstone, and sparkling aqua waterworks!** Sparkling turquoise water pools, coiled waterslide-like tubules, giant mesh strainer arches (glomeruli), and glowing cyan-gold **EPO signal flares** launching skyward toward a bone-marrow signpost.
- **Game mechanic *(my idea)*:** **Strainer bounce-floors + water buoyancy!**
  - Uses classic Nokia *Bounce* water physics: **BIG Hemo floats** across turquoise kidney pools, while normal/small Hemo sinks and bounces through underwater mesh tunnels! *(Behavior inspired by classic Bounce physics summarized from search; direct canonical source not verified.)*
  - Activate low-oxygen beacons to fire an EPO flare that spawns extra helpful oxygen rings or a friend boost.
- **Fun rating:** **4 / 5** — A refreshing cool-blue/teal palette break from warm reds and oranges, and a brilliant excuse for *Bounce*-style floating vs. sinking puzzles.

### 10. A Wound with Clotting
- **What really happens:** **Hemostasis** stops bleeding in fast steps: (1) **vasoconstriction** narrows the vessel to slow flow; (2) **platelets** stick to the broken wall, turn spiky/sticky, and clump into a temporary **platelet plug**; (3) the coagulation cascade turns fibrinogen into **fibrin** threads that weave a tough **fibrin mesh** trapping cells; (4) the exposed top dries into a protective **scab** while healing happens underneath ([PMC9947489](https://pmc.ncbi.nlm.nih.gov/articles/PMC9947489/)).
- **What you could SEE:** A bright, **sunny golden-sunset outdoor edge**! Unlike every other stage, you finally glimpse bright daylight sky *outside* the body beyond a giant gap in the coral wall! Cute little round **Platelet** builders link hands to form golden trampoline bridges and glowing amber-white **fibrin spiderweb ropes** weaving overhead into a crisp toasted-caramel scab roof. Zero graphic gore—make it look like a sunlit treehouse/canyon repair site!
- **Game mechanic *(my idea)*:** **Dynamic building platforms, bouncing fibrin webs & climax finale.**
  - Step on platelets and they *link hands* to unfold temporary springy bridges across the breach (matching [CAST.md](../../art/CAST.md)).
  - Bounce on stretchy golden fibrin webs like trampolines while dodging germs sneaking in from the sunny outside sky (staph clusters, strep chains, spiky viruses needing Y-shaped antibodies).
  - *Note on the Mosquito boss* in [CAST.md](../../art/CAST.md): framing the final boss as a comic **mosquito proboscis** poking down from the daylight gap (rather than a whole bug swimming inside a vein) is both funnier *and* much more accurate! (See Section 3.)
- **Fun rating:** **5 / 5** — Incredible dramatic payoff and visual finale! Turning a scary idea (a cut) into a bright cooperative construction site keeps the game sunny.

### 11. Blood Bank and Transfusion
- **What really happens:** Donated packed red blood cells can be refrigerated safely at 1–6 °C for **up to 42 days** in additive solution ([PMC2851210](https://pmc.ncbi.nlm.nih.gov/articles/PMC2851210/)). Compatibility depends on **ABO** antigens (A, B, AB, O) and **Rh** factor (+ / −): **O-negative** red cells lack A, B, and RhD antigens (universal RBC donor), while **AB-positive** patients can receive any ABO/Rh red cell type ([American Red Cross](https://www.redcrossblood.org/donate-blood/blood-types.html)).
- **What you could SEE:** A cheerful, frosty **mint-and-ice-blue snow level!** Soft icy cushions, rounded clear sky-blue pouches glowing like frosted lanterns, cheerful letter badges (**A, B, AB, O, +, −**), and festive frosty slides—like Mario's ice world, **not** a sterile hospital lab (respecting [BRIEF.md](../../art/BRIEF.md)'s rejection of "lab glass").
- **Game mechanic *(my idea)*:** **Slippery ice physics + matching colour/shape gates.**
  - Hemo wears a friendly badge (`O−` / `A` / `B` / `AB+`)—gates open cleanly based on matching shape+letter symbols (never colour alone, for accessibility!). `O−` opens every gate, teaching the universal donor rule through pure joy!
  - Collect chilly transfusion pouches before they warm up (generous timer—no stressful ticking clock!) or ride gently sloping frosty tubes.
- **Fun rating:** **4 / 5** — Gives the game a classic platformer **ice world** using real hematology! Just keep it cute and frosty (snowy lanterns & soft ice blocks), avoiding clinical syringes or lab-glass aesthetics.

### 12. Fever
- **What really happens:** When immune cells detect infection, they release **pyrogens** (chemical signals like interleukins) that travel to the brain's **hypothalamus**, raising the body's temperature set point. That higher temperature acts as a defense that boosts immune-cell activity (e.g., T cells, neutrophils) to help clear microbes ([PMC4204621](https://pmc.ncbi.nlm.nih.gov/articles/PMC4204621/)).
- **What you could SEE:** A bright, **toasty terracotta-orange and sunshine-gold lava/desert-heat world** (think *Super Mario* desert heat haze, never dark hellish fire!). Rising shimmering heat waves, glowing amber thermometer pillars in the background, cheerful pumped-up bouncing **neutrophils** wearing little speed headbands.
- **Game mechanic *(my idea)*:** **Heat updrafts & turbo-charged allies.**
  - Rising golden heat currents let Hemo glide high over wide gaps.
  - Because fever boosts immune helpers, riding bouncy **neutrophil** allies sends you flying extra far, and **complement cascade** invincibility stars appear slightly more often!
  - Some microbes overheat and slow down in sunny steam zones while puddles sizzle briefly into bouncy steam clouds.
- **Fun rating:** **3.5 / 5** — Cool modifier or mid-game remix variant ("Fever Mode" / warm bonus stage), though slightly less architecturally iconic than Heart, Lungs, Capillaries, or Wound.

### 13. High Altitude *(Bonus environment / special stage)*
- **What really happens:** At high altitude, lower air pressure means less oxygen reaches the lungs (**hypoxia**). The kidneys respond by releasing **erythropoietin (EPO)**, signaling the bone marrow to make more red blood cells—raising oxygen capacity, though very high red-cell counts can also thicken the blood (**increased viscosity**), making it harder to pump ([Cleveland Clinic](https://my.clevelandclinic.org/health/articles/24407-erythropoiesis); *general altitude-viscosity link confirmed via search summary; direct canonical NCBI page could not be resolved during link check*).
- **What you could SEE:** A crisp **alpine pink-and-lavender cloud-peak stage** — thin airy pastel skies, snow-tipped alveolar ridges, golden EPO wind-updrafts, and thick, syrupy ruby-honey pools in low valleys.
- **Game mechanic *(my idea)*:** **Floaty low-gravity + thick viscosity pools.**
  - Upper cloud routes have breezy, floaty jumps (less air resistance) and fewer oxygen rings; dipping into lower "high-viscosity" ruby pools makes rolling slow and super-bouncy like a trampoline gel.
- **Fun rating:** **3.5 / 5** — Really neat remix stage or secret unlockable 7th/bonus level once you beat the main 6.

---

### Ranked Top 8 Stage Settings *(my judgment for Hemo)*

For a **6-stage web game**, pick **6 stages with completely different colour palettes, silhouettes, and signature mechanics**, keeping 2 strong backups in case you expand to 8:

| Rank | Stage | Core Colour Story *(my idea)* | Signature Mechanic *(my idea)* | Why It Belongs |
|---|---|---|---|---|
| **1** | **Heart (Chambers & Valves)** | Coral pink, scarlet, gold arches | *Lub-dub* beat pumps & dual-side oxygen switch | Unforgettable centerpiece; music, visuals & biology fuse into one. |
| **2** | **Capillaries** | Honey cream, amber, translucent glass-like weave | Liquid **squash & squeeze** single-file puzzles (small vs. BIG Hemo) | Best possible use of Hemo being a *liquid drop* + *Bounce* DNA. |
| **3** | **Lungs (Alveoli)** | Pastel sky blue, mint clouds, rosy bridges | Inhale/exhale wind waves + dark→bright red O₂ charge | Huge sunny palette contrast; joyous classic platformer sky level. |
| **4** | **A Wound with Clotting** | Golden sunset + bright daylight gap, caramel scab | Platelets link hands into bridges, bouncy fibrin webs, comic mosquito proboscis boss | Thrilling, hopeful climax that turns a "scary" topic into teamwork. |
| **5** | **Veins** | Sunlit plum, slate-rose, ivory valve flaps | Vertical climb with **one-way valve trapdoor floors** & flexing muscle-pump lifts | Naturally intuitive mechanic; awesome vertical level variety. |
| **6** | **Bone Marrow** *(existing Stage 1)* | Warm ochre/yellow spongy cliffs, peach sky | Gentle World 1-1 onboarding: 5 hoops, BIG bag, sickle cell rescue, Stem Cell mentor | Already built & sunny; perfect warm starting home base. |
| **7** | **Arteries** *(swap/expansion)* | Bright scarlet, gold elastic bands | Fast downhill rolling, **Windkessel elastic recoil** trampolines, surfable pulse waves | Pure high-speed arcade thrill (great if expanding to 8, or swap in for a faster middle stage). |
| **8** | **Spleen** *(swap/expansion)* | Terracotta sieve lattice, ivory white-pulp lanterns | Filter screens, B-cell antibody pickup, funny Macrophage "quality inspector" chase | Strongest mid/late immune showcase and best playful boss concept. |

*(Runners-up: **Blood Bank** is a terrific frosty ice-world bonus stage with `O−` matching gates; **Kidney** gives classic *Bounce* float-vs-sink water physics if you ever add a water stage; **Fever** works great as a remixed challenge mode.)*

**Suggested 6-stage flow matching real circulation:**
1. **Bone Marrow** (home / born here) →
2. **Veins** (climb up toward the heart) →
3. **Heart — Right & Left** *(mid-game showcase)* →
4. **Lungs** (breezy sky detour for oxygen!) →
5. **Capillaries** *(squeeze puzzles — or Arteries if you prefer speed)* →
6. **The Wound** (sunny golden finale — seal the gap & beat the mosquito proboscis!)

*(Bonus 2 if expanded to 8: insert **Arteries** between Heart/Lungs and Capillaries, and **Spleen** right before The Wound!)*

---

## 3. Facts to Handle With Care (Accuracy & Respect)

A game about blood touches real conditions people live with every day. Handling them with accuracy and warmth keeps Hemo joyful, trustworthy, and respectful.

### A. Blood Colour Myth ("Deoxygenated Blood Is Blue")
- **The fact:** Human blood is **never blue**. Oxygen-rich blood is bright cherry-red; oxygen-poor blood is dark red/burgundy. Veins look bluish under skin only because of how skin tissue and light interact with the dark red blood underneath ([Cleveland Clinic](https://health.clevelandclinic.org/what-color-is-blood)).
- **How to handle in Hemo:** In the Lungs and Heart, change Hemo and background liquid from **dark burgundy/plum-red → bright cherry-red**, NOT blue → red! (You can still use cool pastel *sky/air* blues in the Lungs, *aqua* water in the Kidney, and *icy mint* in the Blood Bank for palette variety.)

### B. Sickle Cell Disease & Sickle Cell Trait
- **The fact:** Sickle cell disease (SCD) is a serious **inherited** blood disorder—not contagious—in which red blood cells can become hard, sticky, and C-shaped, blocking blood flow and causing pain/complications ([CDC: About Sickle Cell Disease](https://www.cdc.gov/sickle-cell/about/index.html)). **Sickle cell trait (SCT)** means inheriting one copy of the gene change; people with SCT generally do not have SCD symptoms, and carrying SCT offers partial protection against severe *Plasmodium falciparum* malaria—not complete immunity ([CDC PDF: Sickle Cell](https://www2c.cdc.gov/podcasts/media/pdf/SickleCell.pdf)).
- **Respectful language:** Health agencies emphasize **person-first language**—say *"a person living with sickle cell disease,"* never *"sickler"* or labels that reduce someone to a condition ([CDC story/resource](https://www.cdc.gov/sickle-cell/stories/harry-williams-jr.html)).
- **How to handle in Hemo:**
  - Your existing rule in [CAST.md](../../art/CAST.md) — **never an enemy, always a friend you rescue** — is spot-on.
  - One subtle polish *(my idea)*: when Hemo pops the bubble trapping the sickle cell friend, show the friend **smiling, waving, and floating happily alongside you** (maybe even handing you a tiny heart/shield sparkle!), rather than "fixing" or transforming them into a round cell. That avoids implying people with sickle cell are "broken."
  - In the Spleen stage, do **not** make sickle cells hazards that clog things or get eaten by the Macrophage boss. Keep obstacles strictly inanimate (debris/stiff wooden practice rings) or actual pathogens.

### C. Malaria
- **The fact:** Malaria is caused by ***Plasmodium*** parasites transmitted mainly through the bite of an infected female ***Anopheles*** mosquito ([CDC: Malaria Causes](https://www.cdc.gov/malaria/causes/index.html)). In the body, parasites travel to the **liver** to multiply, then invade and rupture **red blood cells**, causing waves of fever, chills, and anemia ([CDC DPDx: Malaria](https://www.cdc.gov/dpdx/malaria/index.html)). It is **not** contagious person-to-person through casual contact ([CDC: Malaria Causes](https://www.cdc.gov/malaria/causes/index.html)). Globally, malaria remains a severe, life-threatening burden—especially in sub-Saharan Africa ([WHO AFRO report](https://www.afro.who.int/sites/default/files/2017-11/WHO%20AFRO%20CDS%20Annual%20Report%202016%20web%20version_1.pdf)).
- **How to handle in Hemo:** Making the *microbe* (*Plasmodium*) or the biting *mosquito* a cheeky villain is scientifically accurate and respects the people affected. Keep it clearly about biology (never caricatures of any region or people). If you keep the "malaria parasite reverses controls" idea from [CAST.md](../../art/CAST.md), show a clear goofy dizzy-icon over Hemo and keep it brief (2–3 seconds) — or make it **optional/togglable** in Accessibility settings, because reversed controls can genuinely frustrate players!

### D. HIV
- **The fact:** HIV targets CD4+ T cells (immune helpers). With daily antiretroviral therapy (ART), people living with HIV who maintain an **undetectable viral load** have effectively zero risk of sexually transmitting HIV (**U=U: Undetectable = Untransmittable**). *(U=U consensus verified via search summary; CDC's `Let's Stop HIV Together` stigma language guide resolved directly below.)*
- **Respectful language:** Use *"person with HIV"* or *"person living with HIV"*—never *"AIDS victim," "sufferer," "HIV carrier," "clean/dirty,"* or conflating HIV with AIDS ([CDC Stigma Language Guide PDF](https://www.cdc.gov/stophivtogether/library/stop-hiv-stigma/fact-sheets/cdc-lsht-stigma-factsheet-language-guide.pdf)).
- **How to handle in Hemo *(my strong recommendation)*:** **Skip HIV as an enemy or mechanic in a sunny 6-stage arcade platformer.** Unlike a walking bacillus or a mosquito, HIV carries deep real-world social stigma and emotional weight—reducing it to a spiky cartoon bouncing enemy risks trivializing or stigmatizing a real community. If the game ever wants an educational glossary card, mention it calmly using CDC person-first, U=U framing; otherwise leave it out of gameplay.

### E. Blood Bank & Transfusion Safety
- **The fact:** Modern blood supplies are heavily screened: organizations like the American Red Cross test every donated unit for pathogen markers (including HIV, hepatitis, and others) using sensitive assays, and the WHO promotes mandatory quality-assured screening globally ([American Red Cross](https://www.redcrossblood.org/biomedical-services/blood-diagnostic-testing/blood-testing.html); [WHO Safe Blood Transfusion Module PDF](https://cdn.who.int/media/docs/default-source/blood-transfusion-safety/guidelines-and-principles-for-safe-blood-transfudion-practice-module-2-.pdf?sfvrsn=18dad0c7_1)).
- **How to handle in Hemo:** Treat blood bags and donation pouches as **strictly positive, heroic, life-saving helpers** (just like Hemo's BIG blood bag!). Never include "bad/poisoned donated blood" pickups, which reinforce fear of blood donation or transfusions.

### F. Quick Fact-Check of the Existing [CAST.md](../../art/CAST.md)
Checking the current draft cast against real biology:
- **Hookworm (veins boss):** *Slightly inaccurate.* Human hookworm larvae penetrate skin and travel briefly through the **bloodstream → right heart → lungs**, then get swallowed into the **small intestine** where adults live ([CDC DPDx: Hookworm](https://www.cdc.gov/dpdx/hookworm/index.html)). Fine as a playful cartoon cameo passing through a vein, *or* rename/swap to a more hematology-native boss (like a cheeky **Cholesterol Plaque Boulder** or **Macrophage**).
- **Leech (arteries boss):** *Inaccurate habitat.* Leeches are **external** segmented worms that attach to **skin** to drink blood—they do not swim inside arteries ([Britannica: Leech](https://www.britannica.com/animal/leech)). Best dropped or moved to the outside edge of the Wound stage (peeking in alongside the mosquito).
- **Mosquito (wound final boss):** *Fun with one tiny tweak!* Female mosquitoes use a **proboscis** to pierce skin and reach superficial blood vessels—they don't fly into a wound ([Britannica](https://www.britannica.com/animal/leech) — *note: I saw the CDC/Britannica proboscis summary in search, though only the `leech` URL resolved directly*). Depicting the **giant comic proboscis** poking down from the daylight gap while Hemo deflects it is super accurate *and* hilarious!
- **Complement cascade (star power-up):** *Brilliantly accurate!* The terminal complement cascade literally assembles a ring-like **Membrane Attack Complex (MAC)** that punches pores into bacterial membranes and pops (lyses) them ([NCBI Bookshelf NBK27100](https://www.ncbi.nlm.nih.gov/books/NBK27100/)). Visual idea: surround Hemo with glowing golden ring-sparks!
- **Spiky virus needing antibodies:** Good intuition—just clarify visually (small B-cell card or sparkle) that antibodies *tag and neutralize* viruses so immune cells clear them cleanly.

---

# Part B — What Goes Around the Stages

## 4. What a Finished 6-Stage Web Platformer Needs (vs. the 1-Level Demo)

Looking at [demo-screens.png](../../art/demo-screens.png), the current demo already has:
- Title text (`HEMO`, `PRESS SPACE TO START`, and one tiny low-contrast line: `ARROWS TO MOVE, SPACE TO JUMP, P TO PAUSE, M TO MUTE.`)
- Level Clear screen (`IRON 18  RESCUED 0  TIME 0:27`, `PRESS SPACE TO PLAY AGAIN`)
- Game Over screen (`PRESS SPACE TO TRY AGAIN`)
- Clean minimal gameplay HUD (3 drop lives, `0/5` hoops, coin counter, `MARROW` stage label)

What turns that single-level demo into a **finished, welcoming 6-stage web game**:

| Item | Priority for a 6-Stage Web Game | Why & What It Should Contain *(my judgment)* |
|---|---|---|
| **Title menu** | **Essential** | Clean logo over the *live, sunny animated bone-marrow scene* (Hemo gently bouncing in place). Buttons: **Play / Continue** (primary, auto-selected), **Stages** (unlocked after Stage 1 or accessible directly), **Settings**, **Controls** icon. Works with Enter/Space, gamepad A, mouse click, and touch tap! Currently only `PRESS SPACE TO START` works—looks dead to mobile/mouse/gamepad players. |
| **Level select / Body map** | **Essential** | A simple, joyful **6-stop circulatory loop map** drawn as rounded stepping-stone icons (Marrow → Veins → Heart → Lungs → Capillaries → Wound) showing best iron coins, sickle cell rescue icon, and cleared badge. Lets players replay favourites and immediately see the game's whole journey. |
| **How-to-play / Controls screen** | **Essential** *(compact)* | **One glanceable icon sheet** (no wall of text!), accessible from Title and Pause. Automatically highlights whichever device you used last: **Keyboard**, **Gamepad**, or **Touch**. Remove the tiny low-contrast text sentence from the title screen. |
| **Pause menu contents** | **Essential** | Pressing `P` / `Esc` / Start / tapping top-right `⏸` dims the world softly and shows: **Resume**, **Restart Stage** (from start), **Retry Checkpoint** (optional shortcut if stuck), **Controls**, **Settings** (or direct Music/SFX toggles), **Stage Map / Exit to Title**. *Notice:* the demo has `P TO PAUSE` listed, but needs an on-screen touch/mouse pause button too! |
| **Settings** | **Essential** *(small)* | Keep it to one screen, zero clutter: **Music volume / mute**, **SFX volume / mute**, **Fullscreen toggle**, **Touch controls: Auto / On / Off** (plus Left/Right swap or size on touch), **Screen shake: On / Off**, **Clear Save Data** (with a confirmation step!). |
| **Saving progress** | **Essential** | Save unlocked stages, cleared flags, best iron count, rescued sickle cells, best times, and audio/accessibility settings in **`localStorage`** wrapped in `try/catch` (private browsing can throw errors, so fall back safely to in-memory state). Auto-save on every stage clear and setting change. |
| **Results screen** | **Essential** | Upgrade the demo's `LEVEL CLEAR!` overlay with: **Next Stage** (primary button!), **Replay Stage**, **Stage Map**, plus clear **visual icons** for Hoops (`5/5`), Iron (`18/25`), Rescued Sickle Cells (`1/1`), Time (`0:27`), and a celebratory **Game Clear!** screen after Stage 6 showing totals across the whole body. On Game Over: add **Try Again** (restarts stage cleanly) AND **Stage Map**. |
| **Music & Sound FX** | **Essential** | Crisp, cheerful chiptune/pixel tracks (at least 1 sunny theme + Heart beat track + finale, or 3–4 looping motifs) plus juicy liquid SFX (boing, squish, splash, ring chime, rescue jingle, soft thud). Unlock Web Audio cleanly on the *first user gesture* (click/tap/key), and remember mute preference in `localStorage`. |
| **First-minute teaching without text** | **Essential** | Build Stage 1's opening 3 screens like *Super Mario Bros.* 1-1: safe drop-in, one glowing coin arc that invites jumping, one oxygen ring that lights up bright when rolled through, one gentle bacillus with space to jump *over* or *on*, one unmissable BIG blood bag, and one sickle cell bubble right in your path. *(No popup paragraphs!)* |
| **Accessibility options** | **Essential** *(basics)* / Nice *(extras)* | **Essential basics** ([Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/)): never rely on *colour alone* (match shapes + icons on hoops, gates, oxygen state, and hazards); generous **coyote time** & **jump buffering** so jumping feels fair; **reduced flash/screen shake** toggle; **full keyboard/gamepad menu navigation** with a crisp visible focus highlight ([Microsoft XAG 112](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)). **Nice extras:** *Celeste*-style Assist Mode toggles (slow game speed 75%, infinite lives/no gameover, disable reversed controls on malaria). |
| **Web browser hygiene *(things not named in prompt)*** | **Essential** | **Auto-pause + mute on tab switch** (`visibilitychange` and `blur` listeners — never leave music blaring or kill the player while they switch tabs!); **Loading screen** (progress bar so pixel art & audio never pop in broken); **Fullscreen button**; **Responsive letterboxed scaling** with `touch-action: none` & `user-select: none` on the canvas; **On-screen HUD icon buttons** for **Mute** and **Pause** (huge for web/itch.io players!). |
| **Credits** | **Nice to have** | One clean static page linked from the Title menu ("Credits") listing art, code, blood-language engine, music, fonts, and biology reviewers/sources—plus a short warm note thanking blood donors and sickle cell educators. Takes 20 minutes to build and makes a small game feel genuinely *finished*. |
| **Story / Framing** | **Nice to have** *(keep tiny!)* | Skip long cutscenes. Just **one adorable visual opener** (a 2-line speech bubble from the wise old **Stem Cell** in Bone Marrow, or a 3-panel pixel comic strip before Stage 1, plus a joyful wave at the Wound finale). Zero walls of text; always skippable with any button. |
| **One-click Stage Check / "Did you know?" card** | **Nice to have** | **One tiny optional sentence** of real blood science on the Stage Clear screen (e.g., *"Red cells squeeze through capillaries thinner than themselves!"* with a tiny icon) — totally optional to read, never blocks hitting **Next Stage**. |
| **Key/Button Remapping** | **Nice to have** | Great for accessibility ([Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/)), especially for left-handed players or AZERTY/Dvorak keyboards. At minimum support **both Arrow keys AND WASD** plus **Space / Z / W / Up** for jump out of the box! |
| **Speedrun medals / Hidden collectibles / New Game+** | **Skip** *(for v1)* | Best time + iron count is already plenty for replayability in a 6-stage web game. Gold/Silver/Bronze time medals can wait for v2. |
| **Multiple save slots, cloud sync, accounts, leaderboards** | **Skip** | Overkill for a short 6-stage browser platformer; adds friction and privacy/backend cost. `localStorage` is enough. |
| **Complex inventory / shop / XP trees / skill upgrades** | **Skip** | Breaks the clean pick-up-and-play *Bounce* + *Mario* identity. Power-ups belong *inside* levels! |
| **Multi-language localization** | **Skip** *(for v1)* | Keep UI labels ultra-short (`PLAY`, `STAGES`, `RESUME`, `RETRY`, `NEXT`) and icon-driven so players everywhere understand immediately even before translating. |
| **Online multiplayer / co-op** | **Skip** | Completely outside scope for a compact browser platformer. |

### Specific Fixes Spotted in [demo-screens.png](../../art/demo-screens.png)
1. **Title control hint readability:** `ARROWS TO MOVE, SPACE TO JUMP, P TO PAUSE, M TO MUTE.` sits thinly over the bright pale bone arch and is hard to read at half-width. Replace with clear button glyphs or a small `CONTROLS` button.
2. **Keyboard-only wording:** `PRESS SPACE TO START`, `PRESS SPACE TO PLAY AGAIN`, and `PRESS SPACE TO TRY AGAIN` alienate touch and gamepad players. Use real clickable/tappable pixel buttons (`PLAY`, `NEXT STAGE`, `TRY AGAIN`) that *also* accept `Space`/`Enter` or gamepad `A`.
3. **Missing quick-click icons:** Add subtle top-right **Mute** (`🔊`) and **Pause** (`⏸`) icons on gameplay HUD so mouse and touch users don't have to remember `M` and `P`.
4. **Game Over clarity:** Right now `GAME OVER` resets straight back with `TRY AGAIN`—make sure players keep their unlocked stages in the Stage Map and know they won't lose progress from Stage 1–5!

---

## 5. Good Examples of Start Menus, Pause Menus & Control Prompts

### What Great Small Games Do *(with takeaways for Hemo)*

| Game | Start / Pause / Teaching Pattern | What Makes It Good |
|---|---|---|
| ***Super Mario World*** (SNES) | Title runs over a live demo loop; pressing Start drops straight onto the colourful overworld map *(well-known classic design from search summary)*. | Zero menu bloat—within 2 seconds you are looking at the joyful world and clicking your stage. |
| ***Celeste*** (2018) | Clean title over animated mountain art; pause menu softly tints the game and offers **Resume, Retry, Assist Mode, Options, Save & Quit** *(design details from search summaries; Assist Mode philosophy widely documented)*. | **Instant retry** removes frustration, and **Assist Mode** sits right beside normal options with respectful, non-judgmental wording (granular sliders instead of a patronizing "Easy Mode"). |
| ***Shovel Knight*** (2014) | Crisp retro-framed start screen and focused pause overlay *(from search summary)*. | Nostalgic pixel framing feels *part of the world*, not a generic grey HTML modal slapped on top of a game. |
| ***Downwell*** (2015) | Ultra-minimalist start & pause: **Resume, Options, Quit** *(from search summary)*. | Zero bloat. Arcade games stay snappy when pause shows only actions you actually need right now. |
| ***Baba Is You*** (2019) | Clean low-clutter pause overlay + instant Restart shortcut that keeps the puzzle visible *(from search summary)*. | Preserves spatial memory—players can glance at the screen while paused to plan their next bounce or jump. |
| ***Super Mario Bros.* World 1-1** (1985) | No text tutorial at all: player starts on the left, walks right into a lone Goomba, hits a reward block, and gets pushed toward a helpful Mushroom *(classic breakdown from search summaries)*. | Safe teaching through *geometry* and *positive surprise* beats every text popup. |
| ***Hollow Knight*** (2017) | Minimal environmental teaching in King's Pass; tiny contextual button glyphs appear only when standing next to interactable objects *(from search summary)*. | Respects the player's intelligence—no giant frozen tutorial boxes interrupting flow. |
| ***Cuphead*** (2017) | Optional tutorial room drawn like an animator's sketch board, with simple icons/prompts integrated into the background art *(from search summary)*. | If you *do* show a prompt, integrate it into the game's art style (for Hemo: chalky bone-signposts or speech-free floating icon bubbles). |
| **Nokia *Bounce*** (2001) | Tiny HUD, unmistakable glowing rings that open the exit, instant understanding of rolling, big-vs-small ball size, and floating *(from search summaries)*. | Shows how little text a great ball-platformer needs: **ring counter + lives + exit door** explains 90% of the game. |

### Showing Controls Across Keyboard, Gamepad, and Touch

The best modern web games **never show all three control schemes at once**. Detect the **last input device used** (`keyboard` / `gamepad` / `touch`) and swap icons dynamically *(standard web multi-input architecture)*.

#### 1. Keyboard
- **Support natural defaults out of the box:** `Arrow Keys` **and** `WASD` to move; `Space` / `Z` / `Up` / `W` to jump; `X` / `Shift` / `Down` if Hemo gains a squeeze or shoot move; `P` / `Esc` to pause; `M` to mute; `R` for quick retry.
- **Visual style:** Small pixel keycaps matching Hemo's cream-and-maroon UI palette (e.g., `[←][→]`, `[SPACE]`).
- **Menu navigation:** Arrow keys / `W`/`S` move a bright bouncing drop cursor; `Enter`/`Space` confirms; `Esc` goes back. Every menu must work 100% with **no mouse** ([Microsoft XAG 112](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)).

#### 2. Gamepad *(Browser Gamepad API)*
- **How it works cleanly on the web:** Listen for `gamepadconnected` and **poll `navigator.getGamepads()` inside the game loop**—the browser API is polling-based, not event-driven for button holds ([MDN: Navigator.getGamepads()](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/getGamepads)).
- **Crucial gotchas:**
  - Always apply a **stick deadzone** (around `0.15–0.20`) so slight stick drift doesn't roll Hemo endlessly or steal focus from the keyboard!
  - Support both **D-pad** (standard indices `14`/`15`) and **left stick** (`axes[0]`).
  - Map standard layout: Bottom face button (`A` / Cross, `buttons[0]`) = Jump / Confirm; Right face (`B` / Circle, `buttons[1]`) = Shoot/Action or Back in menus; `Start` (`buttons[9]`) = Pause.
  - Note: Browsers often hide/return `null` until a button on the controller is actually pressed after page load—so trigger the glyph switch only on real button/axis input.
- **Visual style:** Simple rounded colour-neutral button glyphs (label `A`/`B` or highlight bottom/right circle position so Xbox, PlayStation, and generic controllers all make sense).

#### 3. Touch (Phones & Tablets)
- **Layout:** Prefer **separate fixed Left & Right arrow buttons** on the bottom-left and a **large Jump button** on the bottom-right *(plus a secondary action button only on stages/power-ups that need antibodies or squeezing!)*. Discrete Left/Right avoids accidental up/down inputs that frustrate players on virtual D-pads. (Offer an optional setting to swap sides for left-handed players or enlarge buttons.)
- **Hitbox & sizing:** Aim for visible buttons at least **44–48 CSS px** minimum (around **60–72 px** feels much better for frantic platforming Jump buttons), with **generous invisible padding (10–20 px hit slop)** around each button so thumbs never miss during a jump. *(Standard mobile accessibility targets from iOS/Android guidance cited in search summaries.)*
- **Opacity & feedback:** Keep idle controls semi-transparent (**30%–50% opacity**) so they don't hide bone cliffs or needles, jumping to **80%–100%** with a crisp press-down scale the instant a thumb touches them. Subtle optional vibration (`navigator.vibrate(15)`) on jump/bounce is a lovely bonus on Android.
- **Browser lock-down (don't skip!):** Set CSS on the game canvas/container to stop accidental zoom, scroll, and long-press text selection:
  ```css
  canvas, #game-container {
    touch-action: none;
    -webkit-user-select: none;
    user-select: none;
  }
  ```
  And call `e.preventDefault()` on touch handlers (using Pointer Events where practical so multi-touch holds like *Left + Jump* work reliably!).
- **Auto-show rule:** Show touch buttons **only** after a touch event (or when `Touch Controls: On` is picked in Settings). Never clutter a desktop browser window with fake phone buttons!

### Ideal Menu Wireframe for Hemo *(my recommendation)*

```text
[ TITLE SCREEN — live sunny animated Marrow in background ]
                 HEMO
         [  PLAY / CONTINUE  ]   (selected, gentle bounce)
           [  STAGES  ]
   [ Controls ]   [ Settings ]   [ Credits ]     (top-right: [🔊])

[ PAUSE OVERLAY — tinted world still visible behind ]
               PAUSED
            [  RESUME  ]
          [ RESTART STAGE ]
            [  CONTROLS  ]
         [ Music 🔊 ] [ SFX 🔊 ]
        [ SETTINGS ]  [ STAGE MAP ]
```

---

## Sources List (All Verified Links)

**Games & Shows:**
- [Once Upon a Time... Life — Wikipedia](https://en.wikipedia.org/wiki/Once_Upon_a_Time..._Life)
- [Osmosis Jones classroom Q&A — Kansas Dept. of Health & Environment (PDF)](https://kic.kdheks.gov/Download_PDFS/TTVlE0/705653/Questions%20Over%20Osmosis%20Jones.pdf)
- [Cells at Work! Vol. 1 Review — AIPT](https://aiptcomics.com/2017/01/03/cells-at-work-vol-1-review/)
- [MicroBot Review — IGN](https://www.ign.com/articles/2011/01/08/microbot-review-2)
- [MicroBot Review — GameSpot](https://www.gamespot.com/reviews/microbot-review/1900-6286024/)
- [Mario & Luigi: Bowser's Inside Story — Metacritic](https://www.metacritic.com/game/mario-and-luigi-bowsers-inside-story/)
- [Mario & Luigi: Bowser's Inside Story Review — Eurogamer](https://www.eurogamer.net/mario-and-luigi-bowsers-inside-story-review)
- [El Stomacho ("My Heartburn's for You") — RaymanPC Wiki](https://www.raymanpc.com/wiki/en/El_Stomacho)
- [Nano Assault Review — Nintendo Life](https://www.nintendolife.com/reviews/3ds/nano_assault)
- [Trauma Center (video game series) — Wikipedia](https://en.wikipedia.org/wiki/Trauma_Center_(video_game_series))
- [Bio Menace — TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/BioMenace)

**Blood Biology & Medicine:**
- [Bone Marrow & Hematopoiesis — NCBI Bookshelf (NBK534246)](https://www.ncbi.nlm.nih.gov/books/NBK534246/)
- [Bone Marrow MeSH Summary — NCBI](https://www.ncbi.nlm.nih.gov/sites/entrez?Db=mesh&Cmd=DetailsSearch&Term=%22Bone%20Marrow%22%5BMeSH+Terms%5D)
- [Veins & Valves — Cleveland Clinic](https://my.clevelandclinic.org/health/body/23360-veins)
- [Skeletal Muscle Pump — CV Physiology](https://cvphysiology.com/cardiac-function/cf018)
- [How Blood Flows Through the Heart — NHLBI](https://www.nhlbi.nih.gov/health/heart/blood-flow)
- [Cardiac Cycle (Systole & Diastole) — NCBI Bookshelf (NBK459327)](https://www.ncbi.nlm.nih.gov/books/NBK459327/)
- [How the Lungs Work (Alveoli & Gas Exchange) — NHLBI](https://www.nhlbi.nih.gov/health/lungs/respiratory-system)
- [What Color Is Blood? — Cleveland Clinic](https://health.clevelandclinic.org/what-color-is-blood)
- [Elastic Arteries & Windkessel Effect — NCBI Bookshelf (NBK57139)](https://www.ncbi.nlm.nih.gov/books/NBK57139/)
- [Capillaries & Microcirculation — NCBI Bookshelf (NBK53443)](https://www.ncbi.nlm.nih.gov/books/NBK53443/)
- [Red Blood Cell Deformability — PMC (PMC6873820)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6873820/)
- [Spleen Anatomy & Filtration — NCBI Bookshelf (NBK537307)](https://www.ncbi.nlm.nih.gov/books/NBK537307/)
- [Liver Iron & Kupffer Cell Recycling — PMC (PMC7611037)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7611037/)
- [Liver & Clotting Factors — NCBI Bookshelf (NBK482419)](https://www.ncbi.nlm.nih.gov/books/NBK482419/)
- [Erythropoiesis & Kidney EPO — Cleveland Clinic](https://my.clevelandclinic.org/health/articles/24407-erythropoiesis)
- [Hemostasis (Clotting & Wound Repair) — PMC (PMC9947489)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9947489/)
- [Red Blood Cell 42-Day Storage — PMC (PMC2851210)](https://pmc.ncbi.nlm.nih.gov/articles/PMC2851210/)
- [Blood Types (ABO & Rh Compatibility) — American Red Cross](https://www.redcrossblood.org/donate-blood/blood-types.html)
- [Fever & Immune Response — PMC (PMC4204621)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4204621/)
- [Complement System & Membrane Attack Complex — NCBI Bookshelf (NBK27100)](https://www.ncbi.nlm.nih.gov/books/NBK27100/)

**Sensitive Topics & Cast Fact-Checks:**
- [About Sickle Cell Disease — CDC](https://www.cdc.gov/sickle-cell/about/index.html)
- [Sickle Cell Trait & Malaria Fact Sheet — CDC (PDF)](https://www2c.cdc.gov/podcasts/media/pdf/SickleCell.pdf)
- [Living With Sickle Cell Story (Person-First Example) — CDC](https://www.cdc.gov/sickle-cell/stories/harry-williams-jr.html)
- [How Malaria Spreads — CDC](https://www.cdc.gov/malaria/causes/index.html)
- [Malaria Parasite Life Cycle — CDC DPDx](https://www.cdc.gov/dpdx/malaria/index.html)
- [WHO African Region Annual Report (Malaria Burden, PDF)](https://www.afro.who.int/sites/default/files/2017-11/WHO%20AFRO%20CDS%20Annual%20Report%202016%20web%20version_1.pdf)
- [HIV Stigma Language Guide — CDC Let's Stop HIV Together (PDF)](https://www.cdc.gov/stophivtogether/library/stop-hiv-stigma/fact-sheets/cdc-lsht-stigma-factsheet-language-guide.pdf)
- [Blood Testing & Safety — American Red Cross](https://www.redcrossblood.org/biomedical-services/blood-diagnostic-testing/blood-testing.html)
- [Safe Blood Transfusion Guidelines Module 2 — WHO (PDF)](https://cdn.who.int/media/docs/default-source/blood-transfusion-safety/guidelines-and-principles-for-safe-blood-transfudion-practice-module-2-.pdf?sfvrsn=18dad0c7_1)
- [Hookworm Life Cycle — CDC DPDx](https://www.cdc.gov/dpdx/hookworm/index.html)
- [Leech Biology — Encyclopædia Britannica](https://www.britannica.com/animal/leech)

**UX, Input & Accessibility:**
- [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/)
- [Xbox Accessibility Guideline 112: UI Navigation — Microsoft Learn](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/112)
- [Gamepad API (`Navigator.getGamepads()`) — MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/getGamepads)

*(Project files referenced: [CAST.md](../../art/CAST.md), [BRIEF.md](../../art/BRIEF.md), [demo-screens.png](../../art/demo-screens.png).)*
