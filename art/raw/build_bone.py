#!/usr/bin/env python3
"""Build seamless 256x256 opaque web/assets/bone.png from Nano Banana bone_raw.jpg + seam alignment check."""

import os
import sys
from collections import Counter
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from palette_util import (
    ASSETS_DIR,
    RAW_DIR,
    nearest_color,
    assert_sprite_valid,
    C_BONE_TOP,
    C_BONE_LT,
    C_BONE_MID,
    C_BONE_AMB,
    C_BONE_RUST,
    C_BONE_DK,
    C_BONE_CAV,
)


def quantize_bone_256(src_rgb: Image.Image) -> Image.Image:
    """Downsample 1024x1024 bone texture cleanly onto 256x256 using calm warm honey-bone palette subset."""
    # Exact 7-color warm bone ramp from our 48-color shared palette (calmer contrast than characters: no C_OUTLINE/C_PLUM/C_BONE_UND!)
    bone_ramp = [
        C_BONE_TOP,   # #fceab8 lit lower-right crater lip highlight
        C_BONE_LT,    # #fdd475 bright sunlit honey rim
        C_BONE_MID,   # #fcb748 calm plain honey bone matrix
        C_BONE_AMB,   # #f78c1e warm amber mid-crater / outer bevel
        C_BONE_RUST,  # #d94a0c burnt orange-red mid-deep crater interior
        C_BONE_DK,    # #b52408 deep red-orange crater shadow
        C_BONE_CAV,   # #871214 deepest upper-left crater pocket shadow
    ]

    sw, sh = src_rgb.size
    spx = src_rgb.load()
    out = Image.new("RGB", (256, 256))
    opx = out.load()
    cache = {}
    step_x = sw / 256.0
    step_y = sh / 256.0

    for ty in range(256):
        y0 = int(ty * step_y)
        y1 = max(y0 + 1, int((ty + 1) * step_y))
        for tx in range(256):
            x0 = int(tx * step_x)
            x1 = max(x0 + 1, int((tx + 1) * step_x))
            cnt = Counter()
            for sy in range(y0, min(sh, y1)):
                for sx in range(x0, min(sw, x1)):
                    c = spx[sx, sy]
                    bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
                    qc = cache.get(bk)
                    if qc is None:
                        qc = nearest_color(c, bone_ramp)
                        cache[bk] = qc
                    cnt[qc] += 1
            opx[tx, ty] = cnt.most_common(1)[0][0]
    return out


def make_seamless_blend(src_rgb: Image.Image, blend_w: int = 24) -> Image.Image:
    """Apply subtle toroidal edge blending in continuous RGB BEFORE quantizing so x=0..255 and y=0..255 match smoothly."""
    # First check raw edge mismatch!
    im = src_rgb.resize((256, 256), Image.Resampling.LANCZOS)
    px = im.load()

    # Measure raw horizontal and vertical edge diffs
    h_diff = sum(
        abs(px[0, y][0] - px[255, y][0]) + abs(px[0, y][1] - px[255, y][1]) + abs(px[0, y][2] - px[255, y][2])
        for y in range(256)
    ) / (256.0 * 3.0)
    v_diff = sum(
        abs(px[x, 0][0] - px[x, 255][0]) + abs(px[x, 0][1] - px[x, 255][1]) + abs(px[x, 0][2] - px[x, 255][2])
        for x in range(256)
    ) / (256.0 * 3.0)
    print(f"Raw bone_raw edge diffs (0-255 avg channel): horiz={h_diff:.2f}, vert={v_diff:.2f}")

    # Apply smooth linear periodic ramp correction across a narrow margin so opposite edges meet seamlessly
    # Horizontal wrap: for x in [0..blend_w-1] and [256-blend_w..255], average opposite edge smoothly with cosine falloff
    tmp = im.copy()
    tpx = tmp.load()
    for y in range(256):
        c_left = px[0, y]
        c_right = px[255, y]
        mid = tuple((c_left[k] + c_right[k]) * 0.5 for k in range(3))
        for d in range(blend_w):
            # Weight 1.0 at exact edge (d=0), smoothly dropping to 0.0 at d=blend_w
            w = 0.5 * (1.0 + __import__("math").cos(__import__("math").pi * d / blend_w))
            # Pull left edge pixel toward mid by delta
            dl = tuple(mid[k] - c_left[k] for k in range(3))
            dr = tuple(mid[k] - c_right[k] for k in range(3))
            pl = px[d, y]
            pr = px[255 - d, y]
            tpx[d, y] = tuple(max(0, min(255, int(round(pl[k] + w * dl[k])))) for k in range(3))
            tpx[255 - d, y] = tuple(max(0, min(255, int(round(pr[k] + w * dr[k])))) for k in range(3))

    # Vertical wrap
    out = tmp.copy()
    opx = out.load()
    for x in range(256):
        c_top = tpx[x, 0]
        c_bot = tpx[x, 255]
        mid = tuple((c_top[k] + c_bot[k]) * 0.5 for k in range(3))
        for d in range(blend_w):
            w = 0.5 * (1.0 + __import__("math").cos(__import__("math").pi * d / blend_w))
            dt = tuple(mid[k] - c_top[k] for k in range(3))
            db = tuple(mid[k] - c_bot[k] for k in range(3))
            pt = tpx[x, d]
            pb = tpx[x, 255 - d]
            opx[x, d] = tuple(max(0, min(255, int(round(pt[k] + w * dt[k])))) for k in range(3))
            opx[x, 255 - d] = tuple(max(0, min(255, int(round(pb[k] + w * db[k])))) for k in range(3))

    return out


