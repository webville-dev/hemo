#!/usr/bin/env python3
"""Build all 7 files for the 'wound' theme in web/assets/wound/:
sky.png, far.png, near.png, bone.png, terrain.png, ledge.png, moss.png.
Theme: Outdoors at last. Big golden evening sky seen past a coral cliff, fibrin ropes like rigging, caramel scab crust as ground.
"""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_c import (
    WOUND_DIR,
    RAW_C_DIR,
    TRANS,
    rgba,
    nearest_color,
    remove_orphans,
    ensure_outline_c,
    despike_rgba,
    save_inspect_4x,
    verify_png_basic,
    C_OUTLINE, C_PLUM, C_WHITE, C_CREAM,
    C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    C_SCAB_HI, C_SCAB_TOP, C_SCAB_LT, C_SCAB_MID, C_SCAB_DK, C_SCAB_DEEP, C_SCAB_UND,
    C_ESKY_HI, C_ESKY_LT, C_ESKY_MID, C_ESKY_WARM, C_ESKY_HORIZ,
    C_EFAR_LT, C_EFAR_MID, C_EFAR_DK,
    C_CLIFF_HI, C_CLIFF_LT, C_CLIFF_MID, C_CLIFF_DK,
    C_FIB_HI, C_FIB_MID, C_FIB_DK,
)


# ==============================================================================
# 1. WOUND/SKY.PNG (640x360 OPAQUE)
#    Big golden evening sky with warm sunlit bands, soft setting sun & stylized 16-bit clouds
# ==============================================================================
def build_wound_sky():
    os.makedirs(WOUND_DIR, exist_ok=True)
    W, H = 640, 360
    im = Image.new("RGB", (W, H), C_ESKY_MID)
    d = ImageDraw.Draw(im)

    # Clean, calm, flat 16-bit sunlit golden evening bands brightening smoothly toward the sunset horizon!
    d.rectangle([0, 0,   W - 1, 92],  fill=C_ESKY_WARM)   # Warm golden-apricot upper evening sky
    d.rectangle([0, 93,  W - 1, 164], fill=C_ESKY_MID)    # Rich butter-gold upper-mid sky
    d.rectangle([0, 165, W - 1, 232], fill=C_ESKY_LT)     # Luminous pale golden lower-mid sky
    d.rectangle([0, 233, W - 1, H - 1], fill=C_ESKY_HI)   # Bright golden sunset glow behind horizon

    # Soft luminous golden setting sun sitting high in the upper-right outdoor sky (always brighter than sky behind it!)
    sx, sy = 468, 126
    d.ellipse([sx - 66, sy - 66, sx + 66, sy + 66], fill=C_ESKY_LT)
    d.ellipse([sx - 44, sy - 44, sx + 44, sy + 44], fill=C_ESKY_HI)
    d.ellipse([sx - 26, sy - 26, sx + 26, sy + 26], fill=C_WHITE)

    # Stylized flat-bottomed 16-bit golden evening clouds (matching Stage 1 sky.png craft!)
    def draw_evening_cloud(x0: int, y0: int, spans: list[tuple[int, int, int]]):
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx + 3, y0 + dy + 2, x0 + dx + cw - 2, y0 + dy + 4], fill=C_ESKY_HORIZ)
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx, y0 + dy, x0 + dx + cw - 1, y0 + dy + 2], fill=C_ESKY_HI)
        dx0, dy0, cw0 = spans[0]
        d.rectangle([x0 + dx0 + 2, y0 + dy0, x0 + dx0 + cw0 - 3, y0 + dy0], fill=C_WHITE)

    draw_evening_cloud(24, 42, [(22, 0, 34), (10, 3, 62), (0, 6, 94), (18, 9, 58)])
    draw_evening_cloud(148, 86, [(16, 0, 26), (4, 3, 52), (0, 6, 70), (22, 9, 32)])
    draw_evening_cloud(256, 32, [(30, 0, 38), (14, 3, 74), (0, 6, 112), (24, 9, 72), (52, 12, 32)])
    draw_evening_cloud(394, 72, [(18, 0, 28), (6, 3, 56), (0, 6, 78), (22, 9, 38)])
    draw_evening_cloud(524, 46, [(20, 0, 30), (6, 3, 62), (0, 6, 88), (16, 9, 50)])
    # Delicate low sunlit horizon cloud ribbons near the setting sun
    draw_evening_cloud(328, 134, [(14, 0, 30), (0, 3, 68), (18, 6, 34)])
    draw_evening_cloud(512, 122, [(12, 0, 26), (0, 3, 58), (14, 6, 28)])

    out = os.path.join(WOUND_DIR, "sky.png")
    im.save(out)
    im.save(os.path.join(RAW_C_DIR, "inspect_wound_sky.png"))
    verify_png_basic(out, 640, 360, opaque=True, max_colors=16)


