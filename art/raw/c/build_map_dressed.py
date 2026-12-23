#!/usr/bin/env python3
"""Hand-crafted 16-bit pixel art stage-select map (web/assets/map.png, 640x360) and web/assets/map-stops.json.
Matches ending.png's exact sunlit meadow, outfit (peach T-shirt, blue denim shorts, white socks, brown sneakers),
dark plum ink outlines, and warm 16-bit cel-shaded aesthetic.
"""

import json
import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_c import (
    ASSETS_DIR,
    RAW_C_DIR,
    verify_png_basic,
    C_OUTLINE, C_PLUM, C_PLUM_LINE, C_SILVER, C_GLASS, C_WHITE,
    C_CREAM, C_CREAM_AP, C_SKY, C_PEACH,
    C_ROSE, C_CORAL,
    C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
    C_GOLD_LT, C_GOLD, C_GOLD_MID,
    C_CYAN_LT, C_CYAN, C_CYAN_MID,
    C_LIME_LT, C_LIME, C_LIME_MID, C_LIME_DK,
    C_SCAB_MID, C_SCAB_DEEP,
    C_SKIN_HI, C_SKIN_LT, C_SKIN_MID, C_SKIN_DK, C_SKIN_DEEP,
    C_DENIM_HI, C_DENIM_MID, C_DENIM_DK, C_DENIM_DEEP,
    C_ESKY_HI,
)

# Exact matching tones sampled directly from web/assets/ending.png
C_INK       = C_PLUM_LINE        # #3d1230 warm dark plum outline (exact ending.png!)
C_INK_DEEP  = C_OUTLINE          # #1e0a24 deep ink outline for board-game path & stops
C_SKY_FLAT  = C_CREAM_AP         # #fde2b8 exact sky color from ending.png!
C_SAGE_LT   = (200, 214, 132)    # #c8d684 exact far hill light sage from ending.png!
C_SAGE_MD   = (160, 186, 102)    # #a0ba66 exact far hill mid sage from ending.png!
C_SHIRT_HI  = C_CREAM_AP         # #fde2b8 sunlit peach T-shirt highlight
C_SHIRT_MD  = C_SKY              # #fdc9b1 peach T-shirt main warm fabric
C_SHIRT_SH  = C_PEACH            # #fcb29a peach T-shirt soft fold shade
C_SHIRT_DK  = C_SKIN_MID         # #de946c peach T-shirt deep crease
C_HAIR_HI   = C_SKIN_DK          # #b8684b warm chestnut hair sunlit sheen
C_HAIR_MD   = C_SKIN_DEEP        # #854036 rich warm chestnut hair
C_HAIR_DK   = C_SCAB_DEEP        # #6e271c deep warm hair shadow
C_SOCK_HI   = C_ESKY_HI          # #fff7d6 warm cream-white ribbed sock
C_SOCK_SH   = C_GLASS            # #d6dce8 sock shade
C_SOCK_DK   = C_SILVER           # #9da3bd sock rib crease
C_SHOE_HI   = C_SKIN_MID         # #de946c sunlit brown canvas highlight
C_SHOE_MD   = C_SKIN_DK          # #b8684b brown canvas sneaker
C_SHOE_DK   = C_SKIN_DEEP        # #854036 brown sneaker shade


def poly_mask(w: int, h: int, pts: list[tuple[float, float]]) -> set[tuple[int, int]]:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    mpx = m.load()
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0 = max(0, int(min(xs)) - 1)
    x1 = min(w - 1, int(max(xs)) + 1)
    y0 = max(0, int(min(ys)) - 1)
    y1 = min(h - 1, int(max(ys)) + 1)
    return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if mpx[x, y] > 0}


def ellipse_mask(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
    return {
        (x, y)
        for y in range(max(0, int(cy - ry) - 1), min(h, int(cy + ry) + 2))
        for x in range(max(0, int(cx - rx) - 1), min(w, int(cx + rx) + 2))
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
    }


def capsule_mask(w: int, h: int, x0: float, y0: float, x1: float, y1: float, r0: float, r1: float | None = None) -> set[tuple[int, int]]:
    if r1 is None:
        r1 = r0
    dx, dy = x1 - x0, y1 - y0
    len2 = max(1e-6, dx * dx + dy * dy)
    rmax = max(r0, r1)
    bx0 = max(0, int(min(x0, x1) - rmax) - 2)
    bx1 = min(w - 1, int(max(x0, x1) + rmax) + 2)
    by0 = max(0, int(min(y0, y1) - rmax) - 2)
    by1 = min(h - 1, int(max(y0, y1) + rmax) + 2)
    pts = set()
    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / len2))
            px_c = x0 + dx * t
            py_c = y0 + dy * t
            r = r0 * (1.0 - t) + r1 * t
            if (x - px_c) ** 2 + (y - py_c) ** 2 <= r * r:
                pts.add((x, y))
    return pts


def quad_curve_mask(w: int, h: int, p0, p1, p2, r0: float, r1: float) -> set[tuple[int, int]]:
    """Smooth quadratic Bezier tapered tube mask for natural rounded clothing/limbs!"""
    pts = set()
    steps = 36
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        r = r0 * mt + r1 * t
        ir = int(math.ceil(r))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if dx * dx + dy * dy <= r * r:
                    gx, gy = int(round(cx + dx)), int(round(cy + dy))
                    if 0 <= gx < w and 0 <= gy < h:
                        pts.add((gx, gy))
    return pts


