# Stage Design and Progression in Classic Side-Scrolling Platformers

Findings for **Hemo**, a pixel-art blood-drop platformer between Nokia's *Bounce* and *Super Mario* (~6 stages, under an hour, using run, variable-height jump, stomp, blood bags, springs, bumpers, needles, iron coins, 5 oxygen hoops, and sickle cells).

Verified links point directly to real pages. Where a redirect returned 403/404, the site and page are named without a link. Ideas invented for *Hemo* are marked plainly.

---

## 1. The Structure of a Good Level

The clearest formula in classic platforming is **kishōtenketsu**, a four-step structure formalized by Nintendo director **Koichi Hayashida** ([Eurogamer](https://www.eurogamer.net/how-nintendos-best-mario-levels-were-structured-using-chinese-poetry); also Mark Brown's *Game Maker's Toolkit* "4 Step Level Design" and a *Game Developer* interview, links unconfirmed):

1. **Introduce (*Ki*):** One new idea in a safe spot where mistakes cost nothing.
2. **Develop (*Shō*):** Reuse it with a real gap, enemy, or timing test.
3. **Twist (*Ten*):** Flip expectations or pair it with another hazard for an "aha!" moment.
4. **Conclude (*Ketsu*):** One crisp final test, then exit.

*Celeste* director **Maddy Thorson** adds a pacing rule: alternate intense stretches with brief **breather beats** so tension rises and falls instead of ramping straight up ([GDC 2017 talk](https://www.youtube.com/watch?v=4RlpMhBKNr0)).

### Five Real Levels, Beat by Beat

#### 1. *Super Mario Bros.* — World 1-1 (Wordless onboarding)
Sources: [Super Mario Wiki](https://www.mariowiki.com/World_1-1_(Super_Mario_Bros.)), [Iwata Asks](https://iwataasks.nintendo.com/interviews/wii/nsmb/1/4/).
- **Safe start:** Flat ground, empty space ahead, zero danger while testing move and jump.
- **First enemy:** One slow Goomba under low blocks; even an early death costs nothing and teaches avoidance or stomping.
- **Forced good find:** A `?` block spawns a Super Mushroom that bounces off a pipe back toward Mario, catching even nervous players.
- **Escalating gaps:** Solid stairs, then the first pit, then varied pipes teaching jump height (one hides an underground bonus room).
- **Finish:** Tighter gap-and-enemy combos leading to a staircase and flagpole.

#### 2. *Super Mario Bros. 3* — World 1-1 (Power-up playground)
Source: [Super Mario Wiki](https://www.mariowiki.com/World_1-1_(Super_Mario_Bros._3)).
- **Introduce:** Flat terrain, Goombas, a low `?` block (needs a kicked Koopa shell if small), and the **Super Leaf**.
- **Develop:** Pipes (with a Venus Fire Trap), Koopa Troopas, and wide stretches to charge the P-Meter.
- **Twist / secret:** Flying upward enters a hidden cloud zone with coins, a 1-Up, and a giant pipe top.
- **Conclude:** The pipe drops into a "3"-shaped coin bonus room and exits just before the goal.

*Single-stage toy:* **World 5-3** centers entirely on [Goomba's Shoe](https://www.mariowiki.com/Goomba%27s_Shoe), discarded at the exit.

#### 3. *Yoshi's Island* — 1-7: "Touch Fuzzy, Get Dizzy" (Level-long gimmick)
Source: [Super Mario Wiki](https://www.mariowiki.com/Touch_Fuzzy_Get_Dizzy).
- **Warm-up:** Branches, dirt blocks, and a hidden key to a mini-game door before the Middle Ring checkpoint.
- **Gimmick intro:** Flat ground with **Fuzzies** that warp the screen and scramble movement into a swaying dizzy state.
- **Variation:** Sinking wooden platforms over water plus indestructible Tap-Taps shift focus to footing.
- **Secret climax:** A hidden Spring Ball, pushable Chomp Rock, and Winged Cloud sprout a beanstalk to sky Red Coins.

#### 4. *Donkey Kong Country 2* — Toxic Tower (Rising vertical escape)
Source: [Super Mario Wiki](https://www.mariowiki.com/Toxic_Tower_(Donkey_Kong_Country_2)). *(Note:* [Mine Cart Carnage](https://www.mariowiki.com/Mine_Cart_Carnage) *is in DKC1, not DKC2.)*
- **Rattly (bounce climb):** Rising toxic sludge starts; Rattly leaps up ledges and past Zingers.
- **Squawks (tight flight):** Before the Star Barrel checkpoint, flight replaces jumping through cramped Zinger shafts.
- **Squitter (build a climb):** Near the top, shoot web platforms upward (fake-wall Bonus Barrel optional).
- **Escape:** Hit the top exit before the sludge catches up.

#### 5. *Shovel Knight* — Plains of Passage (Tutorial + boss exam)
Source: [HonestGamers walkthrough](https://www.honestgamers.com/guides/shovel-knight/20/read/400.html); indestructible checkpoint note from Shovel Knight Wiki (unconfirmed).
- **Safe basics:** Beetos and dirt mounds teach digging; **checkpoints stay indestructible** here so newcomers can't lose them.
- **Core tool:** Damaging bubbles over hazards teach the downward Shovel Drop bounce.
- **Combined threat:** Sleeping dragons spit bubble streams while breakable walls hide gems.
- **Exam:** **Black Knight** mirrors your own jump and drop rhythm before the world map opens.

**Takeaway for *Hemo*:** In a 1–2 minute stage, show the new idea safely in the first 15 seconds, escalate past the checkpoint, add one twist, and wrap up cleanly. Hemo's 5 hoops naturally signpost each beat.

---

## 2. Making Stages Feel Different Beyond Scenery

Stages feel different when they change **what the player must do**, not just the wall art. Retro Studios demonstrates this by layering mechanics with camera shifts and living backgrounds ([GMTK — Tropical Freeze](https://www.youtube.com/watch?v=JqHcE6B4OP4)).

| Stage type | Asks of the player | Classic examples | *Hemo* fit *(our ideas)* |
|---|---|---|---|
| **Standard horizontal** | Read sightlines, chain jumps, check overhangs. | *SMB* 1-1; *SMB3* 1-1; *Shovel Knight*. | **Bone Marrow** *(exists)*. |
| **Tight precision / maze** | Micro-adjust jumps inside narrow corridors. | *DKC2* [Bramble Scramble](https://www.mariowiki.com/Bramble_Scramble_(Donkey_Kong_Country_2)). | **Capillaries** — narrow tunnels BIG Hemo can't fit through, like [*Bounce*](https://en.wikipedia.org/wiki/Bounce_(video_game_series)). |
| **Vertical climb** | Read upward; manage height and fall cost. | *DKC2* [Toxic Tower](https://www.mariowiki.com/Toxic_Tower_(Donkey_Kong_Country_2)). | **Veins** — one-way valves & Neutrophil rides. |
| **Ride / auto-scroller** | React without pausing to a moving track/screen. | *DKC1* [Mine Cart Carnage](https://www.mariowiki.com/Mine_Cart_Carnage); *TF* [Sawmill Thrill](https://www.mariowiki.com/Sawmill_Thrill); *SMB3* 1-4 (unconfirmed). | Short beat only; skip full slow auto-scrollers. |
| **Chase** | Commit forward; backtracking kills you. | *Celeste* Ch. 2 Badeline; *Rayman Origins* Tricky Treasures (links unconfirmed). | **Rolling clot** downhill; **Macrophage** hunter. |
| **Rhythm / musical flow** | Move on the beat for one unbroken wave. | *Rayman Legends* Castle Rock ([RayTunes](https://raytunes.raymanpc.com/old/raymanl.html), [Designing Sound](https://designingsound.org/2017/12/06/rayman-fun-sound-music-an-interview-with-francois-dumas/)); *TF* [Grassland Groove](https://www.mariowiki.com/Grassland_Groove). | **Arteries** heartbeat surge pulse. |
| **Water / altered physics** | Re-learn drag and buoyancy. | [*Bounce*](https://en.wikipedia.org/wiki/Bounce_(video_game_series)) float/sink; *TF* Irate Eight (unconfirmed). | Skip sluggish water stages; use brief current bursts. |
| **Dark / low-visibility** | Navigate shorter sightlines via light cues. | Classic ghost/cave stages. | Dim **Spleen** with bright cells & needles. |
| **One-stage gimmick** | Learn one fun rule that doesn't linger. | *SMB3* [Goomba's Shoe](https://www.mariowiki.com/Goomba%27s_Shoe); *Yoshi* [Touch Fuzzy](https://www.mariowiki.com/Touch_Fuzzy_Get_Dizzy). | **The Wound** cracking scab ledges. |
| **Boss arena** | Read telegraphs using core movement. | *Shovel Knight* Black Knight; *DKC1* bosses. | Short 3-to-5-hit stomp arenas. |

**Rule:** Never put two stages with the same feel back to back. Alternate **horizontal/vertical**, **calm/fast**, and **open/tight**.

---

## 3. Progression for a 6-Stage, Under-1-Hour Game

- **World map vs. level list:** Full maps suit huge games (*SMB3*, *SMW* Star Road and dynamic routes like [Chocolate Island 2](https://www.mariowiki.com/Chocolate_Island_2), *Shovel Knight*). For 6 short stages, **use one clickable blood-vessel route strip** (6 nodes showing best time, iron, and rescued sickle cells). It gives journey charm without building an overworld *(our idea)*.
- **Unlocking:** Unlike *Rayman Origins* (Electoon gates) or *DKC: Tropical Freeze* (K-O-N-G letters unlocking bonus temples; links unconfirmed), **unlock stages linearly (1→6) and allow instant replay** of cleared stages. Never lock the main ending behind optional collectibles.
- **New abilities vs. new obstacles:** *Kirby Super Star* layers deep Copy Ability move sets for a wide skill gap ([Source Gaming — Sakurai](https://sourcegaming.info/2018/03/18/the-character-named-kirby-sakurais-famitsu-column-vol-17-2/)). *Mario* and *DKC* mostly vary **obstacles** and temporary toys ([Goomba's Shoe](https://www.mariowiki.com/Goomba%27s_Shoe)). For 6 stages, **keep the permanent kit small (run, jump, stomp, BIG swap)** and treat extras (like B cell antibodies or complement) as optional one-stage spices.
- **Replay collectibles:** Classic games use 3–5 visible risks per stage: *SMW* [Dragon Coins](https://www.mariowiki.com/Dragon_Coin) (5), *NSMB* Star Coins (3), *DKC* K-O-N-G letters (4), *Yoshi* Red Coins/Flowers/Stars ([Touch Fuzzy](https://www.mariowiki.com/Touch_Fuzzy_Get_Dizzy)), *Celeste* optional strawberries ([GDC](https://www.youtube.com/watch?v=4RlpMhBKNr0)), and *Rayman* Speed Trophies (unconfirmed). **For *Hemo*:** Keep the **5 oxygen hoops** mandatory to exit, and use 3 optional replay targets already echoed by the demo screen: **rescued sickle cells**, **iron count**, and **best time** *(with bronze/silver/gold targets — our idea)*.
- **Lives vs. unlimited retries:** *Rayman*, *Celeste*, and *Shovel Knight* dropped arcade Game Overs so players stay in flow; *Shovel Knight* even lets veterans smash checkpoints for gold ([Yacht Club Games — Check Point Design](https://www.yachtclubgames.com/blog/check-point-design/)). Like *SMW*'s first [Checkpoint](https://www.mariowiki.com/Checkpoint), **drop Game Overs in *Hemo*** and respawn fast at the checkpoint. On a short web game, losing all lives and restarting from tile 0 drives players to close the tab.
- **What iron coins should buy:** Without Game Overs, *Mario*'s 100-coin 1-Up loses value. Follow *Tropical Freeze*'s [Funky's Fly 'n' Buy](https://www.mariowiki.com/Funky%27s_Fly_%27n%27_Buy) or *Shovel Knight*'s shop instead. **For *Hemo* *(our idea)*:** Either award a high-iron badge per stage, or add a tiny **Stem Cell shop** selling three safe perks: a **starting blood bag** (soft assist), **drop tints / splash trails** (cosmetics), and a **sickle-cell ping hint**.

---

## 4. Boss Design (Run, Jump, and Stomp Only)

**How many bosses?** In a 6-stage, under-1-hour game, **3 bosses is ideal** (midpoint, penultimate, final), or **4 max** using all four in `CAST.md` if the first fights stay quick (**3 hits, ~30–45 s**). Use the classic **rule of three** like [Boom Boom](https://www.mariowiki.com/Boom_Boom) (3 stomps, faster each hit). Save **5 hits** for the final boss.

**Proven stomp-only patterns:**
- **Rhythmic hopper:** *DKC1* Very Gnawty hops back and forth; stomp on landing pause as hops speed up (5 hits; wiki link returned 404).
- **State swap:** *DKC1* King K. Rool throws his spiky crown; stomp only while bare-headed (link returned 404).
- **Charge → spin → dizzy:** *Mario* [Boom Boom](https://www.mariowiki.com/Boom_Boom) forces a jump over its invulnerable spin between stomps.
- **Stationary hazard tree:** *Kirby* [Whispy Woods](https://wikirby.com/wiki/Whispy_Woods) stays put and drops/blows telegraphed hazards (for stomp-only, make a bounceable drop reach its face).
- **Bridge-drop escape:** *SMB* Bowser isn't stomped — bait a jump, run under, hit the axe (wiki link unconfirmed).
- **Mirror duel:** *Shovel Knight* [Black Knight](https://www.honestgamers.com/guides/shovel-knight/20/read/400.html) tests your own jump/drop rhythm.

**Designs for *Hemo*'s four planned bosses *(our ideas)* — run, jump, and stomp only:**
- **Hookworm (Veins — 3 hits, optional):** Arcs out of the floor, exposing its back between hops; speeds up per hit. *(Cut to a stage hazard if trimming to 3 bosses.)*
- **Leech (Arteries — 3 hits):** Fast protected lunge that gets **swollen and stuck** after missing, opening one clean head stomp.
- **Macrophage (Spleen — chase or 3 hits):** Stalks forward down the final hall; either hit a drain-valve switch behind it (Bowser-style) or bounce off its waste bubbles to stomp its top.
- **Mosquito (The Wound — 5 hits / 3 phases):** *P1 (2 hits):* Hovers, telegraphs a straight stab, gets stuck in the scab for 1.5 s to stomp. *P2 (2 hits):* Adds a low swoop + needle droplets. *P3 (1 hit):* Faster double-stab telegraph, with a side-spring blood bag.

---

## 5. Ordering 6 Stages for Difficulty and Variety

**Capillaries** (Stage 2) is our suggestion to fill the 6th slot and use `CAST.md`'s *"too wide for narrow tunnels"* rule (an alternative is **Lungs** for an airy rising-breath breather). All other stages and bosses come from `CAST.md`.

| # | Stage | Feel | One new idea | New enemy / friend | Boss | Difficulty |
|---|---|---|---|---|---|---|
| **1** | **Bone Marrow** *(exists)* | Open horizontal, warm | Core kit: jump, stomp, 5 hoops, blood bag, spring, bumper, needles | Bacillus, Sickle cell | None | 1/5 |
| **2** | **Capillaries** *(suggested)* | Tight puzzle, calm | **Size-gate tunnels** (BIG Hemo won't fit; shrink & refill loops) | Staph cluster (splits) | None | 2/5 |
| **3** | **Veins** | Vertical climb, buoyant | **One-way valves** + bouncy Neutrophil rides | Strep chain (shrinks per hit) | **Hookworm** (3 hits; optional cut) | 3/5 |
| **4** | **Arteries** | Fast horizontal surge | **Heartbeat pulse:** telegraphed current rushes forward, then pauses | Rolling clot chase | **Leech** (3 hits) | 3.5/5 |
| **5** | **Spleen** | Dim, tense filter hunt | **Soft darkness** lit by glowing cells; active Macrophage stalker | Malaria *(see Sec. 6)* | **Macrophage** (drain or 3 hits) | 4/5 |
| **6** | **The Wound** | Bright remix finale | **Cracking scab ledges** remixing springs, bumpers, needles, valves | Earlier enemy mix | **Mosquito** (5 hits, 3 phases) | 5/5 |

This alternates pace every stage (calm → puzzle → climb → surge → stalker → remix), keeps Stage 2 boss-free, leaves B cell antibodies and spiky viruses optional so run/jump/stomp beats the whole game, and puts a generous checkpoint plus blood bag before Mosquito.

---

## 6. What Goes Wrong (Common Complaints to Avoid)

1. **Blind jumps:** Leaping off-screen without seeing the landing causes cheap first-try deaths. *Fix:* Arc iron coins toward drops and shift the camera ahead/down.
2. **New hazards over lethal pits:** Breaks *kishōtenketsu* ([Eurogamer](https://www.eurogamer.net/how-nintendos-best-mario-levels-were-structured-using-chinese-poetry)). *Fix:* Introduce every enemy and gadget on solid ground first.
3. **Sluggish water levels:** Slow drag ruins bouncy rhythm. *Fix:* Use brief directional current bursts instead of an underwater stage.
4. **Punitive auto-scrollers:** Forced slow waits and edge crushes kill momentum (*SMB3* 1-4, link unconfirmed). *Fix:* Let players pace themselves; use momentum nudges instead.
5. **Reversed controls *(Malaria warning)*:** *Yoshi's Island*'s [Touch Fuzzy](https://www.mariowiki.com/Touch_Fuzzy_Get_Dizzy) is funny only on safe ground; near needles it feels awful. *Fix:* Make Malaria rare on wide safe floors with a 3–4 s timer — or swap it to a sluggish "fever hop."
6. **Outdated Game Overs:** Restarting a whole level punishes learning ([Yacht Club Games](https://www.yachtclubgames.com/blog/check-point-design/)). *Fix:* Respawn fast at checkpoints.
7. **Mandatory secret hunting:** Locking endings behind hidden loot frustrates casual players. *Fix:* Keep the 5 hoops clearly visible on the main route; hide bonus sickle cells off-path.
8. **Stiff jump physics:** One-frame missed jumps feel unfair. *Celeste* pairs difficulty with **coyote time**, **jump buffering**, and corner nudges ([GDC talk](https://www.youtube.com/watch?v=4RlpMhBKNr0); *Maddy Makes Games* / *RPS* links unconfirmed) — vital for a rolling drop hero.
9. **Low-contrast hazards:** Unreadable needles or pitch-black rooms cause unfair deaths. *Fix:* Keep needles, valves, surges, and boss telegraphs in loud, consistent silhouettes.

### Unconfirmed / Unresolved Links (cited without URLs)
- *Game Developer* (Hayashida interview); *Game Maker's Toolkit* ("4 Step Level Design"); *Iwata Asks* (*NSMB Wii* Star Coins); *Super Mario Wiki* ("World 1-4 (SMB3)", "Irate Eight", "Very Gnawty", "King K. Rool", "Koopalings", "Bowser"); *Shovel Knight Wiki* ("Plains of Passage"); *Celeste Wiki* ("Old Site"); *RayWiki* ("Electoon", "Speed trophy", "Tricky Treasure" — HTTP 403); *Maddy Makes Games* / *Rock Paper Shotgun* (*Celeste* game-feel).
