#!/usr/bin/env python3
"""Build all 4 Character sprite sheets from Nano Banana raw designs + pixel-grid cleanup."""

import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_util import (
    ASSETS_DIR,
    RAW_DIR,
    TRANS,
    rgba,
    nearest_color,
    flood_remove_bg,
    remove_orphans,
    ensure_outer_outline,
    save_preview_4x,
    assert_sprite_valid,
    C_OUTLINE,
    C_PLUM,
    C_PLUMGRAY,
    C_SILVER,
    C_GLASS,
    C_WHITE,
    C_CREAM,
    C_ROSE,
    C_CORAL,
    C_RIVER,
    C_BERRY,
    C_RED_LT,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_RED_DEEP,
    C_BLUSH,
    C_CYAN_LT,
    C_CYAN,
    C_CYAN_MID,
    C_CYAN_DK,
    C_LIME_LT,
    C_LIME,
    C_LIME_MID,
    C_LIME_DK,
    C_MINT_LT,
    C_MINT,
    C_TEAL,
    C_TEAL_DK,
)


def sample_grid_clean(im_rgba: Image.Image, target_w: int, target_h: int, allowed: list, outline_col=C_OUTLINE, alpha_thresh=115):
    """Downsample RGBA cropped sprite to exact (target_w, target_h) preserving crisp dark linework."""
    sw, sh = im_rgba.size
    spx = im_rgba.load()
    out = Image.new("RGBA", (target_w, target_h), TRANS)
    opx = out.load()
    cache = {}
    for ty in range(target_h):
        y0 = int(ty * sh / target_h)
        y1 = max(y0 + 1, int((ty + 1) * sh / target_h))
        for tx in range(target_w):
            x0 = int(tx * sw / target_w)
            x1 = max(x0 + 1, int((tx + 1) * sw / target_w))
            opaque = []
            total = (y1 - y0) * (x1 - x0)
            for sy in range(y0, min(sh, y1)):
                for sx in range(x0, min(sw, x1)):
                    r, g, b, a = spx[sx, sy]
                    if a >= 128:
                        opaque.append((r, g, b))
            if len(opaque) * 255 >= total * alpha_thresh:
                cnt = Counter()
                for c in opaque:
                    bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
                    qc = cache.get(bk)
                    if qc is None:
                        qc = nearest_color(c, allowed)
                        cache[bk] = qc
                    cnt[qc] += 1
                best = cnt.most_common(1)[0][0]
                # Preserve crisp dark outlines and white highlights
                if outline_col in cnt and cnt[outline_col] >= len(opaque) * 0.30:
                    best = outline_col
                elif C_WHITE in cnt and cnt[C_WHITE] >= len(opaque) * 0.36:
                    best = C_WHITE
                opx[tx, ty] = rgba(best)
    return out


