#!/usr/bin/env python3
"""Build non-mirrored, 100% seamless 1280x280 web/assets/near.png from two distinct Nano Banana panels."""

import math
import os
import sys
from collections import Counter
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from palette_util import (
    ASSETS_DIR,
    RAW_DIR,
    TRANS,
    rgba,
    nearest_color,
    flood_remove_bg,
    remove_orphans,
    assert_sprite_valid,
    C_CREAM_AP,
    C_SKY,
    C_ROSE,
    C_LAV_LT,
    C_LAV_MID,
    C_LAV_DK,
    C_LAV_DEEP,
)

NEAR_ALLOWED = [C_CREAM_AP, C_SKY, C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP, C_ROSE]


def remove_chroma_green_only(im: Image.Image) -> Image.Image:
    """Remove strictly chroma-green (#00FF00) sky and interior arch holes cleanly, never touching lavender."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            # Strict chroma-green check (green clearly dominates red & blue)
            if g > 110 and g > max(r, b) * 1.22:
                mask[y][x] = True

    # Erode 2px greenish anti-aliased fringe around chroma green edges
    for _ in range(2):
        to_mark = []
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    r, g, b = px[x, y]
                    # Fringe pixel touching green background with noticeable green tint
                    if g > min(r, b) + 18 and g >= r * 0.90:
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


def prep_panel(raw_path: str, target_w: int, target_h: int, peak_height: int, bottom_trim_frac: float = 0.16) -> Image.Image:
    """Cut out #00FF00 sky + arch holes cleanly, trim excess flat bottom belly so valleys stay airy, scale to peak_height."""
    raw = Image.open(raw_path)
    cut = remove_chroma_green_only(raw)
    rw, rh = cut.size
    bb = cut.getbbox()
    y_top = max(0, bb[1])
    y_bot = int(rh * (1.0 - bottom_trim_frac))
    crop = cut.crop((0, y_top, rw, y_bot))

    nh = min(target_h - 6, peak_height)
    rgb_scaled = crop.convert("RGB").resize((target_w, nh), Image.Resampling.LANCZOS)
    a_scaled = crop.split()[3].resize((target_w, nh), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (target_w, target_h), TRANS)
    opx = out.load()
    rpx = rgb_scaled.load()
    apx = a_scaled.load()
    oy = target_h - nh
    for y in range(nh):
        for x in range(target_w):
            if apx[x, y] >= 140:
                r, g, b = rpx[x, y]
                if g > max(r, b) + 10:
                    continue
                opx[x, oy + y] = (r, g, b, 255)
    return out


def col_top_y(im: Image.Image, x: int) -> int:
    h = im.height
    px = im.load()
    for y in range(h):
        if px[x, y][3] > 0:
            return y
    return h


def blend_strip(panel_a: Image.Image, ax_start: int, panel_b: Image.Image, bx_start: int, width: int) -> Image.Image:
    """Smoothly bridge panel_a[ax_start : ax_start+width] into panel_b[bx_start : bx_start+width] without flipping."""
    h = panel_a.height
    out = Image.new("RGBA", (width, h), TRANS)
    opx = out.load()
    apx = panel_a.load()
    bpx = panel_b.load()

    for i in range(width):
        t = i / max(1, width - 1)
        # Smoothstep weight (0 at left -> pure A; 1 at right -> pure B)
        s = t * t * (3.0 - 2.0 * t)
        ax = ax_start + i
        bx = bx_start + i
        ya = col_top_y(panel_a, ax)
        yb = col_top_y(panel_b, bx)
        yt = int(round((1.0 - s) * ya + s * yb))

        for y in range(yt, h):
            # Sample each panel shifted vertically relative to its own ridge top so pale rim highlight aligns seamlessly!
            dy_from_top = y - yt
            sy_a = min(h - 1, ya + dy_from_top)
            sy_b = min(h - 1, yb + dy_from_top)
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
                # Fill interior solid lavender if an arch hole slightly clipped the blend strip
                opx[i, y] = rgba(C_LAV_MID if dy_from_top > 8 else C_LAV_LT)
    return out


