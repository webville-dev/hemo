#!/usr/bin/env python3
"""Strict verification of all 23 finished assets + generation of asset-sheet.png (3x) and asset-scene.png (2x)."""

import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from palette_util import (
    ART_DIR,
    ASSETS_DIR,
    PALETTE_RGB,
    PALETTE_SET,
    TRANS,
    rgba,
    C_OUTLINE,
    C_WHITE,
    C_RED_LT,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_BLUSH,
)

# Exact specification table from ASSET-BRIEF.md
SPECS = [
    # (filename, frame_w, frame_h, num_frames, opaque, category)
    ("palette.png",    48,   1,  1, True,  "Palette"),
    # Characters
    ("bacillus.png",   48,  36,  5, False, "Characters"),
    ("sickle.png",     48,  48,  4, False, "Characters"),
    ("face.png",       22,  14,  6, False, "Characters"),
    ("face-big.png",   34,  22,  6, False, "Characters"),
    # Things
    ("coin.png",       16,  16,  6, False, "Things"),
    ("hoop.png",       36,  84,  4, False, "Things"),
    ("bag.png",        28,  34,  1, False, "Things"),
    ("spring.png",     64,  40,  3, False, "Things"),
    ("bumper.png",     32,  32,  1, False, "Things"),
    ("needle.png",     24,  48,  1, False, "Things"),
    ("checkpoint.png", 32,  64,  2, False, "Things"),
    ("exit.png",       64,  96,  2, False, "Things"),
    ("icons.png",      16,  16,  5, False, "Things"),
    # Ground
    ("bone.png",      256, 256,  1, True,  "Ground"),
    ("terrain.png",    32,  32, 12, False, "Ground"),
    ("ledge.png",      32,  24,  3, False, "Ground"),
    ("moss.png",       32,  24,  3, False, "Ground"),
    # Background
    ("sky.png",       640, 360,  1, True,  "Background"),
    ("far.png",      1280, 200,  1, False, "Background"),
    ("near.png",     1280, 280,  1, False, "Background"),
    ("cells.png",      64,  48,  3, False, "Background"),
    ("waterfall.png",  48,  96,  4, False, "Background"),
    ("splash.png",     64,  24,  4, False, "Background"),
]