# ==============================================================================
# SHARED SEAMLESS NON-MIRRORED PANORAMA HELPERS (for far.png & near.png)
# ==============================================================================
def remove_chroma_green_strict(im: Image.Image, preserve_yellow: bool = False) -> Image.Image:
    """Remove strictly pure chroma green (#00FF00) sky & arch holes while keeping warm coral & yellow fibrin ropes intact!"""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if preserve_yellow:
                # Fibrin ropes are warm pale yellow-cream (high R & high G, low-mid B).
                # Chroma green sky has very low R relative to G! Only key where G strongly beats R AND B!
                if g > 110 and g > r * 1.42 and g > b * 1.30:
                    mask[y][x] = True
            else:
                if g > 110 and g > max(r, b) * 1.24:
                    mask[y][x] = True

    # Erode 1px greenish anti-alias fringe bordering pure green sky
    for _ in range(1 if preserve_yellow else 2):
        to_mark = []
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    r, g, b = px[x, y]
                    thresh = (g > r * 1.18 and g > b + 28) if preserve_yellow else (g > min(r, b) + 18 and g >= r * 0.90)
                    if thresh:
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
                # If a thin fibrin rope pixel picked up slight green bleed, pull G <= R so it maps to warm cream-gold!
                if preserve_yellow and g > r and r > 120:
                    g = r
                opx[x, y] = (r, g, b, 255)
    return out


def col_top_y(im: Image.Image, x: int) -> int:
    h = im.height
    px = im.load()
    for y in range(h):
        if px[x, y][3] > 0:
            return y
    return h


def prep_panorama_panel(
    raw_path: str,
    target_w: int,
    target_h: int,
    peak_h: int,
    bottom_trim_frac: float = 0.08,
    preserve_yellow: bool = False,
) -> Image.Image:
    raw = Image.open(raw_path)
    cut = remove_chroma_green_strict(raw, preserve_yellow=preserve_yellow)
    rw, rh = cut.size
    bb = cut.getbbox()
    y_top = max(0, bb[1])
    y_bot = int(rh * (1.0 - bottom_trim_frac))
    crop = cut.crop((0, y_top, rw, y_bot))

    nh = min(target_h - 4, peak_h)
    rgb_s = crop.convert("RGB").resize((target_w, nh), Image.Resampling.LANCZOS)
    a_s = crop.split()[3].resize((target_w, nh), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (target_w, target_h), TRANS)
    opx = out.load()
    rpx = rgb_s.load()
    apx = a_s.load()
    oy = target_h - nh
    a_cut = 110 if preserve_yellow else 135
    for y in range(nh):
        for x in range(target_w):
            if apx[x, y] >= a_cut:
                r, g, b = rpx[x, y]
                if not preserve_yellow and g > max(r, b) + 12:
                    continue
                if preserve_yellow and g > r * 1.25 and g > b + 25:
                    continue
                if preserve_yellow and g > r and r > 110:
                    g = r
                opx[x, oy + y] = (r, g, b, 255)
    return out


def blend_strip_seamless(panel_a: Image.Image, ax_start: int, panel_b: Image.Image, bx_start: int, width: int, fill_fallback) -> Image.Image:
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
            sy_a = min(h - 1, ya + dy)
            sy_b = min(h - 1, yb + dy)
            pa = apx[ax, sy_a]
            pb = bpx[bx, sy_b]
            if pa[3] > 0 and pb[3] > 0:
                r = int(round((1.0 - s) * pa[0] + s * pb[0]))
                g = int(round((1.0 - s) * pa[1] + s * pb[1]))
                b = int(round((1.0 - s) * pa[2] + s * pb[2]))
                opx[i, y] = (r, g, b, 255)
            elif pa[3] > 0 and s < 0.5:
                opx[i, y] = pa
            elif pb[3] > 0 and s >= 0.5:
                opx[i, y] = pb
            else:
                opx[i, y] = rgba(fill_fallback)
    return out