def paint_mask(im: Image.Image, mask_set: set[tuple[int, int]], shade_fn, outline_col=C_INK, outline_w: int = 1):
    """Paint mask with crisp 1px or 2px dark plum outline and clean cel shading."""
    w, h = im.size
    px = im.load()
    if outline_col is not None and outline_w > 0:
        if outline_w == 1:
            offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        else:
            r2 = (outline_w - 0.35) ** 2
            offsets = [(ox, oy) for oy in range(-outline_w, outline_w + 1) for ox in range(-outline_w, outline_w + 1) if 0 < ox * ox + oy * oy <= r2]
        for (x, y) in mask_set:
            for (ox, oy) in offsets:
                nx, ny = x + ox, y + oy
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in mask_set:
                    px[nx, ny] = outline_col
    for (x, y) in mask_set:
        px[x, y] = shade_fn(x, y)


def boundary_depth_bands(mask_set: set[tuple[int, int]], light_dir=(-1, -1)) -> tuple[set, set]:
    """Return crisp contour-following highlight (upper-left edge) and shadow (lower-right edge) pixel bands!"""
    hi_band = set()
    sh_band = set()
    lx, ly = light_dir
    for (x, y) in mask_set:
        # Check if near upper-left outer boundary (within 4px along light_dir)
        near_lit = any((x + lx * k, y + ly * k) not in mask_set for k in range(1, 5))
        near_shd = any((x - lx * k, y - ly * k) not in mask_set for k in range(1, 6))
        if near_lit and not near_shd:
            hi_band.add((x, y))
        elif near_shd:
            sh_band.add((x, y))
    return hi_band, sh_band


def draw_clover(im: Image.Image, cx: int, cy: int):
    d = ImageDraw.Draw(im)
    d.line([(cx, cy + 2), (cx + 1, cy + 8)], fill=C_LIME_DK, width=1)
    for (ox, oy) in [(-3, 0), (3, 0), (0, -3)]:
        d.ellipse([cx + ox - 2, cy + oy - 2, cx + ox + 2, cy + oy + 2], fill=C_LIME_MID, outline=C_LIME_DK)
        im.putpixel((cx + ox, cy + oy - 1), C_LIME)


def draw_daisy(im: Image.Image, cx: int, cy: int, r: int = 5, gold_flower: bool = False):
    w, h = im.size
    px = im.load()
    d = ImageDraw.Draw(im)
    d.line([(cx, cy + r), (cx + 1, cy + r + 9)], fill=C_LIME_DK, width=1)
    d.line([(cx + 1, cy + r + 5), (cx + 5, cy + r + 2)], fill=C_LIME_MID, width=2)
    d.line([(cx, cy + r + 7), (cx - 4, cy + r + 4)], fill=C_LIME_DK, width=1)
    if gold_flower:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C_GOLD, outline=C_INK)
        d.ellipse([cx - r + 1, cy - r + 1, cx + 1, cy + 1], fill=C_GOLD_LT)
        d.ellipse([cx - 1, cy - 1, cx + 2, cy + 2], fill=C_GOLD_MID)
    else:
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            px_p = int(round(cx + math.cos(rad) * (r - 1.0)))
            py_p = int(round(cy + math.sin(rad) * (r - 1.3)))
            d.ellipse([px_p - 2, py_p - 2, px_p + 2, py_p + 2], fill=C_WHITE, outline=C_LIME_DK)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            px_p = int(round(cx + math.cos(rad) * (r - 1.2)))
            py_p = int(round(cy + math.sin(rad) * (r - 1.4)))
            d.ellipse([px_p - 1, py_p - 1, px_p + 1, py_p + 1], fill=C_WHITE)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=C_GOLD)
        if 0 <= cx - 1 < w and 0 <= cy - 1 < h:
            px[cx - 1, cy - 1] = C_GOLD_LT


def draw_grass_blade_cluster(im: Image.Image, bx: int, by: int, scale: float = 1.0):
    d = ImageDraw.Draw(im)
    blades = [(-6, -11), (-2, -14), (2, -12), (6, -9)]
    for (dx, dy) in blades:
        tx = int(round(bx + dx * scale))
        ty = int(round(by + dy * scale))
        d.line([(bx, by), (tx, ty)], fill=C_LIME_DK, width=2)
        d.line([(bx, by - 2), (tx, ty)], fill=C_LIME_MID if abs(dx) > 3 else C_LIME, width=1)


