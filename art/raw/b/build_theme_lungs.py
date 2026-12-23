#!/usr/bin/env python3
"""Build all 7 assets for the LUNGS theme in web/assets/lungs/ + seam & 4x inspection renders."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from part_b_util import (
    ASSETS_DIR,
    RAW_B_DIR,
    TRANS,
    rgba,
    nearest_color,
    remove_chroma_bg,
    sample_grid_clean,
    remove_orphans,
    ensure_outline,
    despike_rgba,
    save_inspect_4x,
    verify_asset,
    C_OUTLINE,
    C_PLUM,
    C_WHITE,
    C_BLUSH,
    C_ROSE,
    C_CORAL,
    C_LAV_LT,
    C_MINT_LT,
    C_MINT,
    C_TEAL,
    C_TEAL_DK,
    C_CYAN_LT,
    C_LUNG_SKY_TOP,
    C_LUNG_SKY_MID,
    C_LUNG_SKY_BOT,
    C_LUNG_CLOUD,
    C_LUNG_FAR_LT,
    C_LUNG_FAR_MID,
    C_LUNG_FAR_ROSE,
    C_LUNG_FAR_DK,
    C_LUNG_NEAR_LT,
    C_LUNG_NEAR_MID,
    C_LUNG_NEAR_DK,
    C_LUNG_NEAR_NET,
    C_LUNG_TOP_HI,
    C_LUNG_TOP_MID,
    C_LUNG_TOP_SH,
    C_LUNG_CORAL_LT,
    C_LUNG_CORAL,
    C_LUNG_CORAL_MID,
    C_LUNG_CORAL_DK,
    C_LUNG_CORAL_UND,
)

THEME_DIR = os.path.join(ASSETS_DIR, "lungs")
os.makedirs(THEME_DIR, exist_ok=True)


def remove_strict_chroma_green(im: Image.Image) -> Image.Image:
    """Strictly remove pure #00FF00 green chroma sky without ever touching pastel mint, pale blue, or pink."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if g > 110 and g > max(r, b) * 1.24:
                mask[y][x] = True
    # Erode 2px anti-aliased greenish fringe touching the mask
    for _ in range(2):
        to_mark = []
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    r, g, b = px[x, y]
                    if g > max(r, b) + 18 and g >= r * 0.92:
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                            if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                                to_mark.append((x, y))
                                break
        for x, y in to_mark:
            mask[y][x] = True
    out = Image.new("RGBA", (w, h), TRANS)
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                r, g, b = px[x, y]
                opx[x, y] = (r, g, b, 255)
    return out


def col_top_y(im: Image.Image, x: int) -> int:
    h = im.height
    px = im.load()
    for y in range(h):
        if px[x, y][3] > 0:
            return y
    return h


def prep_panel(raw_path: str, target_w: int, target_h: int, peak_height: int, bottom_trim_frac: float = 0.08) -> Image.Image:
    raw = Image.open(raw_path)
    cut = remove_strict_chroma_green(raw)
    rw, rh = cut.size
    bb = cut.getbbox()
    y_top = max(0, bb[1])
    y_bot = int(rh * (1.0 - bottom_trim_frac))
    crop = cut.crop((0, y_top, rw, y_bot))

    nh = min(target_h - 4, peak_height)
    rgb_s = crop.convert("RGB").resize((target_w, nh), Image.Resampling.LANCZOS)
    a_s = crop.split()[3].resize((target_w, nh), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (target_w, target_h), TRANS)
    opx = out.load()
    rpx = rgb_s.load()
    apx = a_s.load()
    oy = target_h - nh
    for y in range(nh):
        for x in range(target_w):
            if apx[x, y] >= 140:
                r, g, b = rpx[x, y]
                if g > max(r, b) + 14:
                    continue
                opx[x, oy + y] = (r, g, b, 255)
    return out


