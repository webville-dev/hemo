#!/usr/bin/env python3
"""Build all 7 assets for the ARTERIES ('Speedway') theme in web/assets/arteries/ + seam & 4x previews."""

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
    C_GOLD_LT,
    C_GOLD,
    C_GOLD_MID,
    C_GOLD_DK,
    C_ART_SKY_TOP,
    C_ART_SKY_MID,
    C_ART_SKY_BOT,
    C_ART_STREAK,
    C_ART_FAR_LT,
    C_ART_FAR_MID,
    C_ART_FAR_GOLD,
    C_ART_FAR_DK,
    C_ART_NEAR_LT,
    C_ART_NEAR_MID,
    C_ART_NEAR_GOLD,
    C_ART_NEAR_DK,
    C_ART_TOP_HI,
    C_ART_TOP_MID,
    C_ART_TOP_SH,
    C_ART_WALL_LT,
    C_ART_WALL,
    C_ART_WALL_MID,
    C_ART_WALL_DK,
    C_ART_WALL_UND,
)
from build_theme_lungs import build_panoramic_layer, make_seamless_bone_256, col_top_y

THEME_DIR = os.path.join(ASSETS_DIR, "arteries")
os.makedirs(THEME_DIR, exist_ok=True)


# ==============================================================================
# 1. ARTERIES SKY (640x360, opaque): Calm sunlit salmon-cream speedway sky + crisp horizontal speed-clouds
# ==============================================================================
def build_arteries_sky():
    w, h = 640, 360
    # Calm unified sunlit pale peach-salmon sky (like Stage 1 sky.png — zero harsh horizontal color bands!)
    im = Image.new("RGB", (w, h), C_ART_SKY_TOP)
    d = ImageDraw.Draw(im)

    # Subtle warm sunlit horizon glow tucked behind far.png (y>=210) with breezy stepped cloud-bank transition
    d.rectangle([0, 218, w - 1, h - 1], fill=C_ART_SKY_MID)
    for (wx, wy, ww) in [(0, 214, 150), (190, 215, 180), (410, 214, 230), (95, 211, 90), (330, 212, 110)]:
        d.rectangle([wx, wy, wx + ww, wy + 3], fill=C_ART_SKY_MID)

    # Stylized horizontal rightward-streaming 16-bit speed-wind clouds (echoing Stage 1 clouds, stretched for velocity!)
    def draw_speed_cloud(x0: int, y0: int, spans: list[tuple[int, int, int]]):
        # Soft creamy-gold warm under-lip + crisp pale cream-white wind-stretched streaks!
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx + 4, y0 + dy + 2, x0 + dx + cw - 2, y0 + dy + 3], fill=C_ART_FAR_GOLD)
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx, y0 + dy, x0 + dx + cw - 1, y0 + dy + 2], fill=C_ART_STREAK)

    draw_speed_cloud(16, 34, [(28, 0, 62), (8, 3, 104), (0, 6, 128), (36, 9, 64)])
    draw_speed_cloud(214, 24, [(34, 0, 74), (12, 3, 122), (0, 6, 156), (48, 9, 82)])
    draw_speed_cloud(452, 40, [(24, 0, 58), (6, 3, 98), (0, 6, 126), (32, 9, 60)])
    draw_speed_cloud(112, 82, [(18, 0, 44), (0, 3, 92), (24, 6, 56)])
    draw_speed_cloud(344, 72, [(22, 0, 52), (0, 3, 108), (28, 6, 62)])
    draw_speed_cloud(506, 98, [(16, 0, 42), (0, 3, 84), (20, 6, 48)])
    draw_speed_cloud(44, 134, [(14, 0, 36), (0, 3, 76), (18, 6, 40)])
    draw_speed_cloud(256, 124, [(16, 0, 44), (0, 3, 88), (22, 6, 46)])

    out = os.path.join(THEME_DIR, "sky.png")
    im.save(out)
    im.save(os.path.join(RAW_B_DIR, "inspect_arteries_sky.png"))
    verify_asset(out, 640, 360, opaque=True)