def draw_meadow_background(im: Image.Image):
    """Paint the exact sunlit meadow world of ending.png, keeping the LEFT 200px completely calm!"""
    W, H = im.size
    px = im.load()

    # 1. Flat warm sunlit peach-gold sky (exact ending.png #fde2b8!)
    for y in range(H):
        for x in range(W):
            px[x, y] = C_SKY_FLAT

    # 2. Smooth rolling meadow horizon + gentle distant sage hills fading seamlessly from 0 height at x=215!
    for x in range(W):
        # Super smooth calm horizon line across the whole width (flat & calm on left 200px, gentle rise on right)
        if x <= 200:
            hy = int(round(224 - 3 * math.sin(x / 120.0)))
        else:
            t = (x - 200) / 440.0
            hy = int(round(222 - 14 * math.sin(t * math.pi * 0.9) + 5 * math.sin(t * math.pi * 2.0)))

        # Distant pale sage hills on the right side ONLY — tapering smoothly from 0px at x=215 (ZERO vertical cliff!)
        if x >= 215:
            t = (x - 215) / 425.0
            env = min(1.0, (x - 215) / 95.0)
            env = env * env * (3.0 - 2.0 * env)  # smoothstep 0 -> 1!
            h1_rise = env * (24 * math.sin(t * math.pi * 1.05) + 8 * math.sin(t * math.pi * 2.4))
            h2_rise = env * (15 * math.sin(t * math.pi * 1.45 + 0.8) + 4)
            hill1_y = int(round(hy - max(0.0, h1_rise)))
            hill2_y = int(round(hy - max(0.0, h2_rise)))
            for y in range(hill1_y, hy + 2):
                if 0 <= y < H:
                    # Warm peach backlit ridge on distant right hill (matching ending.png!)
                    px[x, y] = C_SKIN_LT if (y < hill1_y + 6 and x > 490) else C_SAGE_LT
            for y in range(hill2_y, hy + 2):
                if 0 <= y < H:
                    px[x, y] = C_SAGE_MD

        # Smooth sunlit meadow grass bands (ZERO jagged pixel boxes!)
        # Gentle organic sun-wave across the grass slope (completely calm & smooth on x < 200!)
        w_sun = int(round(6 * math.sin(x / 52.0) + 3 * math.cos(x / 23.0))) if x >= 200 else 0
        w_mid = int(round(7 * math.sin(x / 46.0 + 1.1) + 3 * math.cos(x / 29.0))) if x >= 200 else 0
        for y in range(hy, H):
            dy = y - hy
            if dy < 12 + w_sun // 2:
                col = C_LIME_LT if (x >= 205 and dy < 7 + w_sun // 2) else C_LIME
            elif dy < 78 + w_mid:
                col = C_LIME
            else:
                col = C_LIME_MID
            px[x, y] = col

    # 3. Crisp 16-bit grass tufts, clovers & cheerful daisies STRICTLY on the right two-thirds (x >= 224)!
    # Left 200px stays 100% calm plain sky and smooth meadow grass for the panel & two buttons!
    for (tx, ty, sc) in [
        (228, 336, 0.9), (262, 352, 1.0), (296, 332, 0.8), (314, 354, 1.1),
        (412, 352, 0.9), (518, 348, 1.0), (552, 330, 0.85), (586, 354, 1.1),
        (618, 336, 0.9), (248, 294, 0.65), (540, 272, 0.65), (604, 296, 0.7),
    ]:
        draw_grass_blade_cluster(im, tx, ty, scale=sc)

    for (cx, cy) in [(284, 344), (496, 350), (576, 334), (326, 314)]:
        draw_clover(im, cx, cy)

    draw_daisy(im, 240, 340, r=5, gold_flower=False)
    draw_daisy(im, 274, 326, r=4, gold_flower=True)
    draw_daisy(im, 304, 346, r=4, gold_flower=False)
    draw_daisy(im, 534, 342, r=5, gold_flower=False)
    draw_daisy(im, 564, 322, r=4, gold_flower=True)
    draw_daisy(im, 604, 344, r=5, gold_flower=False)
    draw_daisy(im, 588, 294, r=3, gold_flower=False)
    draw_daisy(im, 256, 276, r=3, gold_flower=False)


def draw_dressed_child(im: Image.Image):
    """Draw the fully dressed child from ending.png standing large in x=215..625, y=20..345!"""
    W, H = im.size
    px = im.load()
    d = ImageDraw.Draw(im)

    # Cozy grounded oval shadows under both sneakers
    d.ellipse([318, 336, 404, 349], fill=C_LIME_DK)
    d.ellipse([422, 336, 510, 349], fill=C_LIME_DK)

    # ==========================================================================
    # 1. LEGS (bare knees/shins below cuffed denim shorts & above white socks)
    # ==========================================================================
    def paint_leg(cx: int, is_right: bool):
        lean = 2 if is_right else -2
        leg_m = capsule_mask(W, H, cx, 260, cx + lean, 308, 17, 14.5)
        hi_b, sh_b = boundary_depth_bands(leg_m, (-1, 0))
        def leg_shade(x, y):
            if y < 269:
                return C_SKIN_DK  # crisp shadow cast by cuffed denim shorts hem!
            if (x, y) in sh_b:
                return C_SKIN_MID
            if (x, y) in hi_b:
                return C_SKIN_HI
            return C_SKIN_LT
        paint_mask(im, leg_m, leg_shade, C_INK, 2)
        # Soft kneecap curves
        d.arc([cx - 6, 274, cx + 6, 282], start=205, end=335, fill=C_SKIN_HI, width=1)
        d.arc([cx - 5, 281, cx + 5, 287], start=25, end=155, fill=C_SKIN_MID, width=1)

    paint_leg(370, is_right=False)
    paint_leg(454, is_right=True)

    # ==========================================================================
    # 2. WHITE RIBBED CREW SOCKS (matching ending.png!)
    # ==========================================================================
    def paint_sock(cx: int):
        sock_m = capsule_mask(W, H, cx, 300, cx, 323, 16, 15)
        _, sh_b = boundary_depth_bands(sock_m, (-1, -1))
        def sock_shade(x, y):
            if y <= 304:
                return C_WHITE if (x % 4 != 0) else C_SOCK_SH
            if (x, y) in sh_b:
                return C_SOCK_DK if (x % 4 == 0) else C_SOCK_SH
            if x % 4 == 0 and y < 314:
                return C_SOCK_SH
            return C_SOCK_HI
        paint_mask(im, sock_m, sock_shade, C_INK, 2)
        d.line([(cx - 14, 304), (cx + 14, 304)], fill=C_SOCK_DK, width=1)

    paint_sock(368)
    paint_sock(456)

    # ==========================================================================
    # 3. CHUNKY ROUNDED BROWN CANVAS SNEAKERS (matching ending.png!)
    # ==========================================================================
    def paint_sneaker(heel_x: int, toe_x: int, direction: int):
        # Build smooth chunky rounded sneaker silhouette from ellipses + capsules!
        yb = 343
        yt = 320
        shoe_m = (
            ellipse_mask(W, H, heel_x, yt + 11, 18, 12)
            | capsule_mask(W, H, heel_x, yt + 12, toe_x + direction * (-6), yb - 8, 12, 10)
            | ellipse_mask(W, H, toe_x - direction * 5, yb - 8, 13, 9)
        )
        # Flatten bottom sole crisply at y=yb
        shoe_m = {(x, y) for (x, y) in shoe_m if y <= yb}
        # Fill smooth continuous sole across heel-to-toe at y=yb-6..yb
        xlo = min(x for x, y in shoe_m if y >= yb - 8)
        xhi = max(x for x, y in shoe_m if y >= yb - 8)
        for y in range(yb - 6, yb + 1):
            for x in range(xlo + (1 if y == yb else 0), xhi - (0 if y < yb else 1) + 1):
                shoe_m.add((x, y))

        _, sh_b = boundary_depth_bands(shoe_m, (-1, -1))
        def shoe_shade(x, y):
            # Crisp cream-white rubber sole (bottom 6px!)
            if y >= yb - 5:
                if y == yb - 5:
                    return C_INK
                if y == yb - 2:
                    return C_SOCK_DK
                return C_SOCK_HI if y < yb - 2 else C_SOCK_SH
            # Iconic rounded white rubber toe cap!
            if (x - (toe_x - direction * 3)) ** 2 / 210.0 + (y - (yb - 7)) ** 2 / 110.0 <= 1.0:
                if (x - (toe_x - direction * 3)) ** 2 / 160.0 + (y - (yb - 7)) ** 2 / 80.0 > 1.0:
                    return C_INK
                return C_WHITE if y < yb - 10 else C_SOCK_SH
            # Brown canvas upper with sunlit highlight & deep lower shade!
            if (x, y) in sh_b or y > yb - 10:
                return C_SHOE_DK
            if y < yt + 6:
                return C_SHOE_HI
            return C_SHOE_MD

        paint_mask(im, shoe_m, shoe_shade, C_INK, 2)

        # Crisp white crisscrossed shoelaces + cute plump bow!
        lx0 = heel_x + direction * 5
        for i in range(3):
            lx = lx0 + direction * (i * 6)
            ly = yt + 4 + i * 3
            d.line([(lx - 2, ly + 1), (lx + 3, ly - 1)], fill=C_INK, width=3)
            d.line([(lx - 2, ly + 1), (lx + 3, ly - 1)], fill=C_WHITE, width=1)
        bx, by = lx0 - direction * 3, yt + 1
        d.ellipse([bx - 5, by - 3, bx, by + 2], fill=C_WHITE, outline=C_INK)
        d.ellipse([bx, by - 3, bx + 5, by + 2], fill=C_WHITE, outline=C_INK)

    paint_sneaker(heel_x=374, toe_x=324, direction=-1)
    paint_sneaker(heel_x=450, toe_x=500, direction=+1)

    # ==========================================================================
    # 4. BLUE DENIM SHORTS WITH CUFFED HEMS (exact ending.png denim!)
    # ==========================================================================
    shorts_pts = [
        (356, 202), (468, 202),
        (482, 250), (478, 265),
        (418, 265), (412, 240),
        (406, 265), (346, 265),
        (342, 250),
    ]
    shorts_m = poly_mask(W, H, shorts_pts)
    hi_s, sh_s = boundary_depth_bands(shorts_m, (-1, -1))

    def shorts_shade(x, y):
        # Light-blue cuffed hems (bottom 12px matching ending.png!)
        if y >= 253:
            if y == 253:
                return C_INK
            if y == 255 or y == 263:
                return C_DENIM_DK
            if (x, y) in sh_s:
                return C_DENIM_MID
            return C_DENIM_HI if y < 259 else C_GLASS
        if y <= 210:
            return C_DENIM_DEEP if y <= 206 else C_DENIM_DK
        if (x, y) in sh_s or (400 <= x <= 424 and y > 236):
            return C_DENIM_DK
        if (x, y) in hi_s:
            return C_DENIM_HI
        return C_DENIM_MID

    paint_mask(im, shorts_m, shorts_shade, C_INK, 2)
    # Crisp denim seams & curved front pockets
    d.line([(412, 208), (412, 237)], fill=C_DENIM_DEEP, width=2)
    d.line([(414, 210), (414, 234)], fill=C_DENIM_HI, width=1)
    d.arc([344, 204, 378, 234], start=10, end=112, fill=C_DENIM_DEEP, width=2)
    d.arc([446, 204, 480, 234], start=68, end=170, fill=C_DENIM_DEEP, width=2)
    # Soft denim thigh highlights
    d.line([(360, 218), (356, 248)], fill=C_DENIM_HI, width=2)
    d.line([(446, 218), (450, 248)], fill=C_DENIM_HI, width=2)

    # ==========================================================================
    # 5. ARMS & FRIENDLY OPEN HANDS (x=218..622, strictly inside 215..625!)
    # ==========================================================================
    def paint_limb(mask_s):
        hi_b, sh_b = boundary_depth_bands(mask_s, (0, -1))
        paint_mask(im, mask_s, lambda x, y: C_SKIN_HI if (x, y) in hi_b else (C_SKIN_MID if (x, y) in sh_b else C_SKIN_LT), C_INK, 2)

    # Left arm + open hand (reaching cleanly to x=218)
    l_arm = capsule_mask(W, H, 338, 140, 250, 174, 13.5, 10.5)
    l_hand = ellipse_mask(W, H, 244, 176, 12.5, 11.5)
    for (fx, fy, fr) in [(230, 166, 3.8), (222, 174, 3.8), (224, 183, 3.7), (232, 190, 3.5), (242, 161, 3.8)]:
        l_hand |= capsule_mask(W, H, 243, 175, fx, fy, 4.2, fr)
    paint_limb(l_arm | l_hand)

    # Right arm + outstretched open hand (centered right at x=588, y=170 for Stop 5!)
    r_arm = capsule_mask(W, H, 486, 140, 574, 168, 13.5, 10.5)
    r_hand = ellipse_mask(W, H, 588, 170, 13.5, 12.5)
    for (fx, fy, fr) in [(588, 154, 3.9), (604, 159, 4.0), (616, 167, 4.0), (614, 177, 3.8), (604, 185, 3.6)]:
        r_hand |= capsule_mask(W, H, 588, 170, fx, fy, 4.4, fr)
    paint_limb(r_arm | r_hand)

    # ==========================================================================
    # 6. PEACH T-SHIRT (NATURAL SLOPED CHILD SHOULDERS & SMOOTH CEL SHADING!)
    # ==========================================================================
    # Draw neck BEFORE T-shirt so the curved crew-neck collar sits cleanly on top of the neck!
    neck_m = capsule_mask(W, H, 412, 98, 412, 118, 10.5, 11.5)
    paint_mask(im, neck_m, lambda x, y: C_SKIN_MID if y < 109 else C_SKIN_LT, C_INK, 2)

    # Smooth natural downward-sloping kid's T-shirt shoulders (NO puffed shoulder pads!)
    shirt_m = poly_mask(W, H, [
        (392, 111), (432, 111),
        (466, 119), (516, 140), (506, 166), (472, 158),
        (475, 206), (446, 210), (378, 210), (349, 206),
        (352, 158), (318, 166), (308, 140), (358, 119),
    ])
    # Carve clean rounded crew-neck scoop out of the top center of the T-shirt so skin shows naturally!
    neck_scoop = ellipse_mask(W, H, 412, 108, 16, 11)
    shirt_m -= neck_scoop

    hi_sh, sh_sh = boundary_depth_bands(shirt_m, (-1, -1))

    def shirt_shade(x, y):
        if (x, y) in hi_sh and y < 178:
            return C_SHIRT_HI
        if y >= 203:
            return C_SHIRT_DK if y >= 207 else C_SHIRT_SH
        if (x, y) in sh_sh:
            return C_SHIRT_DK if (x > 466 or y > 195) else C_SHIRT_SH
        return C_SHIRT_MD

    paint_mask(im, shirt_m, shirt_shade, C_INK, 2)

    # Clean curved ribbed crew-neck collar rim wrapping smoothly around the neck scoop!
    collar_band = (ellipse_mask(W, H, 412, 109, 21, 14) - neck_scoop) & shirt_m
    paint_mask(im, collar_band, lambda x, y: C_SHIRT_SH if y > 116 else C_SHIRT_MD, C_INK, 1)

    # Subtle cozy cloth fold lines at sleeve cuffs & armpits (1px crisp!)
    d.line([(312, 143), (321, 162)], fill=C_SHIRT_DK, width=1)
    d.line([(512, 143), (503, 162)], fill=C_SHIRT_DK, width=1)
    d.line([(353, 158), (363, 164)], fill=C_SHIRT_DK, width=1)
    d.line([(471, 158), (461, 164)], fill=C_SHIRT_DK, width=1)
    d.line([(356, 200), (382, 202)], fill=C_SHIRT_SH, width=1)
    d.line([(442, 200), (468, 202)], fill=C_SHIRT_DK, width=1)

    # ==========================================================================
    # 7. PLAYFUL CARTOON STICKER PRINT ON TOP OF THE PEACH T-SHIRT!
    #    Puffy light-blue cartoon lungs + bright red cartoon heart (white sticker rim!)
    # ==========================================================================
    windpipe = (
        capsule_mask(W, H, 412, 126, 412, 144, 3.2, 3.2)
        | capsule_mask(W, H, 412, 140, 396, 150, 2.8, 2.5)
        | capsule_mask(W, H, 412, 140, 428, 150, 2.8, 2.5)
    )
    lung_l = ellipse_mask(W, H, 386, 154, 15, 22) | ellipse_mask(W, H, 382, 168, 12, 12)
    lung_r = ellipse_mask(W, H, 440, 154, 16, 22) | ellipse_mask(W, H, 444, 168, 12, 12)
    all_lungs = windpipe | lung_l | lung_r

    # Clean white sticker halo so it unmistakably reads as a playful T-shirt sticker graphic!
    paint_mask(im, all_lungs, lambda x, y: C_WHITE, C_WHITE, 3)
    hi_lu, sh_lu = boundary_depth_bands(all_lungs, (-1, -1))
    paint_mask(
        im, all_lungs,
        lambda x, y: C_CYAN_LT if (x, y) in hi_lu else (C_CYAN_MID if (x, y) in sh_lu else C_CYAN),
        C_INK, 1,
    )
    d.arc([376, 138, 390, 156], start=185, end=275, fill=C_WHITE, width=2)
    d.arc([430, 138, 444, 156], start=185, end=275, fill=C_WHITE, width=2)

    # Cheerful cartoon HEART sticker printed right at center-chest (cx=410, cy=152 -> clearly visible above Stop 3!)
    heart_m = set()
    hcx, hcy = 410.0, 152.0
    for y in range(132, 174):
        for x in range(390, 432):
            nx = (x - hcx) / 14.5
            ny = -(y - hcy) / 14.5
            if (nx * nx + ny * ny - 1.0) ** 3 - (nx * nx) * (ny ** 3) <= 0.0:
                heart_m.add((x, y))
    paint_mask(im, heart_m, lambda x, y: C_WHITE, C_WHITE, 3)
    _, sh_h = boundary_depth_bands(heart_m, (-1, -1))
    paint_mask(
        im, heart_m,
        lambda x, y: C_RED_MID if (x, y) in sh_h else (C_RED_LT if (x - 403) ** 2 + (y - 146) ** 2 <= 14 else C_RED),
        C_INK, 1,
    )
    d.ellipse([399, 144, 404, 149], fill=C_WHITE)

    # ==========================================================================
    # 8. ADORABLE FRIENDLY FACE & SWOOPY CHESTNUT HAIR (y=20..112)
    # ==========================================================================
    # Cute rounded ears
    for (ex, side) in [(367, -1), (457, +1)]:
        em = ellipse_mask(W, H, ex, 76, 8.5, 11.5)
        paint_mask(im, em, lambda x, y: C_SKIN_MID if abs(x - ex) < 3 and y > 73 else C_SKIN_LT, C_INK, 2)
        d.arc([ex - 3, 72, ex + 3, 80], start=30 if side == -1 else 150, end=210 if side == -1 else 330, fill=C_SKIN_DK, width=1)

    # Smooth contour-shaded friendly child head (NO flat horizontal forehead/chin stripes!)
    face_m = ellipse_mask(W, H, 412, 68, 42, 39) | ellipse_mask(W, H, 412, 81, 35, 26)
    hi_f, sh_f = boundary_depth_bands(face_m, (-1, -1))
    paint_mask(
        im, face_m,
        lambda x, y: C_SKIN_MID if (x, y) in sh_f else (C_SKIN_HI if (x, y) in hi_f else C_SKIN_LT),
        C_INK, 2,
    )

    # Big warm friendly vertical-oval cartoon eyes (joyful & expressive, NOT staring!)
    for ecx in (394, 430):
        ecy = 74
        d.ellipse([ecx - 7, ecy - 9, ecx + 7, ecy + 8], fill=C_WHITE, outline=C_INK, width=1)
        # Warm dark curved upper lash line for friendliness!
        d.arc([ecx - 8, ecy - 10, ecx + 8, ecy + 4], start=195, end=345, fill=C_INK_DEEP, width=2)
        # Warm chestnut iris + deep plum pupil
        d.ellipse([ecx - 5, ecy - 6, ecx + 5, ecy + 6], fill=C_HAIR_MD)
        d.ellipse([ecx - 3, ecy - 4, ecx + 3, ecy + 3], fill=C_INK_DEEP)
        # Sparkling specular highlights!
        d.ellipse([ecx - 4, ecy - 5, ecx - 1, ecy - 2], fill=C_WHITE)
        px[ecx + 2, ecy + 2] = C_WHITE
        # Warm friendly curved eyebrows
        d.arc([ecx - 8, ecy - 16, ecx + 8, ecy - 8], start=205, end=335, fill=C_HAIR_MD, width=2)

    # Soft rosy happy cheeks
    d.ellipse([376, 82, 390, 90], fill=C_CORAL)
    d.ellipse([434, 82, 448, 90], fill=C_CORAL)
    d.ellipse([379, 84, 386, 87], fill=C_ROSE)
    d.ellipse([438, 84, 445, 87], fill=C_ROSE)

    # Cute tiny nose & cheerful friendly smile
    d.arc([409, 80, 415, 85], start=20, end=160, fill=C_SKIN_DK, width=1)
    d.arc([398, 84, 426, 97], start=18, end=162, fill=C_INK, width=2)

    # Cozy tousled warm chestnut hair (y=20..66 — smooth organic crown & swoopy bangs, ZERO blocky lines!)
    hair_m = (
        ellipse_mask(W, H, 412, 46, 47, 25)
        | ellipse_mask(W, H, 371, 56, 11, 17)
        | ellipse_mask(W, H, 453, 56, 11, 17)
        | ellipse_mask(W, H, 405, 25, 16, 6)    # lively swoopy top crest touching y=20!
        | ellipse_mask(W, H, 427, 28, 14, 6)
    )
    # Carve organic swoopy bangs across the forehead!
    for y in range(43, 76):
        for x in range(374, 450):
            u = (x - 374) / 76.0
            bang_y = 53 + 6 * math.sin(u * math.pi * 3.2) - 4 * math.sin(u * math.pi * 6.5)
            if x < 382 or x > 442:
                bang_y += 11
            if y > bang_y:
                hair_m.discard((x, y))

    hi_hr, sh_hr = boundary_depth_bands(hair_m, (-1, -1))
    # Smooth curved crescent highlight arc following the upper crown of the hair!
    crown_arc = {
        (x, y) for (x, y) in hair_m
        if 0.42 <= ((x - 412) / 42.0) ** 2 + ((y - 48) / 22.0) ** 2 <= 0.72 and y < 40
    }
    def hair_shade(x, y):
        if (x, y) in sh_hr:
            return C_HAIR_DK
        if (x, y) in crown_arc or (x, y) in hi_hr:
            return C_HAIR_HI
        return C_HAIR_MD
    paint_mask(im, hair_m, hair_shade, C_INK, 2)
    # Soft sunlit crescent gleam accents inside crown
    d.arc([384, 29, 434, 48], start=205, end=275, fill=C_SKIN_MID, width=2)
    d.arc([416, 30, 444, 46], start=230, end=315, fill=C_HAIR_HI, width=1)

    # ==========================================================================
    # 9. SMALL BONE ICON ON LOWER LEFT LEG & SMALL RED CUT ON RIGHT KNEE!
    # ==========================================================================
    # Crisp little cartoon bone icon sticker on viewer's LEFT lower leg (tilted neatly beside Stop 1!)
    bone_m = capsule_mask(W, H, 371, 275, 386, 290, 3.4, 3.4)
    for (kx, ky) in [(369, 278), (374, 272), (383, 292), (389, 287)]:
        bone_m |= ellipse_mask(W, H, kx, ky, 3.8, 3.8)
    paint_mask(
        im, bone_m,
        lambda x, y: C_WHITE if (x + y) < 656 else (C_SOCK_SH if (x + y) > 664 else C_CREAM),
        C_INK, 1,
    )

    # Neat SMALL RED CUT right on viewer's RIGHT knee (organic small crimson graze with soft blush rim — natural & clear!)
    d.ellipse([441, 272, 454, 282], fill=C_PEACH)
    d.ellipse([443, 274, 452, 280], fill=C_RED)
    d.line([(444, 275), (451, 279)], fill=C_RED_DEEP, width=2)
    d.line([(445, 278), (450, 275)], fill=C_RED_MID, width=1)
    px[446, 274] = C_RED_LT


def draw_board_game_tube(im: Image.Image, pts: list[tuple[float, float]]):
    """Draw ONE bold thick red tube with dark ink outline over the clothes like a board-game path!"""
    w, h = im.size
    dense = []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        steps = 64
        for s in range(steps + 1):
            t = s / steps
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            dense.append((x, y))

    r_core = 4.4
    r_out = 6.3
    out_set = set()
    core_set = set()
    shade_set = set()
    hi_set = set()

    for (fx, fy) in dense:
        ix, iy = int(round(fx)), int(round(fy))
        for dy in range(-7, 8):
            for dx in range(-7, 8):
                px_x, px_y = ix + dx, iy + dy
                if not (0 <= px_x < w and 0 <= px_y < h):
                    continue
                d2 = (px_x - fx) ** 2 + (px_y - fy) ** 2
                if d2 <= r_out * r_out:
                    out_set.add((px_x, px_y))
                if d2 <= r_core * r_core:
                    core_set.add((px_x, px_y))
                if (px_x - (fx - 1.4)) ** 2 + (px_y - (fy - 1.4)) ** 2 <= 1.75:
                    hi_set.add((px_x, px_y))
                if (px_x - (fx + 1.8)) ** 2 + (px_y - (fy + 1.8)) ** 2 <= 2.4:
                    shade_set.add((px_x, px_y))

    px = im.load()
    for (x, y) in out_set:
        px[x, y] = C_INK_DEEP
    for (x, y) in core_set:
        px[x, y] = C_RED
    for (x, y) in shade_set:
        if (x, y) in core_set:
            px[x, y] = C_RED_MID
    for (x, y) in hi_set:
        if (x, y) in core_set:
            px[x, y] = C_RED_LT


def draw_blank_stop_28x28(im: Image.Image, cx: int, cy: int, rim_col, accent_col):
    """Draw a pixel-exact 28x28 blank round board-game stop centered at (cx, cy)!"""
    px = im.load()
    fcx = cx - 0.5
    fcy = cy - 0.5
    for dy in range(-14, 14):
        for dx in range(-14, 14):
            x, y = cx + dx, cy + dy
            dist = math.sqrt((x - fcx) ** 2 + (y - fcy) ** 2)
            if dist <= 13.85:
                if dist >= 12.05:
                    col = C_INK_DEEP
                elif dist >= 9.8:
                    col = C_WHITE if (dx + dy < -9) else (accent_col if (dx + dy < 4) else rim_col)
                elif dist >= 8.7:
                    col = C_INK
                else:
                    col = C_WHITE if (dy < -5 and dx < 3) else C_CREAM
                px[x, y] = col


def build_new_map():
    W, H = 640, 360
    im = Image.new("RGB", (W, H), C_SKY_FLAT)

    # 1. Sunlit meadow background matching ending.png (left 200px calm sky & grass!)
    draw_meadow_background(im)

    # 2. Fully dressed child standing large in x=215..625, y=20..345!
    draw_dressed_child(im)

    # 3. Six stops in exact stage order:
    #    1 bone marrow (left lower leg), 2 veins (left hip over blue denim shorts),
    #    3 heart (T-shirt), 4 lungs (T-shirt), 5 capillaries (right hand), 6 cut knee (right leg)
    stops = [
        {"name": "bone_marrow", "x": 362, "y": 308},  # 1: lower leg
        {"name": "veins",       "x": 352, "y": 230},  # 2: hip over shorts
        {"name": "heart",       "x": 404, "y": 176},  # 3: heart (sticker clearly visible above!)
        {"name": "lungs",       "x": 462, "y": 140},  # 4: lungs
        {"name": "capillaries", "x": 588, "y": 170},  # 5: right outstretched hand
        {"name": "wound",       "x": 468, "y": 278},  # 6: cut right knee
    ]

    # STRICT GEOMETRIC ASSERTIONS!
    min_dist = 999.0
    for i in range(len(stops)):
        si = stops[i]
        assert si["y"] - 14 >= 46, f"Stop {i} lacks 46px free above: y={si['y']}"
        assert si["x"] - 14 >= 215 and si["x"] + 14 <= 625, f"Stop {i} outside x=215..625: {si['x']}"
        for j in range(i + 1, len(stops)):
            sj = stops[j]
            dist = math.hypot(si["x"] - sj["x"], si["y"] - sj["y"])
            min_dist = min(min_dist, dist)
            assert dist >= 62.0, f"Stops {si['name']} & {sj['name']} too close: {dist:.1f}px < 62px!"
            for a, b in ((si, sj), (sj, si)):
                if abs(b["x"] - a["x"]) < 28:
                    hero_top = a["y"] - 14 - 46
                    hero_bot = a["y"] - 14
                    b_top = b["y"] - 14
                    b_bot = b["y"] + 14
                    assert b_bot <= hero_top or b_top >= hero_bot, (
                        f"Stop {b['name']} overlaps 46px hero zone above {a['name']}"
                    )
    print(f"All 15 stop pairs verified! min_dist = {min_dist:.1f}px (>= 62px) & >=46px free above every stop!")

    # 4. ONE thick red board-game tube over the clothes linking 1 -> 2 -> 3 -> 4 -> 5 -> 6!
    #    Hugs gracefully along the right arm and down the right side of the T-shirt & shorts into the cut knee!
    route_pts = [
        (stops[0]["x"], stops[0]["y"]),   # 1: bone marrow (left lower leg)
        (350, 270),                        # up outer left leg
        (stops[1]["x"], stops[1]["y"]),   # 2: veins (left hip over shorts)
        (372, 198),                        # curving onto peach T-shirt
        (stops[2]["x"], stops[2]["y"]),   # 3: heart
        (434, 156),                        # across chest to lungs
        (stops[3]["x"], stops[3]["y"]),   # 4: lungs
        (524, 146),                        # out along upper right sleeve & arm
        (stops[4]["x"], stops[4]["y"]),   # 5: capillaries (right hand)
        (534, 174),                        # hugging smoothly back along underside of right arm!
        (482, 184),                        # curving cleanly onto right side of T-shirt & shorts!
        (468, 228),                        # straight down right denim shorts leg
        (stops[5]["x"], stops[5]["y"]),   # 6: wound (cut right knee)
    ]
    draw_board_game_tube(im, route_pts)

    # 5. Six crisp pixel-exact 28x28 blank round stops!
    stop_styles = [
        (C_GOLD_MID, C_GOLD_LT),     # 1. Bone marrow
        (C_RED_DK,   C_CORAL),       # 2. Veins
        (C_RED_MID,  C_RED_LT),      # 3. Heart
        (C_CYAN_MID, C_CYAN_LT),     # 4. Lungs
        (C_GOLD_MID, C_GOLD_LT),     # 5. Capillaries
        (C_SCAB_MID, C_SKIN_HI),     # 6. Wound
    ]
    for s, (rim, acc) in zip(stops, stop_styles):
        draw_blank_stop_28x28(im, s["x"], s["y"], rim_col=rim, accent_col=acc)

    # 6. Save web/assets/map.png and web/assets/map-stops.json!
    out_png = os.path.join(ASSETS_DIR, "map.png")
    im.save(out_png)
    verify_png_basic(out_png, 640, 360, opaque=True, max_colors=48)

    stops_json = [{"x": s["x"], "y": s["y"]} for s in stops]
    out_json = os.path.join(ASSETS_DIR, "map-stops.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(stops_json, f, indent=2)
        f.write("\n")
    print(f"OK web/assets/map-stops.json          {stops_json}")

    # Save guide inspection copy in art/raw/c/
    insp = im.copy()
    di = ImageDraw.Draw(insp)
    di.line([(200, 0), (200, H - 1)], fill=(40, 200, 240))
    di.rectangle([215, 20, 625, 345], outline=(255, 220, 40))
    for s in stops:
        sx, sy = s["x"], s["y"]
        di.line([(sx - 4, sy), (sx + 4, sy)], fill=(40, 200, 240))
        di.line([(sx, sy - 4), (sx, sy + 4)], fill=(40, 200, 240))
        di.rectangle([sx - 14, sy - 14 - 46, sx + 14, sy - 14], outline=(40, 220, 120))
    insp.save(os.path.join(RAW_C_DIR, "inspect_map_dressed_guides.png"))


if __name__ == "__main__":
    build_new_map()