def blend_strip_seamless(panel_a: Image.Image, ax_start: int, panel_b: Image.Image, bx_start: int, width: int, fallback_col) -> Image.Image:
    """Non-mirrored smooth bridge from panel_a into panel_b so both joins wrap cleanly."""
    h = panel_a.height
    out = Image.new("RGBA", (width, h), TRANS)
    opx = out.load()
    apx = panel_a.load()
    bpx = panel_b.load()

    for i in range(width):
        t = i / max(1, width - 1)
        s = t * t * (3.0 - 2.0 * t)
        ax = ax_start + i
        bx = bx_start + i
        ya = col_top_y(panel_a, ax)
        yb = col_top_y(panel_b, bx)
        yt = int(round((1.0 - s) * ya + s * yb))
        for y in range(yt, h):
            dy = y - yt
            pa = apx[ax, min(h - 1, ya + dy)]
            pb = bpx[bx, min(h - 1, yb + dy)]
            if pa[3] > 0 and pb[3] > 0:
                opx[i, y] = (
                    int(round((1.0 - s) * pa[0] + s * pb[0])),
                    int(round((1.0 - s) * pa[1] + s * pb[1])),
                    int(round((1.0 - s) * pa[2] + s * pb[2])),
                    255,
                )
            elif pa[3] > 0 and s < 0.5:
                opx[i, y] = pa
            elif pb[3] > 0 and s >= 0.5:
                opx[i, y] = pb
            else:
                opx[i, y] = rgba(fallback_col)
    return out