def quantize_panorama(im: Image.Image, allowed: list[tuple[int, int, int]]) -> Image.Image:
    w, h = im.size
    px = im.load()
    out = Image.new("RGBA", (w, h), TRANS)
    opx = out.load()
    cache = {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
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
    return out


# ==============================================================================
# 2. WOUND/FAR.PNG (1280x200, transparent above, SEAMLESS NON-MIRRORED)
#    Pale sunlit distant golden-evening hills, meadows, distant fence & sunset trees
# ==============================================================================
def build_wound_far():
    # Generous 96px overlap blend on BOTH joins so left & right sunset valleys merge invisibly with ZERO seam!
    B = 96
    PW = 640 + B  # 736px
    H = 200
    panel_a = prep_panorama_panel(os.path.join(RAW_C_DIR, "wound_far_left_raw.jpg"),  PW, H, peak_h=172, bottom_trim_frac=0.06)
    panel_b = prep_panorama_panel(os.path.join(RAW_C_DIR, "wound_far_right_raw.jpg"), PW, H, peak_h=174, bottom_trim_frac=0.06)

    # Gently harmonize the bottom 36 rows of both panels in continuous RGB before stitching so ground mist matches seamlessly!
    for pan in (panel_a, panel_b):
        ppx = pan.load()
        for y in range(H - 36, H):
            wt = ((y - (H - 36)) / 36.0) ** 1.4 * 0.58
            for x in range(PW):
                r, g, b, a = ppx[x, y]
                if a > 0:
                    ppx[x, y] = (
                        int(round(r * (1 - wt) + C_EFAR_MID[0] * wt)),
                        int(round(g * (1 - wt) + C_EFAR_MID[1] * wt)),
                        int(round(b * (1 - wt) + C_EFAR_MID[2] * wt)),
                        255,
                    )

    canvas = Image.new("RGBA", (1280, H), TRANS)
    canvas.paste(panel_a.crop((B, 0, 640, H)), (0, 0))
    canvas.paste(blend_strip_seamless(panel_a, 640, panel_b, 0, B, C_EFAR_LT), (640 - B, 0))
    canvas.paste(panel_b.crop((B, 0, 640, H)), (640, 0))
    canvas.paste(blend_strip_seamless(panel_b, 640, panel_a, 0, B, C_EFAR_LT), (1280 - B, 0))

    far_allowed = [C_ESKY_HI, C_ESKY_LT, C_ESKY_MID, C_ESKY_WARM, C_ESKY_HORIZ, C_EFAR_LT, C_EFAR_MID, C_EFAR_DK]
    far = quantize_panorama(canvas, far_allowed)

    # Ensure bottom row solid & zero transparent pinholes inside terrain
    fpx = far.load()
    for x in range(1280):
        ty = col_top_y(far, x)
        for y in range(ty + 6, H):
            if fpx[x, y][3] == 0:
                fpx[x, y] = rgba(C_EFAR_MID)

    out = os.path.join(WOUND_DIR, "far.png")
    far.save(out)
    verify_png_basic(out, 1280, 200, opaque=False, max_colors=12)

    # Save 2x wide seamless inspection over golden sky!
    twice = Image.new("RGB", (2560, H), C_ESKY_LT)
    twice.paste(far, (0, 0), far)
    twice.paste(far, (1280, 0), far)
    twice.save(os.path.join(RAW_C_DIR, "inspect_wound_far_2x.png"))
    t0, t1 = col_top_y(far, 0), col_top_y(far, 1279)
    print(f"  wound/far.png wrap ridge delta: {abs(t0 - t1)}px (y={t1} -> y={t0})")


# ==============================================================================
# 3. WOUND/NEAR.PNG (1280x280, transparent sky & arches, SEAMLESS NON-MIRRORED)
#    Pale sunlit coral tissue cliffs & creamy-gold fibrin rigging ropes
# ==============================================================================
def build_wound_near():
    B = 48
    PW = 640 + B  # 688px
    H = 280
    panel_a = prep_panorama_panel(os.path.join(RAW_C_DIR, "wound_near_left_raw.jpg"),  PW, H, peak_h=248, bottom_trim_frac=0.06, preserve_yellow=True)
    panel_b = prep_panorama_panel(os.path.join(RAW_C_DIR, "wound_near_right_raw.jpg"), PW, H, peak_h=238, bottom_trim_frac=0.06, preserve_yellow=True)

    canvas = Image.new("RGBA", (1280, H), TRANS)
    canvas.paste(panel_a.crop((B, 0, 640, H)), (0, 0))
    canvas.paste(blend_strip_seamless(panel_a, 640, panel_b, 0, B, C_CLIFF_LT), (640 - B, 0))
    canvas.paste(panel_b.crop((B, 0, 640, H)), (640, 0))
    canvas.paste(blend_strip_seamless(panel_b, 640, panel_a, 0, B, C_CLIFF_LT), (1280 - B, 0))

    near_allowed = [
        C_CLIFF_HI, C_CLIFF_LT, C_CLIFF_MID, C_CLIFF_DK,
        C_FIB_HI, C_FIB_MID, C_FIB_DK,
    ]
    near = quantize_panorama(canvas, near_allowed)

    # Clean dark sky-facing JPEG fringe on coral ridge edges into sunlit coral rim, and ensure bottom row solid!
    npx = near.load()
    for y in range(1, H - 1):
        for x in range(1280):
            if npx[x, y][3] == 0:
                continue
            if npx[x, y - 1][3] == 0 and npx[x, y][:3] == C_CLIFF_DK:
                npx[x, y] = rgba(C_CLIFF_LT)
    for x in range(1280):
        if npx[x, H - 1][3] == 0:
            npx[x, H - 1] = rgba(C_CLIFF_LT)

    out = os.path.join(WOUND_DIR, "near.png")
    near.save(out)
    verify_png_basic(out, 1280, 280, opaque=False, max_colors=12)

    twice = Image.new("RGB", (2560, H), C_ESKY_LT)
    twice.paste(near, (0, 0), near)
    twice.paste(near, (1280, 0), near)
    twice.save(os.path.join(RAW_C_DIR, "inspect_wound_near_2x.png"))
    t0, t1 = col_top_y(near, 0), col_top_y(near, 1279)
    print(f"  wound/near.png wrap ridge delta: {abs(t0 - t1)}px (y={t1} -> y={t0})")


# ==============================================================================
# 4. WOUND/BONE.PNG (256x256 OPAQUE, SEAMLESS X & Y)
#    Warm toasted caramel scab crust interior texture
# ==============================================================================
def build_wound_bone():
    raw = Image.open(os.path.join(RAW_C_DIR, "wound_bone_raw.jpg")).convert("RGB")
    im = raw.resize((256, 256), Image.Resampling.LANCZOS)
    px = im.load()

    # Smooth periodic toroidal cosine ramp correction across 20px border so X and Y wrap with ZERO seam!
    blend_w = 20
    tmp = im.copy()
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

    # Quantize onto calm rich caramel scab interior ramp (6 colors — no pure outline black so sprites pop!)
    scab_ramp = [C_SCAB_TOP, C_SCAB_LT, C_SCAB_MID, C_SCAB_DK, C_SCAB_DEEP, C_SCAB_UND]
    out_im = Image.new("RGB", (256, 256))
    opx = out_im.load()
    cache = {}
    for y in range(256):
        for x in range(256):
            c = bpx[x, y]
            bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color(c, scab_ramp)
                cache[bk] = qc
            opx[x, y] = qc

    # Toroidal despike for crisp flat pixel-art crust clusters
    qpx = out_im.load()
    clean = out_im.copy()
    cpx = clean.load()
    for y in range(256):
        for x in range(256):
            me = qpx[x, y]
            nbrs = [qpx[(x - 1) % 256, y], qpx[(x + 1) % 256, y], qpx[x, (y - 1) % 256], qpx[x, (y + 1) % 256]]
            if me not in nbrs:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    cpx[x, y] = top_n

    out_path = os.path.join(WOUND_DIR, "bone.png")
    clean.save(out_path)
    verify_png_basic(out_path, 256, 256, opaque=True, max_colors=8)

    # Save 3x2 tiled verification!
    t3x2 = Image.new("RGB", (256 * 3, 256 * 2))
    for ty in range(2):
        for tx in range(3):
            t3x2.paste(clean, (tx * 256, ty * 256))
    t3x2.save(os.path.join(RAW_C_DIR, "inspect_wound_bone_3x2.png"))


# ==============================================================================
# 5. WOUND/TERRAIN.PNG (384x32 = 12 frames of 32x32, edge-only overlay!)
#    Walkable top edge clearly lighter golden-cream caramel crust!
#    Frames 5, 6, 8 strictly 100% transparent!
# ==============================================================================
def build_wound_terrain():
    def make_tile(top=False, top_var=0, left=False, right=False, bot=False, bot_var=0) -> Image.Image:
        im = Image.new("RGBA", (32, 32), TRANS)
        if not (top or left or right or bot):
            return im
        px = im.load()

        # Broad organic wavy caramel crust lip depth (pinned at 7px at x=0 and x=31 so top tiles join seamlessly!)
        if top_var == 0:
            top_off = [0, 0, 0, 1, 1, 2, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0]
        else:
            top_off = [0, 0, -1, -1, -1, 0, 0, 1, 1, 2, 1, 1, 0, 0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0, 1, 0, 0, 0]
        top_d = [7 + o for o in top_off]

        left_w  = [4 + o for o in [0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0]]
        right_w = [4 + o for o in [0, 0, -1, -1, 0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, 0, 0, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0, 0]]

        if bot_var == 0:
            bot_off = [0, 0, 1, 2, 2, 1, 1, 0, -1, -1, 0, 1, 2, 3, 2, 1, 0, 0, -1, -1, 0, 1, 2, 2, 1, 0, -1, 0, 1, 1, 0, 0]
        else:
            bot_off = [0, 0, -1, -1, 0, 1, 2, 2, 1, 0, -1, -1, 0, 1, 1, 2, 2, 1, 0, -1, 0, 1, 2, 3, 2, 1, 0, 0, -1, 0, 0, 0]
        bot_h = [6 + o for o in bot_off]

        # 1. Left lit caramel wall
        if left:
            for y in range(32):
                w = left_w[y]
                px[0, y] = rgba(C_OUTLINE)
                for x in range(1, w):
                    if x == 1:
                        col = C_SCAB_TOP
                    elif x == 2:
                        col = C_SCAB_LT if (y % 4 != 0) else C_SCAB_TOP
                    else:
                        col = C_SCAB_MID if ((x + y) % 3 == 0) else C_SCAB_LT
                    px[x, y] = rgba(col)

        # 2. Right shaded cinnamon wall
        if right:
            for y in range(32):
                w = right_w[y]
                px[31, y] = rgba(C_OUTLINE)
                for dx in range(1, w):
                    x = 31 - dx
                    if dx == 1:
                        col = C_SCAB_DEEP if (y % 4 == 0) else C_SCAB_DK
                    elif dx == 2:
                        col = C_SCAB_DK if (y % 3 == 0) else C_SCAB_MID
                    else:
                        col = C_SCAB_MID
                    px[x, y] = rgba(col)

        # 3. Clearly lighter walkable golden-cream caramel crust TOP!
        if top:
            for x in range(32):
                d = top_d[x]
                px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_SCAB_UND)
                for y in range(1, d):
                    if (left and x == 0) or (right and x == 31):
                        continue
                    if y == 1:
                        col = C_SCAB_HI
                    elif y == 2:
                        col = C_SCAB_HI if ((x + y) % 4 != 0) else C_SCAB_TOP
                    elif y <= d - 3:
                        col = C_SCAB_TOP
                    elif y == d - 2:
                        col = C_SCAB_TOP if ((x * 3 + y) % 4 == 0) else C_SCAB_LT
                    else:
                        col = C_SCAB_LT if ((x + y) % 3 != 0) else C_SCAB_MID
                    if right and x >= 29 and y >= 2:
                        col = C_SCAB_LT if x == 29 else C_SCAB_MID
                    px[x, y] = rgba(col)
            if left:
                px[1, 1] = rgba(C_SCAB_UND)
            if right:
                px[30, 1] = rgba(C_OUTLINE)

        # 4. Ragged dark plum-caramel UNDERSIDE
        if bot:
            for x in range(32):
                h = bot_h[x]
                if left and x <= 5:
                    h = max(h, 8 - x // 2)
                if right and x >= 26:
                    h = max(h, 8 - (31 - x) // 2)
                ys = 32 - h
                px[x, 31] = rgba(C_OUTLINE)
                for y in range(ys, 31):
                    if (left and x == 0) or (right and x == 31):
                        px[x, y] = rgba(C_OUTLINE)
                        continue
                    db = 31 - y
                    if db == 1:
                        col = C_OUTLINE if ((x + bot_var) % 7 == 0) else C_SCAB_UND
                    elif db == 2:
                        col = C_SCAB_UND if (x % 4 != 0) else C_PLUM
                    elif db == 3:
                        col = C_SCAB_DEEP if (x % 5 != 0) else C_SCAB_UND
                    elif db <= h - 3:
                        col = C_SCAB_DK if db == 4 else C_SCAB_DEEP
                    else:
                        col = C_SCAB_DK if ((x + y) % 3 != 0) else C_SCAB_MID
                    px[x, y] = rgba(col)
            if left:
                px[1, 30] = rgba(C_OUTLINE)
            if right:
                px[30, 30] = rgba(C_OUTLINE)

        return im

    tiles = [
        make_tile(top=True, top_var=0, left=True),   # 0: TL
        make_tile(top=True, top_var=0),              # 1: top A
        make_tile(top=True, top_var=1),              # 2: top B
        make_tile(top=True, top_var=1, right=True),  # 3: TR
        make_tile(left=True),                        # 4: left wall
        make_tile(),                                 # 5: inside A (empty)
        make_tile(),                                 # 6: inside B (empty)
        make_tile(right=True),                       # 7: right wall
        make_tile(),                                 # 8: inside C (empty)
        make_tile(left=True, bot=True, bot_var=0),   # 9: underside left
        make_tile(bot=True,  bot_var=1),             # 10: underside mid
        make_tile(right=True, bot=True, bot_var=0),  # 11: underside right
    ]
    sheet = Image.new("RGBA", (32 * 12, 32), TRANS)
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 32, 0))

    out = os.path.join(WOUND_DIR, "terrain.png")
    sheet.save(out)
    verify_png_basic(out, 384, 32, opaque=False, max_colors=12)
    save_inspect_4x(sheet, "wound_terrain", scale=3, frame_w=32)


