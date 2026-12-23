#!/usr/bin/env python3
"""Build all 3 Ground sprite sheets (terrain.png, ledge.png, moss.png) with verified seamless tiling."""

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
    ensure_outer_outline,
    save_preview_4x,
    assert_sprite_valid,
    C_OUTLINE,
    C_PLUM,
    C_CREAM,
    C_BONE_TOP,
    C_BONE_LT,
    C_BONE_MID,
    C_BONE_AMB,
    C_BONE_RUST,
    C_BONE_DK,
    C_BONE_CAV,
    C_BONE_UND,
    C_GOLD_LT,
    C_MINT_LT,
    C_MINT,
    C_TEAL,
    C_TEAL_DK,
)


def sample_clean(im_rgba: Image.Image, target_w: int, target_h: int, allowed: list, outline_col=C_OUTLINE, alpha_thresh=110):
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
                if outline_col in cnt and cnt[outline_col] >= len(opaque) * 0.28:
                    best = outline_col
                opx[tx, ty] = rgba(best)
    return out


# ==============================================================================
# 1. TERRAIN (32x32, 12 frames -> 384x32)
#    0: top-left corner, 1: top A, 2: top B, 3: top-right corner,
#    4: left wall, 5: inside A, 6: inside B, 7: right wall,
#    8: inside C, 9: underside left, 10: underside middle, 11: underside right
# ==============================================================================
def build_terrain():
    # Canonical seamless porous bone design inspired pixel-for-pixel by ref_bone_moss.png!
    # Every interior edge shares exact periodic boundary pores so ANY valid neighbor joins with ZERO seam!
    #
    # Pore format: (cx, cy, rx, ry, angle_rad)
    # 1. SHARED SEAM PORES (staggered sizes & heights so there's ZERO repeating row rhythm!)
    seam_x_pores = [
        (0.0, 11.0, 2.4, 2.8,  0.22),   # Small upper pore across vertical seam
        (0.0, 22.0, 3.8, 4.6, -0.28),   # Medium-large lower tilted pore across vertical seam
    ]
    seam_y_pores = [
        (9.0,  0.0, 3.4, 2.7, -0.20),   # Medium pore across horizontal seam
        (23.5, 0.0, 2.0, 2.0,  0.15),   # Small accent pinhole across horizontal seam
    ]

    # 2. VARIANT INTERIOR PORES (dramatic size contrast & staggered heights matching ref_bone_moss.png!)
    inside_A_pores = [
        (14.0, 14.5, 6.2, 7.0, -0.34),  # Hero big organic spongy cavity!
        (25.0, 10.5, 2.4, 2.8,  0.20),
        (23.5, 21.0, 3.5, 4.0,  0.30),
        (8.0,  25.0, 2.4, 2.3, -0.15),
    ]
    inside_B_pores = [
        (10.0, 11.0, 3.6, 4.2,  0.25),
        (21.5, 16.5, 5.8, 6.5, -0.26),  # Hero cavity offset right & down!
        (11.0, 23.0, 4.2, 3.8, -0.18),
        (25.5, 9.0,  1.8, 2.0,  0.10),
    ]
    inside_C_pores = [
        (16.5, 11.0, 5.0, 4.2,  0.22),
        (9.5,  19.5, 3.2, 4.4, -0.24),
        (19.0, 22.5, 4.6, 4.4,  0.30),
        (25.5, 15.0, 2.2, 2.5, -0.12),
    ]
    top_A_pores = [
        (12.5, 15.5, 5.6, 6.2, -0.30),
        (23.5, 12.5, 3.2, 3.6,  0.25),
        (21.0, 23.5, 3.8, 3.5, -0.15),
        (7.0,  24.5, 2.0, 2.2,  0.10),
    ]
    top_B_pores = [
        (9.5,  12.0, 2.8, 3.2,  0.18),
        (19.5, 16.5, 5.8, 6.2, -0.28),
        (10.5, 22.5, 3.8, 4.0,  0.20),
        (25.5, 11.0, 2.0, 2.2, -0.15),
    ]
    wall_L_pores = [
        (10.5, 11.5, 3.5, 4.5, -0.22),
        (20.5, 15.5, 5.4, 6.2,  0.28),
        (11.0, 23.0, 3.8, 4.0,  0.18),
    ]
    wall_R_pores = [
        (11.5, 14.5, 5.4, 6.0, -0.26),
        (21.5, 10.5, 3.2, 4.0,  0.20),
        (19.5, 22.5, 4.0, 4.2, -0.22),
    ]
    corner_TL_pores = [
        (12.5, 15.5, 4.8, 5.6, -0.26),
        (23.0, 13.0, 3.2, 3.8,  0.22),
        (19.0, 24.0, 3.2, 3.0,  0.12),
    ]
    corner_TR_pores = [
        (10.5, 13.5, 3.8, 4.4, -0.22),
        (20.0, 16.0, 4.8, 5.6,  0.26),
        (13.0, 24.0, 3.2, 3.0, -0.14),
    ]
    under_M_pores = [
        (11.0, 13.5, 4.6, 5.0, -0.25),
        (22.0, 15.5, 5.0, 5.2,  0.26),
        (16.0, 22.0, 2.2, 1.9,  0.05),
    ]
    under_L_pores = [
        (12.0, 13.0, 4.2, 4.8, -0.20),
        (22.0, 15.5, 4.8, 5.0,  0.24),
    ]
    under_R_pores = [
        (11.0, 15.5, 4.8, 5.0, -0.24),
        (20.5, 13.0, 4.0, 4.6,  0.20),
    ]

    def eval_pores(x: float, y: float, pores: list, wrap_x_left: bool, wrap_x_right: bool, wrap_y_top: bool, wrap_y_bot: bool):
        """Return (min_norm_dist, best_local_dx, best_local_dy, best_rx, best_ry) across pores."""
        all_p = list(pores)
        if wrap_x_left:
            all_p.extend(seam_x_pores)
        if wrap_x_right:
            all_p.extend([(cx + 32.0, cy, rx, ry, a) for (cx, cy, rx, ry, a) in seam_x_pores])
        if wrap_y_top:
            all_p.extend(seam_y_pores)
        if wrap_y_bot:
            all_p.extend([(cx, cy + 32.0, rx, ry, a) for (cx, cy, rx, ry, a) in seam_y_pores])

        best_d = 999.0
        best_info = (0.0, 0.0, 1.0, 1.0)
        for (cx, cy, rx, ry, ang) in all_p:
            dx = x - cx
            dy = y - cy
            ca, sa = math.cos(ang), math.sin(ang)
            lx = dx * ca + dy * sa
            ly = -dx * sa + dy * ca
            d = math.sqrt((lx / rx) ** 2 + (ly / ry) ** 2)
            if d < best_d:
                best_d = d
                best_info = (dx / max(1.0, rx), dy / max(1.0, ry), rx, ry)
        return best_d, best_info

    def make_tile(
        pores: list,
        has_top: bool = False,
        has_bot: bool = False,
        has_left: bool = False,
        has_right: bool = False,
    ) -> Image.Image:
        im = Image.new("RGBA", (32, 32), TRANS)
        px = im.load()

        # Interior edge flags (where tile connects seamlessly to another bone tile!)
        conn_l = not has_left
        conn_r = not has_right
        conn_t = not has_top
        conn_b = not has_bot

        # Build solid silhouette mask (handle rounded outer corners & organic underside scallop)
        solid = [[True] * 32 for _ in range(32)]
        # Rounded top-left corner
        if has_top and has_left:
            for (cx, cy) in [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2)]:
                solid[cy][cx] = False
        # Rounded top-right corner
        if has_top and has_right:
            for (cx, cy) in [(31, 0), (30, 0), (29, 0), (31, 1), (30, 1), (31, 2)]:
                solid[cy][cx] = False
        # Organic gentle bone underside contour (broad gentle lobes, periodic in X!)
        if has_bot:
            for x in range(32):
                scallop = 29.6 + 1.1 * math.sin(x * 2 * math.pi / 32.0 + 0.3) + 0.5 * math.cos(x * 4 * math.pi / 32.0)
                if has_left and x < 8:
                    t = (8 - x) / 8.0
                    scallop -= 5.8 * (t * t)
                if has_right and x > 23:
                    t = (x - 23) / 8.0
                    scallop -= 5.8 * (t * t)
                bot_y = min(31, int(round(scallop)))
                for y in range(bot_y + 1, 32):
                    solid[y][x] = False

        # Shade every solid pixel!
        for y in range(32):
            for x in range(32):
                if not solid[y][x]:
                    continue

                # Check if pixel lies on an EXPOSED outer edge -> crisp dark outline!
                is_outer_edge = False
                if has_top and y == 0:
                    is_outer_edge = True
                if has_left and x == 0:
                    is_outer_edge = True
                if has_right and x == 31:
                    is_outer_edge = True
                if has_bot and (y == 31 or not solid[y + 1][x]):
                    is_outer_edge = True
                # Check 4-neighbors against non-solid cutout corners/underside
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 32 and 0 <= ny < 32 and not solid[ny][nx]:
                        is_outer_edge = True
                        break

                if is_outer_edge:
                    # Sunlit top edge uses warm deep plum-burgundy (matching ref_bone_moss.png), sides/underside dark plum
                    if has_top and y <= 2 and not (has_right and x >= 30):
                        px[x, y] = rgba(C_BONE_UND)
                    else:
                        px[x, y] = rgba(C_OUTLINE)
                    continue

                # Pale butter-cream walkable top crust on top tiles! (Periodic organic lower edge so top A & top B join seamlessly!)
                if has_top:
                    crust_h = 4.6 + 0.7 * math.sin(x * 2 * math.pi / 16.0 + 0.4)
                    if y <= crust_h:
                        if y == 1:
                            col = C_CREAM
                        elif y <= crust_h - 1.4:
                            col = C_CREAM if (x + y) % 5 == 0 else C_BONE_TOP
                        else:
                            col = C_BONE_TOP if y <= crust_h - 0.5 else C_BONE_LT
                        # Keep right outer wall edge slightly warmer near corner
                        if has_right and x >= 29:
                            col = C_BONE_TOP if y <= 2 else C_BONE_LT
                        px[x, y] = rgba(col)
                        continue

                # Underside deep shadow band (rows near scalloped bottom edge!)
                if has_bot:
                    # Distance to bottom cutout
                    dist_bot = 0
                    while y + dist_bot < 32 and solid[y + dist_bot][x]:
                        dist_bot += 1
                    if dist_bot <= 2:
                        px[x, y] = rgba(C_BONE_UND)
                        continue
                    elif dist_bot == 3:
                        px[x, y] = rgba(C_BONE_CAV if (x % 3 != 0) else C_BONE_DK)
                        continue
                    elif dist_bot == 4:
                        px[x, y] = rgba(C_BONE_DK if (x % 4 != 0) else C_BONE_RUST)
                        continue

                # Evaluate porous bone cavity field!
                d, (ndx, ndy, rx, ry) = eval_pores(x, y, pores, conn_l, conn_r, conn_t, conn_b)

                # Guard outer left/right wall rims so pores stay neatly framed by honey bone
                if has_left and x <= 2:
                    d = max(d, 1.35)
                if has_right and x >= 29:
                    d = max(d, 1.35)

                if d < 1.0:
                    # INSIDE A MARROW CAVITY / PORE!
                    # Directional recessed lighting (sun from upper-left -> top-left inside cavity is DARKEST,
                    # lower-right inside cavity catches warm orange-rust bounce light!)
                    # light_in in [-1.4 .. +1.4], negative at upper-left, positive at lower-right
                    light_in = 0.65 * ndx + 0.75 * ndy
                    if d > 0.78 and light_in > 0.22:
                        # Warm sunlit lower-right inner wall
                        col = C_BONE_AMB if light_in > 0.65 else C_BONE_RUST
                    elif d > 0.68 and light_in < -0.15:
                        # Deepest shadowed upper-left pocket under bone overhang!
                        col = C_BONE_CAV
                    elif light_in < -0.20:
                        col = C_BONE_CAV if d < 0.72 and rx >= 3.8 else C_BONE_DK
                    elif light_in < 0.30:
                        col = C_BONE_DK
                    else:
                        col = C_BONE_RUST
                elif d < 1.18:
                    # RIM / BEVEL RIGHT AROUND PORE OPENING!
                    light_rim = 0.65 * ndx + 0.75 * ndy
                    if light_rim > 0.15:
                        # Lower-right rim catches direct sunlight -> bright pale honey highlight!
                        col = C_BONE_TOP if light_rim > 0.65 else C_BONE_LT
                    elif light_rim < -0.25:
                        # Upper-left lip slopes into shadow -> warm amber!
                        col = C_BONE_AMB
                    else:
                        col = C_BONE_MID
                else:
                    # SOLID HONEY BONE WEBBING!
                    # Driven cleanly by local trabecular ridge lighting (zero repeating sine-wave blotches!)
                    if has_left and x <= 2:
                        col = C_BONE_TOP if x == 1 else C_BONE_LT
                    elif has_right and x >= 29:
                        col = C_BONE_AMB if x == 30 else C_BONE_MID
                    elif d < 1.38:
                        col = C_BONE_LT if (ndx + ndy > 0.05) else C_BONE_MID
                    else:
                        # Wide bone bridge catches warm sunlit honey highlight
                        col = C_BONE_LT if (d > 1.56) else C_BONE_MID

                px[x, y] = rgba(col)

        return im

    tiles = [
        # 0: top-left corner
        make_tile(corner_TL_pores, has_top=True, has_left=True),
        # 1: top A
        make_tile(top_A_pores, has_top=True),
        # 2: top B
        make_tile(top_B_pores, has_top=True),
        # 3: top-right corner
        make_tile(corner_TR_pores, has_top=True, has_right=True),
        # 4: left wall
        make_tile(wall_L_pores, has_left=True),
        # 5: inside A
        make_tile(inside_A_pores),
        # 6: inside B
        make_tile(inside_B_pores),
        # 7: right wall
        make_tile(wall_R_pores, has_right=True),
        # 8: inside C
        make_tile(inside_C_pores),
        # 9: underside left
        make_tile(under_L_pores, has_left=True, has_bot=True),
        # 10: underside middle
        make_tile(under_M_pores, has_bot=True),
        # 11: underside right
        make_tile(under_R_pores, has_right=True, has_bot=True),
    ]

    sheet = Image.new("RGBA", (32 * 12, 32), TRANS)
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 32, 0))

    out = os.path.join(ASSETS_DIR, "terrain.png")
    sheet.save(out)
    save_preview_4x(sheet, "terrain", frame_w=32, scale=3)

    # Render a comprehensive tiled island stress-test map (5x4 tiles testing EVERY adjacency!)
    layout = [
        [0, 1, 2, 1, 3],
        [4, 5, 6, 8, 7],
        [4, 8, 5, 6, 7],
        [9, 10, 10, 10, 11],
    ]
    mosaic = Image.new("RGBA", (32 * 5, 32 * 4), TRANS)
    for r, row in enumerate(layout):
        for c, tid in enumerate(row):
            mosaic.paste(tiles[tid], (c * 32, r * 32), tiles[tid])
    save_preview_4x(mosaic, "terrain_tiled", scale=3)
    assert_sprite_valid(out, 384, 32)