def build_panoramic_layer(
    raw_a: str,
    raw_b: str,
    out_path: str,
    height: int,
    peak_a: int,
    peak_b: int,
    allowed: list,
    fallback_col,
    sky_preview_col,
    inspect_name: str,
    trim_a: float = 0.08,
    trim_b: float = 0.08,
):
    B = 48
    PW = 640 + B  # 688px -> 592 pure A + 48 blend A->B + 592 pure B + 48 blend B->A = 1280 exact!
    pa = prep_panel(raw_a, PW, height, peak_height=peak_a, bottom_trim_frac=trim_a)
    pb = prep_panel(raw_b, PW, height, peak_height=peak_b, bottom_trim_frac=trim_b)

    canvas = Image.new("RGBA", (1280, height), TRANS)
    canvas.paste(pa.crop((B, 0, 640, height)), (0, 0))
    canvas.paste(blend_strip_seamless(pa, 640, pb, 0, B, fallback_col), (640 - B, 0))
    canvas.paste(pb.crop((B, 0, 640, height)), (640, 0))
    canvas.paste(blend_strip_seamless(pb, 640, pa, 0, B, fallback_col), (1280 - B, 0))

    # Quantize onto clean low-contrast theme palette + despike with wrap_x=True
    cpx = canvas.load()
    out = Image.new("RGBA", (1280, height), TRANS)
    opx = out.load()
    cache = {}
    for y in range(height):
        for x in range(1280):
            r, g, b, a = cpx[x, y]
            if a < 128:
                continue
            bk = (r >> 2, g >> 2, b >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color((r, g, b), allowed)
                cache[bk] = qc
            opx[x, y] = rgba(qc)

    out = remove_orphans(out)
    out = despike_rgba(out, wrap_x=True)

    # Guarantee solid bottom row (no stray 1px gaps along screen bottom edge)
    opx = out.load()
    for x in range(1280):
        if opx[x, height - 1][3] == 0:
            opx[x, height - 1] = rgba(fallback_col)

    out.save(out_path)
    verify_asset(out_path, 1280, height, opaque=False)

    # Save 1x full preview + wrap seam close-up (right 160px | left 160px at 2x!)
    vis = Image.new("RGB", (1280, height), sky_preview_col)
    vis.paste(out, (0, 0), out)
    vis.save(os.path.join(RAW_B_DIR, f"inspect_{inspect_name}.png"))

    seam = Image.new("RGB", (320, height), sky_preview_col)
    seam.paste(out.crop((1120, 0, 1280, height)), (0, 0), out.crop((1120, 0, 1280, height)))
    seam.paste(out.crop((0, 0, 160, height)), (160, 0), out.crop((0, 0, 160, height)))
    seam.resize((640, height * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_B_DIR, f"inspect_{inspect_name}_seam.png"))
    t0, t1 = col_top_y(out, 0), col_top_y(out, 1279)
    print(f"  SEAM {inspect_name}: x=1279 y={t1} -> x=0 y={t0} (delta={abs(t0 - t1)}px)")


def make_seamless_bone_256(raw_path: str, out_path: str, ramp: list, inspect_name: str, blend_w: int = 18):
    """Build 256x256 opaque seamlessly tiling ground fill texture (both X and Y!)."""
    raw = Image.open(raw_path).convert("RGB").resize((256, 256), Image.Resampling.LANCZOS)
    px = raw.load()

    # Smooth toroidal edge blend BEFORE quantizing so opposite edges meet seamlessly
    tmp = raw.copy()
    tpx = tmp.load()
    for y in range(256):
        cl, cr = px[0, y], px[255, y]
        mid = tuple((cl[k] + cr[k]) * 0.5 for k in range(3))
        for d in range(blend_w):
            w = 0.5 * (1.0 + math.cos(math.pi * d / blend_w))
            pl, pr = px[d, y], px[255 - d, y]
            tpx[d, y] = tuple(max(0, min(255, int(round(pl[k] + w * (mid[k] - cl[k]))))) for k in range(3))
            tpx[255 - d, y] = tuple(max(0, min(255, int(round(pr[k] + w * (mid[k] - cr[k]))))) for k in range(3))

    blended = tmp.copy()
    bpx = blended.load()
    for x in range(256):
        ct, cb = tpx[x, 0], tpx[x, 255]
        mid = tuple((ct[k] + cb[k]) * 0.5 for k in range(3))
        for d in range(blend_w):
            w = 0.5 * (1.0 + math.cos(math.pi * d / blend_w))
            pt, pb = tpx[x, d], tpx[x, 255 - d]
            bpx[x, d] = tuple(max(0, min(255, int(round(pt[k] + w * (mid[k] - ct[k]))))) for k in range(3))
            bpx[x, 255 - d] = tuple(max(0, min(255, int(round(pb[k] + w * (mid[k] - cb[k]))))) for k in range(3))

    # Quantize to calm flat theme ramp
    out = Image.new("RGB", (256, 256))
    opx = out.load()
    cache = {}
    for y in range(256):
        for x in range(256):
            c = bpx[x, y]
            bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color(c, ramp)
                cache[bk] = qc
            opx[x, y] = qc

    # Despike isolated 1px speckles toroidally
    clean = out.copy()
    cpx = clean.load()
    for y in range(256):
        for x in range(256):
            me = opx[x, y]
            nbrs = [opx[(x - 1) % 256, y], opx[(x + 1) % 256, y], opx[x, (y - 1) % 256], opx[x, (y + 1) % 256]]
            if me not in nbrs:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    cpx[x, y] = top_n
    out = clean
    out.save(out_path)
    verify_asset(out_path, 256, 256, opaque=True)

    # Save 3x2 tiled seam check!
    t3x2 = Image.new("RGB", (768, 512))
    for ty in range(2):
        for tx in range(3):
            t3x2.paste(out, (tx * 256, ty * 256))
    t3x2.save(os.path.join(RAW_B_DIR, f"inspect_{inspect_name}_3x2.png"))


# ==============================================================================
# 1. LUNGS SKY (640x360, opaque): Pale blue and mint sky with airy flat clouds
# ==============================================================================
def build_lungs_sky():
    w, h = 640, 360
    im = Image.new("RGB", (w, h), C_LUNG_SKY_MID)
    d = ImageDraw.Draw(im)

    # Calm 3-band sunlit pale sky-blue -> airy blue-mint -> dreamy mint horizon (no harsh stripes!)
    d.rectangle([0, 0, w - 1, 108], fill=C_LUNG_SKY_TOP)
    d.rectangle([0, 109, w - 1, 215], fill=C_LUNG_SKY_MID)
    d.rectangle([0, 216, w - 1, h - 1], fill=C_LUNG_SKY_BOT)

    # Soft horizontal stepped sky transition wisps so the 3 bands feel breezy & hand-pixelled
    for (wx, wy, ww, col) in [
        (30, 105, 110, C_LUNG_SKY_MID), (210, 106, 140, C_LUNG_SKY_MID), (430, 105, 130, C_LUNG_SKY_MID),
        (110, 109, 95, C_LUNG_SKY_TOP), (350, 110, 80, C_LUNG_SKY_TOP),
        (60, 213, 130, C_LUNG_SKY_BOT), (290, 214, 150, C_LUNG_SKY_BOT), (510, 213, 110, C_LUNG_SKY_BOT),
    ]:
        d.rectangle([wx, wy, wx + ww, wy + 2], fill=col)

    def draw_airy_cloud(x0: int, y0: int, spans: list[tuple[int, int, int]]):
        # Soft pale sky-blue underside shadow + crisp sunlit mint-white cloud puffs
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx + 2, y0 + dy + 2, x0 + dx + cw - 2, y0 + dy + 3], fill=C_LUNG_FAR_LT)
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx, y0 + dy, x0 + dx + cw - 1, y0 + dy + 2], fill=C_LUNG_CLOUD)

    draw_airy_cloud(18, 36, [(18, 0, 28), (8, 3, 52), (0, 6, 82), (16, 9, 54)])
    draw_airy_cloud(148, 72, [(14, 0, 22), (4, 3, 46), (0, 6, 66), (22, 9, 28)])
    draw_airy_cloud(264, 24, [(24, 0, 36), (10, 3, 72), (0, 6, 106), (20, 9, 72), (46, 12, 30)])
    draw_airy_cloud(426, 64, [(16, 0, 28), (6, 3, 54), (0, 6, 76), (18, 9, 36)])
    draw_airy_cloud(534, 34, [(18, 0, 26), (6, 3, 56), (0, 6, 82), (14, 9, 48)])
    draw_airy_cloud(340, 128, [(12, 0, 24), (0, 3, 54), (16, 6, 26)])
    draw_airy_cloud(84, 134, [(10, 0, 24), (0, 3, 48), (14, 6, 22)])

    out = os.path.join(THEME_DIR, "sky.png")
    im.save(out)
    im.save(os.path.join(RAW_B_DIR, "inspect_lungs_sky.png"))
    verify_asset(out, 640, 360, opaque=True)


