#!/usr/bin/env python3
"""Build all 7 assets for the CAPILLARIES ('Glowing glass tunnels') theme in web/assets/capillaries/."""

import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from part_b_util import (
    ASSETS_DIR,
    RAW_B_DIR,
    TRANS,
    rgba,
    save_inspect_4x,
    verify_asset,
    C_OUTLINE,
    C_PLUM,
    C_WHITE,
    C_CREAM,
    C_GOLD_LT,
    C_GOLD,
    C_GOLD_MID,
    C_GOLD_DK,
    C_MINT_LT,
    C_MINT,
    C_TEAL,
    C_TEAL_DK,
    C_CAP_SKY_TOP,
    C_CAP_SKY_MID,
    C_CAP_SKY_BOT,
    C_CAP_GARDEN_LT,
    C_CAP_GARDEN_MID,
    C_CAP_GARDEN_DK,
    C_CAP_TISSUE_LT,
    C_CAP_TISSUE_MID,
    C_CAP_TISSUE_DK,
    C_CAP_GLASS_HI,
    C_CAP_GLASS_LT,
    C_CAP_GLASS_MID,
    C_CAP_GLASS_DEEP,
    C_CAP_GLASS_SH,
    C_CAP_GLASS_UND,
)
from build_theme_lungs import col_top_y

THEME_DIR = os.path.join(ASSETS_DIR, "capillaries")
os.makedirs(THEME_DIR, exist_ok=True)


# ==============================================================================
# 1. CAPILLARIES SKY (640x360, opaque): Sunlit warm honey-cream conservatory glow with soft sunbeams
# ==============================================================================
def build_capillaries_sky():
    w, h = 640, 360
    # Calm unified pale sunlit honey-cream sky (zero abrupt horizontal cut!) + soft slanting glasshouse sunbeams!
    im = Image.new("RGB", (w, h), C_CAP_SKY_TOP)
    px = im.load()

    for y in range(h):
        for x in range(w):
            # Gentle sunlit diagonal conservatory light rays slanting smoothly down-right!
            beam = (x - y * 0.58)
            in_beam = (
                (30 <= beam <= 96)
                or (200 <= beam <= 284)
                or (410 <= beam <= 476)
                or (555 <= beam <= 608)
            )
            # Soft warm honey horizon mist tucked low behind far.png (y >= 220)
            if y >= 224:
                base = C_CAP_SKY_MID
            else:
                base = C_CAP_SKY_TOP
            if in_beam:
                col = C_CAP_GLASS_HI if base == C_CAP_SKY_TOP else C_CAP_SKY_TOP
            else:
                col = base
            px[x, y] = col

    d = ImageDraw.Draw(im)
    # Soft stepped horizon mist wisps & calm upper sunlit golden clouds
    for (wx, wy, ww) in [(0, 220, 140), (195, 221, 165), (415, 220, 225), (80, 217, 90), (310, 218, 120)]:
        d.rectangle([wx, wy, wx + ww, wy + 3], fill=C_CAP_SKY_MID)

    def draw_honey_cloud(x0: int, y0: int, spans: list[tuple[int, int, int]]):
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx + 2, y0 + dy + 2, x0 + dx + cw - 2, y0 + dy + 3], fill=C_CAP_SKY_MID)
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx, y0 + dy, x0 + dx + cw - 1, y0 + dy + 2], fill=C_CAP_GLASS_HI)

    draw_honey_cloud(28, 34, [(18, 0, 28), (6, 3, 54), (0, 6, 78), (18, 9, 44)])
    draw_honey_cloud(264, 24, [(24, 0, 34), (10, 3, 68), (0, 6, 98), (22, 9, 60)])
    draw_honey_cloud(486, 42, [(16, 0, 26), (4, 3, 52), (0, 6, 76), (14, 9, 44)])
    draw_honey_cloud(146, 82, [(12, 0, 24), (0, 3, 56), (16, 6, 28)])
    draw_honey_cloud(394, 74, [(14, 0, 26), (0, 3, 60), (18, 6, 30)])

    # Tiny drifting warm sunlit motes
    for (mx, my, r) in [(94, 58, 2), (240, 62, 1), (344, 42, 2), (452, 66, 1), (568, 86, 2)]:
        d.rectangle([mx - r, my, mx + r, my], fill=C_CAP_GLASS_HI)
        d.rectangle([mx, my - r, mx, my + r], fill=C_CAP_GLASS_HI)

    out = os.path.join(THEME_DIR, "sky.png")
    im.save(out)
    im.save(os.path.join(RAW_B_DIR, "inspect_capillaries_sky.png"))
    verify_asset(out, 640, 360, opaque=True)