def build_bone():
    raw = Image.open(os.path.join(RAW_DIR, "bone_raw.jpg")).convert("RGB")
    # Save raw half-shifted preview first so we can see exact natural tile seam
    raw256 = raw.resize((256, 256), Image.Resampling.LANCZOS)
    rolled_raw = Image.new("RGB", (256, 256))
    for y in range(256):
        for x in range(256):
            rolled_raw.putpixel(((x + 128) % 256, (y + 128) % 256), raw256.getpixel((x, y)))
    rolled_raw.save(os.path.join(RAW_DIR, "inspect_bone_raw_rolled.png"))

    # Blend gently in continuous RGB then quantize onto exact calm bone ramp
    blended = make_seamless_blend(raw, blend_w=18)
    bone = quantize_bone_256(blended)

    # Clean tiny isolated 1px noise dots inside calm bone matrix (median-like 4-neighbor despike)
    bpx = bone.load()
    clean = bone.copy()
    cpx = clean.load()
    for y in range(256):
        for x in range(256):
            me = bpx[x, y]
            nbrs = [bpx[(x - 1) % 256, y], bpx[(x + 1) % 256, y], bpx[x, (y - 1) % 256], bpx[x, (y + 1) % 256]]
            if me not in nbrs:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    cpx[x, y] = top_n
    bone = clean

    out_path = os.path.join(ASSETS_DIR, "bone.png")
    bone.save(out_path)
    assert_sprite_valid(out_path, 256, 256, opaque=True)

    # Save 3x2 tiled verification (768x512) WITH terrain.png overlay around a ground block!
    tile3x2 = Image.new("RGBA", (256 * 3, 256 * 2), (253, 201, 177, 255))
    for ty in range(2):
        for tx in range(3):
            tile3x2.paste(bone, (tx * 256, ty * 256))
    tile3x2.convert("RGB").save(os.path.join(RAW_DIR, "inspect_bone_3x2.png"))

    # Also build a ground-block test over sky showing bone.png tiled 3x2 clipped to a multi-tier ground block + terrain.png overlay!
    terrain = Image.open(os.path.join(ASSETS_DIR, "terrain.png")).convert("RGBA")
    def tframe(idx):
        return terrain.crop((idx * 32, 0, (idx + 1) * 32, 32))

    # Build a 16x10 tile (512x320) test scene with both a wide ground island (with underside!) and stepped ground
    gw, gh = 32 * 18, 32 * 11
    test = Image.new("RGBA", (gw, gh), (253, 201, 177, 255))  # apricot sky

    # Map of tile IDs (-1 = sky, 0..11 = terrain overlay tile IDs)
    # Show: floating 8x4 thick bone island on top-left (tests TL, topA, topB, TR, L, insideA/B/C, R, underL, underM, underR)
    # plus a wider 16x4 bottom ground mass spanning across 256px horizontal & vertical bone seams!
    grid = [[-1] * 18 for _ in range(11)]
    # Floating block: cols 1..9, rows 1..4
    grid[1][1:10] = [0, 1, 2, 1, 2, 1, 2, 1, 3]
    grid[2][1:10] = [4, 5, 6, 8, 5, 6, 8, 5, 7]
    grid[3][1:10] = [4, 8, 5, 6, 8, 5, 6, 8, 7]
    grid[4][1:10] = [9, 10, 10, 10, 10, 10, 10, 10, 11]
    # Second floating narrow 3x2 block on right: cols 12..16, rows 2..3
    grid[2][12:17] = [0, 1, 2, 1, 3]
    grid[3][12:17] = [9, 10, 10, 10, 11]
    # Wide bottom ground mass spanning 0..17, rows 6..10 (576px wide -> crosses TWO 256px bone seams!)
    grid[6][0:18] = [1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2]
    for r in range(7, 11):
        grid[r][0:18] = [5, 6, 8, 5, 6, 8, 5, 6, 8, 5, 6, 8, 5, 6, 8, 5, 6, 8]

    for r in range(11):
        for c in range(18):
            tid = grid[r][c]
            if tid == -1:
                continue
            wx, wy = c * 32, r * 32
            # World-space crop of bone.png modulo 256!
            bx, by = wx % 256, wy % 256
            patch = bone.crop((bx, by, bx + 32, by + 32)).convert("RGBA")
            test.paste(patch, (wx, wy))
            ov = tframe(tid)
            test.paste(ov, (wx, wy), ov)

    test.convert("RGB").save(os.path.join(RAW_DIR, "inspect_bone_with_overlay.png"))
    print("Built bone.png + 3x2 & overlay inspection renders!")


if __name__ == "__main__":
    build_bone()