# ==============================================================================
# 1. BACILLUS (48x36, 5 frames -> 240x36)
#    walk 1, walk 2, walk 3, walk 4, squashed flat
# ==============================================================================
def build_bacillus():
    raw = Image.open(os.path.join(RAW_DIR, "bacillus_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="magenta", erode_halo=2)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [C_OUTLINE, C_PLUM, C_WHITE, C_GLASS, C_LIME_LT, C_LIME, C_LIME_MID, C_LIME_DK]
    # Scale base drawing to 46x34 (preserving 648:469 = 1.382 aspect -> 46x33.3 -> 46x34)
    base_full = sample_grid_clean(cut, 46, 34, allowed, alpha_thresh=110)
    base_full = remove_orphans(base_full)

    # Save an intermediate inspection of base_full so we can inspect leg split row
    # Wait: let's find where the legs attach (in bacillus_raw, body goes down to ~72% of height -> row 24 of 34)
    # Place base_full centered horizontally at x=1, bottom at y=35 -> top at y=2
    # Let's extract the UPPER BODY (cilia + pill body + grumpy face, rows 0..24 of base_full) cleanly
    # and animate clean crisp pixel-art legs underneath for all 4 walk frames!
    body = Image.new("RGBA", (48, 36), TRANS)
    bpx = body.load()
    spx = base_full.load()

    # Copy upper body (rows 0..24 of base_full, skipping the raw legs below row 24)
    # Wait: in bacillus_raw, bottom of green body curves slightly lower on right (rows 22..24) and left bottom cilium is around row 23.
    # Let's copy rows 0..24 of base_full, erasing only the two leg stems below the body belly contour!
    for y in range(25):
        for x in range(46):
            p = spx[x, y]
            if p[3] > 0:
                bpx[x + 1, y + 1] = p

    # Clean up the underside of the extracted body (rows 23..25 in 48x36) where the legs joined:
    # Let's seal the belly edge cleanly so we can attach legs at any pose without holes or leftover stubs!
    for y in range(24, 36):
        for x in range(48):
            bpx[x, y] = TRANS

    # Restore clean curved belly outline along y=23..25 under the pill (x=10..39)
    # First scan where the body bottom sits for each x in 8..41
    # Clean any dangling 1px leg stub at y=23
    # Let's do a quick morphological clean on rows 22..24 and re-outline bottom
    def draw_leg_and_foot(canvas: Image.Image, hip_x: int, hip_y: int, knee_x: int, knee_y: int, foot_x: int, foot_y: int, foot_dir: int = 1, toe_up: bool = False):
        """Draw a crisp 16-bit dark-green bacillus leg + rounded boot/foot resting on foot_y."""
        d = ImageDraw.Draw(canvas)
        # Draw leg outline (3px thick dark plum) then 1-2px dark green core
        pts = [(hip_x, hip_y), (knee_x, knee_y), (foot_x, foot_y - 2)]
        # Thick outline along leg segments
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(steps + 1):
                lx = int(round(x0 + (x1 - x0) * i / steps))
                ly = int(round(y0 + (y1 - y0) * i / steps))
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        if abs(ox) + abs(oy) <= 1 or (ox == 0 and oy == 0):
                            if 0 <= lx + ox < 48 and 0 <= ly + oy < 36:
                                canvas.putpixel((lx + ox, ly + oy), rgba(C_OUTLINE))
        # Draw foot outline & fill (facing right: heel at foot_x-2, toe at foot_x+4)
        if not toe_up:
            # Flat planted foot touching y=foot_y (bottom row 35)
            # Outer dark plum oval/capsule (9px wide, 5px tall)
            fx0 = foot_x - 3
            fx1 = foot_x + 5
            fy0 = foot_y - 4
            fy1 = foot_y
            for yy in range(fy0, fy1 + 1):
                for xx in range(fx0, fx1 + 1):
                    # Cut corners for chunky rounded shoe shape
                    if (yy == fy0 and (xx in (fx0, fx0 + 1, fx1, fx1 - 1))) or (yy == fy1 and (xx in (fx0, fx1))):
                        continue
                    if 0 <= xx < 48 and 0 <= yy < 36:
                        canvas.putpixel((xx, yy), rgba(C_OUTLINE))
            # Interior green fill
            for yy in range(fy0 + 1, fy1):
                for xx in range(fx0 + 1, fx1):
                    if yy == fy0 + 1 and xx in (fx0 + 1, fx1 - 1):
                        continue
                    if 0 <= xx < 48 and 0 <= yy < 36:
                        col = C_LIME_MID if yy == fy0 + 1 else C_LIME_DK
                        if yy == fy0 + 1 and fx0 + 2 <= xx <= fx0 + 4:
                            col = C_LIME
                        canvas.putpixel((xx, yy), rgba(col))
        else:
            # Angled lifted-toe stride foot (like front foot in reference!)
            # Heel touches foot_y, toe tilts up-right
            foot_pixels = [
                # (dx, dy, color) relative to (foot_x, foot_y)
                (-1, -1, C_LIME_DK), (0, -1, C_LIME_DK), (1, -1, C_LIME_DK),
                (-1, -2, C_LIME_MID), (0, -2, C_LIME_MID), (1, -2, C_LIME_MID), (2, -2, C_LIME_DK),
                (0, -3, C_LIME), (1, -3, C_LIME), (2, -3, C_LIME_MID), (3, -3, C_LIME_DK),
                (1, -4, C_LIME), (2, -4, C_LIME_MID), (3, -4, C_LIME_MID),
            ]
            # Outline first
            for dx, dy, _ in foot_pixels:
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        if abs(ox) + abs(oy) == 1:
                            px_x, px_y = foot_x + dx + ox, foot_y + dy + oy
                            if 0 <= px_x < 48 and 0 <= px_y < 36:
                                canvas.putpixel((px_x, px_y), rgba(C_OUTLINE))
            for dx, dy, col in foot_pixels:
                px_x, px_y = foot_x + dx, foot_y + dy
                if 0 <= px_x < 48 and 0 <= px_y < 36:
                    canvas.putpixel((px_x, px_y), rgba(col))

        # Fill leg core (lime-dk / lime-mid) on top of leg outline
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(steps + 1):
                lx = int(round(x0 + (x1 - x0) * i / steps))
                ly = int(round(y0 + (y1 - y0) * i / steps))
                if 0 <= lx < 48 and 0 <= ly < 36:
                    canvas.putpixel((lx, ly), rgba(C_LIME_MID if i % 2 == 0 else C_LIME_DK))

    # Actually wait: let's inspect base_full first AND refine the exact body mask!
    # Look at bacillus_raw.jpg: rows 0..24 of 34 has the full body + cilia + eyes + mouth,
    # and the body's lower contour ends cleanly right around y=24..25 in 48x36.
    # Let's check pixels of base_full in rows 20..33 to cleanly trim only the original legs.
    # Original legs in bacillus_raw.jpg are at roughly x=13..22 (left) and x=28..38 (right) below y=24.
    body_clean = Image.new("RGBA", (48, 36), TRANS)
    bcpx = body_clean.load()
    for y in range(34):
        for x in range(46):
            p = spx[x, y]
            if p[3] == 0:
                continue
            # Keep everything above y=23 (in base_full coords, i.e., row 24 in 48x36)
            # Also keep left-bottom cilium around x=4..10, y=23..26
            if y <= 23 or (x <= 11 and y <= 26):
                bcpx[x + 1, y + 1] = p
    # Seal bottom edge of body with dark plum outline
    body_clean = ensure_outer_outline(body_clean, C_OUTLINE)

    # Add crisp 3px grumpy frown mouth to body_clean (matches bacillus_raw.jpg)
    # In body_clean, eyes sit roughly around y=11..19, x=23..38, cheek below around y=20..21, x=30..34
    # Clear old 1px mouth dot and draw clean 3px frown arc
    for my in (19, 20, 21):
        for mx in range(29, 36):
            if body_clean.getpixel((mx, my))[:3] in (C_OUTLINE, C_PLUM):
                # Only clear isolated mouth dot surrounded by lime
                if my >= 19 and mx >= 30 and mx <= 34:
                    body_clean.putpixel((mx, my), rgba(C_LIME))
    body_clean.putpixel((31, 20), rgba(C_OUTLINE))
    body_clean.putpixel((32, 19), rgba(C_OUTLINE))
    body_clean.putpixel((33, 19), rgba(C_OUTLINE))
    body_clean.putpixel((34, 20), rgba(C_OUTLINE))

    # Build 4 walk frames (bottom edge strictly y=35!) with clean non-crossing bouncy stride
    walk_specs = [
        # Frame 0 (walk 1): wide stride (back leg stretched back, front leg forward toe up - matches reference!)
        (0,  (19, 24, 17, 29, 14, 35, False), (30, 24, 33, 29, 34, 35, True)),
        # Frame 1 (walk 2): passing high (body bob up 1px, back leg swinging under, front leg planted)
        (-1, (19, 23, 19, 28, 18, 34, True),  (29, 23, 29, 29, 28, 35, False)),
        # Frame 2 (walk 3): tight counter-stride (back leg forward planted, front leg pushing back)
        (0,  (20, 24, 21, 29, 22, 35, False), (30, 24, 31, 29, 32, 34, True)),
        # Frame 3 (walk 4): passing low (body bob down 1px, back leg pushing behind, front leg landing)
        (1,  (19, 25, 17, 30, 16, 35, False), (29, 25, 31, 30, 31, 35, False)),
    ]

    frames = []
    for fidx, (dy, leg_a, leg_b) in enumerate(walk_specs):
        fr = Image.new("RGBA", (48, 36), TRANS)
        # Draw legs first so body belly overlaps hip cleanly
        draw_leg_and_foot(fr, *leg_a[:6], toe_up=leg_a[6])
        draw_leg_and_foot(fr, *leg_b[:6], toe_up=leg_b[6])
        # Paste body shifted by dy (and tiny horizontal bob? No, brief says "keep the character the same size, in the same place, and on the same ground line")
        fr.paste(body_clean, (0, dy), body_clean)
        # Re-clean any stray pixels outside bottom
        frames.append(fr)

    # Frame 4: Squashed flat!
    # Take the body_clean, squash vertically to ~13px tall and stretch slightly wider (46px wide) sitting flush on y=35!
    sq = Image.new("RGBA", (48, 36), TRANS)
    # Crop tight body_clean
    b_bb = body_clean.getbbox()
    b_crop = body_clean.crop(b_bb)
    # Resample to 44x13 with crisp nearest/palette sampling
    sq_body = sample_grid_clean(b_crop, 44, 12, allowed, alpha_thresh=100)
    sq_body = remove_orphans(sq_body)
    sq.paste(sq_body, (2, 36 - 13), sq_body)
    # Add two tiny splayed flat feet peeking out at the bottom corners on y=35
    d = ImageDraw.Draw(sq)
    for fx in (6, 36):
        d.rectangle([fx, 33, fx + 5, 35], fill=rgba(C_OUTLINE))
        d.rectangle([fx + 1, 34, fx + 4, 34], fill=rgba(C_LIME_DK))
    # Polish squashed wide stunned eyes cleanly on the right side
    d.rectangle([26, 26, 40, 32], fill=rgba(C_LIME))
    for ey_x in (27, 34):
        # 6x5 squished wide white eye with 1px pupil and dark plum outline
        d.rectangle([ey_x, 27, ey_x + 5, 31], fill=rgba(C_OUTLINE))
        d.rectangle([ey_x + 1, 28, ey_x + 4, 30], fill=rgba(C_WHITE))
        sq.putpixel((ey_x + 3, 29), rgba(C_OUTLINE))
        sq.putpixel((ey_x + 1, 30), rgba(C_GLASS))
    # Flat dazed little mouth at y=33
    for mx in range(31, 36):
        sq.putpixel((mx, 33), rgba(C_OUTLINE))
    sq = ensure_outer_outline(sq, C_OUTLINE)
    # Trim any stray pixel above y=23 on squashed frame
    for yy in range(0, 22):
        for xx in range(48):
            sq.putpixel((xx, yy), TRANS)
    # Clip strictly to bottom row y=35 (ensure nothing spills off top/bottom, and bottom touches y=35)
    frames.append(sq)

    sheet = Image.new("RGBA", (48 * 5, 36), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * 48, 0))

    out = os.path.join(ASSETS_DIR, "bacillus.png")
    sheet.save(out)
    save_preview_4x(sheet, "bacillus", frame_w=48)
    assert_sprite_valid(out, 240, 36)


# ==============================================================================
# 2. SICKLE CELL (48x48, 4 frames -> 192x48)
#    in bubble, in bubble blinking, free and happy, free and happy bouncing
# ==============================================================================
def draw_heart(im: Image.Image, x0: int, y0: int):
    """Draw a cute 11x10 emerald-green heart matching chosen-direction.png."""
    art = [
        "..OOO.OOO..",
        ".OmmMOMmmO.",
        "OmLLmOmLLmO",
        "OmLmmmmmLmO",
        "OmmmmmmmmmO",
        ".OmmmmmmmO.",
        "..OmmmmmO..",
        "...OmmmO...",
        "....OmO....",
        ".....O.....",
    ]
    cmap = {
        "O": C_TEAL_DK,
        "M": C_TEAL,
        "m": C_MINT,
        "L": C_MINT_LT,
    }
    for r, row in enumerate(art):
        for c, ch in enumerate(row):
            if ch != ".":
                px, py = x0 + c, y0 + r
                if 0 <= px < im.width and 0 <= py < im.height:
                    im.putpixel((px, py), rgba(cmap[ch]))


def build_sickle():
    raw = Image.open(os.path.join(RAW_DIR, "sickle_raw.jpg"))
    # Extract the exact 32x32 native pixel grid from bbox (256,256,768,768) (pitch=16!)
    crop = raw.crop((256, 256, 768, 768)).convert("RGB")
    grid32 = Image.new("RGBA", (32, 32), TRANS)
    cpx = crop.load()
    gpx = grid32.load()
    # Sample center 6x6 of each 16x16 block to eliminate JPEG edge noise!
    sickle_colors = [C_OUTLINE, C_PLUM, C_WHITE, C_BLUSH, C_RED_LT, C_RED, C_RED_MID, C_ROSE, C_CORAL, C_RIVER, C_BERRY, C_CYAN_LT, C_CYAN, C_GLASS, C_SILVER]
    for gy in range(32):
        for gx in range(32):
            rs, gs, bs = 0, 0, 0
            n = 0
            for dy in range(5, 11):
                for dx in range(5, 11):
                    r, g, b = cpx[gx * 16 + dx, gy * 16 + dy]
                    rs += r; gs += g; bs += b; n += 1
            r, g, b = rs // n, gs // n, bs // n
            # Pure green background check
            if g > 180 and r < 95 and b < 95:
                continue
            gpx[gx, gy] = rgba(nearest_color((r, g, b), sickle_colors))

    # Isolate the inner crescent cell cleanly (everything warm pink/red/plum/white inside x=10..23, y=9..24)
    # Wait: let's build crisp 48x48 frames using the exact crescent geometry from sickle_raw.jpg scaled cleanly onto ~26x28 inside a crisp 42x42 glossy bubble!
    # Let's extract just the pink crescent from grid32 (excluding the cyan/white outer bubble)
    crescent32 = Image.new("RGBA", (32, 32), TRANS)
    crpx = crescent32.load()
    pink_set = {C_OUTLINE, C_PLUM, C_BLUSH, C_RED_LT, C_RED, C_RED_MID, C_ROSE, C_CORAL, C_RIVER, C_BERRY}
    for y in range(8, 26):
        for x in range(8, 25):
            p = gpx[x, y]
            if p[3] > 0 and p[:3] in pink_set:
                crpx[x, y] = p
            # Keep the white eye shine dots inside the crescent
            elif p[3] > 0 and p[:3] == C_WHITE and 12 <= x <= 19 and 13 <= y <= 17:
                crpx[x, y] = p
    cbb = crescent32.getbbox()
    crescent_crop = crescent32.crop(cbb)  # ~12x15 native pixels

    # Upscale crescent smoothly to crisp 21x25 pixel-art crescent (using nearest-ish / clean hand-refined proportions)
    # Better yet: draw a razor-sharp 24x27 crescent directly faithful to sickle_raw.jpg & chosen-direction.png!
    # Let's check: scaling sickle_raw's crescent from 1024px high-res directly? Wait: sickle_raw IS blocky 32x32,
    # so scaling a 12x15 shape to 22x26 cleanly by drawing smooth parametric pixel curves matching sickle_raw's exact silhouette
    # will avoid stair-stepping 2x2 fat blocks and make it genuine 16-bit SNES pixel art!
    def make_crescent(expr: str = "happy_open") -> Image.Image:
        """Crisp 24x28 coral-pink sickle cell facing right, faithful to chosen-direction.png & sickle_raw.jpg."""
        w, h = 24, 28
        im = Image.new("RGBA", (w, h), TRANS)
        px = im.load()

        # Outer left-curving crescent shape (matching ref_sickle.png & sickle_raw.jpg):
        # Outer circle centered at (13.0, 14.0), radius rx=10.5, ry=12.0
        # Carved inner bite centered at (20.8, 11.2), radius rx=9.4, ry=11.0
        # Plus plump rounded top tip & cute pointed-rounded lower-right horn!
        mask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                # Outer egg/circle
                dx1 = (x - 13.0) / 10.6
                dy1 = (y - 14.2) / 12.2
                in_outer = (dx1 * dx1 + dy1 * dy1) <= 1.0
                # Inner bite carving the right-upper hollow of the crescent
                dx2 = (x - 21.2) / 8.8
                dy2 = (y - 10.6) / 10.2
                in_bite = (dx2 * dx2 + dy2 * dy2) < 1.0
                if in_outer and not in_bite:
                    mask[y][x] = True

        # Clean stray single pixels on mask
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if mask[y][x]:
                    n = sum(mask[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                    if n <= 1:
                        mask[y][x] = False

        # Shade interior: sunlit upper-left blush highlight, coral-pink main body, dusty rose lower-right shadow
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                # Determine if border pixel -> dark plum outline
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h and mask[ny][nx]):
                        is_edge = True
                        break
                if is_edge:
                    px[x, y] = rgba(C_OUTLINE)
                else:
                    # Shading gradient by distance from upper-left light
                    if (x <= 11 and y <= 9 and (x + y) <= 17) or (x <= 6 and 7 <= y <= 14):
                        col = C_BLUSH if (x + y <= 14 and y <= 10) else C_RED_LT
                    elif y >= 22 or (x >= 16 and y >= 19) or (y >= 20 and x >= 11):
                        col = C_RIVER
                    elif y >= 19 or (x >= 14 and y >= 17):
                        col = C_CORAL
                    else:
                        col = C_ROSE
                    px[x, y] = rgba(col)

        # Specular shine curve along upper-left inner edge
        for sx, sy in [(9, 6), (8, 7), (7, 8), (6, 9), (6, 10)]:
            if 0 <= sx < w and 0 <= sy < h and mask[sy][sx] and px[sx, sy][:3] != C_OUTLINE:
                px[sx, sy] = rgba(C_WHITE if (sx, sy) in [(8, 7), (7, 8)] else C_BLUSH)

        # Cute rosy cheek dots
        for cx, cy in [(4, 17), (5, 17), (13, 17), (14, 17)]:
            if mask[cy][cx] and px[cx, cy][:3] != C_OUTLINE:
                px[cx, cy] = rgba(C_RED_LT)

        # Draw expression! Eyes shifted 1px left (ex=6 and 11) so right eye has clean margin inside crescent!
        d = ImageDraw.Draw(im)
        if expr == "calm_happy":
            # Two cute vertical dark plum oval eyes with crisp white shine dots (matches ref_sickle.png!)
            for ex in (6, 11):
                d.rectangle([ex, 12, ex + 2, 15], fill=rgba(C_OUTLINE))
                px[ex, 12] = rgba(C_WHITE)
                px[ex + 1, 13] = rgba(C_WHITE)
                px[ex + 2, 15] = rgba(C_PLUM)
            # Cute small happy open mouth
            d.rectangle([7, 17, 12, 18], fill=rgba(C_OUTLINE))
            d.rectangle([8, 19, 11, 19], fill=rgba(C_OUTLINE))
            d.rectangle([8, 18, 11, 18], fill=rgba(C_RED))
            px[9, 18] = rgba(C_RED_LT)
        elif expr == "blink":
            # Cute curved closed blinking eyes (`︶ ︶` gentle blink)
            for ex in (6, 11):
                px[ex, 14] = rgba(C_OUTLINE)
                px[ex + 1, 15] = rgba(C_OUTLINE)
                px[ex + 2, 15] = rgba(C_OUTLINE)
                px[ex + 3, 14] = rgba(C_OUTLINE)
            # Soft closed smile
            px[8, 18] = rgba(C_OUTLINE)
            px[9, 19] = rgba(C_OUTLINE)
            px[10, 19] = rgba(C_OUTLINE)
            px[11, 18] = rgba(C_OUTLINE)
        elif expr == "free_happy":
            # Joyful `^ ^` happy squinting eyes + big cheerful grin!
            for ex in (6, 11):
                px[ex, 14] = rgba(C_OUTLINE)
                px[ex + 1, 13] = rgba(C_OUTLINE)
                px[ex + 2, 13] = rgba(C_OUTLINE)
                px[ex + 3, 14] = rgba(C_OUTLINE)
            # Big happy open D smile
            d.rectangle([7, 17, 13, 17], fill=rgba(C_OUTLINE))
            d.rectangle([7, 18, 13, 19], fill=rgba(C_OUTLINE))
            d.rectangle([8, 20, 12, 20], fill=rgba(C_OUTLINE))
            d.rectangle([8, 18, 12, 18], fill=rgba(C_RED_MID))
            d.rectangle([9, 19, 11, 19], fill=rgba(C_BLUSH))
        elif expr == "free_bounce":
            # Excited sparkling wide eyes + joyful laugh!
            for ex in (6, 11):
                d.rectangle([ex, 11, ex + 2, 15], fill=rgba(C_OUTLINE))
                px[ex, 12] = rgba(C_WHITE)
                px[ex + 1, 12] = rgba(C_WHITE)
                px[ex + 2, 14] = rgba(C_WHITE)
                px[ex + 1, 14] = rgba(C_PLUM)
            # Wide delighted open laugh
            d.rectangle([7, 17, 13, 17], fill=rgba(C_OUTLINE))
            d.rectangle([7, 18, 13, 20], fill=rgba(C_OUTLINE))
            d.rectangle([8, 21, 12, 21], fill=rgba(C_OUTLINE))
            d.rectangle([8, 18, 12, 19], fill=rgba(C_RED_MID))
            d.rectangle([9, 19, 11, 20], fill=rgba(C_BLUSH))

        return im

    def draw_bubble(canvas: Image.Image, cx: int, cy: int, r: int):
        """Draw a crisp 16-bit glossy soap bubble with 1-bit alpha (transparent inside, solid rim & shine)."""
        px = canvas.load()
        for y in range(canvas.height):
            for x in range(canvas.width):
                dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                # Outer crisp thin rim (r-0.6 .. r+0.4) -> pale silver/cyan-mid so it reads on bright sky!
                if r - 0.55 <= dist <= r + 0.45:
                    # Top-left bright white-cyan, bottom-right cooler cyan/silver
                    if x + y < cx + cy - 4:
                        col = C_WHITE if x + y < cx + cy - 12 else C_CYAN_LT
                    elif x + y > cx + cy + 12:
                        col = C_CYAN_MID
                    else:
                        col = C_CYAN
                    px[x, y] = rgba(col)
                # Second inner translucent-looking glossy ring (r-2.5 .. r-0.55)
                elif r - 2.6 <= dist < r - 0.55:
                    if x + y < cx + cy - 6:
                        col = C_CYAN_LT
                    elif x + y > cx + cy + 8:
                        col = C_GLASS if (x - cx) + (y - cy) > 14 else C_CYAN_LT
                    else:
                        col = C_CYAN_LT if ((x + y) % 2 == 0 or dist > r - 1.6) else C_GLASS
                    # Only draw inner ring solidly on top-left and bottom-right crescents for airy bubble feel!
                    if dist >= r - 1.8 or (x < cx - 3 and y < cy - 3) or (x > cx + 4 and y > cy + 4):
                        px[x, y] = rgba(col)

        # Bold curved white glossy specular highlight arc at upper-left inside bubble
        for y in range(cy - r + 3, cy):
            for x in range(cx - r + 3, cx):
                dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                ang_ok = (x - cx) < -3 and (y - cy) < -4
                if ang_ok and (r - 6.2 <= dist <= r - 3.6):
                    if (x - cx) + (y - cy) <= -(r * 0.95):
                        px[x, y] = rgba(C_WHITE)
        # Small secondary dot highlight below main arc
        for ox, oy in [(-11, -3), (-10, -3), (-11, -2), (-10, -2)]:
            if 0 <= cx + ox < canvas.width and 0 <= cy + oy < canvas.height:
                px[cx + ox, cy + oy] = rgba(C_WHITE)
        # Subtle lower-right cyan-white bounce shine
        for ox, oy in [(9, 10), (10, 9), (11, 8), (8, 11), (10, 10)]:
            if 0 <= cx + ox < canvas.width and 0 <= cy + oy < canvas.height:
                px[cx + ox, cy + oy] = rgba(C_WHITE if (ox, oy) == (10, 9) else C_CYAN_LT)

    frames = []

    # Frame 0: in bubble (draw bubble first so crescent outline stays 100% crisp!)
    f0 = Image.new("RGBA", (48, 48), TRANS)
    draw_bubble(f0, 23, 27, 20)
    c0 = make_crescent("calm_happy")
    f0.paste(c0, (12, 14), c0)
    draw_heart(f0, 33, 4)
    frames.append(f0)

    # Frame 1: in bubble blinking (same bubble & position, blinking eyes, heart gently bobbed up 1px)
    f1 = Image.new("RGBA", (48, 48), TRANS)
    draw_bubble(f1, 23, 27, 20)
    c1 = make_crescent("blink")
    f1.paste(c1, (12, 14), c1)
    draw_heart(f1, 33, 3)
    frames.append(f1)

    # Frame 2: free and happy (stands right on bottom edge y=47! crescent height is 28, bottom of crescent at y=26 inside 24x28)
    f2 = Image.new("RGBA", (48, 48), TRANS)
    c2 = make_crescent("free_happy")
    cbb2 = c2.getbbox()
    c2t = c2.crop(cbb2)
    f2.paste(c2t, ((48 - c2t.width) // 2, 48 - c2t.height), c2t)
    draw_heart(f2, 31, 9)
    frames.append(f2)

    # Frame 3: free and happy bouncing (bounced 7px upward, heart lifted + joyful star sparkles!)
    f3 = Image.new("RGBA", (48, 48), TRANS)
    c3 = make_crescent("free_bounce")
    cbb3 = c3.getbbox()
    c3t = c3.crop(cbb3)
    f3.paste(c3t, ((48 - c3t.width) // 2, 48 - c3t.height - 7), c3t)
    draw_heart(f3, 32, 3)
    # Little crisp 4-point white sparkles to show joyful bounce
    for sx, sy in [(8, 16), (39, 26)]:
        f3.putpixel((sx, sy), rgba(C_WHITE))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            f3.putpixel((sx + dx, sy + dy), rgba(C_CREAM))
    frames.append(f3)

    sheet = Image.new("RGBA", (48 * 4, 48), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * 48, 0))

    out = os.path.join(ASSETS_DIR, "sickle.png")
    sheet.save(out)
    save_preview_4x(sheet, "sickle", frame_w=48)
    assert_sprite_valid(out, 192, 48)


# ==============================================================================
# 3 & 4. FACE (22x14 x 6 -> 132x14) and FACE-BIG (34x22 x 6 -> 204x22)
#        calm, blink, happy, excited (jumping), scared (falling), hurt
# ==============================================================================
def draw_pixel_art(canvas: Image.Image, x0: int, y0: int, rows: list[str], cmap: dict):
    for ry, line in enumerate(rows):
        for rx, ch in enumerate(line):
            if ch in cmap:
                px, py = x0 + rx, y0 + ry
                if 0 <= px < canvas.width and 0 <= py < canvas.height:
                    canvas.putpixel((px, py), rgba(cmap[ch]))


def build_faces():
    # Guided directly by our Nano Banana faces_raw.jpg + ref_hemo.png!
    # At 22x14 and 34x22, every single pixel counts for crystal-clear readability on bright red (#fa2438).
    # We use crisp dark plum (#1e0a24) outlines, sunlit white (#fffef7) sclera & shine,
    # cool glass (#d6dce8) lower eye shading, warm plum (#4a1432) pupil tint, and soft blush (#ffbec6 / #ff7c88) tongue!
    cmap = {
        "O": C_OUTLINE,
        "P": C_PLUM,
        "W": C_WHITE,
        "G": C_GLASS,
        "T": C_BLUSH,
        "t": C_RED_LT,
    }

    # --- SMALL FACES: 22x14 (facing right, centered with slight right gaze like Hemo in chosen-direction.png) ---
    small_frames = [
        # 0: calm (tall bright oval eyes looking right + cute open smile)
        [
            "......................",
            "....OOOO.....OOOO.....",
            "...OWWOOW...OWWOOW....",
            "...OWWWOO...OWWWOO....",
            "...OWWOOW...OWWOOW....",
            "...OWWPOO...OWWPOO....",
            "...OGWOOO...OGWOOO....",
            "....OOOO.....OOOO.....",
            "......................",
            "........OOOOOO........",
            "........OPTTPO........",
            ".........OOOO.........",
            "......................",
            "......................",
        ],
        # 1: blink (relaxed happy closed arcs + small gentle smile)
        [
            "......................",
            "......................",
            "......................",
            "......................",
            "...O....O...O....O....",
            "....OOOO.....OOOO.....",
            "......................",
            "......................",
            "......................",
            ".........O..O.........",
            "..........OO..........",
            "......................",
            "......................",
            "......................",
        ],
        # 2: happy (joyful ^ ^ eyes + wide beaming smile with pink tongue)
        [
            "......................",
            "......................",
            "....OOOO.....OOOO.....",
            "...OO..OO...OO..OO....",
            "...O....O...O....O....",
            "......................",
            "......................",
            ".......OOOOOOOO.......",
            ".......OOPPPPOO.......",
            "........OPTTPO........",
            ".........OOOO.........",
            "......................",
            "......................",
            "......................",
        ],
        # 3: excited / jumping (tall sparkling eyes + wide delighted laugh)
        [
            "...OOOOO....OOOOO.....",
            "..OWWWWO...OWWWWO.....",
            "..OWOOWO...OWOOWO.....",
            "..OWOOOW...OWOOOW.....",
            "..OWPPOO...OWPPOO.....",
            "..OGWOOO...OGWOOO.....",
            "...OOOOO....OOOOO.....",
            "......................",
            ".......OOOOOOOO.......",
            ".......OOPPPPOO.......",
            ".......OOTTTTOO.......",
            "........OOTTOO........",
            ".........OOOO.........",
            "......................",
        ],
        # 4: scared / falling (wide round alarmed eyes with tiny pupils + inverted worried O mouth)
        [
            "......................",
            "...OOOOO....OOOOO.....",
            "..OWWWWWO..OWWWWWO....",
            "..OWWWWWO..OWWWWWO....",
            "..OWWOWWO..OWWOWWO....",
            "..OGWWWGO..OGWWWGO....",
            "...OOOOO....OOOOO.....",
            "......................",
            ".........OOOO.........",
            "........OOTTOO........",
            "........OOPPO.........",
            "........O....O........",
            "......................",
            "......................",
        ],
        # 5: hurt (tightly squeezed > < eyes + brow crinkle + wavy grimace)
        [
            "......................",
            ".....OO......OO.......",
            "..OO...........OO.....",
            "....OO.......OO.......",
            "......OO...OO.........",
            "....OO.......OO.......",
            "..OO...........OO.....",
            "......................",
            "......................",
            ".......OO..OO.........",
            "......O..OO..O........",
            "......................",
            "......................",
            "......................",
        ],
    ]

    # Wait - double check line lengths & clean eye shapes!
    # Look at frame 0 row 2: "...OWWOOW...OWWOOW...." -> right edge of eye has W instead of O! Let's fix every row carefully so every eye has a 100% closed dark plum outline!
    small_frames = [
        # 0: calm (22x14) - crisp 6x7 oval eyes with dark plum outline, pupil looking right + crisp white highlight!
        [
            "......................",
            "....OOOO.....OOOO.....",
            "...OWWWOO...OWWWOO....",
            "...OWWOPO...OWWOPO....",
            "...OWWWPO...OWWWPO....",
            "...OWWPOO...OWWPOO....",
            "...OGWOOO...OGWOOO....",
            "....OOOO.....OOOO.....",
            "......................",
            "........OOOOOO........",
            "........OPTTPO........",
            ".........OOOO.........",
            "......................",
            "......................",
        ],
        # 1: blink (22x14)
        [
            "......................",
            "......................",
            "......................",
            "......................",
            "...O....O...O....O....",
            "....OOOO.....OOOO.....",
            "......................",
            "......................",
            "......................",
            "........O....O........",
            ".........OOOO.........",
            "......................",
            "......................",
            "......................",
        ],
        # 2: happy (22x14)
        [
            "......................",
            "......................",
            "....OOOO.....OOOO.....",
            "...OO..OO...OO..OO....",
            "...O....O...O....O....",
            "......................",
            "......................",
            ".......OOOOOOOO.......",
            ".......OOPPPPOO.......",
            "........OPTTPO........",
            ".........OOOO.........",
            "......................",
            "......................",
            "......................",
        ],
        # 3: excited / jumping (22x14) - tall bright sparkling eyes + big happy open D mouth
        [
            "...OOOOO....OOOOO.....",
            "..OWWWWOO..OWWWWOO....",
            "..OWWOPWO..OWWOPWO....",
            "..OWWOOOW..OWWOOOW....",
            "..OWWPPWO..OWWPPWO....",
            "..OGWOOOO..OGWOOOO....",
            "...OOOOO....OOOOO.....",
            "......................",
            ".......OOOOOOOO.......",
            ".......OOPPPPOO.......",
            ".......OOTTTTOO.......",
            "........OOTTOO........",
            ".........OOOO.........",
            "......................",
        ],
        # 4: scared / falling (22x14)
        [
            "......................",
            "...OOOOO....OOOOO.....",
            "..OWWWWWO..OWWWWWO....",
            "..OWWWWWO..OWWWWWO....",
            "..OWWOWWO..OWWOWWO....",
            "..OGWWWGO..OGWWWGO....",
            "...OOOOO....OOOOO.....",
            "......................",
            ".........OOOO.........",
            "........OOPPOO........",
            "........OTTTTO........",
            "........OO..OO........",
            "......................",
            "......................",
        ],
        # 5: hurt (22x14)
        [
            "......................",
            ".....OO......OO.......",
            "..OO...........OO.....",
            "....OO.......OO.......",
            "......OO...OO.........",
            "....OO.......OO.......",
            "..OO...........OO.....",
            "......................",
            "......................",
            ".......OO..OO.........",
            "......O..OO..O........",
            "......................",
            "......................",
            "......................",
        ],
    ]
    # Fix frame 3 row 3 right edge W -> O
    small_frames[3][3] = "..OWWOOPO..OWWOOPO...."
    small_frames[3][2] = "..OWWOPOO..OWWOPOO...."
    small_frames[3][4] = "..OWWPWOO..OWWPWOO...."
    small_frames[3][5] = "..OGWOOOO..OGWOOOO...."

    # Make calm eyes look super cute and faithful to ref_hemo.png!
    # In ref_hemo.png: white sclera on left & bottom of eye, big dark plum pupil on right-center with a bright white shine dot at upper-left of pupil!
    small_frames[0] = [
        "......................",
        "....OOOO.....OOOO.....",
        "...OWWWOO...OWWWOO....",
        "...OWWOOO...OWWOOO....",
        "...OWWOPO...OWWOPO....",
        "...OWWOOO...OWWOOO....",
        "...OGWWOO...OGWWOO....",
        "....OOOO.....OOOO.....",
        "......................",
        "........OOOOOO........",
        "........OPTTPO........",
        ".........OOOO.........",
        "......................",
        "......................",
    ]
    # Wait: let's add the bright white shine dot right inside the dark pupil! (7px wide eye: cols 3..9 and 12..18)
    small_frames[0] = [
        "......................",
        "....OOOO.....OOOO.....",
        "...OWWWWO...OWWWWO....",
        "...OWWOPO...OWWOPO....",
        "...OWOOWO...OWOOWO....",
        "...OWOOOO...OWOOOO....",
        "...OGWWOO...OGWWOO....",
        "....OOOO.....OOOO.....",
        "......................",
        "........OOOOOO........",
        "........OPTTPO........",
        ".........OOOO.........",
        "......................",
        "......................",
    ]
    # Check pixel-by-pixel for 6x7 eye in frame 0:
    # row 1: .OOOO.
    # row 2: OWWWWO  (O at 3,8; W at 4,5,6,7)
    # row 3: OWWOOO  (pupil starts at 6,7) -> white shine dot at 6! -> OWWOWO? No, col 8 must be O!
    # So 7px wide eye (cols 3..9):
    # row 1: .OOOOO.
    # row 2: OWWWWWO
    # row 3: OWWOWOO  (white sclera 4,5; pupil 6,7,8 with white glint at 7! outline 9) -> wait that's O at 3, W at 4,5, O at 6, W at 7, O at 8,9! Let's make pupil 3x4 with 1px white sparkle!
    small_frames[0] = [
        "......................",
        "....OOOOO....OOOOO....",
        "...OWWWWWO..OWWWWWO...",
        "...OWWOOOW..OWWOOOW...",  # fix col 9 to O below
        "...OWWOWOO..OWWOWOO...",
        "...OWWOPOO..OWWOPOO...",
        "...OGWWWGO..OGWWWGO...",
        "....OOOOO....OOOOO....",
        "......................",
        "........OOOOOO........",
        "........OPTTPO........",
        ".........OOOO.........",
        "......................",
        "......................",
    ]
    small_frames[0][3] = "...OWWOOPO..OWWOOPO..."
    small_frames[0][4] = "...OWWOWOO..OWWOWOO..."
    small_frames[0][5] = "...OWWOOOO..OWWOOOO..."

    # Same crystal-clear 7px wide eye for excited (frame 3) — bright sparkling eyes + big happy open D mouth!
    small_frames[3] = [
        "....OOOOO....OOOOO....",
        "...OWWWWWO..OWWWWWO...",
        "...OWWOPOO..OWWOPOO...",
        "...OWWOWOO..OWWOWOO...",
        "...OWWPOOO..OWWPOOO...",
        "...OGWWWGO..OGWWWGO...",
        "....OOOOO....OOOOO....",
        "......................",
        ".......OOOOOOOO.......",
        ".......OOPPPPOO.......",
        ".......OOTTTTOO.......",
        "........OOTTOO........",
        ".........OOOO.........",
        "......................",
    ]

    # Validate row widths
    for fi, rows in enumerate(small_frames):
        assert len(rows) == 14, f"small frame {fi} height {len(rows)}"
        for ri, r in enumerate(rows):
            assert len(r) == 22, f"small frame {fi} row {ri} width {len(r)}"

    sheet_sm = Image.new("RGBA", (22 * 6, 14), TRANS)
    for fi, rows in enumerate(small_frames):
        draw_pixel_art(sheet_sm, fi * 22, 0, rows, cmap)
    out_sm = os.path.join(ASSETS_DIR, "face.png")
    sheet_sm.save(out_sm)

    # --- BIG FACES: 34x22 (6 frames -> 204x22) ---
    # Extract directly from our gorgeous Nano Banana faces_raw.jpg (each face is ~149x150 on a 5px pixel grid -> ~30x22!),
    # removing the bright red background (#fa2039) cleanly and snapping strictly to our palette!
    raw_f = Image.open(os.path.join(RAW_DIR, "faces_raw.jpg")).convert("RGB")
    bg_r, bg_g, bg_b = raw_f.getpixel((10, 10))
    # Exact centers of the 6 faces in faces_raw.jpg:
    face_boxes = [
        (68, 294, 228, 462),
        (278, 294, 438, 462),
        (488, 294, 648, 462),
        (698, 294, 858, 462),
        (908, 294, 1068, 462),
        (1118, 294, 1278, 462),
    ]
    face_allowed = [C_OUTLINE, C_PLUM, C_WHITE, C_GLASS, C_BLUSH, C_RED_LT]

    sheet_big = Image.new("RGBA", (34 * 6, 22), TRANS)
    for fi, box in enumerate(face_boxes):
        crop = raw_f.crop(box)
        cw, ch = crop.size
        cpx = crop.load()
        # Separate foreground from bright red bg (protect pink tongue inside dark mouth outline!)
        # Step 1: flood-fill bright red from border of crop -> bg mask
        def is_red_bg(r, g, b):
            # Bright vivid red matching (250, 32, 57) or slightly shaded red around edges
            return (r > 180 and g < 88 and b < 105 and (r - g) > 110)

        bg = [[False] * cw for _ in range(ch)]
        st = []
        for x in range(cw):
            for y in (0, ch - 1):
                if is_red_bg(*cpx[x, y]):
                    bg[y][x] = True; st.append((x, y))
        for y in range(ch):
            for x in (0, cw - 1):
                if not bg[y][x] and is_red_bg(*cpx[x, y]):
                    bg[y][x] = True; st.append((x, y))
        while st:
            cx, cy = st.pop()
            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if 0 <= nx < cw and 0 <= ny < ch and not bg[ny][nx]:
                    if is_red_bg(*cpx[nx, ny]):
                        bg[ny][nx] = True; st.append((nx, ny))
        # Also remove interior red gaps between eyes/brows (if vivid pure bg red, dist < 35 from bg)
        for y in range(ch):
            for x in range(cw):
                if not bg[y][x]:
                    r, g, b = cpx[x, y]
                    if abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b) < 52:
                        bg[y][x] = True

        # Erode 1px reddish anti-aliased fringe touching bg
        for _ in range(2):
            clear = []
            for y in range(ch):
                for x in range(cw):
                    if not bg[y][x]:
                        r, g, b = cpx[x, y]
                        # Reddish fringe (not dark plum outline, not white eye)
                        if r > 125 and g < 95 and b < 105:
                            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                                if 0 <= nx < cw and 0 <= ny < ch and bg[ny][nx]:
                                    clear.append((x, y))
                                    break
            for x, y in clear:
                bg[y][x] = True

        rgba_crop = Image.new("RGBA", (cw, ch), TRANS)
        rcpx = rgba_crop.load()
        for y in range(ch):
            for x in range(cw):
                if not bg[y][x]:
                    r, g, b = cpx[x, y]
                    rcpx[x, y] = (r, g, b, 255)

        # Downsample uniformly using the shared crop box (160x168 -> 26x22? Wait: 160/168 is 0.95!
        # In 34x22, faces span ~26-28px wide and ~20px tall; let's preserve aspect with uniform scale ~22/168 -> ~21x22,
        # OR widen horizontally slightly (~26x21) so BIG face fills 34x22 cleanly and matches Hemo's wide oval face!)
        # Actually let's check: in faces_raw, each face is 149px wide x 150px tall (~1:1), and 34x22 is wider.
        # Scaling 160x168 -> 26x21 centers it cleanly inside 34x22 with consistent eye height across all 6 frames!
        f_big = sample_grid_clean(rgba_crop, 26, 20, face_allowed, outline_col=C_OUTLINE, alpha_thresh=90)
        f_big = remove_orphans(f_big)
        sheet_big.paste(f_big, (fi * 34 + 4, 1), f_big)

    # Tiny hand-polish on BIG faces:
    # Frame 5 (hurt): bridge the middle of the wavy wince mouth cleanly at y=16
    mx_base = 34 * 5
    sheet_big.putpixel((mx_base + 15, 16), rgba(C_OUTLINE))
    sheet_big.putpixel((mx_base + 16, 17), rgba(C_OUTLINE))
    sheet_big.putpixel((mx_base + 17, 16), rgba(C_OUTLINE))

    out_big = os.path.join(ASSETS_DIR, "face-big.png")
    sheet_big.save(out_big)

    # Save previews on BOTH checkerboard AND Hemo bright red (#fa2438)!
    save_preview_4x(sheet_sm, "face_checker", frame_w=22, scale=6)
    save_preview_4x(sheet_sm, "face_on_red", bg_color=C_RED, frame_w=22, scale=6)
    save_preview_4x(sheet_big, "face_big_checker", frame_w=34, scale=4)
    save_preview_4x(sheet_big, "face_big_on_red", bg_color=C_RED, frame_w=34, scale=4)

    assert_sprite_valid(out_sm, 132, 14)
    assert_sprite_valid(out_big, 204, 22)


if __name__ == "__main__":
    build_bacillus()
    build_sickle()
    build_faces()
    print("All 4 character sheets built successfully!")