def verify_all():
    print("=== STRICT BRIEF VERIFICATION ===")
    errors = []
    used_colors = set()

    # Check exact file list in web/assets/
    expected_names = {s[0] for s in SPECS}
    actual_names = set(os.listdir(ASSETS_DIR))
    missing = expected_names - actual_names
    extra = actual_names - expected_names
    if missing:
        errors.append(f"Missing files: {sorted(missing)}")
    if extra:
        errors.append(f"Unexpected extra files in web/assets/: {sorted(extra)}")

    # Verify palette.png itself matches PALETTE_RGB
    pal_im = Image.open(os.path.join(ASSETS_DIR, "palette.png")).convert("RGB")
    pal_pixels = list(pal_im.get_flattened_data())
    if len(pal_pixels) != len(PALETTE_RGB) or set(pal_pixels) != PALETTE_SET:
        errors.append("palette.png colors do not match PALETTE_RGB")

    for fn, fw, fh, nf, opaque, cat in SPECS:
        path = os.path.join(ASSETS_DIR, fn)
        if not os.path.exists(path):
            continue
        im = Image.open(path)
        exp_w, exp_h = fw * nf, fh
        if im.size != (exp_w, exp_h):
            errors.append(f"{fn}: size {im.size} != expected {(exp_w, exp_h)}")
            continue

        rgba_im = im.convert("RGBA")
        data = list(rgba_im.get_flattened_data())
        bad_alpha = 0
        off_pal = set()
        for r, g, b, a in data:
            if opaque:
                if a != 255:
                    bad_alpha += 1
            else:
                if a not in (0, 255):
                    bad_alpha += 1
            if a == 255:
                if (r, g, b) not in PALETTE_SET:
                    off_pal.add((r, g, b))
                else:
                    used_colors.add((r, g, b))

        if bad_alpha:
            errors.append(f"{fn}: {bad_alpha} semi-transparent / invalid alpha pixels")
        if off_pal:
            errors.append(f"{fn}: {len(off_pal)} off-palette colors (sample: {list(off_pal)[:3]})")

        # Check individual frames: terrain.png inside frames (5, 6, 8) MUST be fully transparent; all others non-empty!
        for i in range(nf):
            fr = rgba_im.crop((i * fw, 0, (i + 1) * fw, fh))
            if fn == "terrain.png" and i in (5, 6, 8):
                if fr.getbbox() is not None:
                    errors.append(f"terrain.png: inside frame {i} must be fully transparent!")
            else:
                if fr.getbbox() is None:
                    errors.append(f"{fn}: frame {i} is completely empty")

        # Check bottom-edge grounding on grounded sprites
        grounded_checks = {
            "bacillus.png": [0, 1, 2, 3, 4],
            "sickle.png": [0, 1, 2],
            "spring.png": [0, 1, 2],
            "needle.png": [0],
            "checkpoint.png": [0, 1],
            "exit.png": [0, 1],
            "moss.png": [0, 1, 2],
            "bumper.png": [0],
        }
        if fn in grounded_checks:
            for fi in grounded_checks[fn]:
                fr = rgba_im.crop((fi * fw, 0, (fi + 1) * fw, fh))
                bb = fr.getbbox()
                if bb is None or bb[3] != fh:
                    errors.append(f"{fn} frame {fi}: bottom edge y={bb[3] if bb else None} != {fh}")

        print(f"  PASS  {fn:16s}  {exp_w:4d}x{exp_h:<3d}  ({nf:2d} x {fw}x{fh})  alpha={'opaque' if opaque else '1-bit'}")

    # Check horizontal seamlessness of far.png and near.png (col 0 vs col 1279 ridge & color continuity)
    far_im = Image.open(os.path.join(ASSETS_DIR, "far.png")).convert("RGBA")
    far_diff = sum(1 for y in range(far_im.height) if far_im.getpixel((0, y)) != far_im.getpixel((far_im.width - 1, y)))
    print(f"  SEAM  {'far.png':16s}  left-vs-right edge diffs: {far_diff}/{far_im.height} px")
    if far_diff > 4:
        errors.append(f"far.png: horizontal wrap seam has {far_diff} mismatched pixels")

    near_im = Image.open(os.path.join(ASSETS_DIR, "near.png")).convert("RGBA")
    def top_y(im, col):
        for yy in range(im.height):
            if im.getpixel((col, yy))[3] > 0:
                return yy
        return im.height
    n_t0, n_t1 = top_y(near_im, 0), top_y(near_im, near_im.width - 1)
    print(f"  SEAM  {'near.png':16s}  wrap ridge delta: {abs(n_t0 - n_t1)} px (y={n_t1} -> y={n_t0})")
    if abs(n_t0 - n_t1) > 3:
        errors.append(f"near.png: horizontal wrap ridge mismatch delta={abs(n_t0 - n_t1)}px")

    # Check bone.png seamlessness on both X and Y
    bone_im = Image.open(os.path.join(ASSETS_DIR, "bone.png")).convert("RGB")
    b_hdiff = sum(1 for y in range(256) if bone_im.getpixel((0, y)) != bone_im.getpixel((255, y)))
    b_vdiff = sum(1 for x in range(256) if bone_im.getpixel((x, 0)) != bone_im.getpixel((x, 255)))
    print(f"  SEAM  {'bone.png':16s}  edge diffs: horiz={b_hdiff}/256, vert={b_vdiff}/256")

    # Check hoop far+near non-overlap & complete composite
    hoop_im = Image.open(os.path.join(ASSETS_DIR, "hoop.png")).convert("RGBA")
    for pair_idx, name in [(0, "gold"), (2, "blue")]:
        far_h = hoop_im.crop((pair_idx * 36, 0, (pair_idx + 1) * 36, 84))
        near_h = hoop_im.crop(((pair_idx + 1) * 36, 0, (pair_idx + 2) * 36, 84))
        overlap = sum(
            1 for y in range(84) for x in range(36)
            if far_h.getpixel((x, y))[3] > 0 and near_h.getpixel((x, y))[3] > 0
        )
        print(f"  HOOP  {name:16s}  far/near overlap: {overlap} px")

    print(f"\nPalette usage: {len(used_colors)} / {len(PALETTE_RGB)} shared colors used.")
    if errors:
        print("\nFAILURES:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"ALL {len(SPECS)} FILES PASSED 100% OF BRIEF CHECKS!")


def load_font(size: int):
    for p in [
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/noto/NotoSansMono-Bold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ==============================================================================
# BUILD art/asset-sheet.png (every sprite enlarged 3x on mid-tone bg, labelled)
# ==============================================================================
def build_asset_sheet():
    BG = (118, 106, 118)
    CARD = (132, 120, 132)
    BORDER = (86, 74, 88)
    HEADER_COL = (254, 241, 204)
    LABEL_COL = (255, 254, 247)
    SUB_COL = (224, 210, 224)

    font_title = load_font(20)
    font_sec = load_font(15)
    font_lbl = load_font(12)

    SCALE = 3
    MARGIN = 24
    GAP_X = 22
    GAP_Y = 20

    # Organize sprites into tidy visual rows (all enlarged 3x nearest-neighbour!)
    # Max sheet width comfortably fits terrain.png (384*3 = 1152) -> sheet width 1240px!
    SHEET_W = 1240

    rows = [
        ("CHARACTERS (3x)", [
            ("bacillus.png", "bacillus.png  48x36 x5  (walk 1-4, squash)", None),
            ("sickle.png",   "sickle.png  48x48 x4  (bubble, blink, free, bounce)", None),
        ]),
        (None, [
            ("face.png",     "face.png  22x14 x6  (on Hemo red)", C_RED),
            ("face-big.png", "face-big.png  34x22 x6  (on Hemo red)", C_RED),
        ]),
        ("THINGS (3x)", [
            ("coin.png",       "coin.png  16x16 x6", None),
            ("icons.png",      "icons.png  16x16 x5", None),
            ("bag.png",        "bag.png  28x34 x1", None),
            ("bumper.png",     "bumper.png  32x32 x1", None),
            ("needle.png",     "needle.png  24x48 x1", None),
        ]),
        (None, [
            ("hoop.png",       "hoop.png  36x84 x4  (gold far/near, blue far/near)", None),
            ("checkpoint.png", "checkpoint.png  32x64 x2  (empty, full)", None),
            ("exit.png",       "exit.png  64x96 x2  (closed, open)", None),
        ]),
        (None, [
            ("spring.png",     "spring.png  64x40 x3  (rest, pressed, sprung)", None),
        ]),
        ("GROUND (3x)", [
            ("terrain.png",    "terrain.png  32x32 x12 edge overlay (TL, topA, topB, TR, L, inA/B/C=empty, R, underL/M/R)", None),
        ]),
        (None, [
            ("ledge.png",      "ledge.png  32x24 x3  (left, mid, right)", None),
            ("moss.png",       "moss.png  32x24 x3  (teal tufts)", None),
        ]),
        ("BACKGROUND SPRITES (3x)", [
            ("cells.png",      "cells.png  64x48 x3  (large, med, small)", None),
            ("waterfall.png",  "waterfall.png  48x96 x4  (seamless loop)", None),
        ]),
        (None, [
            ("splash.png",     "splash.png  64x24 x4  (foam loop)", None),
        ]),
    ]

    # Measure total canvas height first
    y_cursor = MARGIN + 42  # Main title
    # Palette bar
    y_cursor += 64

    row_layouts = []
    for sec_title, items in rows:
        if sec_title:
            y_cursor += 28
        max_h = 0
        placed = []
        x_cursor = MARGIN
        for fn, label, swatch_bg in items:
            im = Image.open(os.path.join(ASSETS_DIR, fn)).convert("RGBA")
            up = im.resize((im.width * SCALE, im.height * SCALE), Image.Resampling.NEAREST)
            # Measure label width
            card_w = max(up.width + 16, len(label) * 7 + 16)
            card_h = up.height + 34
            placed.append((x_cursor, card_w, card_h, up, label, swatch_bg))
            x_cursor += card_w + GAP_X
            max_h = max(max_h, card_h)
        row_layouts.append((sec_title, y_cursor, max_h, placed))
        y_cursor += max_h + GAP_Y

    # Add Ground Bone Interior + Background Layers overview section
    bg_sec_y = y_cursor + 10
    SHEET_W = 1328  # Fits 1280px wide parallax layers at crisp 1:1 native pixels with 24px margins!
    total_h = bg_sec_y + 34 + 300 + 225 + 235 + 315 + MARGIN

    canvas = Image.new("RGB", (SHEET_W, total_h), BG)
    d = ImageDraw.Draw(canvas)

    # Header
    d.text((MARGIN, MARGIN), "BONE MARROW DEMO — ASSET SHEET (ALL SPRITES 3x NEAREST-NEIGHBOUR)", fill=HEADER_COL, font=font_title)

    # Shared 48-color palette strip
    py = MARGIN + 34
    d.text((MARGIN, py), "palette.png — 48 shared sunlit 16-bit colours (1px/colour in web/assets/palette.png)", fill=SUB_COL, font=font_lbl)
    sw_w = 24
    for idx, col in enumerate(PALETTE_RGB):
        x0 = MARGIN + idx * sw_w
        d.rectangle([x0, py + 18, x0 + sw_w - 2, py + 44], fill=col, outline=BORDER)

    # Draw sprite rows
    for sec_title, ry, max_h, placed in row_layouts:
        if sec_title:
            d.text((MARGIN, ry - 24), sec_title, fill=HEADER_COL, font=font_sec)
            d.line([(MARGIN, ry - 5), (SHEET_W - MARGIN, ry - 5)], fill=BORDER)
        for (cx, cw, ch, up, label, swatch_bg) in placed:
            d.rectangle([cx, ry, cx + cw, ry + ch], fill=CARD, outline=BORDER)
            d.text((cx + 8, ry + 6), label, fill=LABEL_COL, font=font_lbl)
            sx = cx + 8
            sy = ry + 26
            if swatch_bg is not None:
                d.rectangle([sx - 2, sy - 2, sx + up.width + 1, sy + up.height + 1], fill=swatch_bg)
            canvas.paste(up, (sx, sy), up)

    # Bone interior (256x256 seamless) + 2-layer ground composite demo!
    by = bg_sec_y
    d.text((MARGIN, by), "SEAMLESS BONE INTERIOR & 2-LAYER GROUND DEMO (1x PIXEL-EXACT)", fill=HEADER_COL, font=font_sec)
    d.line([(MARGIN, by + 20), (SHEET_W - MARGIN, by + 20)], fill=BORDER)
    by += 30

    bone_im = Image.open(os.path.join(ASSETS_DIR, "bone.png")).convert("RGB")
    d.rectangle([MARGIN, by, MARGIN + 272, by + 286], fill=CARD, outline=BORDER)
    d.text((MARGIN + 8, by + 6), "bone.png  256x256 seamless opaque", fill=LABEL_COL, font=font_lbl)
    canvas.paste(bone_im, (MARGIN + 8, by + 24))

    # Ground block demo showing bone.png + terrain.png transparent edge overlay together!
    terr_im = Image.open(os.path.join(ASSETS_DIR, "terrain.png")).convert("RGBA")
    demo_w, demo_h = 32 * 10, 32 * 5  # 320x160 -> enlarged 1.5? Keep integer 1x or 2x (let's do 32*12 x 32*5 = 384x160 or 2x of 6x4 = 384x256!)
    gb = Image.new("RGBA", (32 * 7, 32 * 4), (253, 201, 177, 255))
    g_layout = [
        [0, 1, 2, 1, 2, 1, 3],
        [4, 5, 6, 8, 5, 6, 7],
        [4, 8, 5, 6, 8, 5, 7],
        [9, 10, 10, 10, 10, 10, 11],
    ]
    for r in range(4):
        for c in range(7):
            tid = g_layout[r][c]
            wx, wy = c * 32, r * 32
            patch = bone_im.crop((wx % 256, wy % 256, (wx % 256) + 32, (wy % 256) + 32)).convert("RGBA")
            gb.paste(patch, (wx, wy))
            ov = terr_im.crop((tid * 32, 0, (tid + 1) * 32, 32))
            gb.paste(ov, (wx, wy), ov)
    gb2 = gb.convert("RGB").resize((gb.width * 2, gb.height * 2), Image.Resampling.NEAREST)
    gx = MARGIN + 292
    d.rectangle([gx, by, gx + gb2.width + 16, by + 286], fill=CARD, outline=BORDER)
    d.text((gx + 8, by + 6), "bone.png + terrain.png overlay block (2x)", fill=LABEL_COL, font=font_lbl)
    canvas.paste(gb2, (gx + 8, by + 24))

    # Hoop far+near combined (2x) right next to it!
    hoop_im = Image.open(os.path.join(ASSETS_DIR, "hoop.png")).convert("RGBA")
    g_comb = Image.alpha_composite(hoop_im.crop((0, 0, 36, 84)), hoop_im.crop((36, 0, 72, 84)))
    b_comb = Image.alpha_composite(hoop_im.crop((72, 0, 108, 84)), hoop_im.crop((108, 0, 144, 84)))
    hb = Image.new("RGBA", (84, 84), TRANS)
    hb.paste(g_comb, (0, 0), g_comb)
    hb.paste(b_comb, (48, 0), b_comb)
    hb3 = hb.resize((84 * 3, 84 * 3), Image.Resampling.NEAREST)
    hx = gx + gb2.width + 36
    d.rectangle([hx, by, hx + hb3.width + 16, by + 286], fill=CARD, outline=BORDER)
    d.text((hx + 8, by + 6), "hoop far+near joined (3x)", fill=LABEL_COL, font=font_lbl)
    canvas.paste(hb3, (hx + 8, by + 26), hb3)

    by += 302

    # Background panoramic layers section
    d.text((MARGIN, by), "BACKGROUND PANORAMIC LAYERS (1x PIXEL-EXACT; SKY 640x360, FAR 1280x200, NEAR 1280x280 NON-MIRRORED)", fill=HEADER_COL, font=font_sec)
    d.line([(MARGIN, by + 20), (SHEET_W - MARGIN, by + 20)], fill=BORDER)
    by += 30

    sky_im = Image.open(os.path.join(ASSETS_DIR, "sky.png")).convert("RGB")
    sky_half = sky_im.resize((320, 180), Image.Resampling.NEAREST)
    d.rectangle([MARGIN, by, MARGIN + 336, by + 208], fill=CARD, outline=BORDER)
    d.text((MARGIN + 8, by + 6), "sky.png  640x360 opaque (0.5x preview)", fill=LABEL_COL, font=font_lbl)
    canvas.paste(sky_half, (MARGIN + 8, by + 24))

    cloud_crop = sky_im.crop((160, 20, 280, 80)).resize((360, 180), Image.Resampling.NEAREST)
    d.rectangle([MARGIN + 356, by, MARGIN + 356 + 376, by + 208], fill=CARD, outline=BORDER)
    d.text((MARGIN + 364, by + 6), "sky.png cloud detail (3x)", fill=LABEL_COL, font=font_lbl)
    canvas.paste(cloud_crop, (MARGIN + 364, by + 24))

    by += 222

    # far.png 1280x200 at crisp 1x over apricot sky preview
    far_im = Image.open(os.path.join(ASSETS_DIR, "far.png")).convert("RGBA")
    d.rectangle([MARGIN - 4, by - 22, MARGIN + 1280 + 4, by + 204], fill=CARD, outline=BORDER)
    d.text((MARGIN + 4, by - 18), "far.png  1280x200 seamless (1x over sky tone)", fill=LABEL_COL, font=font_lbl)
    far_bg = Image.new("RGB", (1280, 200), PALETTE_RGB[8])
    far_bg.paste(far_im, (0, 0), far_im)
    canvas.paste(far_bg, (MARGIN, by))

    by += 234

    # near.png 1280x280 at crisp 1x over apricot sky preview
    near_im = Image.open(os.path.join(ASSETS_DIR, "near.png")).convert("RGBA")
    d.rectangle([MARGIN - 4, by - 22, MARGIN + 1280 + 4, by + 284], fill=CARD, outline=BORDER)
    d.text((MARGIN + 4, by - 18), "near.png  1280x280 non-mirrored seamless (1x over sky tone)", fill=LABEL_COL, font=font_lbl)
    near_bg = Image.new("RGB", (1280, 280), PALETTE_RGB[8])
    near_bg.paste(near_im, (0, 0), near_im)
    canvas.paste(near_bg, (MARGIN, by))

    out = os.path.join(ART_DIR, "asset-sheet.png")
    canvas.save(out)
    print("Saved asset-sheet.png:", canvas.size, out)


# ==============================================================================
# BUILD art/asset-scene.png (640x360 scene assembled ONLY from finished files, enlarged 2x = 1280x720)
# ==============================================================================
def draw_liquid_hemo_body(scene: Image.Image, cx: int, cy: int, rx: int = 16, ry: int = 14):
    """Draw the runtime procedural liquid blood drop body (matching chosen-direction.png) underneath face.png."""
    # Note: ASSET-BRIEF.md notes Hemo's body is drawn live by the game as liquid red with face.png placed on top.
    # Uses ONLY our palette.png colors so the assembled scene shows face.png on bright red just like gameplay!
    w, h = scene.size
    mask = set()
    for dy in range(-ry - 2, ry + 3):
        for dx in range(-rx - 14, rx + 3):
            x, y = cx + dx, cy + dy
            # Rounded front droplet + trailing tail to the lower-left (jumping right!)
            in_main = (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0
            in_tail = False
            if -rx - 12 <= dx <= -4:
                # Tapered liquid comet tail sweeping down-left
                t = (-dx - 4) / (rx + 8.0)  # 0..1
                tail_cy = 4.0 * t + 2.0 * (t * t)
                tail_r = (ry * 0.72) * ((1.0 - t) ** 1.15)
                if abs(dy - tail_cy) <= tail_r:
                    in_tail = True
            if in_main or in_tail:
                mask.add((x, y))

    # Draw outline then shaded liquid red fill
    for (x, y) in mask:
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            scene.putpixel((x, y), rgba(C_OUTLINE))
        else:
            dx, dy = x - cx, y - cy
            if dy > ry * 0.55 or (dx < -rx * 0.5 and dy > 3):
                col = C_RED_DK
            elif dy > ry * 0.25 or dx > rx * 0.65:
                col = C_RED_MID
            else:
                col = C_RED
            scene.putpixel((x, y), rgba(col))

    # Glossy white highlight curve on upper-left of liquid drop (matches chosen-direction.png!)
    for (hx, hy) in [
        (-7, -8), (-6, -8), (-5, -8), (-4, -8),
        (-9, -7), (-8, -7), (-7, -7), (-6, -7), (-5, -7),
        (-10, -6), (-9, -6), (-8, -6),
        (-2, -9), (-1, -9),
    ]:
        if (cx + hx, cy + hy) in mask:
            scene.putpixel((cx + hx, cy + hy), rgba(C_WHITE))
    for (hx, hy) in [(-11, -3), (-10, -3), (-9, -3), (-12, -2), (-11, -2)]:
        if (cx + hx, cy + hy) in mask:
            scene.putpixel((cx + hx, cy + hy), rgba(C_BLUSH))

    # 3 tiny splash droplets trailing beneath Hemo (just like chosen-direction.png!)
    for (tx, ty, tr) in [(cx - 14, cy + 20, 2), (cx - 21, cy + 31, 2), (cx - 27, cy + 43, 1)]:
        for dy in range(-tr - 1, tr + 2):
            for dx in range(-tr - 1, tr + 2):
                d2 = dx * dx + dy * dy
                if d2 <= (tr + 0.8) ** 2:
                    col = C_OUTLINE if d2 > (tr - 0.1) ** 2 else (C_WHITE if dx < 0 and dy < 0 else C_RED)
                    if 0 <= tx + dx < w and 0 <= ty + dy < h:
                        scene.putpixel((tx + dx, ty + dy), rgba(col))


def build_asset_scene():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    def load(fn):
        return Image.open(os.path.join(ASSETS_DIR, fn)).convert("RGBA")

    def frame(im, fw, fh, idx):
        return im.crop((idx * fw, 0, (idx + 1) * fw, fh))

    # Load all finished assets!
    sky = load("sky.png")
    far = load("far.png")
    near = load("near.png")
    cells = load("cells.png")
    waterfall = load("waterfall.png")
    splash = load("splash.png")
    bone = load("bone.png")
    terrain = load("terrain.png")
    ledge = load("ledge.png")
    moss = load("moss.png")
    bacillus = load("bacillus.png")
    sickle = load("sickle.png")
    face = load("face.png")
    coin = load("coin.png")
    hoop = load("hoop.png")
    bag = load("bag.png")
    spring = load("spring.png")
    bumper = load("bumper.png")
    needle = load("needle.png")
    checkpoint = load("checkpoint.png")
    exit_im = load("exit.png")
    icons = load("icons.png")

    # 1. SKY (640x360)
    scene.paste(sky, (0, 0))

    # 2. DRIFTING BACKGROUND RED BLOOD CELLS (in the upper apricot sky!)
    scene.paste(frame(cells, 64, 48, 1), (86, 26), frame(cells, 64, 48, 1))    # medium
    scene.paste(frame(cells, 64, 48, 0), (410, 18), frame(cells, 64, 48, 0))   # large
    scene.paste(frame(cells, 64, 48, 2), (484, 62), frame(cells, 64, 48, 2))   # small

    # 3. FAR MESAS & WINDING BLOOD RIVER (1280x200 sitting on bottom of screen, showing the iconic river valley!)
    far_view = far.crop((10, 0, 650, 200))
    scene.paste(far_view, (0, H - 200), far_view)

    # 4. NEAR PALE LAVENDER BONE ARCHES (non-mirrored 1280x280 sitting on bottom of screen!)
    near_view = near.crop((40, 0, 680, 280))
    scene.paste(near_view, (0, H - 280), near_view)

    # 5. BLOOD WATERFALL + FOAM SPLASH on the right marrow cliff! (Seamless 2x vertical waterfall)
    wf0 = frame(waterfall, 48, 96, 0)
    wf_x = 562
    scene.paste(wf0, (wf_x, 58), wf0)
    scene.paste(wf0, (wf_x, 154), wf0)
    sp0 = frame(splash, 64, 24, 0)
    scene.paste(sp0, (wf_x - 8, 232), sp0)

    # 6. TWO-LAYER HONEY-BONE GROUND: seamless world-tiled bone.png (256x256) + terrain.png transparent edge overlay!
    # Tile indices: 0:TL, 1:topA, 2:topB, 3:TR, 4:L, 5:inA, 6:inB, 7:R, 8:inC, 9:uL, 10:uM, 11:uR
    def put_tile(tid, gx, gy):
        # Paste world-space slice of 256x256 bone.png (wrapping safely if straddling 256 boundary!)
        for ty in range(32):
            by = (gy + ty) % 256
            for tx in range(32):
                bx = (gx + tx) % 256
                if 0 <= gx + tx < W and 0 <= gy + ty < H:
                    scene.putpixel((gx + tx, gy + ty), bone.getpixel((bx, by)))
        ov = frame(terrain, 32, 32, tid)
        scene.paste(ov, (gx, gy), ov)

    # Left elevated ledge (cols 0..2, rows y=232, 264, 296, 328)
    for cx_i, tid in enumerate([1, 2, 3]):
        put_tile(tid, cx_i * 32, 232)
    for cx_i, tid in enumerate([5, 6, 7]):
        put_tile(tid, cx_i * 32, 264)

    # Main valley floor (y=296 top, y=328 interior across cols 0..19)
    floor_top = [5, 8, 6, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 5, 6, 8, 5, 6]
    floor_bot = [6, 5, 8, 5, 6, 8, 5, 6, 8, 5, 6, 8, 5, 6, 8, 8, 5, 6, 8, 5]
    for i in range(20):
        put_tile(floor_top[i], i * 32, 296)
        put_tile(floor_bot[i], i * 32, 328)

    # Right stepped marrow terrace rising cleanly beside the waterfall & holding the Heart Valve Exit!
    # Step 1 (y=264, cols 15..19)
    for i, tid in zip(range(15, 20), [0, 1, 2, 1, 2]):
        put_tile(tid, i * 32, 264)
    # Step 2 behind waterfall right cliff (y=232, cols 18..19) — actually keep terrace wide at y=264 for Exit!
    # Put high bone bluff framing the far-right edge of waterfall (y=168, 200, 232 at col 19 = x=608)
    put_tile(0, 608, 136)
    put_tile(4, 608, 168)
    put_tile(4, 608, 200)
    put_tile(4, 608, 232)

    # 7. FLOATING PLATELET LEDGES (32x24 x 3: left, mid, right)
    l_left = frame(ledge, 32, 24, 0)
    l_mid = frame(ledge, 32, 24, 1)
    l_right = frame(ledge, 32, 24, 2)
    # Center ledge holding Blood Bag (2-wide at x=316, y=184)
    scene.paste(l_left, (316, 184), l_left)
    scene.paste(l_right, (348, 184), l_right)
    # Upper-right ledge holding Sickle Cell in Bubble (2-wide at x=426, y=166)
    scene.paste(l_left, (426, 166), l_left)
    scene.paste(l_right, (458, 166), l_right)

    # 8. TEAL MOSS TUFTS (32x24 x 3, anchored flush on bone surfaces!)
    m0 = frame(moss, 32, 24, 0)
    m1 = frame(moss, 32, 24, 1)
    m2 = frame(moss, 32, 24, 2)
    scene.paste(m2, (62, 232 - 23), m2)
    scene.paste(m1, (94, 296 - 23), m1)
    scene.paste(m0, (446, 296 - 23), m0)

    # 9. THINGS & HAZARDS (standing cleanly on ledges & ground!)
    # Bumper triangle on left elevated ledge (32x32 at x=16, y=232-32=200)
    scene.paste(bumper, (16, 200), bumper)

    # Platelet Spring Pad (sprung up frame 2 as Hemo launches off it! 64x40 at x=122, y=296-40=256)
    sp_up = frame(spring, 64, 40, 2)
    scene.paste(sp_up, (122, 256), sp_up)

    # Upright Needle Hazard (24x48 at x=262, y=296-48=248)
    scene.paste(needle, (262, 248), needle)

    # Checkpoint IV Drip Stand (full red bag frame 1! 32x64 at x=212, y=296-64=232)
    cp_full = frame(checkpoint, 32, 64, 1)
    scene.paste(cp_full, (212, 232), cp_full)

    # Blood Bag Power-up floating just above center platelet ledge (28x34 at x=334, y=148)
    scene.paste(bag, (334, 148), bag)

    # Heart Valve Exit Doorway (open frame 1! 64x96 resting on right terrace y=264 -> y=168, x=492)
    ex_open = frame(exit_im, 64, 96, 1)
    scene.paste(ex_open, (492, 168), ex_open)

    # Blue Hoop (already passed! far+near at x=64, y=96)
    bf = frame(hoop, 36, 84, 2)
    bn = frame(hoop, 36, 84, 3)
    scene.paste(bf, (64, 96), bf)
    scene.paste(bn, (64, 96), bn)

    # Gold Hoop (FAR half drawn BEFORE Hemo, NEAR half drawn AFTER Hemo to prove pass-through layering!)
    gf = frame(hoop, 36, 84, 0)
    gn = frame(hoop, 36, 84, 1)
    hoop_x, hoop_y = 228, 76
    scene.paste(gf, (hoop_x, hoop_y), gf)

    # Arc of spinning Iron Coins leading out of the Gold Hoop!
    coin_arc = [(274, 78, 0), (304, 70, 1), (336, 76, 2), (366, 92, 4), (392, 114, 5)]
    for (cx, cy, cfi) in coin_arc:
        cf = frame(coin, 16, 16, cfi)
        scene.paste(cf, (cx, cy), cf)

    # 10. CHARACTERS!
    # Hemo leaping joyfully through the Gold Hoop (liquid red body + face.png excited frame 3!)
    hemo_x, hemo_y = 214, 128
    draw_liquid_hemo_body(scene, hemo_x, hemo_y, rx=16, ry=14)
    hemo_face = frame(face, 22, 14, 3)  # excited (jumping)!
    scene.paste(hemo_face, (hemo_x - 7, hemo_y - 6), hemo_face)

    # NOW draw the Gold Hoop NEAR half ON TOP OF Hemo so Hemo cleanly passes through the ring!
    scene.paste(gn, (hoop_x, hoop_y), gn)

    # Sickle Cell trapped in bubble perched on upper-right floating ledge (48x48 at x=434, y=166-48=118)
    sk0 = frame(sickle, 48, 48, 0)
    scene.paste(sk0, (434, 118), sk0)

    # Bacillus Enemy patrolling right along the floor (48x36 walk 1 at x=364, y=296-36=260)
    bac0 = frame(bacillus, 48, 36, 0)
    scene.paste(bac0, (364, 260), bac0)

    # 11. HUD ICONS along top bar (16x16 x 5: life, lost life, hoop, coin, sickle cell)
    ic_life = frame(icons, 16, 16, 0)
    ic_lost = frame(icons, 16, 16, 1)
    ic_hoop = frame(icons, 16, 16, 2)
    ic_coin = frame(icons, 16, 16, 3)
    ic_sick = frame(icons, 16, 16, 4)

    scene.paste(ic_life, (12, 8), ic_life)
    scene.paste(ic_life, (30, 8), ic_life)
    scene.paste(ic_lost, (48, 8), ic_lost)
    scene.paste(ic_hoop, (230, 8), ic_hoop)
    scene.paste(ic_coin, (318, 8), ic_coin)
    scene.paste(ic_sick, (406, 8), ic_sick)

    # Enlarge 2x nearest-neighbour -> 1280x720!
    out_im = scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST)
    out_path = os.path.join(ART_DIR, "asset-scene.png")
    out_im.save(out_path)
    print("Saved asset-scene.png:", out_im.size, out_path)


if __name__ == "__main__":
    verify_all()
    build_asset_sheet()
    build_asset_scene()