def quantize_near_rgba(im: Image.Image) -> Image.Image:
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
                qc = nearest_color((r, g, b), NEAR_ALLOWED)
                cache[bk] = qc
            opx[x, y] = rgba(qc)
    out = remove_orphans(out)
    # Despike isolated 1px color specks for crisp 16-bit flat clusters
    qpx = out.load()
    clean = out.copy()
    cpx = clean.load()
    for y in range(h):
        for x in range(w):
            if qpx[x, y][3] == 0:
                continue
            me = qpx[x, y]
            nbrs = [
                qpx[(x - 1) % w, y],
                qpx[(x + 1) % w, y],
                qpx[x, max(0, y - 1)],
                qpx[x, min(h - 1, y + 1)],
            ]
            op_nbrs = [n for n in nbrs if n[3] > 0]
            if me not in op_nbrs and len(op_nbrs) >= 3:
                top_n, cnt_n = Counter(op_nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    cpx[x, y] = top_n
    return clean


def build_near_seamless():
    left_path = os.path.join(RAW_DIR, "near_left_raw.jpg")
    right_path = os.path.join(RAW_DIR, "near_right_raw.jpg")
    assert os.path.exists(left_path) and os.path.exists(right_path), "Need both near_left_raw.jpg and near_right_raw.jpg!"

    # Overlap width B = 48px on BOTH joins (middle join A->B and wrap join B->A)!
    # So each panel has width = 640 + B = 688px:
    #   Panel A: [0..47] wraps with Panel B's end, [48..639] pure A core (592px), [640..687] blends into Panel B's start!
    # Wait: even cleaner:
    #   Total output width = 1280px = 592 (pure A) + 48 (blend A->B) + 592 (pure B) + 48 (blend B->A)!
    #   592 + 48 + 592 + 48 = 1280 exact!!
    #   Zero mirroring! Pure A is panel_a[48 : 640], blend A->B bridges panel_a[640:688] -> panel_b[0:48],
    #   pure B is panel_b[48 : 640], blend B->A bridges panel_b[640:688] -> panel_a[0:48]!
    #   Then x=1279 (end of blend B->A) is panel_a[47], which sits IMMEDIATELY before x=0 = panel_a[48] -> 100% SEAMLESS WRAP!!
    B = 48
    PW = 640 + B  # 688px
    H = 280

    # Give Panel A and Panel B bold uneven heights (236px vs 258px) with low airy valleys!
    panel_a = prep_panel(left_path, PW, H, peak_height=236, bottom_trim_frac=0.18)
    panel_b = prep_panel(right_path, PW, H, peak_height=258, bottom_trim_frac=0.16)

    print("Panel A edge tops (x=0,48,640,687):", [col_top_y(panel_a, x) for x in (0, B, 640, PW - 1)])
    print("Panel B edge tops (x=0,48,640,687):", [col_top_y(panel_b, x) for x in (0, B, 640, PW - 1)])

    canvas = Image.new("RGBA", (1280, H), TRANS)
    # 1. Pure A core: panel_a[B : 640] -> canvas[0 : 592]
    canvas.paste(panel_a.crop((B, 0, 640, H)), (0, 0))
    # 2. Blend A -> B: panel_a[640:688] into panel_b[0:48] -> canvas[592 : 640]
    ab = blend_strip(panel_a, 640, panel_b, 0, B)
    canvas.paste(ab, (640 - B, 0))
    # 3. Pure B core: panel_b[B : 640] -> canvas[640 : 1232]
    canvas.paste(panel_b.crop((B, 0, 640, H)), (640, 0))
    # 4. Blend B -> A: panel_b[640:688] into panel_a[0:48] -> canvas[1232 : 1280]
    ba = blend_strip(panel_b, 640, panel_a, 0, B)
    canvas.paste(ba, (1280 - B, 0))

    # Quantize onto exact shared pastel lavender palette + despike
    near = quantize_near_rgba(canvas)

    # Clean any dark fringe pixel sitting strictly on a sky-facing outer contour (JPEG green-pink edge artifact)
    npx = near.load()
    for y in range(1, H - 1):
        for x in range(1280):
            if npx[x, y][3] == 0:
                continue
            # If sky is directly above this pixel, brighten dark JPEG fringe to soft sunlit lavender rim!
            if npx[x, y - 1][3] == 0 and npx[x, y][:3] in (C_LAV_DEEP, C_LAV_DK):
                npx[x, y] = rgba(C_LAV_LT)

    # Ensure bottom row y=279 is solid across all 1280px (no accidental 1px hole on the floor line)
    for x in range(1280):
        if npx[x, H - 1][3] == 0:
            npx[x, H - 1] = rgba(C_LAV_MID)

    out_path = os.path.join(ASSETS_DIR, "near.png")
    near.save(out_path)
    assert_sprite_valid(out_path, 1280, 280)

    # Check exact wrap seam continuity at x=1279 -> x=0
    t0 = col_top_y(near, 0)
    t1 = col_top_y(near, 1279)
    print(f"Final near.png wrap ridge heights: x=1279 -> y={t1}, x=0 -> y={t0} (delta={abs(t0 - t1)}px)")

    # Inspection 1: near.png placed TWICE side by side (2560x280) over apricot sky!
    twice = Image.new("RGB", (2560, H), C_SKY)
    twice.paste(near, (0, 0), near)
    twice.paste(near, (1280, 0), near)
    twice.save(os.path.join(RAW_DIR, "inspect_near_2x_wide.png"))

    # Inspection 2: close-up of BOTH joins (middle join x=540..700 AND wrap join x=1180..1280 + 0..100) at 2x!
    j1 = twice.crop((520, 0, 720, H))
    j2 = twice.crop((1180, 0, 1380, H))
    joins = Image.new("RGB", (412, H), (80, 70, 80))
    joins.paste(j1, (0, 0))
    joins.paste(j2, (212, 0))
    joins.resize((824, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_DIR, "inspect_near_joins.png"))
    print("Saved non-mirrored near.png + 2x side-by-side & join inspections!")


if __name__ == "__main__":
    build_near_seamless()