# ==============================================================================
# 2. LUNGS TERRAIN OVERLAY (384x32 = 12 frames): Mint-white walkable top + rosy coral edges
# ==============================================================================
def build_lungs_terrain():
    def make_tile(top=False, top_variant=0, left=False, right=False, bot=False, bot_variant=0):
        im = Image.new("RGBA", (32, 32), TRANS)
        if not (top or left or right or bot):
            return im  # Inside A/B/C strictly transparent!
        px = im.load()

        # Soft puffy air-sac scalloped mint-white top edge (6..8px deep, pinned 7px at x=0 and x=31!)
        if top_variant == 0:
            top_off = [0, 0, 0, 1, 1, 1, 1, 0, 0, -1, -1, -1, -1, 0, 0, 1, 1, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, 0, 0]
        else:
            top_off = [0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 1, 1, 0, 0, -1, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0, 0, 0, 0]
        top_depth = [7 + o for o in top_off]

        left_w = [4 + o for o in [0, 0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0, 0]]
        right_w = [4 + o for o in [0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0, 0]]

        if bot_variant == 0:
            bot_off = [0, 0, 1, 2, 2, 1, 0, 0, -1, -1, 0, 1, 2, 2, 2, 1, 0, -1, -1, 0, 1, 2, 2, 1, 0, 0, -1, 0, 1, 1, 0, 0]
        else:
            bot_off = [0, 0, -1, -1, 0, 1, 2, 2, 2, 1, 0, -1, -1, 0, 1, 1, 2, 2, 1, 0, -1, -1, 0, 1, 2, 1, 0, 0, -1, 0, 0, 0]
        bot_h = [6 + o for o in bot_off]

        # 1. Lit left rosy-coral wall
        if left:
            for y in range(32):
                w = left_w[y]
                px[0, y] = rgba(C_OUTLINE)
                for x in range(1, w):
                    if x == 1:
                        col = C_BLUSH
                    elif x == 2:
                        col = C_LUNG_CORAL_LT if y % 4 != 0 else C_BLUSH
                    else:
                        col = C_LUNG_CORAL
                    px[x, y] = rgba(col)

        # 2. Shaded right rose-berry wall
        if right:
            for y in range(32):
                w = right_w[y]
                px[31, y] = rgba(C_OUTLINE)
                for dx in range(1, w):
                    x = 31 - dx
                    if dx == 1:
                        col = C_LUNG_CORAL_DK if y % 4 == 0 else C_LUNG_CORAL_MID
                    elif dx == 2:
                        col = C_LUNG_CORAL_MID
                    else:
                        col = C_LUNG_CORAL
                    px[x, y] = rgba(col)

        # 3. Clearly lighter MINT-WHITE walkable top crust!
        if top:
            for x in range(32):
                d = top_depth[x]
                px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_LUNG_CORAL_UND)
                for y in range(1, d):
                    if left and x == 0:
                        continue
                    if right and x == 31:
                        continue
                    if y == 1:
                        col = C_LUNG_TOP_HI
                    elif y == 2:
                        col = C_LUNG_TOP_HI if ((x + y) % 4 != 0) else C_LUNG_TOP_MID
                    elif y <= d - 3:
                        col = C_LUNG_TOP_MID
                    elif y == d - 2:
                        col = C_LUNG_TOP_SH
                    else:
                        # Clean rosy-mint seam blending softly onto rosy coral bone.png
                        col = C_LUNG_CORAL_MID if ((x + y) % 3 == 0) else C_LUNG_TOP_SH
                    if right and x >= 29 and y >= 2:
                        col = C_LUNG_TOP_SH if x == 29 else C_LUNG_CORAL_MID
                    px[x, y] = rgba(col)
            if left:
                px[1, 1] = rgba(C_LUNG_CORAL_UND)
            if right:
                px[30, 1] = rgba(C_OUTLINE)

        # 4. Puffy dark plum-rose underside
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
                        col = C_OUTLINE if (x + bot_variant) % 7 == 0 else C_LUNG_CORAL_UND
                    elif db == 2:
                        col = C_LUNG_CORAL_UND if x % 4 != 0 else C_PLUM
                    elif db == 3:
                        col = C_LUNG_CORAL_DK
                    elif db <= h - 2:
                        col = C_LUNG_CORAL_MID
                    else:
                        col = C_LUNG_CORAL if (x + y) % 3 != 0 else C_LUNG_CORAL_MID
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
    save_inspect_4x(sheet, "lungs_terrain", scale=3, frame_w=32)
    verify_asset(out, 384, 32)