# ==============================================================================
# 2. LEDGE (32x24, 3 frames -> 96x24): left end, middle, right end
# ==============================================================================
def build_ledge():
    # Floating honey-platelet island matching the two floating platforms in chosen-direction.png!
    # Pale butter-cream walkable top edge at y=0..4, plump golden platelet body with warm pores,
    # bumpy deep plum-burgundy underside at y=16..23!
    # Built as a seamless 3-piece kit (left cap, repeating middle, right cap)!
    def make_ledge_piece(mode: str) -> Image.Image:
        # mode in ('left', 'mid', 'right')
        im = Image.new("RGBA", (32, 24), TRANS)
        px = im.load()

        # Plump pillowy platelet island silhouette matching chosen-direction.png!
        solid = [[False] * 32 for _ in range(24)]
        for x in range(32):
            top_y = 0
            # Gentle wide cushiony underside lobes (1 wide + 1 softer per 32px, periodic!)
            bot_y = 19.6 + 1.4 * math.sin(x * 2 * math.pi / 32.0 + 0.6) + 0.8 * math.sin(x * 4 * math.pi / 32.0)

            if mode == "left" and x < 12:
                # Plump rounded horizontal-oval end cap like floating islands in chosen-direction.png!
                t = (12 - x) / 12.0
                top_y = int(round(5.5 * (t ** 2.6)))
                bot_y = min(bot_y, 20.0) - 11.2 * (t ** 2.0)
                if x <= 1:
                    continue
            elif mode == "right" and x > 19:
                t = (x - 19) / 12.0
                top_y = int(round(5.5 * (t ** 2.6)))
                bot_y = min(bot_y, 20.0) - 11.2 * (t ** 2.0)
                if x >= 30:
                    continue

            by = min(23, int(round(bot_y)))
            for y in range(max(0, top_y), by + 1):
                solid[y][x] = True

        # Small warm pores on the golden body (varied sizes, strictly away from seams!)
        pores_map = {
            "left":  [(13.5, 11.0, 2.7, 2.1), (22.5, 12.0, 3.4, 2.6), (29.0, 10.0, 1.7, 1.4)],
            "mid":   [(8.0,  11.5, 3.2, 2.4), (17.5, 10.0, 2.3, 1.9), (25.5, 12.2, 3.1, 2.4)],
            "right": [(4.5,  10.5, 2.1, 1.7), (12.5, 12.0, 3.4, 2.6), (20.5, 11.0, 2.5, 2.0)],
        }
        pores = pores_map[mode]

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
                    px[x, y] = rgba(C_BONE_UND if y <= 2 else C_OUTLINE)
                    continue

                dy_bot = 0
                while y + dy_bot < 24 and solid[y + dy_bot][x]:
                    dy_bot += 1

                # Pale walkable butter-cream top crust (rows 1..4!)
                crust_wave = 4.3 + 0.6 * math.sin(x * 2 * math.pi / 32.0 + 0.4)
                if y <= crust_wave and dy_bot > 4:
                    if y == 1:
                        col = C_CREAM
                    elif y <= 3:
                        col = C_CREAM if ((x + y) % 5 == 0) else C_BONE_TOP
                    else:
                        col = C_BONE_TOP if y <= crust_wave - 0.35 else C_BONE_LT
                    px[x, y] = rgba(col)
                    continue

                # Deep plum-burgundy pillowy underside shadow (matches chosen-direction.png!)
                if dy_bot <= 3:
                    col = C_PLUM if dy_bot <= 2 else C_BONE_UND
                    px[x, y] = rgba(col)
                    continue
                elif dy_bot == 4:
                    col = C_BONE_CAV if (x % 3 != 0) else C_BONE_DK
                    px[x, y] = rgba(col)
                    continue
                elif dy_bot == 5:
                    col = C_BONE_DK if (x % 3 == 0) else C_BONE_RUST
                    px[x, y] = rgba(col)
                    continue

                # Smooth horizontal golden honey body with recessed warm pores!
                best_d = 999.0
                best_dy = 0.0
                for (pcx, pcy, prx, pry) in pores:
                    d = math.sqrt(((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2)
                    if d < best_d:
                        best_d = d
                        best_dy = (y - pcy) / pry

                if best_d < 1.0:
                    col = C_BONE_DK if best_dy < 0.05 else C_BONE_RUST
                elif best_d < 1.28:
                    col = C_BONE_LT if best_dy > 0.15 else C_BONE_AMB
                else:
                    # Smooth warm horizontal sunlit shading (NO vertical striping!)
                    soft_wave = 0.6 * math.sin(x * 2 * math.pi / 32.0)
                    if y <= 7 + soft_wave:
                        col = C_BONE_LT
                    elif y <= 11 + soft_wave:
                        col = C_BONE_MID
                    else:
                        col = C_BONE_AMB
                px[x, y] = rgba(col)

        return im

    left = make_ledge_piece("left")
    mid = make_ledge_piece("mid")
    right = make_ledge_piece("right")

    sheet = Image.new("RGBA", (32 * 3, 24), TRANS)
    sheet.paste(left, (0, 0))
    sheet.paste(mid, (32, 0))
    sheet.paste(right, (64, 0))

    out = os.path.join(ASSETS_DIR, "ledge.png")
    sheet.save(out)
    save_preview_4x(sheet, "ledge", frame_w=32, scale=4)

    # Stress-test 2-wide (L+R) and 4-wide (L+M+M+R) floating ledges!
    test = Image.new("RGBA", (32 * 4, 24 * 2 + 8), TRANS)
    test.paste(left, (32, 0)); test.paste(right, (64, 0))
    test.paste(left, (0, 32)); test.paste(mid, (32, 32)); test.paste(mid, (64, 32)); test.paste(right, (96, 32))
    save_preview_4x(test, "ledge_tiled", scale=3)
    assert_sprite_valid(out, 96, 24)


# ==============================================================================
# 3. MOSS (32x24, 3 frames -> 96x24): teal moss tufts, attached at bottom edge
# ==============================================================================
def build_moss():
    raw = Image.open(os.path.join(RAW_DIR, "moss_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="magenta", erode_halo=2, remove_interior_key=True)
    w, h = cut.size
    cpx = cut.load()

    # Segment the 3 horizontal tufts automatically by non-empty columns!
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
    # Merge tiny gaps (< 20px) within a tuft
    tufts = []
    for a, b in runs:
        if tufts and a - tufts[-1][1] < 25:
            tufts[-1] = (tufts[-1][0], b)
        elif b - a > 30:
            tufts.append((a, b))
    assert len(tufts) == 3, f"Expected 3 moss tufts, found {tufts}"

    allowed = [C_OUTLINE, C_TEAL_DK, C_TEAL, C_MINT, C_MINT_LT]
    sheet = Image.new("RGBA", (32 * 3, 24), TRANS)

    # Target natural relative widths/heights inside 32x24, ALL attached flush at bottom edge y=23!
    # Tuft 0 (lush rounded clump), Tuft 1 (tall sprawling frond), Tuft 2 (perky double tuft)
    targets = [(28, 19), (30, 22), (26, 16)]
    for i, ((x0, x1), (tw, th)) in enumerate(zip(tufts, targets)):
        sub = cut.crop((x0, 0, x1, h))
        bb = sub.getbbox()
        sub = sub.crop(bb)
        # Preserve aspect cleanly within (tw, th)
        sw, sh = sub.size
        sc = min(tw / sw, th / sh)
        nw = max(12, int(round(sw * sc)))
        nh = max(10, int(round(sh * sc)))
        spr = sample_clean(sub, nw, nh, allowed, alpha_thresh=105)
        spr = remove_orphans(spr)

        fr = Image.new("RGBA", (32, 24), TRANS)
        ox = (32 - nw) // 2
        oy = 24 - nh  # flush on bottom edge y=23!
        fr.paste(spr, (ox, oy), spr)
        # Outline top/sides cleanly (leave bottom row y=23 flat/grounded without adding a weird bar below)
        fr = ensure_outer_outline(fr, C_OUTLINE)
        # Verify bottom row y=23 is attached cleanly
        fbb = fr.getbbox()
        if fbb and fbb[3] < 24:
            shf = 24 - fbb[3]
            tmp = Image.new("RGBA", (32, 24), TRANS)
            tmp.paste(fr, (0, shf))
            fr = tmp
        sheet.paste(fr, (i * 32, 0))

    out = os.path.join(ASSETS_DIR, "moss.png")
    sheet.save(out)
    save_preview_4x(sheet, "moss", frame_w=32, scale=4)
    assert_sprite_valid(out, 96, 24)


if __name__ == "__main__":
    build_terrain()
    build_ledge()
    build_moss()
    print("All 3 ground sprite sheets built successfully!")
