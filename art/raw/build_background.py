#!/usr/bin/env python3
"""Build all 6 Background sprite sheets (sky, far, near, cells, waterfall, splash)."""

import math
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
    save_preview_4x,
    assert_sprite_valid,
    C_WHITE,
    C_CREAM,
    C_CREAM_AP,
    C_SKY,
    C_PEACH,
    C_ROSE,
    C_CORAL,
    C_RIVER,
    C_BERRY,
    C_LAV_LT,
    C_LAV_MID,
    C_LAV_DK,
    C_LAV_DEEP,
    C_RED_LT,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_RED_DEEP,
    C_BLUSH,
)


def downsample_quantize(im_rgba: Image.Image, target_w: int, target_h: int, allowed: list, alpha_thresh: int = 128) -> Image.Image:
    """Crisp cell-mode downsampling directly onto allowed palette subset with hard 1-bit alpha."""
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
                opx[tx, ty] = rgba(best)
    return out


# ==============================================================================
# 1. SKY (640x360, OPAQUE): Apricot sky with stylized flat cream clouds
# ==============================================================================
def build_sky():
    w, h = 640, 360
    im = Image.new("RGB", (w, h), C_SKY)
    d = ImageDraw.Draw(im)

    # Pure calm sunlit apricot sky matching chosen-direction.png (no abrupt horizontal stripe!)
    # Stylized wispy flat-bottomed horizontal 16-bit cream clouds matching chosen-direction.png!
    def draw_wispy_cloud(x0: int, y0: int, spans: list[tuple[int, int, int]]):
        """Draw crisp flat-layered horizontal 16-bit clouds: each span is (dx, dy, width)."""
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx + 2, y0 + dy + 2, x0 + dx + cw - 2, y0 + dy + 3], fill=C_CREAM_AP)
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx, y0 + dy, x0 + dx + cw - 1, y0 + dy + 2], fill=C_CREAM)

    # Left wispy cloud bank (matches top-left of chosen-direction.png)
    draw_wispy_cloud(6, 46, [
        (18, 0, 26), (10, 3, 44), (0, 6, 74), (16, 9, 48),
    ])
    # Mid-left small floating wisp
    draw_wispy_cloud(108, 88, [
        (14, 0, 20), (4, 3, 46), (0, 6, 62), (24, 9, 26),
    ])
    # Upper-center long sunlit cloud (matches top-center of chosen-direction.png)
    draw_wispy_cloud(168, 28, [
        (28, 0, 32), (14, 3, 62), (0, 6, 96), (20, 9, 66), (48, 12, 28),
    ])
    # Center-right delicate streak
    draw_wispy_cloud(364, 68, [
        (16, 0, 28), (6, 3, 52), (0, 6, 70), (20, 9, 32),
    ])
    # Far-right wispy cloud (matches upper-right of chosen-direction.png)
    draw_wispy_cloud(502, 42, [
        (22, 0, 26), (8, 3, 58), (0, 6, 86), (14, 9, 52),
    ])
    # Lower subtle horizon wisps peeking behind arches
    draw_wispy_cloud(278, 126, [
        (12, 0, 24), (0, 3, 54), (16, 6, 26),
    ])
    draw_wispy_cloud(444, 118, [
        (10, 0, 22), (0, 3, 48), (18, 6, 22),
    ])

    out = os.path.join(ASSETS_DIR, "sky.png")
    im.save(out)
    # Save 1x preview copy in raw
    im.save(os.path.join(RAW_DIR, "inspect_sky.png"))
    assert_sprite_valid(out, 640, 360, opaque=True)