# ==============================================================================
# 2. CAPILLARIES FAR (1280x200, non-mirrored seamless):
#    Warm sunlit botanical tissue garden glowing peacefully behind the glass tunnels!
# ==============================================================================
def build_capillaries_far():
    W, H = 1280, 200
    im = Image.new("RGBA", (W, H), TRANS)
    px = im.load()

    def draw_foliage_cluster(cx_base: float, cy_base: float, lobes: list[tuple[float, float, float, float]], pal3):
        """Draw an organic multi-lobed 16-bit garden tree/shrub canopy cluster (NOT a plain single circle!)."""
        c_lt, c_mid, c_dk = pal3
        # Paint darker back lobes first, then sunlit front puffs!
        for (ox, oy, rx, ry) in lobes:
            cx, cy = cx_base + ox, cy_base + oy
            for dy in range(int(-ry) - 1, int(ry) + 2):
                y = int(round(cy + dy))
                if not (0 <= y < H):
                    continue
                for dx in range(int(-rx) - 1, int(rx) + 2):
                    # Subtle leafy scallop on silhouette
                    ang = math.atan2(dy, dx)
                    sc = 1.0 + 0.08 * math.cos(ang * 5.0 + ox)
                    if (dx / (rx * sc)) ** 2 + (dy / (ry * sc)) ** 2 <= 1.0:
                        x = int(round(cx + dx)) % W
                        # Soft sunlit upper-left crown shading
                        if dy < -ry * 0.22 and dx < rx * 0.35:
                            col = c_lt
                        elif dy > ry * 0.32 or dx > rx * 0.55:
                            col = c_dk
                        else:
                            col = c_mid
                        px[x, y] = rgba(col)

    def far_hill_y(x: float) -> float:
        t = x * 2.0 * math.pi / W
        return 82.0 + 20.0 * math.sin(t + 0.5) + 14.0 * math.cos(2 * t - 0.8) + 8.0 * math.sin(3 * t + 1.4)

    def mid_garden_y(x: float) -> float:
        t = x * 2.0 * math.pi / W
        return 126.0 + 16.0 * math.cos(t - 0.7) + 11.0 * math.sin(2 * t + 0.5) + 6.0 * math.cos(3 * t + 1.1)

    # 1. Distant pale warm peach-apricot tissue hills with soft rolling contours
    for x in range(W):
        hy = int(round(far_hill_y(x)))
        for y in range(hy, H):
            dy = y - hy
            if dy <= 5:
                col = C_CAP_SKY_TOP if dy <= 2 else C_CAP_TISSUE_LT
            elif dy <= 30:
                col = C_CAP_TISSUE_LT
            else:
                col = C_CAP_TISSUE_MID
            px[x, y] = rgba(col)

    # 2. Lush organic multi-lobed distant sage-garden canopy groves nestled along the warm tissue ridge!
    groves = [
        (95,  [(-18, 4, 15, 11), (16, 5, 14, 10), (-4, -6, 17, 13), (8, -2, 13, 10), (-10, 0, 12, 9)]),
        (275, [(-24, 5, 18, 12), (20, 4, 17, 11), (-6, -9, 20, 14), (10, -5, 16, 12), (0, 2, 18, 10)]),
        (495, [(-16, 4, 14, 10), (14, 3, 16, 11), (0, -7, 18, 13), (-8, -1, 12, 9)]),
        (715, [(-26, 6, 19, 13), (22, 5, 18, 12), (-8, -10, 21, 15), (12, -6, 17, 13), (2, 2, 20, 11)]),
        (950, [(-18, 4, 15, 10), (15, 5, 14, 10), (-2, -6, 16, 12), (9, -1, 13, 10)]),
        (1145,[(-22, 5, 17, 12), (18, 4, 16, 11), (-5, -8, 19, 14), (10, -3, 15, 11)]),
    ]
    sage_pal = (C_CAP_GARDEN_LT, C_CAP_GARDEN_MID, C_CAP_GARDEN_DK)
    for (gx, lobes) in groves:
        draw_foliage_cluster(gx, far_hill_y(gx) + 2, lobes, sage_pal)

    # 3. Closer rolling sunlit apricot-tissue garden terraces (soft curving meadows + warm winding stream!)
    for x in range(W):
        my = int(round(mid_garden_y(x)))
        for y in range(my, H):
            dy = y - my
            # Winding pale sunlit honey garden stream glowing gently across the terraces
            stream = math.sin(x * 2.0 * math.pi / 640.0 + dy * 0.045)
            if dy <= 4:
                col = C_CAP_SKY_TOP if dy <= 1 else C_CAP_TISSUE_LT
            elif dy <= 24:
                col = C_CAP_SKY_MID if abs(stream) > 0.86 else C_CAP_TISSUE_LT
            elif dy <= 52:
                col = C_CAP_TISSUE_LT if abs(stream) > 0.82 else C_CAP_TISSUE_MID
            else:
                col = C_CAP_TISSUE_MID if dy <= 70 else C_CAP_TISSUE_DK
            px[x, y] = rgba(col)

    # 4. Rich irregular lower sage-garden hedgerows & flowering tissue tufts tucked naturally across the foreground hills!
    hedges = [
        (35,  [(-20, 4, 16, 10), (0, -3, 18, 12), (18, 3, 15, 10)]),
        (185, [(-24, 5, 18, 11), (-4, -5, 20, 13), (18, 0, 17, 11), (32, 6, 14, 9)]),
        (385, [(-18, 3, 15, 10), (4, -4, 18, 12), (22, 4, 15, 10)]),
        (595, [(-22, 4, 17, 11), (0, -5, 21, 13), (20, 2, 16, 10)]),
        (825, [(-28, 5, 19, 12), (-6, -6, 22, 14), (18, -1, 18, 11), (34, 5, 14, 9)]),
        (1035,[(-20, 4, 16, 10), (2, -4, 19, 12), (22, 3, 16, 10)]),
        (1205,[(-18, 3, 16, 10), (6, -3, 17, 11), (22, 4, 14, 9)]),
    ]
    for (hx, lobes) in hedges:
        hy = mid_garden_y(hx) + 5
        draw_foliage_cluster(hx, hy, lobes, sage_pal)
        # Warm glowing sunlit honey-blossom clusters nestled inside the garden hedges!
        for ox, oy in [(-10, -2), (4, -5), (14, 1)]:
            fx, fy = (hx + ox) % W, int(round(hy + oy))
            if 2 <= fy < H - 2:
                px[fx, fy] = rgba(C_CAP_GLASS_HI)
                px[(fx + 1) % W, fy] = rgba(C_CAP_GLASS_HI)
                px[fx, fy + 1] = rgba(C_CAP_GLASS_LT)
                px[(fx + 1) % W, fy + 1] = rgba(C_CAP_GLASS_LT)

    out_path = os.path.join(THEME_DIR, "far.png")
    im.save(out_path)
    verify_asset(out_path, 1280, 200, opaque=False)

    vis = Image.new("RGB", (1280, 200), C_CAP_SKY_TOP)
    vis.paste(im, (0, 0), im)
    vis.save(os.path.join(RAW_B_DIR, "inspect_capillaries_far.png"))
    seam = Image.new("RGB", (320, 200), C_CAP_SKY_TOP)
    seam.paste(im.crop((1120, 0, 1280, 200)), (0, 0), im.crop((1120, 0, 1280, 200)))
    seam.paste(im.crop((0, 0, 160, 200)), (160, 0), im.crop((0, 0, 160, 200)))
    seam.resize((640, 400), Image.Resampling.NEAREST).save(os.path.join(RAW_B_DIR, "inspect_capillaries_far_seam.png"))
    t0, t1 = col_top_y(im, 0), col_top_y(im, 1279)
    print(f"  SEAM capillaries_far: x=1279 y={t1} -> x=0 y={t0} (delta={abs(t0 - t1)}px)")