# ==============================================================================
# 2. ARTERIES TERRAIN OVERLAY (384x32 = 12 frames): Creamy-gold elastic walkable top + scarlet walls
# ==============================================================================
def build_arteries_terrain():
    def make_tile(top=False, top_variant=0, left=False, right=False, bot=False, bot_variant=0):
        im = Image.new("RGBA", (32, 32), TRANS)
        if not (top or left or right or bot):
            return im
        px = im.load()

        if top_variant == 0:
            top_off = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0, 0]
        else:
            top_off = [0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
        top_depth = [7 + o for o in top_off]

        left_w = [4 + o for o in [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0]]
        right_w = [4 + o for o in [0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0, 0]]
        bot_off = [0, 0, 1, 1, 2, 2, 1, 0, -1, -1, 0, 1, 2, 2, 1, 0, 0, -1, -1, 0, 1, 2, 2, 1, 0, -1, -1, 0, 1, 1, 0, 0]
        bot_h = [6 + o for o in bot_off]

        if left:
            for y in range(32):
                w = left_w[y]
                px[0, y] = rgba(C_OUTLINE)
                is_band = (y % 16) in (6, 7, 8)
                for x in range(1, w):
                    if is_band:
                        col = C_ART_TOP_HI if x == 1 else (C_ART_TOP_MID if x == 2 else C_ART_TOP_SH)
                    else:
                        col = C_ART_WALL_LT if x == 1 else (C_ART_WALL if x == 2 else C_ART_WALL_MID)
                    px[x, y] = rgba(col)

        if right:
            for y in range(32):
                w = right_w[y]
                px[31, y] = rgba(C_OUTLINE)
                is_band = (y % 16) in (6, 7, 8)
                for dx in range(1, w):
                    x = 31 - dx
                    if is_band:
                        col = C_ART_TOP_SH if dx == 1 else C_ART_TOP_MID
                    else:
                        col = C_ART_WALL_DK if dx == 1 else C_ART_WALL_MID
                    px[x, y] = rgba(col)

        if top:
            for x in range(32):
                d = top_depth[x]
                px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_ART_WALL_UND)
                for y in range(1, d):
                    if left and x == 0:
                        continue
                    if right and x == 31:
                        continue
                    on_sheen = ((x - y * 2) % 16) in (0, 1, 2)
                    if y == 1:
                        col = C_ART_TOP_HI
                    elif y == 2:
                        col = C_ART_TOP_HI if on_sheen else C_ART_TOP_MID
                    elif y <= d - 3:
                        col = C_ART_TOP_HI if (on_sheen and y == 3) else C_ART_TOP_MID
                    elif y == d - 2:
                        col = C_ART_TOP_SH
                    else:
                        col = C_ART_WALL_MID if (x + y) % 3 == 0 else C_ART_TOP_SH
                    if right and x >= 29 and y >= 2:
                        col = C_ART_TOP_SH if x == 29 else C_ART_WALL_MID
                    px[x, y] = rgba(col)
            if left:
                px[1, 1] = rgba(C_ART_WALL_UND)
            if right:
                px[30, 1] = rgba(C_OUTLINE)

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
                        col = C_OUTLINE if (x + bot_variant) % 7 == 0 else C_ART_WALL_UND
                    elif db == 2:
                        col = C_ART_WALL_UND if x % 4 != 0 else C_PLUM
                    elif db == 3:
                        col = C_ART_WALL_DK
                    elif db <= h - 2:
                        col = C_ART_WALL_MID
                    else:
                        col = C_ART_WALL if (x + y) % 3 != 0 else C_ART_WALL_MID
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
    save_inspect_4x(sheet, "arteries_terrain", scale=3, frame_w=32)
    verify_asset(out, 384, 32)


