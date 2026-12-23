#!/usr/bin/env python3
"""Build all 6 Part C marrow & UI sprites (stemcell, nursery, sign, logo, puddle, ui) into web/assets/."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_c import (
    ASSETS_DIR,
    RAW_C_DIR,
    TRANS,
    rgba,
    remove_chroma,
    keep_largest_components,
    sample_grid_clean,
    ensure_outline_c,
    despike_rgba,
    remove_orphans,
    save_inspect_4x,
    verify_png_basic,
    C_OUTLINE, C_PLUM, C_PLUM_LINE, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
    C_CREAM, C_CREAM_AP, C_SKY, C_PEACH,
    C_ROSE, C_CORAL, C_RIVER, C_BERRY,
    C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP,
    C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST, C_BONE_DK, C_BONE_CAV, C_BONE_UND,
    C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP, C_BLUSH,
    C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
    C_MINT_LT, C_MINT, C_TEAL, C_TEAL_DK,
)


def shift_im(im: Image.Image, dx: int, dy: int) -> Image.Image:
    out = Image.new("RGBA", im.size, TRANS)
    out.paste(im, (dx, dy), im)
    return out


# ==============================================================================
# 1. STEMCELL (64x72, 4 frames -> 256x72)
#    0: resting, 1: blinking, 2: waving 1, 3: waving 2
# ==============================================================================
def build_stemcell():
    raw = Image.open(os.path.join(RAW_C_DIR, "stemcell_raw.jpg"))
    cut = remove_chroma(raw, mode="green", tol=70, erode_halo=2, remove_interior=True)
    cut = keep_largest_components(cut, min_ratio=0.002)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_PLUM_LINE, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
        C_CREAM, C_CREAM_AP, C_SKY, C_PEACH,
        C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP,
        C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
        C_ROSE, C_CORAL,
    ]
    W, H = 64, 72
    sw, sh = cut.size
    scale = min(58.0 / sw, 68.0 / sh)
    tw, th = int(round(sw * scale)), int(round(sh * scale))
    base = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=110, outline_boost=0.28, white_boost=0.30)
    base = remove_orphans(base)
    base = despike_rgba(base)

    # Frame 2 (WAVING 1) comes directly from Nano Banana's charming raised-hand pose!
    f2 = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = H - th - 1
    f2.paste(base, (ox, oy), base)
    f2 = ensure_outline_c(f2, C_OUTLINE)
    bb2 = f2.getbbox()
    if bb2 and bb2[3] < H:
        f2 = shift_im(f2, 0, H - bb2[3])

    # Separate halo (y < 21) and raised right waving arm (x >= 46, y in 26..48) from the locked torso!
    p2 = f2.load()
    # Find the rightmost edge of the spherical body around y=48 (just below armpit) so we know clean split x
    # In stemcell_raw (58x68 centered in 64x72): halo sits y=3..18, body sphere spans x=12..46, waving arm protrudes x=46..61!
    halo = Image.new("RGBA", (W, H), TRANS)
    torso = Image.new("RGBA", (W, H), TRANS)
    wave_arm = Image.new("RGBA", (W, H), TRANS)
    hpx, tpx, apx = halo.load(), torso.load(), wave_arm.load()

    for y in range(H):
        for x in range(W):
            c = p2[x, y]
            if c[3] == 0:
                continue
            # Split halo strictly above the top of the head (y < 18 so head top outline at y=18 stays locked!)
            if y < 18:
                hpx[x, y] = c
            elif x >= 45 and y < 50:
                apx[x, y] = c
            else:
                tpx[x, y] = c

    torso = ensure_outline_c(torso, C_OUTLINE)

    # Gentle resting right arm matching his left arm's exact warm sunlit cream + soft peach shading!
    def add_resting_arm(im: Image.Image):
        d = ImageDraw.Draw(im)
        d.ellipse([44, 38, 52, 53], fill=rgba(C_CREAM_AP), outline=rgba(C_OUTLINE))
        d.ellipse([45, 39, 50, 50], fill=rgba(C_CREAM))
        d.arc([44, 42, 52, 53], start=20, end=155, fill=rgba(C_LAV_LT), width=2)
        for y in range(40, 48):
            im.putpixel((44, y), rgba(C_CREAM_AP))
            im.putpixel((45, y), rgba(C_CREAM))

    # Locate exact centers of the two spectacles lenses in torso (left lens x=26..31, right lens x=37..42, y=31..37)
    def clear_lens_interior(im: Image.Image):
        px = im.load()
        for (lx, ly) in [(28, 34), (39, 34)]:
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if 0 <= lx + dx < W and 0 <= ly + dy < H:
                        if px[lx + dx, ly + dy][:3] in (C_OUTLINE, C_PLUM, C_PLUM_LINE):
                            px[lx + dx, ly + dy] = rgba(C_CREAM)

    def draw_open_eyes(im: Image.Image):
        clear_lens_interior(im)
        px = im.load()
        for (lx, ly) in [(28, 34), (39, 34)]:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    px[lx + dx, ly + dy] = rgba(C_OUTLINE)
            px[lx - 1, ly - 1] = rgba(C_WHITE)

    def draw_blink_eyes(im: Image.Image):
        clear_lens_interior(im)
        px = im.load()
        for (lx, ly) in [(28, 35), (39, 35)]:
            for dx in (-2, -1, 0, 1, 2):
                px[lx + dx, ly] = rgba(C_OUTLINE)

    # Frame 0: RESTING
    f0 = Image.new("RGBA", (W, H), TRANS)
    f0.paste(halo, (0, 0), halo)
    f0.paste(torso, (0, 0), torso)
    add_resting_arm(f0)
    draw_open_eyes(f0)

    # Frame 1: BLINKING (halo floats up 1px cleanly, head stays 100% locked!)
    f1 = Image.new("RGBA", (W, H), TRANS)
    f1.paste(shift_im(halo, 0, -1), (0, 0), shift_im(halo, 0, -1))
    f1.paste(torso, (0, 0), torso)
    add_resting_arm(f1)
    draw_blink_eyes(f1)

    # Frame 2: WAVING 1
    f2_out = f2.copy()
    draw_open_eyes(f2_out)

    # Frame 3: WAVING 2 (halo bobbed up 1px, waving arm raised 2px higher + cheerful wave sparkle!)
    f3 = Image.new("RGBA", (W, H), TRANS)
    f3.paste(shift_im(halo, 0, -1), (0, 0), shift_im(halo, 0, -1))
    f3.paste(torso, (0, 0), torso)
    arm_hi = shift_im(wave_arm, -1, -2)
    f3.paste(arm_hi, (0, 0), arm_hi)
    d3 = ImageDraw.Draw(f3)
    d3.rectangle([44, 36, 47, 42], fill=rgba(C_CREAM_AP))
    f3.putpixel((45, 35), rgba(C_OUTLINE))
    f3.putpixel((45, 43), rgba(C_OUTLINE))
    for (sx, sy) in [(57, 22), (58, 21), (59, 22), (58, 23)]:
        if 0 <= sx < W and 0 <= sy < H:
            f3.putpixel((sx, sy), rgba(C_GOLD_LT))
    f3.putpixel((58, 22), rgba(C_WHITE))
    draw_open_eyes(f3)

    sheet = Image.new("RGBA", (W * 4, H), TRANS)
    for i, fr in enumerate([f0, f1, f2_out, f3]):
        sheet.paste(fr, (i * W, 0))

    out = os.path.join(ASSETS_DIR, "stemcell.png")
    sheet.save(out)
    verify_png_basic(out, 256, 72)
    save_inspect_4x(sheet, "stemcell", scale=3, frame_w=64)


# ==============================================================================
# 2. NURSERY (96x96, 2 frames -> 192x96)
#    Bone marrow landmark: baby blood cells budding on stalks, swaying
# ==============================================================================
def build_nursery():
    raw = Image.open(os.path.join(RAW_C_DIR, "nursery_raw.jpg"))
    cut = remove_chroma(raw, mode="green", tol=70, erode_halo=2, remove_interior=True)
    cut = keep_largest_components(cut, min_ratio=0.002)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_PLUM_LINE, C_WHITE, C_CREAM,
        C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST, C_BONE_DK, C_BONE_CAV, C_BONE_UND,
        C_ROSE, C_CORAL, C_RIVER, C_BERRY,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP, C_BLUSH,
        C_GOLD_LT, C_GOLD,
    ]
    W, H = 96, 96
    sw, sh = cut.size
    scale = min(92.0 / sw, 92.0 / sh)
    tw, th = int(round(sw * scale)), int(round(sh * scale))
    base = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=110, outline_boost=0.28, white_boost=0.30)
    base = remove_orphans(base)
    base = despike_rgba(base)

    f0 = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = H - th - 1
    f0.paste(base, (ox, oy), base)
    f0 = ensure_outline_c(f0, C_OUTLINE)
    bb0 = f0.getbbox()
    if bb0 and bb0[3] < H:
        f0 = shift_im(f0, 0, H - bb0[3])

    # Frame 1: GENTLE SWAY! Keep porous bone nest base (y >= 56) rock solid on ground,
    # gently sway upper stalks & budding baby blood cells smoothly right by +2px at the very top
    # tapering to 0px at the trunk root y=56, plus twinkle sparkles!
    f1 = Image.new("RGBA", (W, H), TRANS)
    p0 = f0.load()
    p1 = f1.load()
    for y in range(H):
        if y >= 58:
            dx = 0
        else:
            # Smooth progressive sway from 0 at y=58 up to +2px at top buds!
            t = (58 - y) / 52.0
            dx = int(round(2.2 * (t ** 1.15)))
        for x in range(W):
            c = p0[x, y]
            if c[3] == 0:
                continue
            nx = x + dx
            if 0 <= nx < W:
                p1[nx, y] = c
    # Gently fill any 1px step shear at the exact dx transition rows (keeps stalks 100% solid & smooth!)
    f1 = remove_orphans(f1)
    f1 = ensure_outline_c(f1, C_OUTLINE)

    # Swap twinkling golden sparkle sizes slightly between Frame 0 and Frame 1 for magical life!
    d1 = ImageDraw.Draw(f1)
    for (sx, sy) in [(26, 20), (77, 29), (48, 8)]:
        if p1[sx, sy][3] == 0:
            d1.line([(sx - 2, sy), (sx + 2, sy)], fill=rgba(C_GOLD_LT))
            d1.line([(sx, sy - 2), (sx, sy + 2)], fill=rgba(C_GOLD_LT))
            f1.putpixel((sx, sy), rgba(C_WHITE))

    sheet = Image.new("RGBA", (W * 2, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))

    out = os.path.join(ASSETS_DIR, "nursery.png")
    sheet.save(out)
    verify_png_basic(out, 192, 96)
    save_inspect_4x(sheet, "nursery", scale=3, frame_w=96)


# ==============================================================================
# 3. SIGN (64x48, 1 frame)
#    Blank bone signpost. Flat face MUST be at least 52x24! (We give a crisp 54x26!)
# ==============================================================================
def build_sign():
    W, H = 64, 48
    im = Image.new("RGBA", (W, H), TRANS)
    px = im.load()
    d = ImageDraw.Draw(im)

    # Inspired directly by sign_raw.jpg's charming bone-knuckle plaque & sturdy bone post!
    # Guarantee exact flat uniform blank face: x=5..58 (width 54 >= 52!), y=5..30 (height 26 >= 24!)

    # 1. Sturdy short bone post (bottom-anchored at y=47, centered x=27..36)
    # Flared bone-knuckle foot at y=42..47 (flat bottom y=47!)
    d.rectangle([28, 34, 35, 46], fill=rgba(C_BONE_LT), outline=rgba(C_OUTLINE))
    d.rectangle([25, 42, 38, 47], fill=rgba(C_BONE_MID), outline=rgba(C_OUTLINE))
    d.rectangle([26, 43, 37, 46], fill=rgba(C_BONE_LT))
    d.rectangle([29, 35, 31, 45], fill=rgba(C_BONE_TOP))
    d.rectangle([34, 35, 34, 45], fill=rgba(C_BONE_MID))
    # Subtle drop shadow right under sign plaque on top of post
    d.rectangle([29, 35, 34, 36], fill=rgba(C_BONE_AMB))
    # Tiny cute marrow pore speck on post
    px[33, 40] = rgba(C_BONE_RUST)
    px[27, 45] = rgba(C_BONE_AMB)
    # Clean flat bottom foot outline at y=47
    for x in range(25, 39):
        px[x, 47] = rgba(C_OUTLINE)

    # 2. Outer chunky honey-bone plaque silhouette with cute organic bone-knuckle corners!
    # Main board x=2..61, y=2..33 + 4 rounded corner knuckles reaching x=0..63, y=0..35!
    board = set()
    for y in range(2, 34):
        for x in range(2, 62):
            board.add((x, y))
    # 4 iconic bone-knuckle lobes at the corners (matching sign_raw.jpg!)
    knuckles = [
        (4, 3, 3.2, 2.8),    # top-left upper
        (2, 5, 2.4, 2.8),    # top-left side
        (59, 3, 3.2, 2.8),   # top-right upper
        (61, 5, 2.4, 2.8),   # top-right side
        (4, 32, 3.2, 2.8),   # bot-left lower
        (2, 30, 2.4, 2.8),   # bot-left side
        (59, 32, 3.2, 2.8),  # bot-right lower
        (61, 30, 2.4, 2.8),  # bot-right side
    ]
    for (kx, ky, rx, ry) in knuckles:
        for y in range(max(0, int(ky - ry) - 1), min(36, int(ky + ry) + 2)):
            for x in range(max(0, int(kx - rx) - 1), min(W, int(kx + rx) + 2)):
                if ((x - kx) / rx) ** 2 + ((y - ky) / ry) ** 2 <= 1.0:
                    board.add((x, y))

    # Paint outer bone frame shading (sunlit top-left cream, warm honey sides, rich amber lower rim)
    for (x, y) in board:
        is_edge = any((x + ox, y + oy) not in board for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px[x, y] = rgba(C_OUTLINE)
        elif y <= 3 or x <= 3:
            px[x, y] = rgba(C_CREAM)
        elif y >= 32:
            px[x, y] = rgba(C_BONE_AMB)
        elif x >= 59:
            px[x, y] = rgba(C_BONE_MID)
        else:
            px[x, y] = rgba(C_BONE_LT)

    # Subtle recessed bevel line around the inner writing face (x=4..59, y=4..31)
    for x in range(5, 59):
        px[x, 4] = rgba(C_BONE_MID)   # top inner bevel shadow
        px[x, 31] = rgba(C_CREAM)     # bottom inner bevel highlight
    for y in range(5, 31):
        px[4, y] = rgba(C_BONE_MID)   # left inner bevel shadow
        px[59, y] = rgba(C_CREAM)     # right inner bevel highlight

    # 3. GUARANTEED CLEAN UNIFORM FLAT WRITING FACE: x=5..58 (54px wide!), y=5..30 (26px tall!)
    FLAT_X0, FLAT_Y0, FLAT_X1, FLAT_Y1 = 5, 5, 58, 30
    flat_w = FLAT_X1 - FLAT_X0 + 1
    flat_h = FLAT_Y1 - FLAT_Y0 + 1
    assert flat_w >= 52 and flat_h >= 24, f"Sign flat face too small: {flat_w}x{flat_h}"
    for y in range(FLAT_Y0, FLAT_Y1 + 1):
        for x in range(FLAT_X0, FLAT_X1 + 1):
            px[x, y] = rgba(C_BONE_TOP)

    # Tiny cute bone pore accents STRICTLY on the outer corner knuckles (NEVER touching the 54x26 face!)
    for (cx, cy) in [(3, 32), (60, 4), (60, 32)]:
        px[cx, cy] = rgba(C_BONE_RUST)

    out = os.path.join(ASSETS_DIR, "sign.png")
    im.save(out)
    verify_png_basic(out, 64, 48)
    save_inspect_4x(im, "sign", scale=4)
    print(f"  sign.png flat face verified: {flat_w}x{flat_h} (>= 52x24)")


# ==============================================================================
# 4. LOGO (360x120, 1 frame)
#    The word HEMO in chunky glossy blood-red liquid letters, transparent around it
# ==============================================================================
def build_logo():
    raw = Image.open(os.path.join(RAW_C_DIR, "logo_raw.jpg"))
    cut = remove_chroma(raw, mode="green", tol=72, erode_halo=2, remove_interior=True)
    cut = keep_largest_components(cut, min_ratio=0.002)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_BLUSH,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
    ]
    W, H = 360, 120
    # Sample at chunky true 16-bit half-res (180x60) then 2x nearest-neighbour OR direct crisp 1:1?
    # Wait: STAGE-ASSETS.md says "One image pixel is one game pixel."
    # Sampling directly to ~336x112 at 1:1 pixel grid with despike + crisp dark plum outline gives authentic razor-sharp 1px detail!
    sw, sh = cut.size
    scale = min(344.0 / sw, 112.0 / sh)
    tw, th = int(round(sw * scale)), int(round(sh * scale))
    # Sample onto clean half-step then clean or direct crisp 1:1 — let's sample at 1:1 and thicken outline to crisp 2px so it matches 16-bit bold arcade title scale!
    logo_core = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=120, outline_boost=0.30, white_boost=0.34)
    logo_core = remove_orphans(logo_core)
    logo_core = despike_rgba(logo_core)

    im = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = (H - th) // 2
    im.paste(logo_core, (ox, oy), logo_core)
    im = ensure_outline_c(im, C_OUTLINE)
    im = keep_largest_components(im, min_ratio=0.002)

    out = os.path.join(ASSETS_DIR, "logo.png")
    im.save(out)
    verify_png_basic(out, 360, 120)
    save_inspect_4x(im, "logo", scale=2)


# ==============================================================================
# 5. PUDDLE (96x40, 2 frames -> 192x40)
#    Hemo as a sad flat puddle with a face, blinking. For Game Over screen.
# ==============================================================================
def build_puddle():
    raw = Image.open(os.path.join(RAW_C_DIR, "puddle_raw.jpg"))
    cut = remove_chroma(raw, mode="green", tol=70, erode_halo=2, remove_interior=True)
    cut = keep_largest_components(cut, min_ratio=0.005)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS, C_BLUSH,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
        C_CYAN_LT, C_CYAN,
    ]
    W, H = 96, 40
    sw, sh = cut.size
    scale = min(90.0 / sw, 36.0 / sh)
    tw, th = int(round(sw * scale)), int(round(sh * scale))
    base = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=115, outline_boost=0.28, white_boost=0.30)
    base = remove_orphans(base)
    base = despike_rgba(base)

    f0 = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = H - th - 1
    f0.paste(base, (ox, oy), base)
    f0 = ensure_outline_c(f0, C_OUTLINE)
    bb0 = f0.getbbox()
    if bb0 and bb0[3] < H:
        f0 = shift_im(f0, 0, H - bb0[3])

    # Frame 1: BLINKING! Restrict strictly to eye sockets (y=19..28, x=34..62) so BOTH sad eyebrows stay 100% intact & eyelids align symmetrically!
    f1 = f0.copy()
    p1 = f1.load()
    eye_mask = [
        (x, y)
        for y in range(19, 29)
        for x in range(34, 62)
        if p1[x, y][3] > 0 and p1[x, y][:3] in (C_WHITE, C_GLASS, C_CYAN_LT, C_CYAN)
    ]
    if eye_mask:
        mid_ex = (min(x for x, _ in eye_mask) + max(x for x, _ in eye_mask)) / 2.0
        shared_cy = int(round((min(y for _, y in eye_mask) + max(y for _, y in eye_mask)) / 2.0)) + 1
        for side_pts in [
            [(x, y) for (x, y) in eye_mask if x < mid_ex],
            [(x, y) for (x, y) in eye_mask if x >= mid_ex],
        ]:
            if not side_pts:
                continue
            x0 = min(x for x, _ in side_pts) - 1
            x1 = max(x for x, _ in side_pts) + 1
            y0 = max(18, min(y for _, y in side_pts) - 1)
            y1 = max(y for _, y in side_pts) + 1
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if p1[x, y][3] > 0:
                        p1[x, y] = rgba(C_RED)
            # Symmetric gentle sad drooping closed eyelid line!
            for x in range(x0 + 1, x1):
                u = (x - (x0 + x1) * 0.5) / max(1.0, (x1 - x0) * 0.5)
                yy = shared_cy + (1 if abs(u) < 0.55 else 0)
                p1[x, yy] = rgba(C_OUTLINE)
            outer_x = x0 + 1 if x0 < mid_ex else x1 - 1
            p1[outer_x, shared_cy + 1] = rgba(C_WHITE)
            p1[outer_x, shared_cy + 2] = rgba(C_CYAN_LT)

    sheet = Image.new("RGBA", (W * 2, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))

    out = os.path.join(ASSETS_DIR, "puddle.png")
    sheet.save(out)
    verify_png_basic(out, 192, 40)
    save_inspect_4x(sheet, "puddle", scale=3, frame_w=96)


# ==============================================================================
# 6. UI (16x16, 10 frames -> 160x16)
#    0: gold star, 1: empty star, 2: padlock, 3: pause, 4: sound on,
#    5: sound off, 6: clock, 7: play arrow, 8: gear, 9: tick
# ==============================================================================
def build_ui():
    W, H = 16, 16
    frames = []

    def draw_from_ascii(grid: list[str], cmap: dict[str, tuple[int, int, int]]) -> Image.Image:
        assert len(grid) == 16 and all(len(r) == 16 for r in grid), "Grid must be 16x16!"
        im = Image.new("RGBA", (16, 16), TRANS)
        px = im.load()
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                if ch in cmap:
                    px[x, y] = rgba(cmap[ch])
        return im

    CMAP = {
        "O": C_OUTLINE,
        "P": C_PLUM,
        "G": C_PLUMGRAY,
        "S": C_SILVER,
        "L": C_GLASS,
        "W": C_WHITE,
        "C": C_CREAM,
        "y": C_GOLD_LT,
        "Y": C_GOLD,
        "a": C_GOLD_MID,
        "b": C_GOLD_DK,
        "r": C_RED_LT,
        "R": C_RED,
        "d": C_RED_DK,
        "m": C_MINT_LT,
        "M": C_MINT,
        "T": C_TEAL,
        "c": C_CYAN_LT,
        "B": C_CYAN,
        "D": C_CYAN_MID,
    }

    # 0: GOLD STAR (plump chunky 16-bit score star)
    star_gold = [
        ".......OO.......",
        "......OyyO......",
        "......OyYO......",
        ".....OyYYaO.....",
        ".OOOOyYYYYaOOOO.",
        "OyyyyYYYYYYaaaYO",
        ".OyyYYYYYYYYaaO.",
        "..OYYYYYYYYaaO..",
        "...OYYYYYYaaO...",
        "...OYYYYYYaaO...",
        "..OYYYYaaYYaaO..",
        "..OYYYOOOaYYaO..",
        ".OYYaaO..OaaYO..",
        ".OaaOO....OOaO..",
        "..OO........OO..",
        "................",
    ]
    frames.append(draw_from_ascii(star_gold, CMAP))

    # 1: EMPTY STAR (matching silhouette, muted cool silver-plum unfilled slot)
    star_empty = [
        ".......OO.......",
        "......OGGO......",
        "......OGGO......",
        ".....OGPPGO.....",
        ".OOOOGPPPPGOOOO.",
        "OGGGPPPPPGGGGPPO",
        ".OGPPGGGGGGPPGO.",
        "..OPGGGGGGGGPO..",
        "...OPGGGGGGPO...",
        "...OPGGGGGGPO...",
        "..OPGGGPPGGGPO..",
        "..OPGGOOOOGGPO..",
        ".OPGPO....OPGPO.",
        ".OPPO......OPPO.",
        "..OO........OO..",
        "................",
    ]
    frames.append(draw_from_ascii(star_empty, CMAP))

    # 2: PADLOCK (silver shackle + sunlit golden lock body + crisp keyhole)
    padlock = [
        ".....OOOOOO.....",
        "....OWLLLLSO....",
        "...OWLSOOSLSO...",
        "...OWSO..OSSO...",
        "...OWSO..OSSO...",
        "...OWSO..OSSO...",
        "..OOOOOOOOOOOO..",
        ".OyyyyYYYYYYaaO.",
        ".OyYYYYOOYYYYaO.",
        ".OyYYYOOOOYYYaO.",
        ".OYYYYOOOOYYYaO.",
        ".OYYYYYOOYYYYaO.",
        ".OYYYYYOOYYYYaO.",
        ".OaaaaYYYYaaaaO.",
        "..OOOOOOOOOOOO..",
        "................",
    ]
    frames.append(draw_from_ascii(padlock, CMAP))

    # 3: PAUSE (two bold chunky rounded cream-white bars)
    pause = [
        "................",
        "..OOOO....OOOO..",
        ".OWWWLO..OWWWLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWCCLO..OWCCLO.",
        ".OWSSSO..OWSSSO.",
        ".OSSSSO..OSSSSO.",
        "..OOOO....OOOO..",
        "................",
        "................",
    ]
    frames.append(draw_from_ascii(pause, CMAP))

    # 4: SOUND ON (chunky speaker + two distinct open curved sound wave arcs `))`!)
    sound_on = [
        "................",
        "......OO........",
        ".....OWLO...OO..",
        "....OWWLO..OcBO.",
        ".OOOWWCLO..O.OBO",
        "OWWCCWCLOOO...cO",
        "OWCCCWCLOOBO.OcO",
        "OWCCCWCLOOBO.OcO",
        "OWCCCWCLOOBO.OcO",
        "OWSSSWCLOOO...cO",
        ".OOOSSSLO..O.OBO",
        "....OSSSO..OcBO.",
        ".....OSSO...OO..",
        "......OO........",
        "................",
        "................",
    ]
    # Make both wave arcs cleanly outlined & open on left (no connecting top/bottom bar!):
    sound_on = [
        "................",
        "......OO........",
        ".....OWLO..OO...",
        "....OWWLO.OcBO..",
        ".OOOWWCLO..OBOO.",
        "OWWCCWCLOO..OcBO",
        "OWCCCWCLOcO..OBO",
        "OWCCCWCLOBO..OBO",
        "OWCCCWCLOBO..OBO",
        "OWSSSWCLOcO..OBO",
        ".OOOSSSLOO..OcBO",
        "....OSSSO..OBOO.",
        ".....OSSO.OcBO..",
        "......OO...OO...",
        "................",
        "................",
    ]
    frames.append(draw_from_ascii(sound_on, CMAP))

    # 5: SOUND OFF (same chunky speaker + bold crisp red X mute cross!)
    sound_off = [
        "................",
        "......OO........",
        ".....OWLO.......",
        "....OWWLO.......",
        ".OOOWWCLO.OO.OO.",
        "OWWCCWCLOOrROrRO",
        "OWCCCWCLO.OrRRO.",
        "OWCCCWCLO..OrO..",
        "OWCCCWCLO.OrRRO.",
        "OWSSSWCLOOrROrRO",
        ".OOOSSSLO.OO.OO.",
        "....OSSSO.......",
        ".....OSSO.......",
        "......OO........",
        "................",
        "................",
    ]
    frames.append(draw_from_ascii(sound_off, CMAP))

    # 6: CLOCK (stopwatch with gold rim, sunlit cream dial, crisp dark hands!)
    clock = [
        ".....OOOOOO.....",
        ".....OyyyyO.....",
        "......OOOO......",
        "...OOOYYYYOOO...",
        "..OyyWCCCCWaaO..",
        ".OyWWCCOOCCWWaO.",
        ".OyWCCCOOCCWWaO.",
        ".OYWCCCOOOOOYaO.",
        ".OYWCCCOOOOOWaO.",
        ".OYWCCCCCCCCWaO.",
        ".OaaWCCCCCCWaaO.",
        "..OaaWCCCCWaaO..",
        "...OOOaaaaOOO...",
        ".....OOOOOO.....",
        "................",
        "................",
    ]
    frames.append(draw_from_ascii(clock, CMAP))

    # 7: PLAY ARROW (chunky sunlit golden-cream right triangle!)
    play_arrow = [
        "................",
        "..OOO...........",
        "..OyyOO.........",
        "..OyyYYOO.......",
        "..OyyYYYYOO.....",
        "..OyyYYYYYYOO...",
        "..OyyYYYYYYYYO..",
        "..OYYYYYYYYYYYO.",
        "..OYYYYYYYYYYYO.",
        "..OYYYYYYYYaaO..",
        "..OYYYYYYaaOO...",
        "..OYYYYaaOO.....",
        "..OYYaaOO.......",
        "..OaaOO.........",
        "..OOO...........",
        "................",
    ]
    frames.append(draw_from_ascii(play_arrow, CMAP))

    # 8: GEAR (crisp 8-tooth silver/lavender cogwheel!)
    gear = [
        "......OOOO......",
        "......OWLO......",
        "..OO.OWWLLO.OO..",
        ".OWLOOWLLSSOSSO.",
        ".OWWLLLLLLLSSSO.",
        "..OLLLLOOLLSSO..",
        "OOOWLLOOOOLLSOOO",
        "OWWLLOO..OOLLSSO",
        "OWSLLOO..OOLLSSO",
        "OOOSLLOOOOLLSOOO",
        "..OSSLLOOLLSSO..",
        ".OSSLLLLLLLSSSO.",
        ".OSSOSSSSSSOSOO.",
        "..OO.OSSSSO.OO..",
        "......OSSO......",
        "......OOOO......",
    ]
    frames.append(draw_from_ascii(gear, CMAP))

    # 9: TICK (bold joyful sunlit emerald-mint checkmark!)
    tick = [
        "................",
        "............OO..",
        "...........OmmO.",
        "..........OmmMO.",
        ".........OmmMTO.",
        ".OO.....OmmMTO..",
        "OmmO...OmmMTO...",
        "OmMMO.OmmMTO....",
        ".OmMMOmmMTO.....",
        "..OmMMMMTO......",
        "...OmMMTO.......",
        "....OMTO........",
        ".....OO.........",
        "................",
        "................",
        "................",
    ]
    frames.append(draw_from_ascii(tick, CMAP))

    sheet = Image.new("RGBA", (W * 10, H), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * W, 0))

    out = os.path.join(ASSETS_DIR, "ui.png")
    sheet.save(out)
    verify_png_basic(out, 160, 16)
    save_inspect_4x(sheet, "ui", scale=4, frame_w=16)


if __name__ == "__main__":
    build_stemcell()
    build_nursery()
    build_sign()
    build_logo()
    build_puddle()
    build_ui()
    print("ALL 6 marrow & UI sprites built!")