# ==============================================================================
# 6. WOUND/LEDGE.PNG (96x24 = 3 frames of 32x24: left end, middle, right end)
#    Floating caramel scab & fibrin-woven crust ledge
# ==============================================================================
def build_wound_ledge():
    W, H = 32, 24

    def make_ledge_piece(is_left: bool, is_right: bool) -> Image.Image:
        im = Image.new("RGBA", (W, H), TRANS)
        px = im.load()

        # Bottom organic contour pinned at y=18 at x=0 and x=31 so left + mid*N + right join with ZERO seam!
        bot_y = [18, 18, 19, 19, 20, 20, 21, 20, 19, 19, 18, 19, 20, 21, 21, 20,
                 19, 19, 20, 20, 21, 20, 19, 18, 19, 19, 20, 20, 19, 19, 18, 18]
        for x in range(W):
            if is_left and x < 3:
                continue
            if is_right and x > 28:
                continue
            # Taper outer ends gracefully into rounded crusty caps
            yt = 1
            yb = bot_y[x]
            if is_left and x < 8:
                t = (8 - x) / 5.0
                yt = int(round(1 + 2.5 * (t ** 1.6)))
                yb = int(round(yb - 5.5 * (t ** 1.6)))
            elif is_right and x > 23:
                t = (x - 23) / 5.0
                yt = int(round(1 + 2.5 * (t ** 1.6)))
                yb = int(round(yb - 5.5 * (t ** 1.6)))

            if yb <= yt + 3:
                continue

            px[x, yt - 1] = rgba(C_OUTLINE)
            px[x, yb + 1] = rgba(C_OUTLINE)
            for y in range(yt, yb + 1):
                dy = y - yt
                if dy == 0:
                    col = C_SCAB_HI
                elif dy == 1:
                    col = C_SCAB_HI if (x % 4 != 0) else C_SCAB_TOP
                elif dy <= 3:
                    col = C_SCAB_TOP
                elif dy == 4:
                    col = C_SCAB_LT
                elif y >= yb - 1:
                    col = C_SCAB_UND if y == yb else C_SCAB_DEEP
                elif y >= yb - 3:
                    col = C_SCAB_DK
                else:
                    # Clean organic flaky caramel crust plates (zero noisy scattered dots!)
                    px[x, y] = rgba(C_SCAB_MID)

        # Paint clean overlapping caramel crust nodules (wrapping mod 32 so left/mid/right join seamlessly!)
        nodules = [(0.0, 11.5, 5.4, 3.6), (11.0, 12.0, 5.2, 3.6), (22.0, 11.5, 5.5, 3.8)]
        for (cx, cy, rx, ry) in nodules:
            for y in range(6, 17):
                for x in range(W):
                    if is_left and x < 6:
                        continue
                    if is_right and x > 25:
                        continue
                    if px[x, y][3] == 0 or px[x, y][:3] in (C_OUTLINE, C_SCAB_UND, C_SCAB_DEEP):
                        continue
                    dx = ((x - cx + 16.0) % 32.0) - 16.0
                    dy = y - cy
                    d = (dx / rx) ** 2 + (dy / ry) ** 2
                    if d <= 1.0:
                        if dy < -ry * 0.25:
                            px[x, y] = rgba(C_SCAB_LT)
                        elif dy > ry * 0.45 or d > 0.78:
                            px[x, y] = rgba(C_SCAB_DK)
                        else:
                            px[x, y] = rgba(C_SCAB_MID)

        # One clean subtle golden fibrin binding strand running smoothly near the lower rim (y=14..15)
        for x in range(6 if is_left else 0, 26 if is_right else W):
            sy = 14 + (1 if ((x // 4) % 2 == 0) else 0)
            if px[x, sy][3] > 0 and px[x, sy][:3] not in (C_OUTLINE, C_SCAB_UND):
                px[x, sy] = rgba(C_FIB_MID if (x % 3 != 0) else C_FIB_HI)

        # Crisp dark plum outline on outer rounded left/right ends ONLY (leave inner join edges open!)
        p = im.load()
        for y in range(H):
            for x in range(W):
                if p[x, y][3] == 0:
                    if (is_left and x < 8) or (is_right and x > 23):
                        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            nx, ny = x + ox, y + oy
                            if 0 <= nx < W and 0 <= ny < H and p[nx, ny][3] > 0 and p[nx, ny][:3] != C_OUTLINE:
                                p[x, y] = rgba(C_OUTLINE)
                                break
        return im

    f0 = make_ledge_piece(True, False)
    f1 = make_ledge_piece(False, False)
    f2 = make_ledge_piece(False, True)

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))
    sheet.paste(f2, (W * 2, 0))

    out = os.path.join(WOUND_DIR, "ledge.png")
    sheet.save(out)
    verify_png_basic(out, 96, 24, opaque=False, max_colors=12)
    save_inspect_4x(sheet, "wound_ledge", scale=4, frame_w=32)


# ==============================================================================
# 7. WOUND/MOSS.PNG (96x24 = 3 frames of 32x24, bottom-aligned at y=24)
#    Wound ground decorations: fibrin silk tufts, golden platelet sprouts, coral-fibrin knots
# ==============================================================================
def build_wound_moss():
    W, H = 32, 24

    def draw_blade(im, x0, y0, dx_top, dy_top, col_main, col_hi, col_sh, thick=2):
        steps = max(abs(dx_top), abs(dy_top), 1) * 2
        px = im.load()
        for i in range(steps + 1):
            t = i / steps
            # Graceful organic curve
            x = x0 + dx_top * (t ** 1.25)
            y = y0 + dy_top * t
            r = max(0.6, thick * (1.0 - 0.55 * t))
            for oy in range(-int(r) - 1, int(r) + 2):
                for ox in range(-int(r) - 1, int(r) + 2):
                    if ox * ox + oy * oy <= r * r:
                        gx, gy = int(round(x + ox)), int(round(y + oy))
                        if 1 <= gx < W - 1 and 1 <= gy < H - 1:
                            col = col_hi if (t > 0.65 or oy < 0) else (col_sh if oy > 0 else col_main)
                            px[gx, gy] = rgba(col)

    # Frame 0: Plump golden-cream fibrin silk clump with tiny sunlit platelet beads!
    m0 = Image.new("RGBA", (W, H), TRANS)
    d0 = ImageDraw.Draw(m0)
    for (cx, cy, rx, ry, c1, c2) in [
        (11, 18, 6, 5, C_FIB_MID, C_FIB_HI),
        (20, 19, 6, 4, C_SCAB_LT, C_FIB_MID),
        (16, 15, 7, 5, C_FIB_MID, C_FIB_HI),
    ]:
        d0.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=rgba(c1))
        d0.ellipse([cx - rx + 1, cy - ry + 1, cx + rx - 2, cy], fill=rgba(c2))
    # Tiny golden platelet buds popping on top
    for (bx, by) in [(10, 12), (16, 9), (22, 13)]:
        d0.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=rgba(C_GOLD), outline=rgba(C_OUTLINE))
        m0.putpixel((bx - 1, by - 1), rgba(C_GOLD_LT))
    m0 = ensure_outline_c(m0, C_OUTLINE)
    # Anchor flush to bottom y=23
    bb0 = m0.getbbox()
    if bb0 and bb0[3] < H:
        tmp = Image.new("RGBA", (W, H), TRANS)
        tmp.paste(m0, (0, H - bb0[3]), m0)
        m0 = tmp

    # Frame 1: Sweeping pale golden-cream fibrin silk strands & sunlit tendrils!
    m1 = Image.new("RGBA", (W, H), TRANS)
    draw_blade(m1, 14, 22, -10, -11, C_FIB_MID, C_FIB_HI, C_SCAB_LT, thick=2.1)
    draw_blade(m1, 15, 22, -4,  -16, C_FIB_MID, C_WHITE,  C_FIB_DK,  thick=2.2)
    draw_blade(m1, 17, 22,  5,  -15, C_FIB_MID, C_FIB_HI, C_SCAB_LT, thick=2.1)
    draw_blade(m1, 18, 22, 11,  -10, C_SCAB_LT, C_FIB_MID, C_SCAB_MID, thick=1.9)
    # Tiny warm coral-gold anchor knot at base
    d1 = ImageDraw.Draw(m1)
    d1.ellipse([11, 19, 21, 23], fill=rgba(C_SCAB_MID))
    d1.ellipse([12, 19, 20, 21], fill=rgba(C_SCAB_LT))
    m1 = ensure_outline_c(m1, C_OUTLINE)
    bb1 = m1.getbbox()
    if bb1 and bb1[3] < H:
        tmp = Image.new("RGBA", (W, H), TRANS)
        tmp.paste(m1, (0, H - bb1[3]), m1)
        m1 = tmp

    # Frame 2: Graceful organic cluster of curling golden-cream fibrin silk tendrils & tiny sunlit coral crust buds!
    m2 = Image.new("RGBA", (W, H), TRANS)
    draw_blade(m2, 11, 22, -7, -10, C_SCAB_LT,  C_FIB_MID,  C_SCAB_MID, thick=1.8)
    draw_blade(m2, 15, 22, -2, -14, C_CLIFF_LT, C_CLIFF_HI, C_CLIFF_MID, thick=2.0)
    draw_blade(m2, 19, 22,  5, -12, C_FIB_MID,  C_FIB_HI,   C_SCAB_LT,  thick=1.9)
    draw_blade(m2, 23, 22,  6,  -8, C_CLIFF_LT, C_CLIFF_HI, C_CLIFF_MID, thick=1.8)
    d2 = ImageDraw.Draw(m2)
    # Cute tiny sunlit golden-coral bud droplets at stalk tips
    for (bx, by, c1, c2) in [(13, 8, C_GOLD, C_GOLD_LT), (24, 10, C_FIB_MID, C_WHITE), (5, 12, C_CLIFF_LT, C_CLIFF_HI)]:
        d2.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=rgba(c1))
        m2.putpixel((bx - 1, by - 1), rgba(c2))
    d2.ellipse([7, 19, 25, 23], fill=rgba(C_SCAB_MID))
    d2.ellipse([9, 19, 23, 21], fill=rgba(C_SCAB_LT))
    m2 = ensure_outline_c(m2, C_OUTLINE)
    bb2 = m2.getbbox()
    if bb2 and bb2[3] < H:
        tmp = Image.new("RGBA", (W, H), TRANS)
        tmp.paste(m2, (0, H - bb2[3]), m2)
        m2 = tmp

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    for i, m in enumerate([m0, m1, m2]):
        sheet.paste(m, (i * W, 0))

    out = os.path.join(WOUND_DIR, "moss.png")
    sheet.save(out)
    verify_png_basic(out, 96, 24, opaque=False, max_colors=16)
    save_inspect_4x(sheet, "wound_moss", scale=4, frame_w=32)


if __name__ == "__main__":
    build_wound_sky()
    build_wound_far()
    build_wound_near()
    build_wound_bone()
    build_wound_terrain()
    build_wound_ledge()
    build_wound_moss()
    print("ALL 7 wound theme files built!")