# ==============================================================================
# 3. ARTERIES LEDGE (96x24 = 3 frames): Scarlet & creamy-gold speedway deck with RIGHT-POINTING (>>>) chevrons!
# ==============================================================================
def build_arteries_ledge():
    def make_piece(mode: str) -> Image.Image:
        im = Image.new("RGBA", (32, 24), TRANS)
        px = im.load()
        solid = [[False] * 32 for _ in range(24)]
        for x in range(32):
            top_y = 0
            bot_y = 18.6 + 0.6 * math.sin(x * 2 * math.pi / 16.0)
            if mode == "left" and x < 12:
                t = (12 - x) / 12.0
                top_y = int(round(4.0 * (t ** 2.6)))
                bot_y = 18.6 - 9.8 * (t ** 1.8)
                if x <= 1:
                    continue
            elif mode == "right" and x > 19:
                t = (x - 19) / 12.0
                top_y = int(round(3.0 * (t ** 2.8)))
                bot_y = 18.6 - 10.5 * (t ** 1.6)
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
                    px[x, y] = rgba(C_ART_WALL_UND if y <= 2 else C_OUTLINE)
                    continue

                dy_bot = 0
                while y + dy_bot < 24 and solid[y + dy_bot][x]:
                    dy_bot += 1

                if y <= 4 and dy_bot > 4:
                    if y == 1:
                        col = C_ART_TOP_HI
                    elif y <= 3:
                        col = C_ART_TOP_HI if ((x - y) % 8 == 0) else C_ART_TOP_MID
                    else:
                        col = C_ART_TOP_SH
                    px[x, y] = rgba(col)
                    continue

                if dy_bot <= 2:
                    px[x, y] = rgba(C_ART_WALL_UND)
                    continue
                elif dy_bot == 3:
                    px[x, y] = rgba(C_ART_WALL_DK)
                    continue

                # RIGHT-POINTING speedway chevrons (>>>)! Notice PLUS sign: x increases as |y - 10| decreases -> tip points RIGHT!
                chev_phase = (x + abs(y - 10) * 1.35) % 16.0
                if 7.5 <= chev_phase <= 10.8 and 6 <= y <= 14:
                    col = C_ART_TOP_HI if y <= 9 else (C_ART_TOP_MID if y <= 12 else C_ART_TOP_SH)
                else:
                    col = C_ART_WALL_LT if y <= 7 else (C_ART_WALL if y <= 12 else C_ART_WALL_MID)
                px[x, y] = rgba(col)
        return im

    sheet = Image.new("RGBA", (96, 24), TRANS)
    for i, m in enumerate(("left", "mid", "right")):
        sheet.paste(make_piece(m), (i * 32, 0))
    out = os.path.join(THEME_DIR, "ledge.png")
    sheet.save(out)
    save_inspect_4x(sheet, "arteries_ledge", scale=4, frame_w=32)
    verify_asset(out, 96, 24)


# ==============================================================================
# 4. ARTERIES MOSS (96x24 = 3 frames): Sleek windswept golden-and-scarlet elastic speed tufts leaning RIGHT!
# ==============================================================================
def build_arteries_moss():
    """Draw 3 organic dark-plum outlined speed-swept endothelial ribbon tufts leaning right (shaded cleanly along arc length!)."""
    def render_ribbons(ribbons):
        # ribbon = (base_x, height, sweep_x, rad_base, pal4: (deep, mid, hi, tip))
        fr = Image.new("RGBA", (32, 24), TRANS)
        px = fr.load()
        cell_col = {}  # (x, y) -> color (later ribbons layer cleanly in front!)
        for (bx, h_max, sweep_x, r0, pal4) in ribbons:
            steps = 56
            # First gather pixels for this single ribbon so each ribbon has crisp 1px dark plum inner separation!
            rmask = {}
            for i in range(steps + 1):
                t = i / steps
                # Smooth S-curve plume streaming briskly to the right!
                cx = bx + sweep_x * (t ** 1.35)
                cy = 22.0 - h_max * math.sin(t * math.pi * 0.64)
                rad = r0 * (1.0 - 0.78 * (t ** 1.15))
                for y in range(2, 23):
                    for x in range(2, 30):
                        d = math.hypot(x - cx, y - cy)
                        if d <= rad:
                            # Shade smoothly along t (root -> sunlit tip) + upper-left rim highlight!
                            if t < 0.24:
                                col = pal4[0]
                            elif t < 0.54:
                                col = pal4[1] if (y - cy) > -rad * 0.2 else pal4[2]
                            elif t < 0.80:
                                col = pal4[2]
                            else:
                                col = pal4[3]
                            rmask[(x, y)] = col
            # Draw 1px dark plum outline around this ribbon before filling so overlapping fronds read crisply!
            for (x, y) in list(rmask.keys()):
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < 32 and 0 <= ny < 24 and (nx, ny) not in rmask:
                        if (nx, ny) not in cell_col:
                            cell_col[(nx, ny)] = C_OUTLINE
            for k, v in rmask.items():
                cell_col[k] = v

        # Ensure outer outline all around the merged silhouette
        body_keys = {k for k, v in cell_col.items() if v != C_OUTLINE}
        for (x, y) in body_keys:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if 0 <= nx < 32 and 0 <= ny < 24 and (nx, ny) not in body_keys:
                    cell_col[(nx, ny)] = C_OUTLINE
        # Ground bottom line neatly on y=23
        bot_xs = [x for (x, y) in body_keys if y >= 21]
        if bot_xs:
            for x in range(max(1, min(bot_xs) - 1), min(31, max(bot_xs) + 2)):
                cell_col[(x, 23)] = C_OUTLINE

        for (x, y), c in cell_col.items():
            px[x, y] = rgba(c)
        return fr

    gold_pal = (C_GOLD_DK, C_ART_TOP_SH, C_ART_TOP_MID, C_ART_TOP_HI)
    coral_pal = (C_ART_WALL_DK, C_ART_WALL, C_ART_WALL_LT, C_ART_TOP_HI)

    # Frame 0: Compact cluster of golden elastic speed-fronds leaning right
    f0 = render_ribbons([
        (10, 11, 8,  2.4, coral_pal),
        (15, 14, 10, 2.5, gold_pal),
        (20, 9,  7,  2.1, gold_pal),
    ])
    # Frame 1: Tall heroic scarlet-and-gold double speed plume streaming right
    f1 = render_ribbons([
        (8,  12, 9,  2.3, gold_pal),
        (13, 17, 13, 2.6, coral_pal),
        (18, 13, 10, 2.3, gold_pal),
        (22, 8,  6,  1.9, coral_pal),
    ])
    # Frame 2: Low arched golden elastic speed-loop & side fin leaning right!
    f2 = render_ribbons([
        (8,  9,  9,  2.2, gold_pal),
        (14, 12, 11, 2.4, gold_pal),
        (20, 9,  8,  2.1, coral_pal),
    ])

    sheet = Image.new("RGBA", (96, 24), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (32, 0))
    sheet.paste(f2, (64, 0))
    out = os.path.join(THEME_DIR, "moss.png")
    sheet.save(out)
    save_inspect_4x(sheet, "arteries_moss", scale=4, frame_w=32)
    verify_asset(out, 96, 24)


