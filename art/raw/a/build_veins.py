#!/usr/bin/env python3
"""Build all 7 assets for the VEINS theme in web/assets/veins/."""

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
    V_SKY_TOP,
    V_SKY_HI,
    V_SKY_MID,
    V_SKY_LOW,
    V_FAR_CREAM,
    V_FAR_VALVE,
    V_FAR_LT,
    V_FAR_MID,
    V_FAR_DK,
    V_NEAR_HI,
    V_NEAR_LT,
    V_NEAR_MID,
    V_NEAR_DK,
    V_TOP_HI,
    V_TOP_MID,
    V_ROCK_LT,
    V_ROCK_MID,
    V_ROCK_DK,
    V_ROCK_DEEP,
    V_ROCK_CAV,
    V_MOSS_HI,
    V_MOSS_LT,
    V_MOSS_MID,
    V_MOSS_DK,
)

VEINS_DIR = os.path.join(ASSETS_DIR, "veins")
os.makedirs(VEINS_DIR, exist_ok=True)


# ==============================================================================
# 1. SKY.PNG (640x360, OPAQUE): Dusky pink light glowing softly from above
# ==============================================================================
def build_sky():
    W, H = 640, 360
    im = Image.new("RGB", (W, H), V_SKY_MID)
    px = im.load()

    cx = W * 0.5
    for y in range(H):
        ny = y / float(H)
        for x in range(W):
            dx = abs(x - cx) / (W * 0.5)
            # Broad, calm dusky-pink canopy light shining from above down the tall canyon
            glow = (1.0 - ny * 0.72) * (1.0 - 0.44 * (dx ** 1.8))
            if glow > 0.68:
                col = V_SKY_TOP
            elif glow > 0.42:
                col = V_SKY_HI
            elif glow > 0.20:
                col = V_SKY_MID
            else:
                col = V_SKY_LOW
            px[x, y] = col

    # Subtle stylized flat 16-bit misty cloud wisps floating across the upper-mid canyon sky
    d = ImageDraw.Draw(im)
    def draw_wisp(x0: int, y0: int, spans: list[tuple[int, int, int]], hi_col, lo_col):
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx + 2, y0 + dy + 2, x0 + dx + cw - 2, y0 + dy + 3], fill=lo_col)
        for dx, dy, cw in spans:
            d.rectangle([x0 + dx, y0 + dy, x0 + dx + cw - 1, y0 + dy + 2], fill=hi_col)

    draw_wisp(218, 62,  [(20, 0, 36), (6, 3, 72), (0, 6, 92), (24, 9, 44)], C_WHITE, V_SKY_TOP)
    draw_wisp(346, 114, [(14, 0, 28), (0, 3, 62), (16, 6, 32)], C_WHITE, V_SKY_TOP)
    draw_wisp(236, 198, [(16, 0, 30), (0, 3, 68), (18, 6, 36)], V_SKY_TOP, V_SKY_HI)
    draw_wisp(332, 266, [(18, 0, 28), (0, 3, 60), (14, 6, 32)], V_SKY_TOP, V_SKY_HI)

    out = os.path.join(VEINS_DIR, "sky.png")
    im.save(out)
    im.save(os.path.join(RAW_A_DIR, "inspect_veins_sky.png"))
    verify_png(out, W, H, opaque=True)