# ==============================================================================
# 3. LUNGS LEDGE (96x24 = 3 frames): Puffy rosy air-sac net bridge with mint-white top
# ==============================================================================
def build_lungs_ledge():
    def make_piece(mode: str) -> Image.Image:
        im = Image.new("RGBA", (32, 24), TRANS)
        px = im.load()
        solid = [[False] * 32 for _ in range(24)]
        for x in range(32):
            top_y = 0
            # Puffy scalloped balloon-puff lobes underneath (periodic every 16px so L+M+R joins seamlessly!)
            bot_y = 19.4 + 1.8 * math.sin(x * 2 * math.pi / 16.0)
            if mode == "left" and x < 12:
                t = (12 - x) / 12.0
                top_y = int(round(5.0 * (t ** 2.5)))
                bot_y = min(bot_y, 19.5) - 10.5 * (t ** 2.0)
                if x <= 1:
                    continue
            elif mode == "right" and x > 19:
                t = (x - 19) / 12.0
                top_y = int(round(5.0 * (t ** 2.5)))
                bot_y = min(bot_y, 19.5) - 10.5 * (t ** 2.0)
                if x >= 30:
                    continue
            by = min(23, int(round(bot_y)))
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
                    px[x, y] = rgba(C_LUNG_CORAL_UND if y <= 2 else C_OUTLINE)
                    continue

                dy_bot = 0
                while y + dy_bot < 24 and solid[y + dy_bot][x]:
                    dy_bot += 1

                # Crisp mint-white walkable top cushion (y=1..5)
                crust_y = 4.6 + 0.5 * math.sin(x * 2 * math.pi / 16.0)
                if y <= crust_y and dy_bot > 4:
                    if y == 1:
                        col = C_LUNG_TOP_HI
                    elif y <= 3:
                        col = C_LUNG_TOP_HI if (x + y) % 5 == 0 else C_LUNG_TOP_MID
                    else:
                        col = C_LUNG_TOP_SH
                    px[x, y] = rgba(col)
                    continue

                # Deep rosy-plum underside shadow
                if dy_bot <= 2:
                    px[x, y] = rgba(C_LUNG_CORAL_UND)
                    continue
                elif dy_bot == 3:
                    px[x, y] = rgba(C_LUNG_CORAL_DK)
                    continue

                # Puffy rosy-coral pillow body with delicate criss-cross rosy net-vessel bands!
                # Two periodic puffy air-sac cushions per 32px (centered at x=8 and x=24!)
                local_x = (x % 16) - 8.0
                # Delicate rosy capillary net lines wrapping between & diagonally across the air sacs!
                on_net = (abs((x + y) % 16 - 8) <= 0.6) or (abs((x - y) % 16 - 8) <= 0.6)
                if on_net and y >= 7:
                    col = C_LUNG_CORAL_DK if y >= 13 else C_LUNG_CORAL_MID
                else:
                    # Plump spherical shading on each puff
                    d_puff = math.hypot(local_x / 7.5, (y - 9.5) / 6.5)
                    if d_puff < 0.45 and y <= 10:
                        col = C_BLUSH
                    elif d_puff < 0.78 and y <= 12:
                        col = C_LUNG_CORAL_LT
                    elif y >= 14:
                        col = C_LUNG_CORAL_MID
                    else:
                        col = C_LUNG_CORAL
                px[x, y] = rgba(col)
        return im

    sheet = Image.new("RGBA", (96, 24), TRANS)
    for i, m in enumerate(("left", "mid", "right")):
        sheet.paste(make_piece(m), (i * 32, 0))
    out = os.path.join(THEME_DIR, "ledge.png")
    sheet.save(out)
    save_inspect_4x(sheet, "lungs_ledge", scale=4, frame_w=32)
    verify_asset(out, 96, 24)