# ==============================================================================
# 5. ARTERIES NEAR (1280x280, non-mirrored seamless):
#    True parametric spline tubular speedway arches banded with sweeping creamy-gold elastic rings!
# ==============================================================================
def build_arteries_near_spline():
    """Craft crisp 16-bit sculpted arterial speedway arches + banked deck along smooth parametric splines (zero pinwheels!)."""
    W, H = 1280, 280
    im = Image.new("RGBA", (W, H), TRANS)
    px = im.load()

    def draw_tubular_curve(pts_xy, rad_fn, ring_spacing=46.0, ring_width=9.5, ring_phase=0.0):
        """Render a smooth 3D-shaded pale coral arterial arch/viaduct tube with wrapped creamy-gold elastic rings!"""
        # Compute cumulative arc length & smooth unit tangents along polyline
        n = len(pts_xy)
        arc = [0.0] * n
        for i in range(1, n):
            arc[i] = arc[i - 1] + math.hypot(pts_xy[i][0] - pts_xy[i - 1][0], pts_xy[i][1] - pts_xy[i - 1][1])
        tang = []
        for i in range(n):
            p0 = pts_xy[max(0, i - 1)]
            p1 = pts_xy[min(n - 1, i + 1)]
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = max(1e-6, math.hypot(dx, dy))
            tang.append((dx / L, dy / L))

        # Stamp each dense sample with proper cross-section normal shading (n_dot in [-1, 1]) & arc-length elastic rings!
        # Keep closest tube distance per pixel so overlaps self-occlude cleanly!
        # Even cleaner: stamp back-to-front along curve using local normal coordinates!
        for i in range(n):
            cx, cy = pts_xy[i]
            tx, ty = tang[i]
            # Upward-pointing unit normal (-ty, tx) -> flip if pointing down (want ny < 0 for sunlit top!)
            nx, ny = ty, -tx
            if ny > 0:
                nx, ny = -nx, -ny
            s = arc[i]
            r = rad_fn(i / max(1, n - 1))
            r_int = int(math.ceil(r)) + 2

            # Check if this arc-length s lies on a wrapped creamy-gold elastic ring band!
            rmod = (s + ring_phase) % ring_spacing
            in_ring = rmod < ring_width
            ring_edge = in_ring and (rmod < 1.8 or rmod > ring_width - 1.8)
            ring_crest = in_ring and (2.2 <= rmod <= ring_width - 3.0)

            for dy in range(-r_int, r_int + 1):
                y = int(round(cy + dy))
                if not (0 <= y < H):
                    continue
                for dx in range(-r_int, r_int + 1):
                    d = math.hypot(dx, dy)
                    # Elastic ring bulges slightly (+1.8px) around the arterial tube like real rings!
                    rad_eff = r + (1.8 if in_ring else 0.0)
                    if d > rad_eff:
                        continue
                    x = int(round(cx + dx)) % W
                    # Cross-section projection along sunlit upward normal [-1..+1]
                    proj_n = (dx * nx + dy * ny) / max(1.0, rad_eff)
                    if in_ring:
                        if proj_n > 0.35 or ring_crest and proj_n > -0.1:
                            col = C_ART_FAR_GOLD
                        elif proj_n > -0.35 and not ring_edge:
                            col = C_ART_NEAR_GOLD
                        else:
                            col = C_ART_NEAR_LT
                    else:
                        # Smooth 3-tone sunlit cylindrical arterial tube shading + subtle longitudinal muscle ridge
                        if proj_n > 0.56:
                            col = C_ART_FAR_LT
                        elif proj_n > 0.12:
                            col = C_ART_NEAR_LT
                        elif proj_n > -0.45:
                            col = C_ART_NEAR_MID
                        else:
                            col = C_ART_NEAR_DK
                    px[x, y] = rgba(col)

    def eval_cubic(p0, p1, p2, p3, steps=240):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            x = (u**3)*p0[0] + 3*(u**2)*t*p1[0] + 3*u*(t**2)*p2[0] + (t**3)*p3[0]
            y = (u**3)*p0[1] + 3*(u**2)*t*p1[1] + 3*u*(t**2)*p2[1] + (t**3)*p3[1]
            pts.append((x, y))
        return pts

    # 1. Background secondary sleek arterial overpass loops (paler, slightly thinner, sweeping briskly RIGHT!)
    bg_arch1 = eval_cubic((420, 275), (490, 110), (650, 95), (760, 265), 220)
    draw_tubular_curve(bg_arch1, lambda t: 16.0 + 5.0 * abs(t - 0.5), ring_spacing=52.0, ring_width=8.0, ring_phase=12.0)

    bg_arch2 = eval_cubic((1080, 275), (1160, 128), (1310, 118), (1410, 270), 220)
    draw_tubular_curve(bg_arch2, lambda t: 15.0 + 4.0 * abs(t - 0.5), ring_spacing=50.0, ring_width=8.0, ring_phase=24.0)

    # 2. Continuous sweeping low speedway ribbon floor across full 1280px (periodic & non-mirrored!)
    def floor_y(x: float) -> float:
        t = x * 2.0 * math.pi / W
        return 214.0 + 18.0 * math.sin(t - 0.3) + 11.0 * math.sin(2 * t + 0.9) + 6.0 * math.cos(3 * t - 0.5)

    for x in range(W):
        fy = int(round(floor_y(x)))
        # Compute local slope for subtle speed-stripe angle
        for y in range(fy, H):
            dy = y - fy
            # Sweeping horizontal-curved elastic speed track rim on top + shaded arterial canyon bank below!
            if dy <= 4:
                col = C_ART_FAR_GOLD if dy <= 2 else C_ART_NEAR_GOLD
            elif dy <= 11:
                col = C_ART_FAR_LT if ((x + dy * 3) % 72 < 24) else C_ART_NEAR_LT
            elif dy <= 34:
                # Subtle sweeping muscle strata lines running briskly right!
                wave = math.sin((x * 0.025) - (dy * 0.14))
                col = C_ART_NEAR_LT if wave > 0.65 else C_ART_NEAR_MID
            else:
                wave = math.sin((x * 0.022) - (dy * 0.12))
                col = C_ART_NEAR_MID if wave > 0.55 else C_ART_NEAR_DK
            px[x, y] = rgba(col)

    # 3. Hero foreground sweeping forward-leaning arterial speedway arches (3 totally distinct heights & spans!)
    # Arch A (left third): Bold dramatic forward-leaning arch swooping up & right, open sky underneath!
    arch_a = eval_cubic((65, 278), (125, 48), (320, 26), (445, 278), 320)
    draw_tubular_curve(arch_a, lambda t: 22.0 + 14.0 * ((2 * t - 1) ** 2), ring_spacing=46.0, ring_width=10.5, ring_phase=6.0)

    # Arch B (center-right): Sleek lower sweeping banked viaduct curve leaping rightward!
    arch_b = eval_cubic((590, 278), (665, 88), (825, 76), (920, 278), 280)
    draw_tubular_curve(arch_b, lambda t: 19.0 + 11.0 * ((2 * t - 1) ** 2), ring_spacing=44.0, ring_width=9.5, ring_phase=20.0)

    # Arch C (right quarter): Tall soaring grand arterial arch leaning forward-right!
    arch_c = eval_cubic((870, 278), (945, 22), (1145, 16), (1255, 278), 320)
    draw_tubular_curve(arch_c, lambda t: 23.0 + 15.0 * ((2 * t - 1) ** 2), ring_spacing=48.0, ring_width=11.0, ring_phase=14.0)

    # 4. Sleek continuous speedway guardrail ribbon tying the arches into the lower floor seamlessly across x=0..1279!
    rail_pts = [(x, floor_y(x) + 18.0) for x in range(0, W + 4, 4)]
    draw_tubular_curve(rail_pts, lambda t: 7.5, ring_spacing=64.0, ring_width=10.0, ring_phase=0.0)

    out_path = os.path.join(THEME_DIR, "near.png")
    im.save(out_path)
    verify_asset(out_path, 1280, 280, opaque=False)

    vis = Image.new("RGB", (1280, 280), C_ART_SKY_TOP)
    vis.paste(im, (0, 0), im)
    vis.save(os.path.join(RAW_B_DIR, "inspect_arteries_near.png"))
    seam = Image.new("RGB", (320, 280), C_ART_SKY_TOP)
    seam.paste(im.crop((1120, 0, 1280, 280)), (0, 0), im.crop((1120, 0, 1280, 280)))
    seam.paste(im.crop((0, 0, 160, 280)), (160, 0), im.crop((0, 0, 160, 280)))
    seam.resize((640, 560), Image.Resampling.NEAREST).save(os.path.join(RAW_B_DIR, "inspect_arteries_near_seam.png"))
    t0, t1 = col_top_y(im, 0), col_top_y(im, 1279)
    print(f"  SEAM arteries_near (spline): x=1279 y={t1} -> x=0 y={t0} (delta={abs(t0 - t1)}px)")


