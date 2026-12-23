#!/usr/bin/env python3
"""Build all 9 Part C gameplay sprites (scab, platelet, bridge, web, staph, staph-small, leech, mosquito, proboscis)."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_c import (
    ASSETS_DIR,
    RAW_C_DIR,
    TRANS,
    rgba,
    remove_chroma,
    keep_largest_components,
    sample_grid_clean,
    ensure_outline_c,
    despike_rgba,
    remove_orphans,
    save_inspect_4x,
    verify_png_basic,
    C_OUTLINE, C_PLUM, C_PLUM_LINE, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
    C_CREAM, C_CREAM_AP,
    C_ROSE, C_CORAL, C_RIVER, C_BERRY,
    C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP,
    C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST, C_BONE_DK, C_BONE_CAV, C_BONE_UND,
    C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP, C_BLUSH,
    C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
    C_SCAB_HI, C_SCAB_TOP, C_SCAB_LT, C_SCAB_MID, C_SCAB_DK, C_SCAB_DEEP, C_SCAB_UND,
    C_FIB_HI, C_FIB_MID, C_FIB_DK,
    C_VIO_LT, C_VIO_MID, C_VIO_DK, C_VIO_DEEP,
)


def shift_im(im: Image.Image, dx: int, dy: int) -> Image.Image:
    out = Image.new("RGBA", im.size, TRANS)
    out.paste(im, (dx, dy), im)
    return out


def scale_sprite_anchor_bottom(im: Image.Image, new_w: int, new_h: int, frame_w: int, frame_h: int, cx_off: int = 0, bot_y: int | None = None) -> Image.Image:
    bb = im.getbbox()
    if bb is None:
        return Image.new("RGBA", (frame_w, frame_h), TRANS)
    crop = im.crop(bb)
    scaled = crop.resize((max(1, new_w), max(1, new_h)), Image.Resampling.NEAREST)
    out = Image.new("RGBA", (frame_w, frame_h), TRANS)
    ox = (frame_w - new_w) // 2 + cx_off
    oy = (frame_h if bot_y is None else bot_y) - new_h
    out.paste(scaled, (ox, oy), scaled)
    return out


# ==============================================================================
# 1. SCAB (32x32, 3 frames -> 96x32)
#    0: whole (joins side by side), 1: cracked, 2: crumbling
# ==============================================================================
def build_scab():
    W, H = 32, 32

    def make_whole() -> Image.Image:
        im = Image.new("RGBA", (W, H), TRANS)
        px = im.load()

        bot_wave = [29, 29, 30, 30, 30, 29, 29, 28, 28, 29, 30, 30, 31, 31, 30, 29,
                    29, 29, 30, 30, 29, 28, 28, 29, 30, 30, 30, 29, 29, 29, 29, 29]
        top_lip = [6, 6, 7, 7, 7, 6, 6, 5, 5, 6, 6, 7, 7, 6, 6, 5,
                   6, 6, 7, 7, 6, 6, 5, 5, 6, 7, 7, 6, 6, 6, 6, 6]

        for x in range(W):
            by = bot_wave[x]
            px[x, 0] = rgba(C_SCAB_UND)
            for y in range(1, by + 1):
                if y == by:
                    px[x, y] = rgba(C_OUTLINE)
                elif y == by - 1:
                    px[x, y] = rgba(C_SCAB_UND)
                elif y == by - 2:
                    px[x, y] = rgba(C_SCAB_DEEP)
                elif y == 1:
                    px[x, y] = rgba(C_SCAB_HI)
                elif y == 2:
                    px[x, y] = rgba(C_SCAB_HI if (x % 5 != 0) else C_SCAB_TOP)
                elif y < top_lip[x] - 1:
                    px[x, y] = rgba(C_SCAB_TOP)
                elif y == top_lip[x] - 1:
                    px[x, y] = rgba(C_SCAB_LT)
                elif y >= by - 5:
                    px[x, y] = rgba(C_SCAB_DK)
                else:
                    px[x, y] = rgba(C_SCAB_MID)

        nodules = [
            (0.0,  14.0, 5.2, 4.0),
            (11.0, 12.5, 5.4, 3.8),
            (22.0, 14.5, 5.6, 4.2),
            (6.0,  21.5, 5.0, 3.6),
            (17.5, 22.0, 5.5, 3.8),
            (28.0, 21.0, 4.8, 3.5),
        ]
        for (cx, cy, rx, ry) in nodules:
            for y in range(6, 28):
                for x in range(W):
                    if y >= bot_wave[x] - 2:
                        continue
                    dx = ((x - cx + 16.0) % 32.0) - 16.0
                    dy = y - cy
                    d = (dx / rx) ** 2 + (dy / ry) ** 2
                    if d <= 1.0:
                        if dy < -ry * 0.35 and d > 0.35:
                            col = C_SCAB_LT
                        elif dy > ry * 0.45 or d > 0.78:
                            col = C_SCAB_DK if dy < ry * 0.55 else C_SCAB_DEEP
                        else:
                            col = C_SCAB_MID if dy > 0 else C_SCAB_LT
                        px[x, y] = rgba(col)

        for (x0, y0, x1, y1) in [(2, 10, 12, 14), (18, 9, 29, 13), (8, 19, 19, 23), (24, 18, 34, 22)]:
            steps = max(abs(x1 - x0), abs(y1 - y0))
            for i in range(steps + 1):
                xx = int(round(x0 + (x1 - x0) * i / steps)) % W
                yy = int(round(y0 + (y1 - y0) * i / steps))
                if 6 <= yy < bot_wave[xx] - 3:
                    px[xx, yy] = rgba(C_SCAB_TOP if i % 2 == 0 else C_SCAB_LT)

        return im

    f0 = make_whole()

    # Frame 1: CRACKED
    f1 = f0.copy()
    p1 = f1.load()
    cracks = [
        [(15, 0), (15, 1), (14, 2), (14, 3), (15, 4), (16, 5), (16, 6), (15, 7), (15, 8),
         (14, 9), (13, 10), (13, 11), (14, 12), (15, 13), (16, 14), (16, 15), (15, 16),
         (14, 17), (14, 18), (15, 19), (16, 20), (16, 21), (15, 22), (14, 23), (14, 24),
         (15, 25), (15, 26), (14, 27), (14, 28), (14, 29)],
        [(13, 11), (12, 11), (11, 12), (10, 12), (9, 13), (8, 13), (7, 14), (6, 15), (5, 15)],
        [(16, 15), (17, 15), (18, 14), (19, 14), (20, 13), (21, 13), (22, 12), (23, 12), (24, 11)],
        [(7, 0), (7, 1), (8, 2), (8, 3), (9, 4), (9, 5), (8, 6)],
        [(25, 0), (25, 1), (24, 2), (24, 3), (23, 4), (23, 5), (24, 6), (24, 7)],
    ]
    for path in cracks:
        for idx, (cx, cy) in enumerate(path):
            if 0 <= cx < W and 0 <= cy < H and p1[cx, cy][3] > 0:
                p1[cx, cy] = rgba(C_OUTLINE)
                if idx % 3 == 1 and cx + 1 < W and p1[cx + 1, cy][3] > 0:
                    p1[cx + 1, cy] = rgba(C_SCAB_UND)
                if cx - 1 >= 0 and p1[cx - 1, cy][3] > 0 and p1[cx - 1, cy][:3] not in (C_OUTLINE, C_SCAB_UND):
                    p1[cx - 1, cy] = rgba(C_SCAB_HI if cy < 10 else C_SCAB_TOP)

    # Frame 2: CRUMBLING — angular fractured scab crust shards splitting along the exact fault lines!
    f2 = Image.new("RGBA", (W, H), TRANS)
    p0 = f0.load()
    p2 = f2.load()

    def copy_polygon_shard(poly_pts, ox: int, oy: int):
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon(poly_pts, fill=255)
        mpx = mask.load()
        for sy in range(H):
            for sx in range(W):
                if mpx[sx, sy] > 0 and p0[sx, sy][3] > 0:
                    tx, ty = sx + ox, sy + oy
                    if 1 <= tx < W - 1 and 1 <= ty < H - 1:
                        p2[tx, ty] = p0[sx, sy]

    # Top-left jagged crust shard (retains flat pale walkable top crust!)
    copy_polygon_shard([(1, 1), (13, 1), (12, 6), (10, 12), (4, 14), (1, 11)], -1, 1)
    # Top-right jagged crust shard (tilted slightly down)
    copy_polygon_shard([(17, 1), (30, 1), (30, 10), (24, 13), (18, 11), (16, 6)], 1, 2)
    # Center-lower falling angular flake
    copy_polygon_shard([(7, 15), (16, 14), (17, 22), (12, 26), (6, 23)], -1, 4)
    # Bottom-right smaller falling shard
    copy_polygon_shard([(19, 15), (27, 15), (28, 22), (23, 25), (18, 22)], 2, 5)
    # Falling crust crumbs in the split gaps
    for (kx, ky, col) in [
        (14, 8, C_SCAB_TOP), (15, 8, C_SCAB_LT), (14, 9, C_SCAB_MID),
        (2, 19, C_SCAB_LT),  (3, 19, C_SCAB_MID),
        (16, 28, C_SCAB_LT), (17, 28, C_SCAB_DK),
        (29, 17, C_SCAB_TOP),
    ]:
        p2[kx, ky] = rgba(col)
    f2 = ensure_outline_c(f2, C_OUTLINE)

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))
    sheet.paste(f2, (W * 2, 0))

    out = os.path.join(ASSETS_DIR, "scab.png")
    sheet.save(out)
    verify_png_basic(out, 96, 32)
    save_inspect_4x(sheet, "scab", scale=4, frame_w=32)


# ==============================================================================
# 2. PLATELET (32x32, 3 frames -> 96x32)
#    0: waiting, 1: waving, 2: happily linked (arms stretched wide left & right!)
# ==============================================================================
def build_platelet():
    raw = Image.open(os.path.join(RAW_C_DIR, "platelet_disc_raw.jpg"))
    cut = remove_chroma(raw, mode="magenta", tol=72, erode_halo=2, remove_interior=False)
    cut = keep_largest_components(cut, min_ratio=0.01)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS,
        C_CREAM, C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
        C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST,
        C_ROSE, C_CORAL, C_RED_LT, C_RED,
    ]
    W, H = 32, 32
    # Fit adorable scalloped platelet nicely into 28x24 anchored flush to bottom edge y=32!
    sw, sh = cut.size
    tw = 28
    th = max(20, min(25, int(round(tw * sh / sw))))
    base = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=110, outline_boost=0.28, white_boost=0.28)
    base = remove_orphans(base)
    base = despike_rgba(base)

    # Frame 1 (WAVING): directly from Nano Banana base (which already has a cheerful waving pose!)
    f1 = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = H - th - 1
    f1.paste(base, (ox, oy), base)
    f1 = ensure_outline_c(f1, C_OUTLINE)
    bb1 = f1.getbbox()
    if bb1 and bb1[3] < H:
        f1 = shift_im(f1, 0, H - bb1[3])

    # Let's make the 3 frames unmistakably distinct & charming while keeping exact size, ground line, and identity:
    # - Frame 0 (WAITING): calm cute scalloped cloud-platelet standing eagerly, both arms resting down at sides, cheerful sparkle eyes + gentle smile!
    # - Frame 1 (WAVING): cheerful bounce up 1px, right arm waving high enthusiastically in greeting + happy open smile!
    # - Frame 2 (HAPPILY LINKED): both plump arms stretched all the way out horizontally to x=0 and x=31 (so adjacent platelets visibly link hands!), happy ^_^ joyful crescent eyes + rosy cheeks!

    # Extract clean armless body from f1 (masking out the protruding right arm at x>=24, y>=18)
    body = f1.copy()
    bpx = body.load()
    for y in range(20, 28):
        for x in range(26, W):
            if bpx[x, y][3] > 0:
                bpx[x, y] = TRANS
    body = remove_orphans(body)
    body = ensure_outline_c(body, C_OUTLINE)

    # Note: sampled platelet body uses warm honey C_BONE_MID (#fcb748), C_BONE_LT (#fdd475), C_BONE_AMB (#f78c1e)!
    # Match those EXACT body colors on every added arm & face edit so there is zero color mismatch!
    f0 = body.copy()
    d0 = ImageDraw.Draw(f0)
    d0.rectangle([25, 22, 27, 25], fill=rgba(C_BONE_AMB), outline=rgba(C_OUTLINE))
    f0.putpixel((26, 23), rgba(C_BONE_MID))

    # Frame 1: WAVING (body lively + warm honey waving right arm raised cleanly to y=11!)
    f1_wave = body.copy()
    d1 = ImageDraw.Draw(f1_wave)
    for (ax, ay, r) in [(25, 19, 2), (27, 17, 2), (28, 14, 2), (28, 12, 2)]:
        d1.ellipse([ax - r, ay - r, ax + r, ay + r], fill=rgba(C_BONE_MID), outline=rgba(C_OUTLINE))
    # Remove interior outline seam where arm joins body
    for y in range(17, 22):
        f1_wave.putpixel((24, y), rgba(C_BONE_MID))
        f1_wave.putpixel((25, y), rgba(C_BONE_MID))
    for (ax, ay) in [(27, 16), (28, 13), (28, 11)]:
        f1_wave.putpixel((ax, ay), rgba(C_BONE_LT))
    f1_wave.putpixel((30, 8), rgba(C_WHITE))
    f1_wave.putpixel((25, 8), rgba(C_GOLD_LT))
    f1_wave = ensure_outline_c(f1_wave, C_OUTLINE)

    # Frame 2: HAPPILY LINKED (arms stretched to x=0 and x=31 + clean ^ ^ joyful eyes in matching honey!)
    f2 = body.copy()
    p2 = f2.load()
    d2 = ImageDraw.Draw(f2)
    # Clear the open eyes cleanly (x=14..24, y=15..22) with exact matching body fill C_BONE_MID!
    for y in range(15, 22):
        for x in range(14, 25):
            if p2[x, y][3] > 0:
                p2[x, y] = rgba(C_BONE_MID)
    # Crisp separated cheerful ^ ^ curved happy eyes! (left eye x=15..18, right eye x=21..24)
    for (ecx, ey) in [(16, 18), (22, 18)]:
        p2[ecx - 1, ey + 1] = rgba(C_OUTLINE)
        p2[ecx,     ey]     = rgba(C_OUTLINE)
        p2[ecx + 1, ey]     = rgba(C_OUTLINE)
        p2[ecx + 2, ey + 1] = rgba(C_OUTLINE)
    # Cute rosy blush cheeks pop cleanly under both ^ ^ eyes
    for (bx, by) in [(14, 21), (15, 21), (23, 21), (24, 21)]:
        if p2[bx, by][3] > 0:
            p2[bx, by] = rgba(C_ROSE)
    # Stretch BOTH matching warm honey arms horizontally straight to x=0 and x=31 at y=18..22!
    d2.rectangle([0, 18, 6, 22], fill=rgba(C_BONE_MID), outline=rgba(C_OUTLINE))
    d2.line([(0, 19), (6, 19)], fill=rgba(C_BONE_LT))
    d2.line([(0, 20), (6, 20)], fill=rgba(C_BONE_MID))
    d2.line([(0, 21), (6, 21)], fill=rgba(C_BONE_AMB))
    # Blend left shoulder smoothly into body
    for y in range(19, 22):
        p2[6, y] = rgba(C_BONE_MID)
    d2.rectangle([25, 18, 31, 22], fill=rgba(C_BONE_MID), outline=rgba(C_OUTLINE))
    d2.line([(25, 19), (31, 19)], fill=rgba(C_BONE_LT))
    d2.line([(25, 20), (31, 20)], fill=rgba(C_BONE_MID))
    d2.line([(25, 21), (31, 21)], fill=rgba(C_BONE_AMB))
    for y in range(19, 22):
        p2[25, y] = rgba(C_BONE_MID)

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1_wave, (W, 0))
    sheet.paste(f2, (W * 2, 0))

    out = os.path.join(ASSETS_DIR, "platelet.png")
    sheet.save(out)
    verify_png_basic(out, 96, 32)
    save_inspect_4x(sheet, "platelet", scale=4, frame_w=32)


# ==============================================================================
# 3. BRIDGE (32x20, 3 frames -> 96x20)
#    Platelets holding hands as a bridge: left end, middle, right end.
#    CRITICAL: Walkable top at y=2! Joins seamlessly left + mid*N + right!
# ==============================================================================
def build_bridge():
    W, H = 32, 20

    def draw_platelet_link(is_left: bool, is_right: bool) -> Image.Image:
        im = Image.new("RGBA", (W, H), TRANS)
        px = im.load()
        d = ImageDraw.Draw(im)

        # Each 32x20 tile shows a plump golden linked platelet holding hands across the bridge!
        # Walkable top outline at y=1, bright walkable flat golden cushion top at y=2..4!
        # Body spans x=4..27 (or extends smoothly into held hands at x=0..5 and x=26..31).
        x_start = 4 if is_left else 0
        x_end = 27 if is_right else 31

        # 1. Held-hand fibrin-clasped arms bridging across x=0..6 (if not left) and x=25..31 (if not right)
        if not is_left:
            # Arm & clasped hand flush at x=0 (y=4..12)
            d.rectangle([0, 3, 7, 13], fill=rgba(C_GOLD_MID))
            d.line([(0, 2), (7, 2)], fill=rgba(C_OUTLINE))
            d.line([(0, 3), (7, 3)], fill=rgba(C_CREAM))
            d.line([(0, 4), (7, 4)], fill=rgba(C_GOLD_LT))
            d.line([(0, 5), (7, 5)], fill=rgba(C_GOLD))
            d.line([(0, 12), (7, 12)], fill=rgba(C_GOLD_DK))
            d.line([(0, 13), (7, 13)], fill=rgba(C_OUTLINE))
            # Cute clasped knuckle highlight right at x=0..1!
            d.rectangle([0, 6, 2, 10], fill=rgba(C_GOLD_LT))
            px[0, 8] = rgba(C_BONE_RUST)
            px[1, 8] = rgba(C_BONE_RUST)
        if not is_right:
            d.rectangle([24, 3, 31, 13], fill=rgba(C_GOLD_MID))
            d.line([(24, 2), (31, 2)], fill=rgba(C_OUTLINE))
            d.line([(24, 3), (31, 3)], fill=rgba(C_CREAM))
            d.line([(24, 4), (31, 4)], fill=rgba(C_GOLD_LT))
            d.line([(24, 5), (31, 5)], fill=rgba(C_GOLD))
            d.line([(24, 12), (31, 12)], fill=rgba(C_GOLD_DK))
            d.line([(24, 13), (31, 13)], fill=rgba(C_OUTLINE))
            d.rectangle([29, 6, 31, 10], fill=rgba(C_GOLD_LT))
            px[31, 8] = rgba(C_BONE_RUST)
            px[30, 8] = rgba(C_BONE_RUST)

        # 2. Plump flat-topped scalloped golden platelet cushion body (x=4..27, y=2..17)!
        # Scalloped bottom bumps & flat sunlit walkable top at y=2!
        body_mask = set()
        for y in range(2, 18):
            for x in range(3, 29):
                # Flat top edge across y=2..4 (x=6..25), rounded shoulders on left/right ends
                if is_left and x < 5 and y < 4:
                    continue
                if is_right and x > 26 and y < 4:
                    continue
                # Scalloped rounded bottom lobes centered at x=8, 15.5, 23
                in_rect = (5 <= x <= 26) and (2 <= y <= 14)
                in_lobe = (
                    ((x - 8.5) / 5.0) ** 2 + ((y - 11.5) / 5.5) ** 2 <= 1.0
                    or ((x - 15.5) / 5.5) ** 2 + ((y - 12.2) / 5.6) ** 2 <= 1.0
                    or ((x - 22.5) / 5.0) ** 2 + ((y - 11.5) / 5.5) ** 2 <= 1.0
                )
                in_cap_l = is_left and ((x - 5.5) / 3.8) ** 2 + ((y - 8.5) / 5.5) ** 2 <= 1.0
                in_cap_r = is_right and ((x - 25.5) / 3.8) ** 2 + ((y - 8.5) / 5.5) ** 2 <= 1.0
                if in_rect or in_lobe or in_cap_l or in_cap_r:
                    body_mask.add((x, y))

        for (x, y) in body_mask:
            if y == 2:
                col = C_CREAM
            elif y == 3:
                col = C_CREAM if (x % 4 != 0) else C_GOLD_LT
            elif y == 4:
                col = C_GOLD_LT
            elif y >= 15:
                col = C_GOLD_DK
            elif y >= 13:
                col = C_GOLD_MID
            else:
                col = C_GOLD
            px[x, y] = rgba(col)

        # Crisp dark plum outline around the platelet body (leaving open-join x=0 and x=31 continuous!)
        for (x, y) in list(body_mask):
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in body_mask:
                    # Don't overwrite the arm bridge connections on the left/right edges!
                    if not is_left and nx <= 6 and 3 <= ny <= 12:
                        continue
                    if not is_right and nx >= 25 and 3 <= ny <= 12:
                        continue
                    px[nx, ny] = rgba(C_OUTLINE)

        # Ensure walkable top outline is rock solid at y=1 across the whole walkable span!
        for x in range(0 if not is_left else 5, W if not is_right else 27):
            if px[x, 2][3] > 0:
                px[x, 1] = rgba(C_OUTLINE)
                px[x, 2] = rgba(C_CREAM)

        # 3. Adorable tiny smiling linked platelet face right in the middle of each platelet (x=11..20, y=7..13)!
        # Cute happy ^_^ squinting joyful eyes + pink blush + tiny happy smile!
        for ecx in (12, 19):
            px[ecx - 1, 9] = rgba(C_OUTLINE)
            px[ecx, 8] = rgba(C_OUTLINE)
            px[ecx + 1, 9] = rgba(C_OUTLINE)
        # Rosy cheeks
        px[9, 10] = rgba(C_ROSE)
        px[10, 10] = rgba(C_ROSE)
        px[21, 10] = rgba(C_ROSE)
        px[22, 10] = rgba(C_ROSE)
        # Happy little smile
        px[14, 11] = rgba(C_OUTLINE)
        px[15, 12] = rgba(C_OUTLINE)
        px[16, 12] = rgba(C_OUTLINE)
        px[17, 11] = rgba(C_OUTLINE)
        px[15, 11] = rgba(C_RED_LT)
        px[16, 11] = rgba(C_RED_LT)

        # Subtle dangling little happy feet tucked underneath (y=17..19) so they feel alive!
        for fx in (10, 20):
            d.rectangle([fx, 16, fx + 3, 19], fill=rgba(C_GOLD_MID), outline=rgba(C_OUTLINE))
            px[fx + 1, 17] = rgba(C_GOLD)

        return im

    f0 = draw_platelet_link(is_left=True,  is_right=False)
    f1 = draw_platelet_link(is_left=False, is_right=False)
    f2 = draw_platelet_link(is_left=False, is_right=True)

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))
    sheet.paste(f2, (W * 2, 0))

    out = os.path.join(ASSETS_DIR, "bridge.png")
    sheet.save(out)
    verify_png_basic(out, 96, 20)
    save_inspect_4x(sheet, "bridge", scale=4, frame_w=32)

    # Tiled 4-segment bridge preview (left + mid + mid + right)!
    tiled = Image.new("RGBA", (W * 4, H), TRANS)
    for i, fr in enumerate([f0, f1, f1, f2]):
        tiled.paste(fr, (i * W, 0))
    save_inspect_4x(tiled, "bridge_tiled", scale=4)


# ==============================================================================
# 4. WEB (64x40, 3 frames -> 192x40) — CLEAN CRISP WOVEN FIBRIN TRAMPOLINE
#    0: resting, 1: pressed, 2: sprung
# ==============================================================================
def build_web():
    raw = Image.open(os.path.join(RAW_C_DIR, "web_raw.jpg"))
    cut = remove_chroma(raw, mode="magenta", tol=72, erode_halo=2, remove_interior=True)
    cut = keep_largest_components(cut, min_ratio=0.01)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_SCAB_UND, C_SCAB_DEEP, C_SCAB_DK, C_SCAB_MID, C_SCAB_LT, C_SCAB_TOP,
        C_CREAM, C_FIB_HI, C_FIB_MID, C_FIB_DK, C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    ]
    W, H = 64, 40
    # Sample crisp caramel posts straight from Nano Banana web_raw!
    sw, sh = cut.size
    target_w = 60
    target_h = 26
    sampled = sample_grid_clean(cut, target_w, target_h, allowed, alpha_thresh=115, outline_boost=0.28)
    sampled = remove_orphans(sampled)
    sampled = despike_rgba(sampled)

    # Extract clean left post (x < 16) and right post (x >= 44) anchored flush to y=39!
    posts_base = Image.new("RGBA", (W, H), TRANS)
    spx = sampled.load()
    pbx = posts_base.load()
    ox, oy = 2, H - target_h - 1
    for y in range(target_h):
        for x in range(target_w):
            if x < 15 or x >= target_w - 15:
                if spx[x, y][3] > 0:
                    pbx[ox + x, oy + y] = spx[x, y]
    posts_base = ensure_outline_c(posts_base, C_OUTLINE)
    bbp = posts_base.getbbox()
    if bbp and bbp[3] < H:
        posts_base = shift_im(posts_base, 0, H - bbp[3])

    def build_web_frame(sag_px: float, post_lean: float, glow: bool = False) -> Image.Image:
        fr = Image.new("RGBA", (W, H), TRANS)
        px = fr.load()
        pbase = posts_base.load()

        # 1. Draw caramel anchor posts with slight elastic lean at top (bases rock-solid at y=39!)
        for x in range(W):
            is_l = x < 20
            is_r = x >= 44
            if not (is_l or is_r):
                continue
            for y in range(H):
                if pbase[x, y][3] == 0:
                    continue
                ht = max(0.0, min(1.0, (H - 1 - y) / 26.0))
                dx = int(round(post_lean * ht * (1 if is_l else -1)))
                nx = max(0, min(W - 1, x + dx))
                px[nx, y] = pbase[x, y]

        # 2. Draw crisp, unmistakable 16-bit woven fibrin hammock web spanning x=12..51!
        # Top lip anchored at y_top = 18 + sag*curve, bottom lip at y_bot = 27 + sag*curve!
        y_top_arr = {}
        y_bot_arr = {}
        for x in range(13, 51):
            u = (x - 31.5) / 19.0  # -1..+1
            curve = max(0.0, 1.0 - u * u)
            # Natural gentle trampoline oval thickness: 4px near ties, 9px in middle
            thick = 4.2 + 5.2 * curve
            cy = 23.0 + sag_px * curve
            yt = int(round(cy - thick * 0.5))
            yb = int(round(cy + thick * 0.5))
            yt = max(4, min(H - 8, yt))
            yb = max(yt + 4, min(H - 3, yb))
            y_top_arr[x] = yt
            y_bot_arr[x] = yb

            # Paint top & bottom crisp dark plum outlines + clean sunlit woven cream-gold fibrin net!
            px[x, yt - 1] = rgba(C_OUTLINE)
            px[x, yb + 1] = rgba(C_OUTLINE)
            for y in range(yt, yb + 1):
                if y == yt:
                    col = C_WHITE if (glow and x % 2 == 0) else C_FIB_HI
                elif y == yt + 1:
                    col = C_FIB_HI if ((x + y) % 3 != 0) else C_FIB_MID
                elif y == yb:
                    col = C_SCAB_MID
                elif y == yb - 1:
                    col = C_FIB_DK
                else:
                    # Crisp clean diagonal criss-cross silk weave pattern (zero mud, zero black specks!)
                    d1 = (x + (y - yt) * 2) % 6
                    d2 = (x - (y - yt) * 2) % 6
                    if d1 in (0, 1) or d2 in (0, 1):
                        col = C_WHITE if (glow and d1 == 0) else C_FIB_HI
                    elif d1 == 2 or d2 == 2:
                        col = C_FIB_MID
                    else:
                        col = C_SCAB_LT
                px[x, y] = rgba(col)

        # 3. Crisp golden platelet tie-ropes & knots wrapping cleanly around both posts at y=21..25!
        d = ImageDraw.Draw(fr)
        for (kx0, kx1, knot_x) in [(2, 14, 12), (49, 61, 51)]:
            # Horizontal golden rope band across post
            for x in range(kx0, kx1 + 1):
                if 0 <= x < W and any(px[x, yy][3] > 0 for yy in range(18, 28)):
                    px[x, 21] = rgba(C_OUTLINE)
                    px[x, 22] = rgba(C_GOLD_LT if (x % 3 == 0) else C_GOLD)
                    px[x, 23] = rgba(C_GOLD_MID)
                    px[x, 24] = rgba(C_OUTLINE)
            # Chunky golden platelet knot tie where web meets post
            d.ellipse([knot_x - 2, 20, knot_x + 2, 25], fill=rgba(C_GOLD), outline=rgba(C_OUTLINE))
            px[knot_x - 1, 21] = rgba(C_GOLD_LT)

        fr = remove_orphans(fr)
        return fr

    f0 = build_web_frame(sag_px=+0.5, post_lean=0.0, glow=False)
    f1 = build_web_frame(sag_px=+8.0, post_lean=+1.2, glow=False)  # Pressed down deep, stays cleanly above y=39!
    f2 = build_web_frame(sag_px=-9.5, post_lean=-1.0, glow=True)   # Sprung high with bright cream-white highlight!

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))
    sheet.paste(f2, (W * 2, 0))

    out = os.path.join(ASSETS_DIR, "web.png")
    sheet.save(out)
    verify_png_basic(out, 192, 40)
    save_inspect_4x(sheet, "web", scale=4, frame_w=64)


# ==============================================================================
# 5. STAPH (48x56, 4 frames -> 192x56) & STAPH-SMALL (28x28, 3 frames -> 84x28)
# ==============================================================================
def build_staph_and_small():
    raw = Image.open(os.path.join(RAW_C_DIR, "staph_raw.jpg"))
    cut = remove_chroma(raw, mode="magenta", tol=72, erode_halo=2, remove_interior=False)
    cut = keep_largest_components(cut, min_ratio=0.01)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
        C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST,
    ]
    W, H = 48, 56
    sw, sh = cut.size
    th = 50
    tw = max(24, min(42, int(round(th * sw / sh))))
    rest_s = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=115, outline_boost=0.28, white_boost=0.32)
    rest_s = remove_orphans(rest_s)
    rest_s = despike_rgba(rest_s)

    f0 = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = H - th - 1
    f0.paste(rest_s, (ox, oy), rest_s)
    f0 = ensure_outline_c(f0, C_OUTLINE)
    bb0 = f0.getbbox()
    if bb0 and bb0[3] < H:
        f0 = shift_im(f0, 0, H - bb0[3])

    f1 = scale_sprite_anchor_bottom(rest_s, min(W - 4, int(round(tw * 1.18))), int(round(th * 0.80)), W, H, bot_y=H - 1)
    f1 = ensure_outline_c(f1, C_OUTLINE)
    bb1 = f1.getbbox()
    if bb1 and bb1[3] < H:
        f1 = shift_im(f1, 0, H - bb1[3])

    f2 = scale_sprite_anchor_bottom(rest_s, max(20, int(round(tw * 0.90))), min(H - 4, int(round(th * 1.04))), W, H, bot_y=H - 3)
    f2 = ensure_outline_c(f2, C_OUTLINE)

    # Frame 3: SQUASHED — clean crisp pancake stack + tidy wincing eyes (no ragged resize artifacts!)
    f3 = Image.new("RGBA", (W, H), TRANS)
    d3 = ImageDraw.Draw(f3)
    # 3 pancakes stacked tightly at bottom y=40..55
    for (cx, cy, rx, ry) in [(24, 51, 20, 4), (24, 46, 16, 3.5), (24, 42, 13, 3.2)]:
        d3.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=rgba(C_GOLD_MID), outline=rgba(C_OUTLINE))
        d3.ellipse([cx - rx + 2, cy - ry + 1, cx + rx - 2, cy + 1], fill=rgba(C_GOLD))
        d3.line([(cx - rx + 5, int(cy - ry + 1)), (cx - 2, int(cy - ry + 1))], fill=rgba(C_GOLD_LT))
    d3.line([(16, 40), (20, 40)], fill=rgba(C_WHITE))
    # Cute squashed flat wince eyes on top pancake
    for (ex, ey) in [(24, 42), (31, 42)]:
        d3.line([(ex - 2, ey - 1), (ex + 1, ey)], fill=rgba(C_OUTLINE))
        d3.line([(ex - 2, ey + 1), (ex + 1, ey)], fill=rgba(C_OUTLINE))
    # Tiny squashed dots on middle pancake
    f3.putpixel((26, 47), rgba(C_OUTLINE))
    f3.putpixel((31, 47), rgba(C_OUTLINE))
    # Little squashed feet sticking out bottom
    d3.rectangle([13, 53, 18, 55], fill=rgba(C_GOLD_MID), outline=rgba(C_OUTLINE))
    d3.rectangle([30, 53, 35, 55], fill=rgba(C_GOLD_MID), outline=rgba(C_OUTLINE))

    sheet = Image.new("RGBA", (W * 4, H), TRANS)
    for i, fr in enumerate([f0, f1, f2, f3]):
        sheet.paste(fr, (i * W, 0))
    out = os.path.join(ASSETS_DIR, "staph.png")
    sheet.save(out)
    verify_png_basic(out, 192, 56)
    save_inspect_4x(sheet, "staph", scale=4, frame_w=48)

    # --- STAPH-SMALL (28x28, 3 frames -> 84x28): ONE CLEAN ROUND GOLDEN BALL ---
    # Extract clean face/eye expression from the top ball, drawn cleanly onto a crisp round golden ball so zero rim wings leak from ball #2!
    SW, SH = 28, 28

    def draw_gold_germ(rx: float, ry: float, cy: float, foot_y: int | None, eye_mode: str = "grumpy") -> Image.Image:
        fr = Image.new("RGBA", (SW, SH), TRANS)
        px = fr.load()
        d = ImageDraw.Draw(fr)
        cx = 13.5

        # Stubby little feet first (underneath ball)
        if foot_y is not None:
            for fx in (8, 16):
                d.rectangle([fx, foot_y - 3, fx + 4, foot_y], fill=rgba(C_OUTLINE))
                d.rectangle([fx + 1, foot_y - 2, fx + 3, foot_y - 1], fill=rgba(C_GOLD_MID))
                px[fx + 2, foot_y - 2] = rgba(C_GOLD)

        # Round golden ball matching staph.png's exact rich warm honey-gold color ramp!
        ball = set()
        for y in range(SH):
            for x in range(SW):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    ball.add((x, y))
        for (x, y) in ball:
            is_edge = any((x + ox, y + oy) not in ball for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                px[x, y] = rgba(C_OUTLINE)
            else:
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if ny > 0.72:
                    col = C_BONE_RUST
                elif ny > 0.42 or nx > 0.72:
                    col = C_GOLD_DK
                elif (nx + 0.42) ** 2 + (ny + 0.48) ** 2 <= 0.08:
                    col = C_WHITE
                elif (nx + 0.36) ** 2 + (ny + 0.42) ** 2 <= 0.25:
                    col = C_GOLD_LT
                elif ny < 0.05 and nx < 0.35:
                    col = C_GOLD
                else:
                    col = C_GOLD_MID
                px[x, y] = rgba(col)

        # Mischievous grumpy-cute expressive eyes matching staph.png & bacillus.png (wide readable sclera, crisp angled brow!)
        ey = int(round(cy + (0 if eye_mode != "squashed" else 1)))
        if eye_mode in ("grumpy", "jump"):
            # Wide expressive left eye (x=12..16, y=ey-2..ey+2) & right eye (x=18..21, y=ey-2..ey+2)
            # Soft bottom outline only — angled fierce V-brow on top (NO chunky black square sunglasses!)
            for (ex0, ex1) in [(12, 16), (18, 21)]:
                for yy in range(ey - 1, ey + 3):
                    for xx in range(ex0, ex1 + 1):
                        if (xx, yy) in ball:
                            px[xx, yy] = rgba(C_WHITE)
                # Subtle lower eyelid rim
                for xx in range(ex0 + 1, ex1):
                    px[xx, ey + 3] = rgba(C_OUTLINE)
            # Crisp dark plum pupils looking right with tiny white sparkle
            for (px0, py0) in [(14, ey), (19, ey)]:
                px[px0, py0] = rgba(C_OUTLINE)
                px[px0 + 1, py0] = rgba(C_OUTLINE)
                px[px0, py0 + 1] = rgba(C_OUTLINE)
                px[px0 + 1, py0 + 1] = rgba(C_OUTLINE)
                px[px0, py0] = rgba(C_PLUM)
            # Angled V-shaped grumpy eyebrows right across the top of the eyes
            d.line([(11, ey - 3), (16, ey - 1)], fill=rgba(C_OUTLINE), width=1)
            d.line([(12, ey - 2), (16, ey)], fill=rgba(C_OUTLINE), width=1)
            d.line([(18, ey - 1), (22, ey - 3)], fill=rgba(C_OUTLINE), width=1)
            d.line([(18, ey), (21, ey - 2)], fill=rgba(C_OUTLINE), width=1)
            # Cute tiny grumpy frown
            px[16, ey + 4] = rgba(C_OUTLINE)
            px[17, ey + 4] = rgba(C_OUTLINE)
        else:
            # Squashed wincing eyes (> <)
            d.line([(12, ey - 1), (15, ey)], fill=rgba(C_OUTLINE))
            d.line([(12, ey + 1), (15, ey)], fill=rgba(C_OUTLINE))
            d.line([(21, ey - 1), (18, ey)], fill=rgba(C_OUTLINE))
            d.line([(21, ey + 1), (18, ey)], fill=rgba(C_OUTLINE))
            px[16, ey + 2] = rgba(C_OUTLINE)
            px[17, ey + 2] = rgba(C_OUTLINE)

        return fr

    s0 = draw_gold_germ(rx=10.5, ry=9.8, cy=14.5, foot_y=SH - 1, eye_mode="grumpy")   # resting
    s1 = draw_gold_germ(rx=9.2,  ry=11.0, cy=12.5, foot_y=SH - 3, eye_mode="jump")    # jumping!
    s2 = draw_gold_germ(rx=12.2, ry=5.4, cy=22.2, foot_y=None,   eye_mode="squashed") # squashed flat on bottom!

    s_sheet = Image.new("RGBA", (SW * 3, SH), TRANS)
    for i, fr in enumerate([s0, s1, s2]):
        s_sheet.paste(fr, (i * SW, 0))
    out_s = os.path.join(ASSETS_DIR, "staph-small.png")
    s_sheet.save(out_s)
    verify_png_basic(out_s, 84, 28)
    save_inspect_4x(s_sheet, "staph_small", scale=4, frame_w=28)


# ==============================================================================
# 6. LEECH (32x72, 2 frames -> 64x72)
#    0: mouth closed (smooth curved dome + cute pinched snout!), 1: mouth open
# ==============================================================================
def build_leech():
    raw = Image.open(os.path.join(RAW_C_DIR, "leech_raw.jpg"))
    cut = remove_chroma(raw, mode="green", tol=70, erode_halo=2, remove_interior=False)
    cut = keep_largest_components(cut, min_ratio=0.01)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_PLUM_LINE, C_WHITE, C_GLASS,
        C_VIO_LT, C_VIO_MID, C_VIO_DK, C_VIO_DEEP,
        C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP,
        C_BLUSH, C_RED_LT, C_ROSE, C_CORAL, C_RIVER, C_BERRY,
    ]
    W, H = 32, 72
    sw, sh = cut.size
    th = 66
    tw = min(28, max(20, int(round(th * sw / sh))))
    open_core = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=115, outline_boost=0.28, white_boost=0.30)
    open_core = remove_orphans(open_core)
    open_core = despike_rgba(open_core)

    f1 = Image.new("RGBA", (W, H), TRANS)
    ox = (W - tw) // 2
    oy = H - th - 1
    f1.paste(open_core, (ox, oy), open_core)
    f1 = ensure_outline_c(f1, C_OUTLINE)
    bb1 = f1.getbbox()
    if bb1 and bb1[3] < H:
        f1 = shift_im(f1, 0, H - bb1[3])

    # Build Frame 0 (MOUTH CLOSED) by seamlessly replacing the top sucker-mouth region (y < 22)
    # with a smooth, naturally curved glossy plum-violet rounded leech head & cute tucked pout!
    f0 = f1.copy()
    p0 = f0.load()
    # Erase everything above y=21 cleanly and sculpt a smooth curved head dome connecting seamlessly at y=21!
    # Check existing body span at y=21
    xs_21 = [x for x in range(W) if p0[x, 21][3] > 0]
    lx21, rx21 = min(xs_21), max(xs_21)
    # Clear y=0..20
    for y in range(21):
        for x in range(W):
            p0[x, y] = TRANS

    # Sculpt smooth rounded arch dome curving gracefully upward from (lx21..rx21, y=21) to top crest y=8!
    cx_h = (lx21 + rx21) * 0.5 + 0.5
    rx_h = (rx21 - lx21) * 0.5
    dome_pts = set()
    for y in range(8, 22):
        # Smooth super-elliptical rounded head profile curving slightly right toward snout
        t = (21 - y) / 13.0  # 0 at y=21, 1 at y=8
        row_cx = cx_h + 1.2 * math.sin(t * math.pi * 0.7)
        half_w = rx_h * math.sqrt(max(0.0, 1.0 - (t ** 2.15)))
        for x in range(W):
            if abs(x - row_cx) <= half_w:
                dome_pts.add((x, y))

    for (x, y) in dome_pts:
        t = (21 - y) / 13.0
        row_cx = cx_h + 1.2 * math.sin(t * math.pi * 0.7)
        half_w = max(1.0, rx_h * math.sqrt(max(0.0, 1.0 - (t ** 2.15))))
        nx = (x - row_cx) / half_w  # -1 left .. +1 right
        # Match exact violet-plum shading & left lavender specular highlight streak of f1!
        if nx < -0.35 and nx > -0.78 and y >= 11:
            col = C_WHITE if (y in (14, 15) and -0.68 < nx < -0.45) else C_LAV_DK
        elif nx < -0.2:
            col = C_VIO_MID
        elif nx > 0.55:
            col = C_VIO_DEEP
        else:
            col = C_VIO_DK
        p0[x, y] = rgba(col)

    # Cute tucked closed mouth smile/dimple on the upper-right crest (y=13..15)!
    for (mx, my, mc) in [
        (int(cx_h + 3), 14, C_OUTLINE),
        (int(cx_h + 4), 14, C_OUTLINE),
        (int(cx_h + 5), 14, C_OUTLINE),
        (int(cx_h + 6), 13, C_OUTLINE),
        (int(cx_h + 4), 13, C_ROSE),
        (int(cx_h + 5), 13, C_ROSE),
    ]:
        if (mx, my) in dome_pts:
            p0[mx, my] = rgba(mc)

    f0 = ensure_outline_c(f0, C_OUTLINE)

    sheet = Image.new("RGBA", (W * 2, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))

    out = os.path.join(ASSETS_DIR, "leech.png")
    sheet.save(out)
    verify_png_basic(out, 64, 72)
    save_inspect_4x(sheet, "leech", scale=4, frame_w=32)


# ==============================================================================
# 7. MOSQUITO (128x96, 5 frames -> 640x96) & PROBOSCIS (16x128, 1 frame)
# ==============================================================================
def build_mosquito_and_proboscis():
    raw = Image.open(os.path.join(RAW_C_DIR, "mosquito_raw.jpg"))
    cut = remove_chroma(raw, mode="green", tol=70, erode_halo=2, remove_interior=True)
    cut = keep_largest_components(cut, min_ratio=0.005)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_PLUM_LINE, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
        C_CREAM, C_CREAM_AP, C_BONE_TOP, C_BONE_LT,
        C_VIO_LT, C_VIO_MID, C_VIO_DK, C_VIO_DEEP,
        C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP,
        C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
        C_RED_LT, C_RED, C_GOLD_LT, C_GOLD,
    ]
    W, H = 128, 96
    sw, sh = cut.size
    scale = min(118.0 / sw, 86.0 / sh)
    tw, th = int(round(sw * scale)), int(round(sh * scale))
    base_s = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=115, outline_boost=0.28, white_boost=0.30)
    base_s = remove_orphans(base_s)
    base_s = despike_rgba(base_s)

    bpx = base_s.load()
    mid_x = tw // 2
    snout_y = max(y for y in range(th) if any(bpx[xx, y][3] > 0 for xx in range(mid_x - 3, mid_x + 4)))
    ox = (W - tw) // 2
    oy = (H - 2) - snout_y
    if oy < 2:
        shrink = (H - 4.0) / max(1, snout_y + 2)
        tw, th = int(round(tw * shrink)), int(round(th * shrink))
        base_s = sample_grid_clean(cut, tw, th, allowed, alpha_thresh=115, outline_boost=0.28, white_boost=0.30)
        base_s = remove_orphans(base_s)
        base_s = despike_rgba(base_s)
        bpx = base_s.load()
        mid_x = tw // 2
        snout_y = max(y for y in range(th) if any(bpx[xx, y][3] > 0 for xx in range(mid_x - 3, mid_x + 4)))
        ox = (W - tw) // 2
        oy = (H - 2) - snout_y

    f0 = Image.new("RGBA", (W, H), TRANS)
    f0.paste(base_s, (ox, oy), base_s)
    p0 = f0.load()

    # Cleanly extend snout socket to bottom center (x=61..66, y=95)
    cbot = max((y for y in range(H) for x in range(60, 68) if p0[x, y][3] > 0), default=85)
    for y in range(cbot, H - 1):
        for x in range(62, 66):
            p0[x, y] = rgba(C_VIO_MID if x < 64 else C_VIO_DK)
        p0[61, y] = rgba(C_OUTLINE)
        p0[66, y] = rgba(C_OUTLINE)
    for x in range(61, 67):
        p0[x, H - 1] = rgba(C_OUTLINE)
    f0 = ensure_outline_c(f0, C_OUTLINE)
    p0 = f0.load()

    # Extract CLEAN wingless body (removing ALL wing pixels + tiny cyan shoulder root triangles!)
    body_only = Image.new("RGBA", (W, H), TRANS)
    bo_px = body_only.load()
    wing_cols = {C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK, C_GLASS, C_SILVER, C_WHITE}
    for y in range(H):
        for x in range(W):
            c = p0[x, y]
            if c[3] == 0:
                continue
            if y < 54 and (x < 48 or x > 79):
                continue
            # Strip ALL cyan/white wing root pixels anywhere above y=56 (head eyes sit strictly below y=62!)
            if y < 56 and c[:3] in wing_cols:
                continue
            bo_px[x, y] = c
    for y in range(54):
        for x in range(W):
            if (x < 52 or x > 75) and bo_px[x, y][3] > 0:
                has_body_nbr = any(
                    0 <= x + dx < W and 0 <= y + dy < H
                    and bo_px[x + dx, y + dy][3] > 0
                    and bo_px[x + dx, y + dy][:3] not in (C_OUTLINE, C_PLUM, C_CYAN_DK)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if not has_body_nbr:
                    bo_px[x, y] = TRANS
    body_only = keep_largest_components(body_only, min_ratio=0.05)
    body_only = ensure_outline_c(body_only, C_OUTLINE)

    # Crisp gap-free procedural translucent pixel wings matching Frame 0's exact pastel-cyan + white + dark-outline look!
    def draw_wings(canvas: Image.Image, angle_deg: float, y_pivot: int = 44, length: int = 46, width_r: int = 12, droop: float = 0.0):
        px = canvas.load()
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        for side in (-1, 1):
            px0 = 64 + side * 10
            py0 = y_pivot
            # Inverse-map every canvas pixel in bounding box -> 100% SOLID, ZERO HOLES/SPECKLES!
            wing_map = {}
            for gy in range(2, H - 4):
                for gx in range(2, W - 2):
                    # Vector from pivot
                    vx = side * (gx - px0)
                    vy = -(gy - py0)
                    # Rotate back into local wing space (u along wing, v perpendicular)
                    u = vx * ca + vy * sa
                    v_raw = -vx * sa + vy * ca
                    if u < 0 or u > length:
                        continue
                    t = u / length
                    # Apply vertical droop offset in local v
                    v = v_raw + droop * (t * t) * 14.0
                    # Smooth teardrop wing width profile
                    half_w = width_r * math.sin(math.pi * (t ** 0.72)) * (0.86 + 0.28 * t)
                    if half_w >= 0.8 and abs(v) <= half_w:
                        wing_map[(gx, gy)] = (t, v / half_w)

            for (gx, gy), (t, vn) in wing_map.items():
                is_edge = any((gx + dx, gy + dy) not in wing_map for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if is_edge:
                    # Crisp dark plum-blue outline matching Frame 0's crisp readability!
                    px[gx, gy] = rgba(C_OUTLINE if (vn < -0.1 or t > 0.7) else C_CYAN_DK)
                elif vn > 0.42:
                    px[gx, gy] = rgba(C_WHITE)
                elif abs(vn) < 0.13 and 0.16 < t < 0.84:
                    # Crisp clean inner wing vein
                    px[gx, gy] = rgba(C_CYAN)
                elif abs(vn + 0.38) < 0.10 and 0.30 < t < 0.78:
                    px[gx, gy] = rgba(C_CYAN)
                elif vn < -0.50:
                    px[gx, gy] = rgba(C_CYAN)
                else:
                    px[gx, gy] = rgba(C_CYAN_LT)

    # Locate the REAL eyes strictly inside the face box (y=62..80, x=52..76)!
    bp = body_only.load()
    eye_white_pts = [(x, y) for y in range(62, 81) for x in range(52, 77) if bp[x, y][3] > 0 and bp[x, y][:3] in (C_WHITE, C_GLASS)]
    ey_mid = (min(y for _, y in eye_white_pts) + max(y for _, y in eye_white_pts)) // 2 if eye_white_pts else 71
    left_pts = [x for x, _ in eye_white_pts if x < 64]
    right_pts = [x for x, _ in eye_white_pts if x >= 64]
    ex_left_c = int(round(sum(left_pts) / len(left_pts))) if left_pts else 57
    ex_right_c = int(round(sum(right_pts) / len(right_pts))) if right_pts else 70
    print(f"  mosquito eye centers verified: L=({ex_left_c},{ey_mid}), R=({ex_right_c},{ey_mid})")

    def compose_boss(wing_fn, body_im: Image.Image, dy_body: int = 0) -> Image.Image:
        fr = Image.new("RGBA", (W, H), TRANS)
        wing_fn(fr)
        shifted_b = shift_im(body_im, 0, dy_body)
        fr.paste(shifted_b, (0, 0), shifted_b)
        fpx = fr.load()
        cbot = max((y for y in range(H) for x in range(60, 68) if fpx[x, y][3] > 0), default=88)
        for y in range(cbot, H - 1):
            for x in range(62, 66):
                fpx[x, y] = rgba(C_VIO_MID if x < 64 else C_VIO_DK)
            fpx[61, y] = rgba(C_OUTLINE)
            fpx[66, y] = rgba(C_OUTLINE)
        for x in range(61, 67):
            fpx[x, H - 1] = rgba(C_OUTLINE)
        return fr

    # Frame 0: WINGS UP (original crisp Nano Banana frame!)
    fr0 = f0.copy()

    # Frame 1: WINGS DOWN
    fr1 = compose_boss(lambda c: draw_wings(c, angle_deg=-24, y_pivot=46, length=46, width_r=12), body_only, dy_body=-2)

    # Frame 2: ABOUT TO STAB! (Wings swept high, fierce furrowed eyebrows, glowing glint on snout!)
    body_stab = body_only.copy()
    ds = ImageDraw.Draw(body_stab)
    ds.line([(ex_left_c - 6, ey_mid - 7), (ex_left_c + 4, ey_mid - 2)], fill=rgba(C_OUTLINE), width=2)
    ds.line([(ex_right_c + 6, ey_mid - 7), (ex_right_c - 4, ey_mid - 2)], fill=rgba(C_OUTLINE), width=2)
    fr2 = compose_boss(lambda c: draw_wings(c, angle_deg=+44, y_pivot=42, length=46, width_r=11), body_stab, dy_body=1)
    # Bright glint star on snout socket!
    d2 = ImageDraw.Draw(fr2)
    d2.line([(60, 91), (67, 91)], fill=rgba(C_GOLD_LT))
    d2.line([(63, 87), (63, 94)], fill=rgba(C_GOLD_LT))
    fr2.putpixel((63, 91), rgba(C_WHITE))

    # Frame 3: STUCK AND DIZZY! (Drooped wilted wings, goofy spiral eyes REPLACING the real eyes, 3 spinning stars!)
    body_dizzy = body_only.copy()
    dd = ImageDraw.Draw(body_dizzy)
    for ecx in (ex_left_c, ex_right_c):
        dd.ellipse([ecx - 6, ey_mid - 6, ecx + 6, ey_mid + 6], fill=rgba(C_WHITE), outline=rgba(C_OUTLINE))
        for (sx, sy) in [
            (-3, -2), (-2, -3), (-1, -3), (0, -3), (1, -3), (2, -2), (3, -1), (3, 0),
            (3, 1), (2, 2), (1, 3), (0, 3), (-1, 2), (-2, 1), (-2, 0), (-1, -1), (0, -1), (1, 0), (0, 1)
        ]:
            body_dizzy.putpixel((ecx + sx, ey_mid + sy), rgba(C_OUTLINE))
    fr3 = compose_boss(lambda c: draw_wings(c, angle_deg=-8, y_pivot=50, length=42, width_r=10, droop=1.15), body_dizzy, dy_body=2)
    d3 = ImageDraw.Draw(fr3)
    for (stx, sty, r) in [(42, 11, 4), (64, 6, 5), (86, 12, 4)]:
        d3.line([(stx - r, sty), (stx + r, sty)], fill=rgba(C_OUTLINE), width=3)
        d3.line([(stx, sty - r), (stx, sty + r)], fill=rgba(C_OUTLINE), width=3)
        d3.line([(stx - r + 1, sty), (stx + r - 1, sty)], fill=rgba(C_GOLD), width=1)
        d3.line([(stx, sty - r + 1), (stx, sty + r - 1)], fill=rgba(C_GOLD), width=1)
        fr3.putpixel((stx, sty), rgba(C_WHITE))

    # Frame 4: HURT! (Warm rosy-coral hurt recoil, tight > < eyes REPLACING the real eyes, wings jolted up!)
    body_hurt = body_only.copy()
    hp = body_hurt.load()
    for y in range(H):
        for x in range(W):
            if hp[x, y][3] > 0:
                c = hp[x, y][:3]
                if c in (C_VIO_LT, C_LAV_LT):
                    hp[x, y] = rgba(C_RED_LT)
                elif c in (C_VIO_MID, C_LAV_MID):
                    hp[x, y] = rgba(C_CORAL)
                elif c == C_VIO_DK:
                    hp[x, y] = rgba(C_BERRY)
    dh = ImageDraw.Draw(body_hurt)
    for ecx, sign in ((ex_left_c, 1), (ex_right_c, -1)):
        dh.ellipse([ecx - 6, ey_mid - 6, ecx + 6, ey_mid + 6], fill=rgba(C_CORAL), outline=rgba(C_CORAL))
        dh.line([(ecx - 4 * sign, ey_mid - 4), (ecx + 3 * sign, ey_mid)], fill=rgba(C_OUTLINE), width=2)
        dh.line([(ecx + 3 * sign, ey_mid), (ecx - 4 * sign, ey_mid + 4)], fill=rgba(C_OUTLINE), width=2)
    fr4 = compose_boss(lambda c: draw_wings(c, angle_deg=+18, y_pivot=44, length=46, width_r=12, droop=-0.3), body_hurt, dy_body=-2)

    m_sheet = Image.new("RGBA", (W * 5, H), TRANS)
    for i, fr in enumerate([fr0, fr1, fr2, fr3, fr4]):
        m_sheet.paste(fr, (i * W, 0))
    out_m = os.path.join(ASSETS_DIR, "mosquito.png")
    m_sheet.save(out_m)
    verify_png_basic(out_m, 640, 96)
    save_inspect_4x(m_sheet, "mosquito", scale=2, frame_w=128)

    # --- PROBOSCIS (16x128, 1 frame): Monotonic gleaming silver/cyan needle pointing straight down! ---
    PW, PH = 16, 128
    pr = Image.new("RGBA", (PW, PH), TRANS)
    ppx = pr.load()
    # Exact monotonic pixel-width profile centered on columns 7 & 8!
    # y=0..7:   violet collar (x=5..10 -> 6px wide, matches mosquito snout!)
    # y=8..13:  golden band ferrule (x=4..11 -> 8px wide at 9..11, 6px at 8,12,13)
    # y=14..59: upper gleaming steel needle (x=5..10 -> 6px wide: outline, white, glass, silver, cyan, outline)
    # y=60..99: mid gleaming steel needle (x=5..9 -> 5px wide: outline, white, glass, cyan_mid, outline)
    # y=100..117: lower tapered tip (x=6..9 -> 4px wide: outline, white, cyan, outline)
    # y=118..124: sharp tip (x=6..8 -> 3px wide: outline, white, outline)
    # y=125..127: razor point (x=7..7 -> 1px outline point!)
    for y in range(PH):
        if y <= 7:
            cols = [(5, C_OUTLINE), (6, C_VIO_LT), (7, C_VIO_MID), (8, C_VIO_MID), (9, C_VIO_DK), (10, C_OUTLINE)]
            if y == 0:
                cols = [(x, C_OUTLINE) for x in range(5, 11)]
        elif y <= 13:
            if y in (8, 13):
                cols = [(x, C_OUTLINE) for x in range(5, 11)]
            else:
                cols = [(4, C_OUTLINE), (5, C_GOLD_LT), (6, C_GOLD_LT), (7, C_GOLD), (8, C_GOLD), (9, C_GOLD_MID), (10, C_GOLD_DK), (11, C_OUTLINE)]
        elif y <= 59:
            hi = C_WHITE if (y % 12 < 9) else C_CYAN_LT
            cols = [(5, C_OUTLINE), (6, hi), (7, C_GLASS), (8, C_SILVER), (9, C_CYAN_MID), (10, C_OUTLINE)]
        elif y <= 99:
            hi = C_WHITE if (y % 10 < 7) else C_CYAN_LT
            cols = [(5, C_OUTLINE), (6, hi), (7, C_GLASS), (8, C_CYAN_MID), (9, C_OUTLINE)]
        elif y <= 117:
            cols = [(6, C_OUTLINE), (7, C_WHITE), (8, C_CYAN), (9, C_OUTLINE)]
        elif y <= 124:
            cols = [(6, C_OUTLINE), (7, C_WHITE if y < 123 else C_CYAN_LT), (8, C_OUTLINE)]
        else:
            cols = [(7, C_OUTLINE)]
        for (x, c) in cols:
            ppx[x, y] = rgba(c)

    out_p = os.path.join(ASSETS_DIR, "proboscis.png")
    pr.save(out_p)
    verify_png_basic(out_p, 16, 128)
    save_inspect_4x(pr, "proboscis", scale=3)


if __name__ == "__main__":
    build_scab()
    build_platelet()
    build_bridge()
    build_web()
    build_staph_and_small()
    build_leech()
    build_mosquito_and_proboscis()
    print("ALL 9 Part C gameplay sprites built & polished!")