# ==============================================================================
# 4. LUNGS MOSS (96x24 = 3 frames): Mint & blush-pink air-sac buds / cilia tufts
# ==============================================================================
def build_lungs_moss():
    raw = Image.open(os.path.join(RAW_B_DIR, "lungs_moss_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="magenta", tol=68, erode_halo=2, remove_interior_key=True)
    w, h = cut.size
    cpx = cut.load()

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
    tufts = []
    for a, b in runs:
        if tufts and a - tufts[-1][1] < 25:
            tufts[-1] = (tufts[-1][0], b)
        elif b - a > 30:
            tufts.append((a, b))
    assert len(tufts) == 3, f"Expected 3 lungs tufts, found {tufts}"

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_LUNG_TOP_HI, C_LUNG_TOP_MID,
        C_MINT_LT, C_MINT, C_TEAL, C_TEAL_DK,
        C_BLUSH, C_LUNG_CORAL_LT, C_LUNG_CORAL, C_LUNG_CORAL_MID,
    ]
    sheet = Image.new("RGBA", (96, 24), TRANS)
    targets = [(28, 19), (30, 22), (28, 19)]
    for i, ((x0, x1), (tw, th)) in enumerate(zip(tufts, targets)):
        sub = cut.crop((x0, 0, x1, h))
        sub = sub.crop(sub.getbbox())
        sc = min(tw / sub.width, th / sub.height)
        nw = max(12, int(round(sub.width * sc)))
        nh = max(10, int(round(sub.height * sc)))
        spr = sample_grid_clean(sub, nw, nh, allowed, alpha_thresh=105, boost_outline=0.28)
        spr = despike_rgba(remove_orphans(spr))

        fr = Image.new("RGBA", (32, 24), TRANS)
        fr.paste(spr, ((32 - nw) // 2, 24 - nh), spr)
        fr = ensure_outline(fr, C_OUTLINE)
        fbb = fr.getbbox()
        if fbb and fbb[3] < 24:
            tmp = Image.new("RGBA", (32, 24), TRANS)
            tmp.paste(fr, (0, 24 - fbb[3]))
            fr = tmp
        sheet.paste(fr, (i * 32, 0))

    out = os.path.join(THEME_DIR, "moss.png")
    sheet.save(out)
    save_inspect_4x(sheet, "lungs_moss", scale=4, frame_w=32)
    verify_asset(out, 96, 24)


def build_lungs_all():
    build_lungs_sky()
    build_lungs_terrain()
    build_lungs_ledge()
    build_lungs_moss()

    # Ground fill (bone.png 256x256 seamless)
    lungs_bone_ramp = [
        C_BLUSH, C_LUNG_CORAL_LT, C_LUNG_CORAL, C_LUNG_CORAL_MID, C_LUNG_CORAL_DK, C_ROSE,
    ]
    make_seamless_bone_256(
        os.path.join(RAW_B_DIR, "lungs_bone_raw.jpg"),
        os.path.join(THEME_DIR, "bone.png"),
        lungs_bone_ramp,
        "lungs_bone",
    )

    # Far parallax (1280x200 non-mirrored seamless)
    far_allowed = [
        C_LUNG_CLOUD, C_LUNG_FAR_LT, C_LUNG_FAR_MID, C_LUNG_FAR_ROSE, C_LUNG_FAR_DK, C_LUNG_NEAR_LT, C_LUNG_SKY_MID,
    ]
    build_panoramic_layer(
        os.path.join(RAW_B_DIR, "lungs_far_a_raw.jpg"),
        os.path.join(RAW_B_DIR, "lungs_far_b_raw.jpg"),
        os.path.join(THEME_DIR, "far.png"),
        height=200,
        peak_a=184,
        peak_b=190,
        allowed=far_allowed,
        fallback_col=C_LUNG_FAR_LT,
        sky_preview_col=C_LUNG_SKY_MID,
        inspect_name="lungs_far",
        trim_a=0.04,
        trim_b=0.04,
    )

    # Near parallax (1280x280 non-mirrored seamless)
    near_allowed = [
        C_WHITE, C_LUNG_NEAR_LT, C_LUNG_NEAR_MID, C_LUNG_NEAR_DK, C_LUNG_NEAR_NET, C_LAV_LT,
    ]
    build_panoramic_layer(
        os.path.join(RAW_B_DIR, "lungs_near_a_raw.jpg"),
        os.path.join(RAW_B_DIR, "lungs_near_b_raw.jpg"),
        os.path.join(THEME_DIR, "near.png"),
        height=280,
        peak_a=248,
        peak_b=262,
        allowed=near_allowed,
        fallback_col=C_LUNG_NEAR_MID,
        sky_preview_col=C_LUNG_SKY_MID,
        inspect_name="lungs_near",
        trim_a=0.14,
        trim_b=0.14,
    )

    # Combined bone + terrain overlay verification block!
    bone = Image.open(os.path.join(THEME_DIR, "bone.png")).convert("RGBA")
    terr = Image.open(os.path.join(THEME_DIR, "terrain.png")).convert("RGBA")
    gb = Image.new("RGBA", (32 * 8, 32 * 4), rgba(C_LUNG_SKY_BOT))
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
        os.path.join(RAW_B_DIR, "inspect_lungs_ground_block.png")
    )
    print("ALL 7 LUNGS THEME FILES BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    build_lungs_all()