# ==============================================================================
# 2. FAR (1280x200, transparent above, seamless left-to-right):
#    Distant mesas and the winding blood river
# ==============================================================================
def build_far():
    raw = Image.open(os.path.join(RAW_DIR, "far_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="green", erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    # Crop vertically from mesa horizon to bottom (preserve full horizontal span 0..1344!)
    crop = cut.crop((0, bb[1], raw.width, raw.height))

    # Strictly pale, low-contrast dusty-rose/coral/peach far palette!
    far_allowed = [C_CREAM_AP, C_SKY, C_PEACH, C_ROSE, C_CORAL, C_RIVER, C_LAV_LT, C_LAV_MID]
    half_h = 192
    half_a = downsample_quantize(crop, 640, half_h, far_allowed, alpha_thresh=125)
    half_a = remove_orphans(half_a)

    # Ensure bottom row is solid opaque across all 640 columns (no accidental gaps at bottom edge!)
    apx = half_a.load()
    for x in range(640):
        # Fill any transparent pixel below the highest opaque pixel in this column
        top_y = None
        for y in range(half_h):
            if apx[x, y][3] > 0:
                top_y = y
                break
        if top_y is not None:
            last_col = apx[x, top_y]
            for y in range(top_y, half_h):
                if apx[x, y][3] == 0:
                    apx[x, y] = last_col
                else:
                    last_col = apx[x, y]

    # Build Half B by horizontally mirroring Half A so BOTH boundaries (x=639|640 and x=1279|0) match 100% seamlessly!
    half_b = half_a.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    # Gently vary the center valley of Half B by softening the mirrored river into a calm dusty-coral canyon floor (no striping!)
    bpx = half_b.load()
    for y in range(half_h):
        for x in range(155, 485):
            p = bpx[x, y]
            if p[3] == 0:
                continue
            if p[:3] == C_RIVER:
                bpx[x, y] = rgba(C_CORAL)

    # Assemble 1280x200 sitting flush on the bottom edge (y=8..199)!
    full = Image.new("RGBA", (1280, 200), TRANS)
    full.paste(half_a, (0, 200 - half_h))
    full.paste(half_b, (640, 200 - half_h))

    out = os.path.join(ASSETS_DIR, "far.png")
    full.save(out)

    # Save visual check + wrap-around seam check ([right 160px | left 160px] on apricot sky!)
    vis = Image.new("RGB", (1280, 200), C_SKY)
    vis.paste(full, (0, 0), full)
    vis.save(os.path.join(RAW_DIR, "inspect_far.png"))

    seam = Image.new("RGB", (320, 200), C_SKY)
    seam.paste(full.crop((1280 - 160, 0, 1280, 200)), (0, 0), full.crop((1280 - 160, 0, 1280, 200)))
    seam.paste(full.crop((0, 0, 160, 200)), (160, 0), full.crop((0, 0, 160, 200)))
    seam.resize((640, 400), Image.Resampling.NEAREST).save(os.path.join(RAW_DIR, "inspect_far_seam.png"))
    assert_sprite_valid(out, 1280, 200)


# ==============================================================================
# 3. NEAR (1280x280, transparent sky & arch windows, seamless left-to-right):
#    Pale lavender bone arches
# ==============================================================================
def build_near():
    raw = Image.open(os.path.join(RAW_DIR, "near_raw.jpg"))
    cut = flood_remove_bg(raw, tol=80, key_mode="green", erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    crop = cut.crop((0, bb[1], raw.width, raw.height))

    # Strictly soft pastel lavender bone ramp (paler and lower contrast than foreground honey bone!)
    near_allowed = [C_CREAM_AP, C_SKY, C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP, C_ROSE]
    half_h = 264
    half_a = downsample_quantize(crop, 640, half_h, near_allowed, alpha_thresh=135)
    half_a = remove_orphans(half_a)

    # Mirror for Half B -> guaranteed 100% seamless join at BOTH x=639|640 AND x=1279|0!
    half_b_src = half_a.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Apply a smooth cosine vertical scale dip in the middle of Half B (0 at edges x=0 and x=639, ~14% lower at x=320)
    # so the two halves have visibly different arch heights while matching pixel-for-pixel at both seams!
    half_b = Image.new("RGBA", (640, half_h), TRANS)
    spx = half_b_src.load()
    bpx = half_b.load()
    for x in range(640):
        # Smooth bell weight: 0 at x=0 and x=639, 1 at x=320
        w_bell = 0.5 * (1.0 - math.cos(2.0 * math.pi * x / 639.0))
        scale_y = 1.0 - 0.14 * w_bell  # compresses height slightly from bottom up
        for y in range(half_h):
            # Map destination y (anchored at bottom half_h-1) back to source y
            dist_from_bot = (half_h - 1) - y
            src_y = int(round((half_h - 1) - dist_from_bot / scale_y))
            if 0 <= src_y < half_h:
                bpx[x, y] = spx[x, src_y]

    full = Image.new("RGBA", (1280, 280), TRANS)
    full.paste(half_a, (0, 280 - half_h))
    full.paste(half_b, (640, 280 - half_h))

    out = os.path.join(ASSETS_DIR, "near.png")
    full.save(out)

    vis = Image.new("RGB", (1280, 280), C_SKY)
    vis.paste(full, (0, 0), full)
    vis.save(os.path.join(RAW_DIR, "inspect_near.png"))

    seam = Image.new("RGB", (320, 280), C_SKY)
    seam.paste(full.crop((1280 - 160, 0, 1280, 280)), (0, 0), full.crop((1280 - 160, 0, 1280, 280)))
    seam.paste(full.crop((0, 0, 160, 280)), (160, 0), full.crop((0, 0, 160, 280)))
    seam.resize((640, 560), Image.Resampling.NEAREST).save(os.path.join(RAW_DIR, "inspect_near_seam.png"))
    assert_sprite_valid(out, 1280, 280)


# ==============================================================================
# 4. CELLS (64x48, 3 frames -> 192x48): Drifting red blood cells: large, medium, small
# ==============================================================================
def build_cells():
    raw = Image.open(os.path.join(RAW_DIR, "cells_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="green", erode_halo=2, remove_interior_key=True)
    w, h = cut.size
    cpx = cut.load()

    # Automatically find the 3 cells horizontally
    cols = [any(cpx[x, y][3] > 0 for y in range(h)) for x in range(w)]
    runs = []
    in_r = False
    s = 0
    for x, v in enumerate(cols):
        if v and not in_r:
            in_r = True; s = x
        elif not v and in_r:
            in_r = False; runs.append((s, x))
    if in_r:
        runs.append((s, w))
    cells = []
    for a, b in runs:
        if cells and a - cells[-1][1] < 25:
            cells[-1] = (cells[-1][0], b)
        elif b - a > 30:
            cells.append((a, b))
    assert len(cells) == 3, f"Expected 3 blood cells, found {cells}"

    # Soft low-contrast coral-rose background palette (NO dark outlines!)
    cell_allowed = [C_BLUSH, C_ROSE, C_CORAL, C_RIVER, C_BERRY]
    targets = [(56, 38), (38, 28), (24, 18)]

    sheet = Image.new("RGBA", (64 * 3, 48), TRANS)
    for i, ((x0, x1), (tw, th)) in enumerate(zip(cells, targets)):
        sub = cut.crop((x0, 0, x1, h))
        bb = sub.getbbox()
        sub = sub.crop(bb)
        sw, sh = sub.size
        sc = min(tw / sw, th / sh)
        nw = max(10, int(round(sw * sc)))
        nh = max(8, int(round(sh * sc)))
        spr = downsample_quantize(sub, nw, nh, cell_allowed, alpha_thresh=125)
        spr = remove_orphans(spr)

        fr = Image.new("RGBA", (64, 48), TRANS)
        ox = (64 - nw) // 2
        oy = (48 - nh) // 2
        fr.paste(spr, (ox, oy), spr)
        sheet.paste(fr, (i * 64, 0))

    out = os.path.join(ASSETS_DIR, "cells.png")
    sheet.save(out)
    save_preview_4x(sheet, "cells", bg_color=C_SKY, frame_w=64, scale=3)
    assert_sprite_valid(out, 192, 48)


# ==============================================================================
# 5. WATERFALL (48x96, 4 frames -> 192x96):
#    Falling blood. Repeats top to bottom, and loops seamlessly!
# ==============================================================================
def build_waterfall():
    w, h = 48, 96
    sheet = Image.new("RGBA", (w * 4, h), TRANS)

    # Periodic vertical flow streams (each stream wraps seamlessly modulo h=96!)
    # (x_center, half_width, y_phase, length_amp, color_tier, speed_mult)
    # speed_mult is integer multiple of 24px per frame so frame 0->1->2->3->0 loops with ZERO jump!
    for fi in range(4):
        fr = Image.new("RGBA", (w, h), TRANS)
        px = fr.load()
        shift1 = fi * 24  # 96 / 4 = 24px per frame!
        shift2 = fi * 48  # faster surface sheen streaks (2x speed, still exact mod 96!)

        for y in range(h):
            # Subtle organic wavy outer edges (periodic in y mod 96 AND scrolling smoothly by shift1!)
            y1 = (y - shift1) % h
            y2 = (y - shift2) % h
            ang1 = 2.0 * math.pi * y1 / h
            ang2 = 2.0 * math.pi * y2 / h

            left_edge = int(round(4.0 + 1.2 * math.sin(ang1 * 2.0 + 0.5) + 0.6 * math.cos(ang1 * 4.0)))
            right_edge = int(round(43.0 + 1.2 * math.sin(ang1 * 2.0 + 2.2) + 0.6 * math.cos(ang1 * 4.0 + 1.0)))

            for x in range(left_edge, right_edge + 1):
                # Normalized lateral position in [-1..+1] across the blood stream
                nx = (x - 23.5) / 20.0

                # Base vertical column folds (matching ref_waterfall.png: deep ruby outer folds, bright red center!)
                fold = (
                    0.55 * math.sin(x * 0.42 + 0.8 * math.sin(ang1))
                    + 0.45 * math.sin(x * 0.85 - 0.5 * math.cos(ang1 * 2.0))
                )
                # Periodic vertical surging current streaks
                surge = math.sin(ang1 * 2.0 + x * 0.35) + 0.6 * math.cos(ang1 * 3.0 - x * 0.55)
                fast_foam = math.sin(ang2 * 1.0 + x * 0.48) * math.cos(ang1 * 2.0 + x * 0.25)

                # Outer shaded edge margins (soft low-contrast edge matching ref_waterfall.png!)
                if x <= left_edge + 1 or x >= right_edge - 1:
                    col = C_RED_DK
                elif x >= right_edge - 4:
                    col = C_RED_DK if fold < 0.25 else C_RED_MID
                elif x <= left_edge + 3:
                    col = C_RED_DK if fold < -0.2 else C_RED_MID
                else:
                    # Interior lush flowing blood columns with lively sunlit coral & blush foam ribbons!
                    val = fold * 0.52 + surge * 0.42 - 0.28 * (nx * nx)
                    # Add dedicated vertical cascading froth streams around x=14..21 and x=28..35 (like ref_waterfall.png!)
                    ribbon_a = math.exp(-((x - (17.5 + 1.8 * math.sin(ang1))) / 3.8) ** 2) * (0.55 + 0.45 * math.sin(ang1 * 2.0 + 0.4))
                    ribbon_b = math.exp(-((x - (31.0 + 1.6 * math.cos(ang1))) / 3.2) ** 2) * (0.55 + 0.45 * math.cos(ang1 * 2.0 + 1.8))
                    ribbon = max(ribbon_a, ribbon_b)

                    if ribbon > 0.68:
                        col = C_BLUSH if ribbon > 0.84 else C_RED_LT
                    elif val > 0.65 and fast_foam > 0.20 and -0.7 < nx < 0.7:
                        col = C_BLUSH if (val > 0.86 and fast_foam > 0.45) else C_RED_LT
                    elif val > 0.15:
                        col = C_RED
                    elif val > -0.35:
                        col = C_RED_MID
                    else:
                        col = C_RED_DK

                # Crisp vertical sparkling droplets riding down the bright ribbons (like ref_waterfall.png!)
                if col == C_BLUSH and ((y2 + x * 5) % 16) in (0, 1, 2):
                    col = C_WHITE

                px[x, y] = rgba(col)

        sheet.paste(fr, (fi * w, 0))

    out = os.path.join(ASSETS_DIR, "waterfall.png")
    sheet.save(out)
    save_preview_4x(sheet, "waterfall", bg_color=C_SKY, frame_w=w, scale=2)

    # Vertical seam check: stack Frame 0 twice vertically (192px tall) to verify ZERO horizontal seam!
    stacked = Image.new("RGBA", (w * 2, h * 2), TRANS)
    f0 = sheet.crop((0, 0, w, h))
    f1 = sheet.crop((w, 0, w * 2, h))
    stacked.paste(f0, (0, 0)); stacked.paste(f0, (0, h))
    stacked.paste(f1, (w, 0)); stacked.paste(f1, (w, h))
    save_preview_4x(stacked, "waterfall_tiled", bg_color=C_SKY, frame_w=w, scale=2)
    assert_sprite_valid(out, 192, 96)


# ==============================================================================
# 6. SPLASH (64x24, 4 frames -> 256x24): Foam at the foot of the waterfall
# ==============================================================================
def build_splash():
    w, h = 64, 24
    sheet = Image.new("RGBA", (w * 4, h), TRANS)

    # 4 looping frames of billowing bubbly white/blush/rose foam domes anchored flush at bottom edge y=23!
    base_puffs = [
        # (cx_base, cy_base, rx_base, ry_base, phase_rad)
        (10.0, 20.5, 6.2, 5.2, 0.0),
        (17.5, 16.5, 7.6, 7.2, 1.57),
        (26.5, 14.5, 8.2, 8.2, 3.14),
        (36.5, 15.0, 8.0, 7.8, 4.71),
        (45.5, 17.0, 7.2, 6.8, 0.8),
        (53.5, 20.5, 6.0, 5.0, 2.3),
        # Lower grounding froth row flush with y=23
        (14.5, 22.0, 7.5, 3.8, 2.1),
        (31.5, 21.8, 12.5, 4.2, 0.4),
        (48.5, 22.0, 7.5, 3.8, 3.9),
    ]

    # Flying spray droplets cycling cleanly around 4 frames
    droplets = [
        [(6, 12), (22, 5), (42, 6), (58, 13)],
        [(4, 9),  (20, 3), (45, 4), (60, 10)],
        [(5, 11), (26, 6), (39, 3), (59, 12)],
        [(8, 14), (19, 7), (47, 7), (56, 14)],
    ]

    for fi in range(4):
        fr = Image.new("RGBA", (w, h), TRANS)
        px = fr.load()
        t = fi * (2.0 * math.pi / 4.0)

        puffs = []
        for (cx, cy, rx, ry, ph) in base_puffs:
            dy = -2.0 * math.sin(t + ph)
            dr = 1.4 * math.cos(t + ph)
            dx = 1.2 * math.sin(t + ph * 1.3)
            puffs.append((cx + dx, cy + dy, max(3.5, rx + dr), max(3.0, ry + dr * 0.85)))

        # Rasterize individual overlapping bubble spheres (back-to-front by cy so upper domes layer cleanly!)
        # Sort by cy ascending (higher domes behind, front lower domes in front for authentic 16-bit cloud depth!)
        puffs_sorted = sorted(puffs, key=lambda p: p[1])
        for (cx, cy, rx, ry) in puffs_sorted:
            for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
                for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
                    dx = (x - cx) / rx
                    dy = (y - cy) / ry
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        if y >= 22:
                            col = C_ROSE
                        elif dy < -0.05 and (dx + dy) < 0.35:
                            col = C_WHITE
                        elif dy < 0.45:
                            col = C_BLUSH
                        else:
                            col = C_ROSE
                        px[x, y] = rgba(col)

        # Crisp bubbly flying white/blush spray droplets
        for di, (dx, dy) in enumerate(droplets[fi]):
            if 1 <= dx < w - 1 and 1 <= dy < h - 1:
                px[dx, dy] = rgba(C_WHITE)
                if di in (1, 2):
                    px[dx + 1, dy] = rgba(C_WHITE)
                    px[dx, dy + 1] = rgba(C_BLUSH)

        sheet.paste(fr, (fi * w, 0))

    out = os.path.join(ASSETS_DIR, "splash.png")
    sheet.save(out)
    save_preview_4x(sheet, "splash", bg_color=C_SKY, frame_w=w, scale=3)
    assert_sprite_valid(out, 256, 24)


if __name__ == "__main__":
    build_sky()
    build_far()
    build_near()
    build_cells()
    build_waterfall()
    build_splash()
    print("All 6 background sprite sheets built successfully!")