# ==============================================================================
# 2. FAR.PNG (640x720, REPEATS TOP-TO-BOTTOM, NO SEAM, NON-MIRRORED)
#    Distant plum/slate-rose canyon walls + pale cream valve flaps in the distance
# ==============================================================================
def build_far():
    W, H = 640, 720
    B = 72  # Vertical silhouette-aligned wrap bridge (non-mirrored, ZERO seam!)
    raw = Image.open(os.path.join(RAW_A_DIR, "veins_far_raw.jpg")).convert("RGB")
    scaled = raw.resize((W, H + B), Image.Resampling.LANCZOS)
    spx = scaled.load()

    # Step 1: Cut out the luminous open central dusky-pink canyon chasm cleanly via center-seeded flood fill!
    # Keep ALL distant cliffs & cream valve flaps along the left and right, while keeping the central chasm open & airy!
    chasm = [[False] * W for _ in range(H + B)]
    stack = []
    # Seed down the center vertical axis (x = 295..345) where bright pale rose sky/mist lives
    for y in range(H + B):
        for x in range(295, 345):
            r, g, b = spx[x, y]
            if r >= 224 and g >= 176 and b >= 186:
                chasm[y][x] = True
                stack.append((x, y))

    while stack:
        cx, cy = stack.pop()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 165 <= nx < W - 165 and 0 <= ny < H + B and not chasm[ny][nx]:
                r, g, b = spx[nx, ny]
                # Stop cleanly at the darker plum/mauve cliffs (r<226 or g<178) and warm cream valve ledges!
                if r >= 226 and g >= 178 and b >= 188:
                    chasm[ny][nx] = True
                    stack.append((nx, ny))

    # Keep the central chasm column (x=285..355) completely free of lone misty fog flecks
    for y in range(H + B):
        for x in range(285, 355):
            r, g, b = spx[x, y]
            if r >= 218 and g >= 170 and b >= 182:
                chasm[y][x] = True

    # Build clean RGBA panel (opaque left/right distant cliffs + cream valves, transparent open chasm!)
    panel = Image.new("RGBA", (W, H + B), TRANS)
    ppx = panel.load()
    for y in range(H + B):
        for x in range(W):
            if not chasm[y][x]:
                r, g, b = spx[x, y]
                ppx[x, y] = (r, g, b, 255)

    # Ensure no stray floating chasm pixels confuse the left/right cliff edge detector:
    # keep only pixels connected to the left edge (x=0) or right edge (x=W-1)!
    connected = [[False] * W for _ in range(H + B)]
    q = []
    for y in range(H + B):
        if ppx[0, y][3] > 0:
            connected[y][0] = True; q.append((0, y))
        if ppx[W - 1, y][3] > 0:
            connected[y][W - 1] = True; q.append((W - 1, y))
    while q:
        cx, cy = q.pop()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < W and 0 <= ny < H + B and not connected[ny][nx] and ppx[nx, ny][3] > 0:
                connected[ny][nx] = True
                q.append((nx, ny))
    for y in range(H + B):
        for x in range(W):
            if not connected[y][x]:
                ppx[x, y] = TRANS

    raw_le = []
    raw_re = []
    for y in range(H + B):
        lx = 0
        for x in range(W // 2, -1, -1):
            if ppx[x, y][3] > 0:
                lx = x; break
        rx = W - 1
        for x in range(W // 2, W):
            if ppx[x, y][3] > 0:
                rx = x; break
        raw_le.append(lx)
        raw_re.append(rx)

    # Close any tiny interior chasm inlets inside 0..raw_le[y] and raw_re[y]..W-1 so distant cliffs have clean solid contours!
    for y in range(H + B):
        for x in range(0, raw_le[y]):
            if ppx[x, y][3] == 0:
                ppx[x, y] = rgba(V_FAR_LT)
        for x in range(raw_re[y], W):
            if ppx[x, y][3] == 0:
                ppx[x, y] = rgba(V_FAR_LT)

    # Median-smooth edge profiles over a 7-row window to prevent any 1px horizontal streak at the bridge!
    def left_edge_x(y: int) -> int:
        win = [raw_le[max(0, min(H + B - 1, y + d))] for d in range(-3, 4)]
        return sorted(win)[3]

    def right_edge_x(y: int) -> int:
        win = [raw_re[max(0, min(H + B - 1, y + d))] for d in range(-3, 4)]
        return sorted(win)[3]

    # Step 2: Silhouette-aligned non-mirrored vertical wrap bridge!
    #   canvas[0 .. H-B-1] = panel[B .. H-1]
    #   canvas[H-B .. H-1] = silhouette-aligned smoothstep blend panel[H..H+B-1] -> panel[0..B-1]
    canvas = Image.new("RGBA", (W, H), TRANS)
    cpx = canvas.load()
    for y in range(H - B):
        for x in range(W):
            cpx[x, y] = ppx[x, y + B]

    # Exact boundary-anchored smoothstep bridge (0px jump at BOTH y=H-B AND y=H-1 -> y=0!)
    le_start, le_end = raw_le[H - 1], raw_le[B]
    re_start, re_end = raw_re[H - 1], raw_re[B]
    for i in range(B):
        t = (i + 1) / float(B)
        s = t * t * (3.0 - 2.0 * t)
        ya = H + i
        yb = i
        y_out = H - B + i

        la, lb = raw_le[ya], raw_le[yb]
        # Smoothly blend from exact le_start at i=0 to exact le_end at i=B-1, with gentle organic modulation in middle!
        base_l = (1.0 - s) * le_start + s * le_end
        mid_mod_l = 0.5 * (1.0 - math.cos(2.0 * math.pi * t)) * (((1.0 - s) * left_edge_x(ya) + s * left_edge_x(yb)) - base_l)
        lt = int(round(base_l + 0.55 * mid_mod_l))
        if i == B - 1:
            lt = le_end
        for x in range(0, lt + 1):
            dx_in = lt - x
            # Anchor interior horizontal sampling cleanly to x as s->0 or s->1 so strata align pixel-for-pixel!
            sxa = max(0, min(W - 1, int(round((1.0 - s) * x + s * (la - dx_in)))))
            sxb = max(0, min(W - 1, int(round(s * x + (1.0 - s) * (lb - dx_in)))))
            pa = ppx[sxa, ya]
            pb = ppx[sxb, yb]
            if pa[3] > 0 and pb[3] > 0:
                cpx[x, y_out] = (
                    int(round((1.0 - s) * pa[0] + s * pb[0])),
                    int(round((1.0 - s) * pa[1] + s * pb[1])),
                    int(round((1.0 - s) * pa[2] + s * pb[2])),
                    255,
                )
            elif pa[3] > 0 and s < 0.5:
                cpx[x, y_out] = pa
            elif pb[3] > 0 and s >= 0.5:
                cpx[x, y_out] = pb
            else:
                cpx[x, y_out] = rgba(V_FAR_LT)

        ra, rb = raw_re[ya], raw_re[yb]
        base_r = (1.0 - s) * re_start + s * re_end
        mid_mod_r = 0.5 * (1.0 - math.cos(2.0 * math.pi * t)) * (((1.0 - s) * right_edge_x(ya) + s * right_edge_x(yb)) - base_r)
        rt = int(round(base_r + 0.55 * mid_mod_r))
        if i == B - 1:
            rt = re_end
        for x in range(rt, W):
            dx_in = x - rt
            sxa = max(0, min(W - 1, int(round((1.0 - s) * x + s * (ra + dx_in)))))
            sxb = max(0, min(W - 1, int(round(s * x + (1.0 - s) * (rb + dx_in)))))
            pa = ppx[sxa, ya]
            pb = ppx[sxb, yb]
            if pa[3] > 0 and pb[3] > 0:
                cpx[x, y_out] = (
                    int(round((1.0 - s) * pa[0] + s * pb[0])),
                    int(round((1.0 - s) * pa[1] + s * pb[1])),
                    int(round((1.0 - s) * pa[2] + s * pb[2])),
                    255,
                )
            elif pa[3] > 0 and s < 0.5:
                cpx[x, y_out] = pa
            elif pb[3] > 0 and s >= 0.5:
                cpx[x, y_out] = pb
            else:
                cpx[x, y_out] = rgba(V_FAR_LT)

    # Step 3: Quantize cleanly onto calm pale distant cliff + cream valve palette (NO dark outlines!)
    far_palette = [V_FAR_CREAM, V_FAR_VALVE, V_FAR_LT, V_FAR_MID, V_FAR_DK]
    out_im = Image.new("RGBA", (W, H), TRANS)
    opx = out_im.load()
    cache = {}
    for y in range(H):
        for x in range(W):
            r, g, b, a = cpx[x, y]
            if a < 128:
                continue
            bk = (r >> 2, g >> 2, b >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color((r, g, b), far_palette)
                cache[bk] = qc
            opx[x, y] = rgba(qc)

    out_im = despike_rgba(out_im, wrap_x=False, wrap_y=True)
    out_im = remove_orphans(out_im)

    out = os.path.join(VEINS_DIR, "far.png")
    out_im.save(out)
    verify_png(out, W, H)

    # Verification previews
    sky = Image.open(os.path.join(VEINS_DIR, "sky.png")).convert("RGB")
    vis = Image.new("RGB", (W, H), V_SKY_MID)
    vis.paste(sky, (0, 0)); vis.paste(sky, (0, 360))
    vis.paste(out_im, (0, 0), out_im)
    vis.resize((320, 360), Image.Resampling.NEAREST).save(os.path.join(RAW_A_DIR, "inspect_veins_far.png"))

    seam = Image.new("RGB", (W, 240), V_SKY_HI)
    bot_slice = out_im.crop((0, H - 120, W, H))
    top_slice = out_im.crop((0, 0, W, 120))
    seam.paste(bot_slice, (0, 0), bot_slice)
    seam.paste(top_slice, (0, 120), top_slice)
    seam.save(os.path.join(RAW_A_DIR, "inspect_veins_far_seam.png"))


# ==============================================================================
# 3. NEAR.PNG (640x720, REPEATS TOP-TO-BOTTOM, LEFT & RIGHT THIRDS, OPEN MIDDLE)
# ==============================================================================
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


def build_near():
    W, H = 640, 720
    B = 64
    raw = Image.open(os.path.join(RAW_A_DIR, "veins_near_raw.jpg"))
    cut = remove_chroma_green_strict(raw)

    rgb_s = cut.convert("RGB").resize((W, H + B), Image.Resampling.LANCZOS)
    a_s = cut.split()[3].resize((W, H + B), Image.Resampling.LANCZOS)
    panel = Image.new("RGBA", (W, H + B), TRANS)
    ppx = panel.load()
    rpx, apx = rgb_s.load(), a_s.load()
    for y in range(H + B):
        for x in range(W):
            if apx[x, y] >= 140:
                r, g, b = rpx[x, y]
                if g > max(r, b) + 10:
                    continue
                if 224 <= x <= 416:
                    continue
                ppx[x, y] = (r, g, b, 255)

    def left_edge_x(y: int) -> int:
        for x in range(W // 2, -1, -1):
            if ppx[x, y][3] > 0:
                return x
        return 0

    def right_edge_x(y: int) -> int:
        for x in range(W // 2, W):
            if ppx[x, y][3] > 0:
                return x
        return W - 1

    canvas = Image.new("RGBA", (W, H), TRANS)
    cpx = canvas.load()
    for y in range(H - B):
        for x in range(W):
            cpx[x, y] = ppx[x, y + B]

    for i in range(B):
        t = i / max(1, B - 1)
        s = t * t * (3.0 - 2.0 * t)
        ya = H + i
        yb = i
        y_out = H - B + i

        la, lb = left_edge_x(ya), left_edge_x(yb)
        lt = int(round((1.0 - s) * la + s * lb))
        for x in range(0, lt + 1):
            dx_in = lt - x
            pa = ppx[max(0, la - dx_in), ya]
            pb = ppx[max(0, lb - dx_in), yb]
            if pa[3] > 0 and pb[3] > 0:
                cpx[x, y_out] = (
                    int(round((1.0 - s) * pa[0] + s * pb[0])),
                    int(round((1.0 - s) * pa[1] + s * pb[1])),
                    int(round((1.0 - s) * pa[2] + s * pb[2])),
                    255,
                )
            elif pa[3] > 0 and s < 0.5:
                cpx[x, y_out] = pa
            elif pb[3] > 0 and s >= 0.5:
                cpx[x, y_out] = pb
            else:
                cpx[x, y_out] = rgba(V_NEAR_MID)

        ra, rb = right_edge_x(ya), right_edge_x(yb)
        rt = int(round((1.0 - s) * ra + s * rb))
        for x in range(rt, W):
            dx_in = x - rt
            pa = ppx[min(W - 1, ra + dx_in), ya]
            pb = ppx[min(W - 1, rb + dx_in), yb]
            if pa[3] > 0 and pb[3] > 0:
                cpx[x, y_out] = (
                    int(round((1.0 - s) * pa[0] + s * pb[0])),
                    int(round((1.0 - s) * pa[1] + s * pb[1])),
                    int(round((1.0 - s) * pa[2] + s * pb[2])),
                    255,
                )
            elif pa[3] > 0 and s < 0.5:
                cpx[x, y_out] = pa
            elif pb[3] > 0 and s >= 0.5:
                cpx[x, y_out] = pb
            else:
                cpx[x, y_out] = rgba(V_NEAR_MID)

    near_allowed = [V_NEAR_HI, V_NEAR_LT, V_NEAR_MID, V_NEAR_DK]
    out_im = Image.new("RGBA", (W, H), TRANS)
    opx = out_im.load()
    cache = {}
    for y in range(H):
        for x in range(W):
            r, g, b, a = cpx[x, y]
            if a < 128:
                continue
            bk = (r >> 2, g >> 2, b >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color((r, g, b), near_allowed)
                cache[bk] = qc
            opx[x, y] = rgba(qc)

    out_im = despike_rgba(out_im, wrap_x=False, wrap_y=True)
    out_im = remove_orphans(out_im)

    for y in range(H):
        for x in range(1, W - 1):
            if opx[x, y][3] == 0:
                continue
            if (opx[x + 1, y][3] == 0 or opx[x - 1, y][3] == 0) and opx[x, y][:3] == V_NEAR_DK:
                opx[x, y] = rgba(V_NEAR_LT)

    out = os.path.join(VEINS_DIR, "near.png")
    out_im.save(out)
    verify_png(out, W, H)

    seam = Image.new("RGB", (W, 240), V_SKY_HI)
    b_sl = out_im.crop((0, H - 120, W, H))
    t_sl = out_im.crop((0, 0, W, 120))
    seam.paste(b_sl, (0, 0), b_sl)
    seam.paste(t_sl, (0, 120), t_sl)
    seam.save(os.path.join(RAW_A_DIR, "inspect_veins_near_seam.png"))

    vis = Image.new("RGB", (W, H), V_SKY_MID)
    vis.paste(out_im, (0, 0), out_im)
    vis.resize((320, 360), Image.Resampling.NEAREST).save(os.path.join(RAW_A_DIR, "inspect_veins_near.png"))


# ==============================================================================
# 4. BONE.PNG (256x256, OPAQUE, SEAMLESS BOTH WAYS)
# ==============================================================================
def build_bone():
    raw = Image.open(os.path.join(RAW_A_DIR, "veins_bone_raw.jpg")).convert("RGB")
    im = raw.resize((256, 256), Image.Resampling.LANCZOS)
    px = im.load()

    blend_w = 18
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

    rock_ramp = [V_ROCK_LT, V_ROCK_MID, V_ROCK_DK, V_ROCK_DEEP, V_ROCK_CAV]
    bone = Image.new("RGB", (256, 256))
    opx = bone.load()
    cache = {}
    for y in range(256):
        for x in range(256):
            c = bpx[x, y]
            bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
            qc = cache.get(bk)
            if qc is None:
                qc = nearest_color(c, rock_ramp)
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

    out = os.path.join(VEINS_DIR, "bone.png")
    bone.save(out)
    verify_png(out, 256, 256, opaque=True)

    t32 = Image.new("RGB", (256 * 3, 256 * 2))
    for ty in range(2):
        for tx in range(3):
            t32.paste(bone, (tx * 256, ty * 256))
    t32.save(os.path.join(RAW_A_DIR, "inspect_veins_bone_3x2.png"))


# ==============================================================================
# 5. TERRAIN.PNG (32x32, 12 frames -> 384x32): EDGES ONLY OVERLAY (zero dithering!)
# ==============================================================================
def build_terrain():
    def make_overlay_tile(top=False, top_variant=0, left=False, right=False, bot=False, bot_variant=0):
        im = Image.new("RGBA", (32, 32), TRANS)
        if not (top or left or right or bot):
            return im
        px = im.load()

        # Broad smooth organic stratified ledge profiles (zero dithering!)
        if top_variant == 0:
            top_off = [0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0, 0, 0]
        else:
            top_off = [0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0]
        top_depth = [7 + o for o in top_off]

        left_w = [4 + o for o in [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 0, 0, 0, 0]]
        right_w = [4 + o for o in [0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]]

        if bot_variant == 0:
            bot_off = [0, 0, 0, 1, 2, 2, 2, 1, 0, -1, -1, -1, 0, 1, 2, 2, 2, 2, 1, 0, 0, -1, -1, 0, 1, 1, 2, 1, 0, 0, 0, 0]
        else:
            bot_off = [0, 0, -1, -1, 0, 1, 2, 2, 2, 2, 1, 0, 0, -1, -1, 0, 0, 1, 2, 2, 1, 1, 0, -1, -1, 0, 1, 2, 1, 0, 0, 0]
        bot_h = [6 + o for o in bot_off]

        if left:
            for y in range(32):
                w = left_w[y]
                px[0, y] = rgba(C_OUTLINE)
                for x in range(1, w):
                    if x == 1:
                        col = V_TOP_MID
                    elif x == 2:
                        col = V_ROCK_LT
                    else:
                        col = V_ROCK_MID
                    px[x, y] = rgba(col)

        if right:
            for y in range(32):
                w = right_w[y]
                px[31, y] = rgba(C_OUTLINE)
                for dx in range(1, w):
                    x = 31 - dx
                    if dx == 1:
                        col = V_ROCK_CAV
                    elif dx == 2:
                        col = V_ROCK_DEEP
                    else:
                        col = V_ROCK_DK
                    px[x, y] = rgba(col)

        if top:
            for x in range(32):
                d = top_depth[x]
                px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_PLUM)
                for y in range(1, d):
                    if (left and x == 0) or (right and x == 31):
                        continue
                    if y == 1:
                        col = C_WHITE if (x % 8 < 5) else V_TOP_HI
                    elif y <= 3:
                        col = V_TOP_HI
                    elif y <= d - 2:
                        col = V_TOP_MID
                    else:
                        col = V_ROCK_LT
                    if right and x >= 29 and y >= 2:
                        col = V_ROCK_LT if x == 29 else V_ROCK_MID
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
                        col = V_ROCK_CAV
                    elif dist_bot <= h - 2:
                        col = V_ROCK_DEEP
                    else:
                        col = V_ROCK_DK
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

    out = os.path.join(VEINS_DIR, "terrain.png")
    sheet.save(out)
    save_preview_4x(sheet, "veins_terrain", frame_w=32, scale=3)
    verify_png(out, 384, 32)

    bone = Image.open(os.path.join(VEINS_DIR, "bone.png")).convert("RGBA")
    gw, gh = 32 * 10, 32 * 6
    test = Image.new("RGBA", (gw, gh), rgba(V_SKY_HI))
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
        os.path.join(RAW_A_DIR, "inspect_veins_ground_test.png")
    )


# ==============================================================================
# 6. LEDGE.PNG (32x24, 3 frames -> 96x24)
# ==============================================================================
def build_ledge():
    def make_piece(mode: str) -> Image.Image:
        im = Image.new("RGBA", (32, 24), TRANS)
        px = im.load()

        solid = [[False] * 32 for _ in range(24)]
        for x in range(32):
            top_y = 0
            bot_y = 18.8 + 1.5 * math.sin(x * 2 * math.pi / 32.0 + 0.5) + 0.7 * math.cos(x * 4 * math.pi / 32.0)
            if mode == "left" and x < 12:
                t = (12 - x) / 12.0
                top_y = int(round(4.5 * (t ** 2.4)))
                bot_y = min(bot_y, 19.2) - 10.5 * (t ** 1.9)
                if x <= 1:
                    continue
            elif mode == "right" and x > 19:
                t = (x - 19) / 12.0
                top_y = int(round(4.5 * (t ** 2.4)))
                bot_y = min(bot_y, 19.2) - 10.5 * (t ** 1.9)
                if x >= 30:
                    continue
            by = min(23, int(round(bot_y)))
            for y in range(max(0, top_y), by + 1):
                solid[y][x] = True

        x_lo = 9 if mode == "left" else 4
        x_hi = 22 if mode == "right" else 27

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

                crust = 4.6 + 0.6 * math.sin(x * 2 * math.pi / 32.0 + 0.3)
                if y <= crust and dy_bot > 4:
                    if y == 1:
                        col = C_WHITE if (x % 8 < 5) else V_TOP_HI
                    elif y <= 3:
                        col = V_TOP_HI
                    else:
                        col = V_TOP_MID
                    px[x, y] = rgba(col)
                    continue

                if dy_bot <= 2:
                    px[x, y] = rgba(V_ROCK_CAV)
                    continue
                if dy_bot <= 4:
                    px[x, y] = rgba(V_ROCK_DEEP)
                    continue

                wave = 1.0 * math.sin((x + (0 if mode == "left" else 11 if mode == "mid" else 22)) * 2 * math.pi / 32.0)
                if x_lo <= x <= x_hi and abs(y - (10.5 + wave)) < 0.95:
                    col = V_ROCK_DEEP if y < 10.5 + wave else V_ROCK_LT
                elif y <= 8 + wave * 0.5:
                    col = V_ROCK_LT
                elif y <= 13 + wave * 0.5:
                    col = V_ROCK_MID
                else:
                    col = V_ROCK_DK
                px[x, y] = rgba(col)

        return im

    left = make_piece("left")
    mid = make_piece("mid")
    right = make_piece("right")

    sheet = Image.new("RGBA", (32 * 3, 24), TRANS)
    sheet.paste(left, (0, 0))
    sheet.paste(mid, (32, 0))
    sheet.paste(right, (64, 0))

    out = os.path.join(VEINS_DIR, "ledge.png")
    sheet.save(out)
    save_preview_4x(sheet, "veins_ledge", frame_w=32, scale=4)

    test = Image.new("RGBA", (32 * 4, 24 * 2 + 8), TRANS)
    test.paste(left, (32, 0)); test.paste(right, (64, 0))
    test.paste(left, (0, 32)); test.paste(mid, (32, 32)); test.paste(mid, (64, 32)); test.paste(right, (96, 32))
    save_preview_4x(test, "veins_ledge_tiled", scale=3)
    verify_png(out, 96, 24)


# ==============================================================================
# 7. MOSS.PNG (32x24, 3 frames -> 96x24)
# ==============================================================================
def build_moss():
    raw = Image.open(os.path.join(RAW_A_DIR, "veins_moss_raw.jpg"))
    cut = flood_remove_bg(raw, tol=76, key_mode="magenta", erode_halo=2, remove_interior_key=True)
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
    assert len(tufts) == 3, f"Expected 3 vein moss tufts, found {tufts}"

    allowed = [C_OUTLINE, V_MOSS_DK, V_MOSS_MID, V_MOSS_LT, V_MOSS_HI]
    sheet = Image.new("RGBA", (32 * 3, 24), TRANS)
    targets = [(26, 19), (28, 21), (24, 17)]

    for i, ((x0, x1), (tw, th)) in enumerate(zip(tufts, targets)):
        sub = cut.crop((x0, 0, x1, h))
        bb = sub.getbbox()
        sub = sub.crop(bb)
        sw, sh = sub.size
        sc = min(tw / sw, th / sh)
        nw = max(12, int(round(sw * sc)))
        nh = max(10, int(round(sh * sc)))
        spr = sample_clean(sub, nw, nh, allowed, alpha_thresh=105, outline_boost=0.26)
        spr = remove_orphans(spr)
        spr = despike_rgba(spr)

        # Keep only the largest connected component (removes tiny detached 2px fringe specks!)
        spx = spr.load()
        visited = [[False] * nw for _ in range(nh)]
        comps = []
        for yy in range(nh):
            for xx in range(nw):
                if spx[xx, yy][3] > 0 and not visited[yy][xx]:
                    comp = []
                    st = [(xx, yy)]
                    visited[yy][xx] = True
                    while st:
                        cx, cy = st.pop()
                        comp.append((cx, cy))
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < nw and 0 <= ny < nh and not visited[ny][nx] and spx[nx, ny][3] > 0:
                                visited[ny][nx] = True
                                st.append((nx, ny))
                    comps.append(comp)
        if comps:
            biggest = set(max(comps, key=len))
            for yy in range(nh):
                for xx in range(nw):
                    if (xx, yy) not in biggest:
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

    out = os.path.join(VEINS_DIR, "moss.png")
    sheet.save(out)
    save_preview_4x(sheet, "veins_moss", frame_w=32, scale=4)
    verify_png(out, 96, 24)


if __name__ == "__main__":
    build_sky()
    build_far()
    build_near()
    build_bone()
    build_terrain()
    build_ledge()
    build_moss()
    print("ALL 7 VEINS theme assets rebuilt cleanly!")