# ==============================================================================
# 3. CAPILLARIES NEAR (1280x280, non-mirrored seamless):
#    Glowing pale honey-and-amber stained-glass conservatory tunnel arches framing the warm tissue garden!
# ==============================================================================
def build_capillaries_near():
    W, H = 1280, 280
    im = Image.new("RGBA", (W, H), TRANS)
    px = im.load()

    # Keep near.png PALER and SOFTER than foreground bone.png: pale sunlit honey glass & soft amber mullions!
    # Low sculpted stained-glass arched parapet along bottom (y=224..279)
    def sill_y(x: float) -> float:
        t = x * 2.0 * math.pi / W
        return 228.0 + 8.0 * math.sin(t + 0.3) + 5.0 * math.cos(2 * t - 0.6)

    for x in range(W):
        sy = int(round(sill_y(x)))
        for y in range(sy, H):
            dy = y - sy
            # Subtle arched glass bay dividers every 64px (wide peaceful stained-glass bays, NOT dense fence!)
            on_bay = (x % 64) in (0, 1)
            diag_gleam = ((x + y) % 44) in (0, 1, 2, 3, 4)
            if dy <= 4:
                col = C_CAP_GLASS_HI if dy <= 2 else C_CAP_SKY_TOP
            elif on_bay:
                col = C_CAP_GLASS_MID
            elif dy <= 22:
                col = C_CAP_GLASS_HI if diag_gleam else C_CAP_GLASS_LT
            else:
                col = C_CAP_GLASS_LT if diag_gleam else C_CAP_SKY_BOT
            px[x, y] = rgba(col)

    # Three asymmetric glowing pale honey-glass conservatory arches (smooth sunlit directional shading, ZERO center seam!)
    arches = [
        (210,  34, 158, 118, 24),   # Grand tall left conservatory arch
        (615,  76, 134,  98, 21),   # Medium graceful botanical alcove arch
        (1005, 24, 174, 130, 26),   # Tall soaring right stained-glass dome arch
    ]

    for (acx, peak_y, rx_out, rx_in, top_th) in arches:
        spring_y = 148
        ry_out = spring_y - peak_y
        ry_in = ry_out - top_th

        for y in range(max(0, peak_y - 2), H):
            for dx in range(-rx_out - 12, rx_out + 13):
                x = (acx + dx) % W
                in_outer = False
                in_inner = False

                if y <= spring_y:
                    ux_o, uy_o = dx / rx_out, (y - spring_y) / ry_out
                    if ux_o * ux_o + uy_o * uy_o <= 1.0:
                        in_outer = True
                    ux_i, uy_i = dx / rx_in, (y - spring_y) / ry_in
                    if ux_i * ux_i + uy_i * uy_i <= 1.0:
                        in_inner = True
                else:
                    adx = abs(dx)
                    # Sculpted glass capital molding right at spring_y..spring_y+8 and gentle base flare!
                    cap_bump = 4.0 if (spring_y <= y <= spring_y + 7) else 0.0
                    flare = max(0.0, (y - 210) * 0.16)
                    if adx <= rx_out + flare + cap_bump:
                        in_outer = True
                    if adx <= rx_in - flare * 0.45 - cap_bump * 0.6:
                        in_inner = True

                if in_outer and not in_inner:
                    # Smooth continuous sunlit shading (sun from upper-left (-0.65, -0.76)!) — ZERO abrupt center flip!
                    gleam = ((x + y) % 34) in (0, 1, 2, 3)
                    if y <= spring_y:
                        ang = math.atan2((y - spring_y) / ry_out, dx / rx_out)
                        r_out = math.hypot(dx / rx_out, (y - spring_y) / ry_out)
                        r_in = math.hypot(dx / rx_in, (y - spring_y) / ry_in)
                        # Unit outward normal on the arch
                        nx_v, ny_v = math.cos(ang), math.sin(ang)
                        sun = -0.55 * nx_v - 0.83 * ny_v  # smooth continuous +1 at upper-left, 0 at right!
                        on_rib = abs(math.sin(ang * 8.0)) > 0.965
                        on_outer_rim = r_out > 0.94
                        on_inner_rim = r_in < 1.06
                        pane_idx = int((ang + math.pi) * 8.0 / math.pi)

                        if on_outer_rim:
                            col = C_CAP_GLASS_HI if sun > 0.15 else C_CAP_GLASS_MID
                        elif on_inner_rim:
                            col = C_CAP_GLASS_MID if sun < 0.2 else C_CAP_GLASS_LT
                        elif on_rib:
                            col = C_CAP_GLASS_MID
                        elif gleam:
                            col = C_CAP_GLASS_HI
                        elif pane_idx % 2 == 0:
                            col = C_CAP_SKY_TOP if sun > 0.25 else C_CAP_GLASS_LT
                        else:
                            col = C_CAP_GLASS_LT if sun > -0.15 else C_CAP_SKY_BOT
                    else:
                        adx = abs(dx)
                        is_cap = (spring_y <= y <= spring_y + 7)
                        on_rib = ((y - spring_y) % 28) in (0, 1)
                        # Column left-vs-right sunlit bevel (left face of each column is lit, right face softly shaded!)
                        is_left_face = (dx < 0 and adx > (rx_out + rx_in) * 0.5) or (dx > 0 and adx < (rx_out + rx_in) * 0.5)
                        if is_cap:
                            col = C_CAP_GLASS_HI if y <= spring_y + 2 else (C_CAP_GLASS_LT if y <= spring_y + 5 else C_CAP_GLASS_MID)
                        elif on_rib:
                            col = C_CAP_GLASS_MID
                        elif gleam:
                            col = C_CAP_GLASS_HI
                        elif is_left_face:
                            col = C_CAP_SKY_TOP if ((y // 28) % 2 == 0) else C_CAP_GLASS_LT
                        else:
                            col = C_CAP_GLASS_LT if ((y // 28) % 2 == 0) else C_CAP_SKY_BOT
                    px[x, y] = rgba(col)

    # Delicate pale sage climbing conservatory vine fronds hugging the glass columns
    vine_anchors = [(210 - 138, 228), (615 + 114, 224), (1005 - 152, 230)]
    for (vx0, vy0) in vine_anchors:
        for i in range(48):
            t = i / 47.0
            vx = int(round(vx0 + 11.0 * math.sin(t * 7.5))) % W
            vy = int(round(vy0 - t * 66.0))
            if 0 <= vy < H:
                for ox in (-1, 0, 1):
                    px[(vx + ox) % W, vy] = rgba(C_CAP_GARDEN_DK if ox == 1 else C_CAP_GARDEN_MID)
                if i % 9 == 4:
                    side = 1 if (i // 9) % 2 == 0 else -1
                    for ly in range(-3, 4):
                        for lx in range(0, 8):
                            if ((lx - 3.5) / 3.8) ** 2 + (ly / 2.8) ** 2 <= 1.0:
                                px[(vx + side * (lx + 1)) % W, max(0, min(H - 1, vy + ly))] = rgba(
                                    C_CAP_GARDEN_LT if ly < 0 else C_CAP_GARDEN_MID
                                )

    out_path = os.path.join(THEME_DIR, "near.png")
    im.save(out_path)
    verify_asset(out_path, 1280, 280, opaque=False)

    vis = Image.new("RGB", (1280, 280), C_CAP_SKY_TOP)
    vis.paste(im, (0, 0), im)
    vis.save(os.path.join(RAW_B_DIR, "inspect_capillaries_near.png"))
    seam = Image.new("RGB", (320, 280), C_CAP_SKY_TOP)
    seam.paste(im.crop((1120, 0, 1280, 280)), (0, 0), im.crop((1120, 0, 1280, 280)))
    seam.paste(im.crop((0, 0, 160, 280)), (160, 0), im.crop((0, 0, 160, 280)))
    seam.resize((640, 560), Image.Resampling.NEAREST).save(os.path.join(RAW_B_DIR, "inspect_capillaries_near_seam.png"))
    t0, t1 = col_top_y(im, 0), col_top_y(im, 1279)
    print(f"  SEAM capillaries_near: x=1279 y={t1} -> x=0 y={t0} (delta={abs(t0 - t1)}px)")


# ==============================================================================
# 4. CAPILLARIES BONE (256x256, opaque, mathematically 100% seamless BOTH X & Y!):
#    Glowing translucent honey-and-amber stained-glass endothelial cell mosaic!
# ==============================================================================
def build_capillaries_bone():
    S = 256
    # Deterministic organic jittered grid of 6x6 stained-glass honey panes on the 256x256 torus!
    # Because distances wrap modulo 256 in BOTH X and Y, tiling is 100% mathematically seamless!
    seeds = []
    gx, gy = 6, 6
    cell = S / gx
    for r in range(gy):
        for c in range(gx):
            # Deterministic organic jitter (never grid-rigid, never collapsing!)
            h1 = math.sin((c * 12.9898 + r * 78.233) * 43.758)
            h2 = math.cos((c * 39.346 + r * 11.135) * 29.317)
            # Slight honeycomb brick row stagger + organic jitter
            sx = ((c + (0.45 if r % 2 == 1 else 0.0) + 0.5 + 0.24 * h1) * cell) % S
            sy = ((r + 0.5 + 0.24 * h2) * cell) % S
            # Pane tone class: 0=bright honey, 1=warm amber, 2=deep honey-amber
            tone = (c * 3 + r * 5 + (1 if h1 > 0.2 else 0)) % 3
            seeds.append((sx, sy, tone))

    im = Image.new("RGB", (S, S))
    px = im.load()

    for y in range(S):
        for x in range(S):
            # Find closest and second-closest toroidal Voronoi cell (F1, F2)
            d1 = 1e9
            d2 = 1e9
            best_i = 0
            best_dx = 0.0
            best_dy = 0.0
            for idx, (sx, sy, _) in enumerate(seeds):
                dx = x - sx
                if dx > S * 0.5: dx -= S
                elif dx < -S * 0.5: dx += S
                dy = y - sy
                if dy > S * 0.5: dy -= S
                elif dy < -S * 0.5: dy += S
                d = math.hypot(dx, dy)
                if d < d1:
                    d2 = d1
                    d1 = d
                    best_i = idx
                    best_dx = dx
                    best_dy = dy
                elif d < d2:
                    d2 = d

            # Edge distance (distance to stained-glass lead seam between panes!)
            edge_gap = d2 - d1
            tone = seeds[best_i][2]

            # 1. Warm caramel-amber stained-glass lead seam (2px crisp rounded bevel seam!)
            if edge_gap < 2.2:
                col = C_CAP_GLASS_SH
            # 2. Inner beveled rim right beside lead seam (sunlit upper-left vs rich deep amber lower-right!)
            elif edge_gap < 4.6:
                # Upper-left inner edge catches bright honey glow; lower-right inner edge casts deep amber bevel!
                if best_dx + best_dy < -2.0:
                    col = C_CAP_GLASS_HI if tone == 0 else C_CAP_GLASS_LT
                elif best_dx + best_dy > 4.0:
                    col = C_CAP_GLASS_DEEP
                else:
                    col = C_CAP_GLASS_MID if tone != 2 else C_CAP_GLASS_DEEP
            else:
                # 3. Luminous translucent stained-glass pane interior!
                # Crisp 45-degree diagonal glass reflection band inside each pane!
                diag = (best_dx + best_dy)
                is_spec_main = (-11.0 <= diag <= -6.0) and (d1 < 18.0)
                is_spec_thin = (-2.0 <= diag <= 0.5) and (d1 < 14.0)
                if is_spec_main:
                    col = C_CAP_GLASS_HI if tone != 2 else C_CAP_GLASS_LT
                elif is_spec_thin and tone == 0:
                    col = C_CAP_GLASS_HI
                else:
                    # Subtle luminous center glow fading slightly toward warm amber rim
                    if tone == 0:
                        col = C_CAP_GLASS_LT if d1 < 14.0 else C_CAP_GLASS_MID
                    elif tone == 1:
                        col = C_CAP_GLASS_LT if d1 < 8.5 else (C_CAP_GLASS_MID if d1 < 17.0 else C_CAP_GLASS_DEEP)
                    else:
                        col = C_CAP_GLASS_MID if d1 < 12.0 else C_CAP_GLASS_DEEP
            px[x, y] = col

    out_path = os.path.join(THEME_DIR, "bone.png")
    im.save(out_path)
    verify_asset(out_path, 256, 256, opaque=True)

    # Save 3x2 tiled verification!
    t3x2 = Image.new("RGB", (768, 512))
    for ty in range(2):
        for tx in range(3):
            t3x2.paste(im, (tx * 256, ty * 256))
    t3x2.save(os.path.join(RAW_B_DIR, "inspect_capillaries_bone_3x2.png"))


# ==============================================================================
# 5. CAPILLARIES TERRAIN OVERLAY (384x32 = 12 frames): Radiant honey-cream beveled glass lip!
# ==============================================================================
def build_capillaries_terrain():
    def make_tile(top=False, top_variant=0, left=False, right=False, bot=False, bot_variant=0):
        im = Image.new("RGBA", (32, 32), TRANS)
        if not (top or left or right or bot):
            return im  # Inside A/B/C strictly transparent!
        px = im.load()

        # Crisp architectural stained-glass beveled rim (subtle organic bevel step 6..7px!)
        if top_variant == 0:
            top_off = [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, -1, -1, -1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
        else:
            top_off = [0, 0, 0, -1, -1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0]
        top_depth = [7 + o for o in top_off]
        left_w = [4] * 32
        right_w = [4] * 32
        bot_off = [0, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0, 1, 1, 2, 1, 1, 0, 0, -1, -1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
        bot_h = [6 + o for o in bot_off]

        # 1. Lit sunlit glass left bevel
        if left:
            for y in range(32):
                px[0, y] = rgba(C_OUTLINE)
                is_mull = (y % 16) == 8
                for x in range(1, left_w[y]):
                    if is_mull:
                        col = C_CAP_GLASS_SH
                    else:
                        col = C_CAP_GLASS_HI if x == 1 else (C_CAP_GLASS_LT if x == 2 else C_CAP_GLASS_MID)
                    px[x, y] = rgba(col)

        # 2. Shaded caramel-amber right glass bevel
        if right:
            for y in range(32):
                px[31, y] = rgba(C_OUTLINE)
                is_mull = (y % 16) == 8
                for dx in range(1, right_w[y]):
                    x = 31 - dx
                    if is_mull:
                        col = C_CAP_GLASS_UND
                    else:
                        col = C_CAP_GLASS_SH if dx == 1 else C_CAP_GLASS_DEEP
                    px[x, y] = rgba(col)

        # 3. Clearly lighter RADIANT HONEY-CREAM GLASS walkable top lip!
        if top:
            for x in range(32):
                d = top_depth[x]
                px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_CAP_GLASS_UND)
                # Subtle stained-glass joint tick at x=15 (variant 0) or x=21 (variant 1)
                is_joint = (x == 15 if top_variant == 0 else x == 21)
                for y in range(1, d):
                    if left and x == 0:
                        continue
                    if right and x == 31:
                        continue
                    if is_joint and y >= 2:
                        col = C_CAP_GLASS_SH if y >= 4 else C_CAP_GLASS_DEEP
                    elif y == 1:
                        col = C_CAP_GLASS_HI
                    elif y == 2:
                        col = C_CAP_GLASS_HI if ((x + y) % 5 != 0) else C_CAP_GLASS_LT
                    elif y <= d - 3:
                        col = C_CAP_GLASS_LT
                    elif y == d - 2:
                        col = C_CAP_GLASS_MID
                    else:
                        col = C_CAP_GLASS_SH if (x % 4 == 0) else C_CAP_GLASS_DEEP
                    if right and x >= 29 and y >= 2:
                        col = C_CAP_GLASS_DEEP if x == 29 else C_CAP_GLASS_SH
                    px[x, y] = rgba(col)
            if left:
                px[1, 1] = rgba(C_CAP_GLASS_UND)
            if right:
                px[30, 1] = rgba(C_OUTLINE)

        # 4. Dark stained-glass lead mahogany underside
        if bot:
            for x in range(32):
                h = bot_h[x]
                if left and x <= 5:
                    h = max(h, 8 - x // 2)
                if right and x >= 26:
                    h = max(h, 8 - (31 - x) // 2)
                y_start = 32 - h
                px[x, 31] = rgba(C_OUTLINE)
                for y in range(y_start, 31):
                    if left and x == 0:
                        px[x, y] = rgba(C_OUTLINE); continue
                    if right and x == 31:
                        px[x, y] = rgba(C_OUTLINE); continue
                    db = 31 - y
                    if db == 1:
                        col = C_OUTLINE if (x + bot_variant) % 7 == 0 else C_CAP_GLASS_UND
                    elif db == 2:
                        col = C_CAP_GLASS_UND
                    elif db == 3:
                        col = C_CAP_GLASS_SH
                    elif db <= h - 2:
                        col = C_CAP_GLASS_DEEP
                    else:
                        col = C_CAP_GLASS_MID if (x + y) % 3 != 0 else C_CAP_GLASS_DEEP
                    px[x, y] = rgba(col)
            if left:
                px[1, 30] = rgba(C_OUTLINE)
            if right:
                px[30, 30] = rgba(C_OUTLINE)

        return im

    tiles = [
        make_tile(top=True, top_variant=0, left=True),
        make_tile(top=True, top_variant=0),
        make_tile(top=True, top_variant=1),
        make_tile(top=True, top_variant=1, right=True),
        make_tile(left=True),
        make_tile(),
        make_tile(),
        make_tile(right=True),
        make_tile(),
        make_tile(left=True, bot=True, bot_variant=0),
        make_tile(bot=True, bot_variant=1),
        make_tile(right=True, bot=True, bot_variant=0),
    ]
    sheet = Image.new("RGBA", (384, 32), TRANS)
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 32, 0))
    out = os.path.join(THEME_DIR, "terrain.png")
    sheet.save(out)
    save_inspect_4x(sheet, "capillaries_terrain", scale=3, frame_w=32)
    verify_asset(out, 384, 32)


# ==============================================================================
# 6. CAPILLARIES LEDGE (96x24 = 3 frames): Translucent beveled stained-glass honey shelf!
# ==============================================================================
def build_capillaries_ledge():
    def make_piece(mode: str) -> Image.Image:
        im = Image.new("RGBA", (32, 24), TRANS)
        px = im.load()
        solid = [[False] * 32 for _ in range(24)]
        for x in range(32):
            top_y = 0
            # Sleek architectural beveled glass shelf with subtle curved stained-glass corbel bottom
            bot_y = 18.0 + 1.0 * math.cos(x * 2 * math.pi / 16.0)
            if mode == "left" and x < 10:
                t = (10 - x) / 10.0
                top_y = int(round(3.5 * (t ** 2.4)))
                bot_y = 18.0 - 9.0 * (t ** 1.9)
                if x <= 1:
                    continue
            elif mode == "right" and x > 21:
                t = (x - 21) / 10.0
                top_y = int(round(3.5 * (t ** 2.4)))
                bot_y = 18.0 - 9.0 * (t ** 1.9)
                if x >= 30:
                    continue
            by = min(22, int(round(bot_y)))
            for y in range(max(0, top_y), by + 1):
                solid[y][x] = True

        for y in range(24):
            for x in range(32):
                if not solid[y][x]:
                    continue
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0:
                        if mode == "left":
                            is_edge = True
                        continue
                    if nx >= 32:
                        if mode == "right":
                            is_edge = True
                        continue
                    if ny < 0 or ny >= 24 or not solid[ny][nx]:
                        is_edge = True
                        break
                if is_edge:
                    px[x, y] = rgba(C_CAP_GLASS_UND if y <= 2 else C_OUTLINE)
                    continue

                dy_bot = 0
                while y + dy_bot < 24 and solid[y + dy_bot][x]:
                    dy_bot += 1

                # Crisp sunlit honey-cream top glass deck (y=1..4)
                if y <= 4 and dy_bot > 4:
                    if y == 1:
                        col = C_CAP_GLASS_HI
                    elif y <= 3:
                        col = C_CAP_GLASS_HI if ((x + y) % 7 == 0) else C_CAP_GLASS_LT
                    else:
                        col = C_CAP_GLASS_MID
                    px[x, y] = rgba(col)
                    continue

                if dy_bot <= 2:
                    px[x, y] = rgba(C_CAP_GLASS_UND)
                    continue
                elif dy_bot == 3:
                    px[x, y] = rgba(C_CAP_GLASS_SH)
                    continue

                # Stained-glass honey-amber panes with vertical lead mullions (every 16px -> seamless L+M+R!)
                # and crisp 45° diagonal sunlit glass glints inside each pane!
                if (x % 16) == 0:
                    col = C_CAP_GLASS_SH
                elif (x % 16) == 1:
                    col = C_CAP_GLASS_HI if y <= 11 else C_CAP_GLASS_LT
                else:
                    diag = ((x % 16) + y)
                    if diag in (14, 15) or diag == 19:
                        col = C_CAP_GLASS_HI if y <= 10 else C_CAP_GLASS_LT
                    elif y <= 9:
                        col = C_CAP_GLASS_LT
                    elif y <= 13:
                        col = C_CAP_GLASS_MID
                    else:
                        col = C_CAP_GLASS_DEEP
                px[x, y] = rgba(col)
        return im

    sheet = Image.new("RGBA", (96, 24), TRANS)
    for i, m in enumerate(("left", "mid", "right")):
        sheet.paste(make_piece(m), (i * 32, 0))
    out = os.path.join(THEME_DIR, "ledge.png")
    sheet.save(out)
    save_inspect_4x(sheet, "capillaries_ledge", scale=4, frame_w=32)
    verify_asset(out, 96, 24)


# ==============================================================================
# 7. CAPILLARIES MOSS (96x24 = 3 frames): Warm tissue-garden sage sprouts & glowing amber dew-buds!
# ==============================================================================
def build_capillaries_moss():
    def render_garden_tuft(leaves, buds):
        # leaves: list of (bx, h, sweep, r0) ; buds: list of (cx, cy, rx, ry) glowing honey-amber dew berries!
        fr = Image.new("RGBA", (32, 24), TRANS)
        px = fr.load()
        cell = {}
        # 1. Draw lush warm sage-mint garden leaves
        for (bx, h_max, sweep, r0) in leaves:
            lmask = {}
            steps = 44
            for i in range(steps + 1):
                t = i / steps
                cx = bx + sweep * (t ** 1.25)
                cy = 22.0 - h_max * math.sin(t * math.pi * 0.68)
                rad = r0 * math.sin(max(0.08, t) * math.pi * 0.85) + 0.7 * (1.0 - t)
                for y in range(2, 23):
                    for x in range(2, 30):
                        if math.hypot(x - cx, y - cy) <= rad:
                            if t < 0.25:
                                col = C_TEAL_DK
                            elif t < 0.58:
                                col = C_CAP_GARDEN_DK if (y - cy) > 0 else C_CAP_GARDEN_MID
                            else:
                                col = C_CAP_GARDEN_LT if (y - cy) < 0 else C_CAP_GARDEN_MID
                            lmask[(x, y)] = col
            for (x, y) in list(lmask.keys()):
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < 32 and 0 <= ny < 24 and (nx, ny) not in lmask and (nx, ny) not in cell:
                        cell[(nx, ny)] = C_OUTLINE
            cell.update(lmask)

        # 2. Draw glowing sunlit honey-amber glassberry/dew buds nestled in the leaves!
        for (bcx, bcy, brx, bry) in buds:
            bmask = {}
            for y in range(2, 23):
                for x in range(2, 30):
                    if ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 <= 1.0:
                        if (x - bcx) <= -0.3 and (y - bcy) <= -0.3:
                            col = C_CAP_GLASS_HI
                        elif (y - bcy) < bry * 0.25:
                            col = C_CAP_GLASS_LT
                        else:
                            col = C_CAP_GLASS_MID
                        bmask[(x, y)] = col
            for (x, y) in list(bmask.keys()):
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < 32 and 0 <= ny < 24 and (nx, ny) not in bmask:
                        cell[(nx, ny)] = C_OUTLINE
            cell.update(bmask)

        # Crisp outer dark plum outline + flat grounded base at y=23
        body_keys = {k for k, v in cell.items() if v != C_OUTLINE}
        for (x, y) in body_keys:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if 0 <= nx < 32 and 0 <= ny < 24 and (nx, ny) not in body_keys:
                    cell[(nx, ny)] = C_OUTLINE
        bot_xs = [x for (x, y) in body_keys if y >= 21]
        if bot_xs:
            for x in range(max(1, min(bot_xs) - 1), min(31, max(bot_xs) + 2)):
                cell[(x, 23)] = C_OUTLINE

        for (x, y), c in cell.items():
            px[x, y] = rgba(c)
        return fr

    # Frame 0: Lush garden rosette cradling a plump glowing honey-amber dew bud!
    f0 = render_garden_tuft(
        leaves=[(13, 12, -8, 2.5), (18, 12, +8, 2.5), (15, 10, -4, 2.2), (17, 10, +4, 2.2)],
        buds=[(15.5, 11.5, 4.0, 3.8)],
    )
    # Frame 1: Graceful tall botanical fern sprout with twin floating sunlit amber buds!
    f1 = render_garden_tuft(
        leaves=[(14, 15, -7, 2.3), (16, 18, +6, 2.5), (19, 11, +8, 2.1)],
        buds=[(10.5, 8.5, 2.7, 2.7), (22.0, 10.5, 2.6, 2.6)],
    )
    # Frame 2: Cozy garden trio of little glowing glass-berries nestled on broad sage leaves!
    f2 = render_garden_tuft(
        leaves=[(11, 10, -7, 2.4), (21, 10, +7, 2.4), (16, 13, 0, 2.6)],
        buds=[(10.5, 14.0, 2.8, 2.6), (16.0, 10.5, 3.1, 2.9), (21.5, 14.5, 2.8, 2.6)],
    )

    sheet = Image.new("RGBA", (96, 24), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (32, 0))
    sheet.paste(f2, (64, 0))
    out = os.path.join(THEME_DIR, "moss.png")
    sheet.save(out)
    save_inspect_4x(sheet, "capillaries_moss", scale=4, frame_w=32)
    verify_asset(out, 96, 24)


def build_capillaries_all():
    build_capillaries_sky()
    build_capillaries_far()
    build_capillaries_near()
    build_capillaries_bone()
    build_capillaries_terrain()
    build_capillaries_ledge()
    build_capillaries_moss()

    # Combined bone + terrain overlay verification block!
    bone = Image.open(os.path.join(THEME_DIR, "bone.png")).convert("RGBA")
    terr = Image.open(os.path.join(THEME_DIR, "terrain.png")).convert("RGBA")
    gb = Image.new("RGBA", (32 * 8, 32 * 4), rgba(C_CAP_SKY_MID))
    layout = [
        [0, 1, 2, 1, 2, 1, 2, 3],
        [4, 5, 6, 8, 5, 6, 8, 7],
        [4, 8, 5, 6, 8, 5, 6, 7],
        [9, 10, 10, 10, 10, 10, 10, 11],
    ]
    for r in range(4):
        for c in range(8):
            tid = layout[r][c]
            wx, wy = c * 32, r * 32
            gb.paste(bone.crop((wx % 256, wy % 256, (wx % 256) + 32, (wy % 256) + 32)), (wx, wy))
            ov = terr.crop((tid * 32, 0, (tid + 1) * 32, 32))
            gb.paste(ov, (wx, wy), ov)
    gb.convert("RGB").resize((gb.width * 2, gb.height * 2), Image.Resampling.NEAREST).save(
        os.path.join(RAW_B_DIR, "inspect_capillaries_ground_block.png")
    )
    print("ALL 7 CAPILLARIES THEME FILES BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    build_capillaries_all()
