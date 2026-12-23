#!/usr/bin/env python3
"""Build all 7 assets for the HEART CATHEDRAL theme in web/assets/heart/."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_a import (
    ASSETS_DIR,
    RAW_A_DIR,
    TRANS,
    rgba,
    nearest_color,
    flood_remove_bg,
    sample_clean,
    remove_orphans,
    despike_rgba,
    ensure_outer_outline,
    save_preview_4x,
    verify_png,
    C_OUTLINE,
    C_PLUM,
    C_WHITE,
    C_GOLD_LT,
    C_GOLD,
    C_GOLD_MID,
    H_SKY_GLOW,
    H_SKY_TOP,
    H_SKY_MID,
    H_SKY_LOW,
    H_FAR_GOLD,
    H_FAR_LT,
    H_FAR_MID,
    H_FAR_DK,
    H_NEAR_TEND_HI,
    H_NEAR_TEND_MD,
    H_NEAR_TEND_DK,
    H_NEAR_ARCH_LT,
    H_NEAR_ARCH_MD,
    H_NEAR_ARCH_DK,
    H_TOP_HI,
    H_TOP_MID,
    H_HALL_LT,
    H_HALL_MID,
    H_HALL_DK,
    H_HALL_DEEP,
    H_HALL_CAV,
    H_MOSS_HI,
    H_MOSS_LT,
    H_MOSS_MID,
    H_MOSS_DK,
)

HEART_DIR = os.path.join(ASSETS_DIR, "heart")
os.makedirs(HEART_DIR, exist_ok=True)


def remove_chroma_green_strict(im: Image.Image) -> Image.Image:
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if g > 105 and g > max(r, b) * 1.20:
                mask[y][x] = True
    for _ in range(2):
        to_mark = []
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    r, g, b = px[x, y]
                    if g > min(r, b) + 16 and g >= r * 0.88:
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


# ==============================================================================
# 1. SKY.PNG (640x360, OPAQUE): Warm cathedral light through glowing round windows
# ==============================================================================
def build_sky():
    W, H = 640, 360
    im = Image.new("RGB", (W, H), H_SKY_MID)
    px = im.load()

    # Warm sunlit apricot-gold cathedral vault sky (horizontal calm bands, zero dithering!)
    for y in range(H):
        for x in range(W):
            if y < 95:
                col = H_SKY_TOP
            elif y < 225:
                col = H_SKY_MID
            else:
                col = H_SKY_LOW
            px[x, y] = col

    # Soft diagonal warm golden sunbeams slanting smoothly down-right from three high round cathedral windows!
    oculi = [(146, 56, 26), (344, 46, 30), (528, 62, 24)]
    for y in range(H):
        for x in range(W):
            in_beam = False
            for (ox, oy, orad) in oculi:
                # Start cleanly from circle equator so beam tucks invisibly behind window rim (no top corners!)
                # and extend smoothly all the way down behind the cathedral skyline (no flat cutoff!)
                if y >= oy:
                    dy = y - oy
                    beam_cx = ox + 0.30 * dy
                    beam_hw = orad * 0.90 + 0.08 * dy
                    if abs(x - beam_cx) <= beam_hw:
                        in_beam = True
                        break
            if in_beam:
                cur = px[x, y]
                if cur == H_SKY_TOP:
                    px[x, y] = H_SKY_GLOW
                elif cur == H_SKY_MID:
                    px[x, y] = H_SKY_TOP
                elif cur == H_SKY_LOW:
                    px[x, y] = H_SKY_MID

    # Draw the 3 high luminous round cathedral rose/oculus windows (pale, low-contrast cathedral stone rims!)
    for (ox, oy, orad) in oculi:
        for y in range(oy - orad - 5, oy + orad + 6):
            for x in range(ox - orad - 5, ox + orad + 6):
                if not (0 <= x < W and 0 <= y < H):
                    continue
                d = math.hypot(x - ox, y - oy)
                if d <= orad - 4:
                    # Glowing warm cream-white window pane with delicate radial rose-window tracery spokes!
                    ang = math.atan2(y - oy, x - ox)
                    spoke = abs(math.sin(ang * 4.0)) < 0.095 and d > 6
                    ring = abs(d - (orad * 0.45)) < 1.1
                    if spoke or ring:
                        px[x, y] = H_FAR_GOLD
                    elif d < orad * 0.42:
                        px[x, y] = C_WHITE
                    else:
                        px[x, y] = H_SKY_GLOW
                elif d <= orad:
                    # Soft pale golden cathedral window frame (no harsh dark outline!)
                    px[x, y] = H_FAR_GOLD if (y < oy + 4) else H_FAR_LT
                elif d <= orad + 3.5:
                    # Subtle recessed warm halo rim
                    px[x, y] = H_FAR_LT if (y < oy) else H_SKY_MID

    out = os.path.join(HEART_DIR, "sky.png")
    im.save(out)
    im.save(os.path.join(RAW_A_DIR, "inspect_heart_sky.png"))
    verify_png(out, W, H, opaque=True)


# ==============================================================================
# SHARED HORIZONTAL NON-MIRRORED SEAMLESS STITCHER (1280px from two distinct panels)
# ==============================================================================
def col_top_y(im: Image.Image, x: int) -> int:
    h = im.height
    px = im.load()
    for y in range(h):
        if px[x, y][3] > 0:
            return y
    return h


def blend_horiz_strip(
    panel_a: Image.Image,
    ax_start: int,
    panel_b: Image.Image,
    bx_start: int,
    width: int,
    fill_col,
    preserve_holes: bool = False,
) -> Image.Image:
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
            elif not preserve_holes:
                opx[i, y] = rgba(fill_col)
    return out


def prep_horiz_panel(
    raw_path: str,
    target_w: int,
    target_h: int,
    peak_height: int,
    x_crop_frac: tuple[float, float] = (0.0, 1.0),
    bottom_trim_frac: float = 0.04,
) -> Image.Image:
    raw = Image.open(raw_path)
    cut = remove_chroma_green_strict(raw)
    rw, rh = cut.size
    x0 = int(round(rw * x_crop_frac[0]))
    x1 = int(round(rw * x_crop_frac[1]))
    sub = cut.crop((x0, 0, x1, rh))
    bb = sub.getbbox()
    y_top = max(0, bb[1])
    y_bot = int(rh * (1.0 - bottom_trim_frac))
    crop = sub.crop((0, y_top, sub.width, y_bot))

    nh = min(target_h - 4, peak_height)
    rgb_s = crop.convert("RGB").resize((target_w, nh), Image.Resampling.LANCZOS)
    a_s = crop.split()[3].resize((target_w, nh), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (target_w, target_h), TRANS)
    opx = out.load()
    rpx, apx = rgb_s.load(), a_s.load()
    oy = target_h - nh
    for y in range(nh):
        for x in range(target_w):
            if apx[x, y] >= 140:
                r, g, b = rpx[x, y]
                if g > max(r, b) + 10:
                    continue
                opx[x, oy + y] = (r, g, b, 255)
    return out


# ==============================================================================
# 2. FAR.PNG (1280x200, SEAMLESS LEFT-TO-RIGHT, NON-MIRRORED)
#    Distant coral & terracotta cathedral halls, gold arches, glowing round windows
# ==============================================================================
def build_far():
    B = 48
    PW = 640 + B  # 688px
    H = 200

    # Distinct crops so bottom colonnades & skyline towers vary continuously across all 1280px (ZERO mirroring!)
    panel_a = prep_horiz_panel(
        os.path.join(RAW_A_DIR, "heart_far_a_raw.jpg"),
        PW, H, peak_height=168, x_crop_frac=(0.0, 0.92), bottom_trim_frac=0.06
    )
    panel_b = prep_horiz_panel(
        os.path.join(RAW_A_DIR, "heart_far_b_raw.jpg"),
        PW, H, peak_height=188, x_crop_frac=(0.08, 1.0), bottom_trim_frac=0.02
    )

    canvas = Image.new("RGBA", (1280, H), TRANS)
    canvas.paste(panel_a.crop((B, 0, 640, H)), (0, 0))
    canvas.paste(blend_horiz_strip(panel_a, 640, panel_b, 0, B, H_FAR_LT), (640 - B, 0))
    canvas.paste(panel_b.crop((B, 0, 640, H)), (640, 0))
    canvas.paste(blend_horiz_strip(panel_b, 640, panel_a, 0, B, H_FAR_LT), (1280 - B, 0))

    far_allowed = [H_SKY_GLOW, H_SKY_TOP, H_FAR_GOLD, H_FAR_LT, H_FAR_MID, H_FAR_DK]
    out_im = Image.new("RGBA", (1280, H), TRANS)
    cpx = canvas.load()
    opx = out_im.load()
    cache = {}
    for y in range(H):
        for x in range(1280):
            r, g, b, a = cpx[x, y]
            if a < 128:
                continue
            bk = (r >> 2, g >> 2, b >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color((r, g, b), far_allowed)
                cache[bk] = qc
            opx[x, y] = rgba(qc)

    out_im = despike_rgba(out_im, wrap_x=True, wrap_y=False)
    out_im = remove_orphans(out_im)

    # Brighten any dark green-edge artifact strictly on sky-facing upper contour & ensure solid bottom row
    for y in range(1, H):
        for x in range(1280):
            if opx[x, y][3] > 0 and opx[x, y - 1][3] == 0 and opx[x, y][:3] == H_FAR_DK:
                opx[x, y] = rgba(H_FAR_LT)
    for x in range(1280):
        if opx[x, H - 1][3] == 0:
            opx[x, H - 1] = rgba(H_FAR_MID)

    out = os.path.join(HEART_DIR, "far.png")
    out_im.save(out)
    verify_png(out, 1280, H)

    # Inspections: 1x full + 2x-wide + close-up of BOTH joins!
    vis = Image.new("RGB", (1280, H), H_SKY_MID)
    vis.paste(out_im, (0, 0), out_im)
    vis.save(os.path.join(RAW_A_DIR, "inspect_heart_far.png"))

    twice = Image.new("RGB", (2560, H), H_SKY_MID)
    twice.paste(out_im, (0, 0), out_im)
    twice.paste(out_im, (1280, 0), out_im)
    j1 = twice.crop((520, 0, 720, H))
    j2 = twice.crop((1180, 0, 1380, H))
    joins = Image.new("RGB", (412, H), (80, 70, 80))
    joins.paste(j1, (0, 0)); joins.paste(j2, (212, 0))
    joins.resize((824, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_A_DIR, "inspect_heart_far_joins.png"))


# ==============================================================================
# 3. NEAR.PNG (1280x280, SEAMLESS LEFT-TO-RIGHT, NON-MIRRORED)
#    Pale ivory tendon strings like organ pipes + warm coral-gold arches!
# ==============================================================================
def build_near():
    B = 48
    PW = 640 + B  # 688px
    H = 280

    # Use Panel A's left 64% (ends cleanly in low open valley!) + Panel B's 0.04..0.96 (starts & ends in gentle low arches!)
    # and preserve_holes=True so open arch cutouts stay crisp & transparent with ZERO solid fill blocks!
    panel_a = prep_horiz_panel(
        os.path.join(RAW_A_DIR, "heart_near_a_raw.jpg"),
        PW, H, peak_height=242, x_crop_frac=(0.0, 0.63), bottom_trim_frac=0.02
    )
    panel_b = prep_horiz_panel(
        os.path.join(RAW_A_DIR, "heart_near_b_raw.jpg"),
        PW, H, peak_height=256, x_crop_frac=(0.04, 0.96), bottom_trim_frac=0.02
    )

    canvas = Image.new("RGBA", (1280, H), TRANS)
    canvas.paste(panel_a.crop((B, 0, 640, H)), (0, 0))
    canvas.paste(blend_horiz_strip(panel_a, 640, panel_b, 0, B, H_NEAR_ARCH_LT, preserve_holes=True), (640 - B, 0))
    canvas.paste(panel_b.crop((B, 0, 640, H)), (640, 0))
    canvas.paste(blend_horiz_strip(panel_b, 640, panel_a, 0, B, H_NEAR_ARCH_LT, preserve_holes=True), (1280 - B, 0))

    near_allowed = [
        H_NEAR_TEND_HI, H_NEAR_TEND_MD, H_NEAR_TEND_DK,
        H_FAR_GOLD, H_NEAR_ARCH_LT, H_NEAR_ARCH_MD, H_NEAR_ARCH_DK,
    ]
    out_im = Image.new("RGBA", (1280, H), TRANS)
    cpx = canvas.load()
    opx = out_im.load()
    cache = {}
    for y in range(H):
        for x in range(1280):
            r, g, b, a = cpx[x, y]
            if a < 128:
                continue
            bk = (r >> 2, g >> 2, b >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color((r, g, b), near_allowed)
                cache[bk] = qc
            opx[x, y] = rgba(qc)

    out_im = despike_rgba(out_im, wrap_x=True, wrap_y=False)
    out_im = remove_orphans(out_im)

    # Clean sky-facing dark fringe artifacts & keep arch cutouts crisp
    for y in range(1, H):
        for x in range(1280):
            if opx[x, y][3] > 0 and opx[x, y - 1][3] == 0 and opx[x, y][:3] == H_NEAR_ARCH_DK:
                opx[x, y] = rgba(H_NEAR_ARCH_LT)

    out = os.path.join(HEART_DIR, "near.png")
    out_im.save(out)
    verify_png(out, 1280, H)

    vis = Image.new("RGB", (1280, H), H_SKY_MID)
    vis.paste(out_im, (0, 0), out_im)
    vis.save(os.path.join(RAW_A_DIR, "inspect_heart_near.png"))

    twice = Image.new("RGB", (2560, H), H_SKY_MID)
    twice.paste(out_im, (0, 0), out_im)
    twice.paste(out_im, (1280, 0), out_im)
    j1 = twice.crop((520, 0, 720, H))
    j2 = twice.crop((1180, 0, 1380, H))
    joins = Image.new("RGB", (412, H), (80, 70, 80))
    joins.paste(j1, (0, 0)); joins.paste(j2, (212, 0))
    joins.resize((824, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_A_DIR, "inspect_heart_near_joins.png"))


# ==============================================================================
# 4. BONE.PNG (256x256, OPAQUE, SEAMLESS BOTH WAYS)
#    Rich coral & terracotta cathedral sculpted stone with warm gold accents!
# ==============================================================================
def build_bone():
    raw = Image.open(os.path.join(RAW_A_DIR, "heart_bone_raw.jpg")).convert("RGB")
    im = raw.resize((256, 256), Image.Resampling.LANCZOS)
    px = im.load()

    blend_w = 14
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

    # Calm rich coral-terracotta + restrained warm gold capital ramp (6 tones!)
    hall_ramp = [H_TOP_MID, H_HALL_LT, H_HALL_MID, H_HALL_DK, H_HALL_DEEP, H_HALL_CAV]
    bone = Image.new("RGB", (256, 256))
    opx = bone.load()
    cache = {}
    for y in range(256):
        for x in range(256):
            c = bpx[x, y]
            bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color(c, hall_ramp)
                cache[bk] = qc
            opx[x, y] = qc

    clean = bone.copy()
    cpx = clean.load()
    for y in range(256):
        for x in range(256):
            me = opx[x, y]
            nbrs = [opx[(x - 1) % 256, y], opx[(x + 1) % 256, y], opx[x, (y - 1) % 256], opx[x, (y + 1) % 256]]
            if me not in nbrs:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    cpx[x, y] = top_n
    bone = clean

    out = os.path.join(HEART_DIR, "bone.png")
    bone.save(out)
    verify_png(out, 256, 256, opaque=True)

    t32 = Image.new("RGB", (256 * 3, 256 * 2))
    for ty in range(2):
        for tx in range(3):
            t32.paste(bone, (tx * 256, ty * 256))
    t32.save(os.path.join(RAW_A_DIR, "inspect_heart_bone_3x2.png"))


# ==============================================================================
# 5. TERRAIN.PNG (32x32, 12 frames -> 384x32): EDGES ONLY OVERLAY!
#    Walkable top edge clearly lighter (sunlit cream-gold cathedral cornice!)
# ==============================================================================
def build_terrain():
    def make_overlay_tile(top=False, top_variant=0, left=False, right=False, bot=False, bot_variant=0):
        im = Image.new("RGBA", (32, 32), TRANS)
        if not (top or left or right or bot):
            return im
        px = im.load()

        # Subtle scalloped architectural cornice molding for Heart Cathedral (pinned at x=0, x=31!)
        if top_variant == 0:
            top_off = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0]
        else:
            top_off = [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0]
        top_depth = [7 + o for o in top_off]

        left_w = [4 + o for o in [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0]]
        right_w = [4 + o for o in [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0]]

        # Cathedral underside corbel scallops (pinned at 6px at x=0 and x=31!)
        if bot_variant == 0:
            bot_off = [0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 1, 2, 2, 1, 0, 0]
        else:
            bot_off = [0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 0, 1, 2, 2, 2, 1, 0, 0, 1, 2, 1, 0, 0, 0]
        bot_h = [6 + o for o in bot_off]

        if left:
            for y in range(32):
                w = left_w[y]
                px[0, y] = rgba(C_OUTLINE)
                for x in range(1, w):
                    if x == 1:
                        col = H_TOP_MID
                    elif x == 2:
                        col = H_HALL_LT
                    else:
                        col = H_HALL_MID
                    px[x, y] = rgba(col)

        if right:
            for y in range(32):
                w = right_w[y]
                px[31, y] = rgba(C_OUTLINE)
                for dx in range(1, w):
                    x = 31 - dx
                    if dx == 1:
                        col = H_HALL_CAV
                    elif dx == 2:
                        col = H_HALL_DEEP
                    else:
                        col = H_HALL_DK
                    px[x, y] = rgba(col)

        if top:
            for x in range(32):
                d = top_depth[x]
                px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_PLUM)
                for y in range(1, d):
                    if (left and x == 0) or (right and x == 31):
                        continue
                    if y == 1:
                        col = C_WHITE if (x % 8 < 5) else H_TOP_HI
                    elif y <= 3:
                        col = H_TOP_HI
                    elif y <= d - 2:
                        col = H_TOP_MID
                    else:
                        # Subtle golden-coral architectural cornice lip
                        col = C_GOLD_MID if (x % 8 in (3, 4, 5)) else H_HALL_LT
                    if right and x >= 29 and y >= 2:
                        col = H_HALL_LT if x == 29 else H_HALL_MID
                    px[x, y] = rgba(col)
            if left:
                px[1, 1] = rgba(C_PLUM)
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
                    if (left and x == 0) or (right and x == 31):
                        px[x, y] = rgba(C_OUTLINE)
                        continue
                    dist_bot = 31 - y
                    if dist_bot <= 2:
                        col = H_HALL_CAV
                    elif dist_bot <= h - 2:
                        col = H_HALL_DEEP
                    else:
                        col = H_HALL_DK
                    px[x, y] = rgba(col)
            if left:
                px[1, 30] = rgba(C_OUTLINE)
            if right:
                px[30, 30] = rgba(C_OUTLINE)

        return im

    tiles = [
        make_overlay_tile(top=True, top_variant=0, left=True),
        make_overlay_tile(top=True, top_variant=0),
        make_overlay_tile(top=True, top_variant=1),
        make_overlay_tile(top=True, top_variant=1, right=True),
        make_overlay_tile(left=True),
        make_overlay_tile(),
        make_overlay_tile(),
        make_overlay_tile(right=True),
        make_overlay_tile(),
        make_overlay_tile(left=True, bot=True, bot_variant=0),
        make_overlay_tile(bot=True, bot_variant=1),
        make_overlay_tile(right=True, bot=True, bot_variant=0),
    ]

    sheet = Image.new("RGBA", (32 * 12, 32), TRANS)
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 32, 0))

    out = os.path.join(HEART_DIR, "terrain.png")
    sheet.save(out)
    save_preview_4x(sheet, "heart_terrain", frame_w=32, scale=3)
    verify_png(out, 384, 32)

    bone = Image.open(os.path.join(HEART_DIR, "bone.png")).convert("RGBA")
    gw, gh = 32 * 10, 32 * 6
    test = Image.new("RGBA", (gw, gh), rgba(H_SKY_MID))
    grid = [[-1] * 10 for _ in range(6)]
    grid[1][1:9] = [0, 1, 2, 1, 2, 1, 2, 3]
    grid[2][1:9] = [4, 5, 6, 8, 5, 6, 8, 7]
    grid[3][1:9] = [4, 8, 5, 6, 8, 5, 6, 7]
    grid[4][1:9] = [9, 10, 10, 10, 10, 10, 10, 11]
    for r in range(6):
        for c in range(10):
            tid = grid[r][c]
            if tid == -1:
                continue
            wx, wy = c * 32, r * 32
            bx, by = wx % 256, wy % 256
            patch = bone.crop((bx, by, bx + 32, by + 32))
            test.paste(patch, (wx, wy))
            ov = tiles[tid]
            test.paste(ov, (wx, wy), ov)
    test.convert("RGB").resize((gw * 2, gh * 2), Image.Resampling.NEAREST).save(
        os.path.join(RAW_A_DIR, "inspect_heart_ground_test.png")
    )


# ==============================================================================
# 6. LEDGE.PNG (32x24, 3 frames -> 96x24): Ornate coral & gold cathedral balcony ledge
# ==============================================================================
def build_ledge():
    def make_piece(mode: str) -> Image.Image:
        im = Image.new("RGBA", (32, 24), TRANS)
        px = im.load()

        solid = [[False] * 32 for _ in range(24)]
        for x in range(32):
            top_y = 0
            # Soft rounded cathedral corbel scallops underneath (friendly curved lobes, periodic every 16px!)
            arch = 0.5 + 0.5 * math.cos(x * 2 * math.pi / 16.0)
            bot_y = 18.2 + 2.4 * arch
            if mode == "left" and x < 10:
                t = (10 - x) / 10.0
                top_y = int(round(3.5 * (t ** 2.4)))
                bot_y = min(bot_y, 19.5) - 10.0 * (t ** 2.0)
                if x <= 1:
                    continue
            elif mode == "right" and x > 21:
                t = (x - 21) / 10.0
                top_y = int(round(3.5 * (t ** 2.4)))
                bot_y = min(bot_y, 19.5) - 10.0 * (t ** 2.0)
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
                    px[x, y] = rgba(C_PLUM if y <= 2 else C_OUTLINE)
                    continue

                dy_bot = 0
                while y + dy_bot < 24 and solid[y + dy_bot][x]:
                    dy_bot += 1

                # Pale sunlit cream-gold walkable top crust (y=1..4)
                if y <= 4 and dy_bot > 4:
                    if y == 1:
                        col = C_WHITE if (x % 8 < 5) else H_TOP_HI
                    elif y <= 3:
                        col = H_TOP_HI
                    else:
                        col = H_TOP_MID
                    px[x, y] = rgba(col)
                    continue

                # Golden trim band right beneath top molding (y=5..6)
                if y in (5, 6) and dy_bot > 4:
                    px[x, y] = rgba(C_GOLD if y == 5 else C_GOLD_MID)
                    continue

                # Dark scalloped cathedral underside
                if dy_bot <= 2:
                    px[x, y] = rgba(H_HALL_CAV)
                    continue
                if dy_bot == 3:
                    px[x, y] = rgba(H_HALL_DEEP)
                    continue

                # Coral-terracotta cathedral frieze with complete symmetrical gold-framed mini-arches!
                lx = x % 16
                allow_niche = not ((mode == "left" and x < 16) or (mode == "right" and x >= 16))
                in_niche = allow_niche and (4 <= lx <= 11) and (9 <= y <= 14) and ((lx - 7.5) ** 2 / 14.0 + max(0, 11 - y) ** 2 / 6.0 <= 1.0)
                if in_niche:
                    col = H_HALL_DEEP if y <= 11 else H_HALL_DK
                elif allow_niche and ((lx in (3, 12) and 9 <= y <= 14) or (5 <= lx <= 10 and y == 8)):
                    col = H_TOP_MID if y == 8 else H_HALL_LT
                elif y <= 10:
                    col = H_HALL_LT
                elif y <= 14:
                    col = H_HALL_MID
                else:
                    col = H_HALL_DK
                px[x, y] = rgba(col)

        return im

    left = make_piece("left")
    mid = make_piece("mid")
    right = make_piece("right")

    sheet = Image.new("RGBA", (32 * 3, 24), TRANS)
    sheet.paste(left, (0, 0))
    sheet.paste(mid, (32, 0))
    sheet.paste(right, (64, 0))

    out = os.path.join(HEART_DIR, "ledge.png")
    sheet.save(out)
    save_preview_4x(sheet, "heart_ledge", frame_w=32, scale=4)

    test = Image.new("RGBA", (32 * 4, 24 * 2 + 8), TRANS)
    test.paste(left, (32, 0)); test.paste(right, (64, 0))
    test.paste(left, (0, 32)); test.paste(mid, (32, 32)); test.paste(mid, (64, 32)); test.paste(right, (96, 32))
    save_preview_4x(test, "heart_ledge_tiled", scale=3)
    verify_png(out, 96, 24)


# ==============================================================================
# 7. MOSS.PNG (32x24, 3 frames -> 96x24): Golden-ivory cathedral floor ornaments
# ==============================================================================
def build_moss():
    raw = Image.open(os.path.join(RAW_A_DIR, "heart_moss_raw.jpg"))
    cut = flood_remove_bg(raw, tol=76, key_mode="green", erode_halo=2, remove_interior_key=True)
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
        if tufts and a - tufts[-1][1] < 45:
            tufts[-1] = (tufts[-1][0], b)
        elif b - a > 30:
            tufts.append((a, b))
    assert len(tufts) == 3, f"Expected 3 heart moss tufts, found {tufts}"

    allowed = [C_OUTLINE, H_MOSS_DK, H_MOSS_MID, H_MOSS_LT, H_MOSS_HI, C_WHITE]
    sheet = Image.new("RGBA", (32 * 3, 24), TRANS)
    targets = [(26, 19), (28, 21), (26, 16)]

    for i, ((x0, x1), (tw, th)) in enumerate(zip(tufts, targets)):
        sub = cut.crop((x0, 0, x1, h))
        bb = sub.getbbox()
        sub = sub.crop(bb)
        sw, sh = sub.size
        sc = min(tw / sw, th / sh)
        nw = max(12, int(round(sw * sc)))
        nh = max(10, int(round(sh * sc)))
        spr = sample_clean(sub, nw, nh, allowed, alpha_thresh=105, outline_boost=0.28)
        spr = remove_orphans(spr)
        spr = despike_rgba(spr)
        # Second gentle despike pass on tuft 0 to keep golden rosette cleanly cel-shaded (zero speckles!)
        if i == 0:
            spr = despike_rgba(spr)
        # Clean stray 1px dark dangling stem on tuft 1 bottom-left
        if i == 1:
            spx = spr.load()
            for yy in range(nh - 5, nh):
                for xx in range(0, 4):
                    if spx[xx, yy][3] > 0 and spx[xx, yy][:3] == C_OUTLINE:
                        spx[xx, yy] = TRANS

        fr = Image.new("RGBA", (32, 24), TRANS)
        ox = (32 - nw) // 2
        oy = 24 - nh
        fr.paste(spr, (ox, oy), spr)
        fr = ensure_outer_outline(fr, C_OUTLINE, skip_edges={"bottom"})
        fbb = fr.getbbox()
        if fbb and fbb[3] < 24:
            shf = 24 - fbb[3]
            tmp = Image.new("RGBA", (32, 24), TRANS)
            tmp.paste(fr, (0, shf))
            fr = tmp
        sheet.paste(fr, (i * 32, 0))

    out = os.path.join(HEART_DIR, "moss.png")
    sheet.save(out)
    save_preview_4x(sheet, "heart_moss", frame_w=32, scale=4)
    verify_png(out, 96, 24)


if __name__ == "__main__":
    build_sky()
    build_far()
    build_near()
    build_bone()
    build_terrain()
    build_ledge()
    build_moss()
    print("ALL 7 HEART CATHEDRAL theme assets built successfully!")