def build_arteries_all():
    build_arteries_sky()
    build_arteries_terrain()
    build_arteries_ledge()
    build_arteries_moss()

    art_bone_ramp = [
        C_ART_TOP_HI, C_ART_TOP_MID, C_ART_TOP_SH,
        C_ART_WALL_LT, C_ART_WALL, C_ART_WALL_MID, C_ART_WALL_DK,
    ]
    make_seamless_bone_256(
        os.path.join(RAW_B_DIR, "arteries_bone_raw.jpg"),
        os.path.join(THEME_DIR, "bone.png"),
        art_bone_ramp,
        "arteries_bone",
        blend_w=24,
    )

    far_allowed = [
        C_ART_STREAK, C_ART_FAR_GOLD, C_ART_FAR_LT, C_ART_FAR_MID, C_ART_FAR_DK, C_ART_NEAR_GOLD,
    ]
    build_panoramic_layer(
        os.path.join(RAW_B_DIR, "arteries_far_a_raw.jpg"),
        os.path.join(RAW_B_DIR, "arteries_far_b_raw.jpg"),
        os.path.join(THEME_DIR, "far.png"),
        height=200,
        peak_a=182,
        peak_b=186,
        allowed=far_allowed,
        fallback_col=C_ART_FAR_MID,
        sky_preview_col=C_ART_SKY_TOP,
        inspect_name="arteries_far",
        trim_a=0.04,
        trim_b=0.04,
    )

    build_arteries_near_spline()

    bone = Image.open(os.path.join(THEME_DIR, "bone.png")).convert("RGBA")
    terr = Image.open(os.path.join(THEME_DIR, "terrain.png")).convert("RGBA")
    gb = Image.new("RGBA", (32 * 8, 32 * 4), rgba(C_ART_SKY_MID))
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
        os.path.join(RAW_B_DIR, "inspect_arteries_ground_block.png")
    )
    print("ALL 7 ARTERIES THEME FILES REBUILT SUCCESSFULLY!")


if __name__ == "__main__":
    build_arteries_all()
