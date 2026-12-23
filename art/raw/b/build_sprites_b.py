#!/usr/bin/env python3
"""Build all 9 Part B sprite sheets into web/assets/ with crisp pixel cleanup and 4x previews."""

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
    C_PLUM_DARK,
    C_PLUMGRAY,
    C_SILVER,
    C_GLASS,
    C_WHITE,
    C_CREAM,
    C_CREAM_AP,
    C_SKY,
    C_PEACH,
    C_ROSE,
    C_CORAL,
    C_RIVER,
    C_BERRY,
    C_LAV_LT,
    C_LAV_MID,
    C_LAV_DK,
    C_LAV_DEEP,
    C_RED_LT,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_RED_DEEP,
    C_BLUSH,
    C_GOLD_LT,
    C_GOLD,
    C_GOLD_MID,
    C_GOLD_DK,
    C_CYAN_LT,
    C_CYAN,
    C_CYAN_MID,
    C_CYAN_DK,
    C_LUNG_CORAL_LT,
    C_LUNG_CORAL,
    C_LUNG_CORAL_MID,
    C_LUNG_CORAL_DK,
    C_LUNG_CORAL_UND,
    C_VIRUS_LT,
    C_VIRUS_MID,
    C_VIRUS_DK,
    C_VIRUS_DEEP,
    C_MAL_LT,
    C_MAL_MID,
    C_MAL_DK,
    C_MAL_DEEP,
)


def paste_centered(canvas: Image.Image, spr: Image.Image, dx: int = 0, dy: int = 0):
    ox = (canvas.width - spr.width) // 2 + dx
    oy = (canvas.height - spr.height) // 2 + dy
    canvas.paste(spr, (ox, oy), spr)


def paste_grounded(canvas: Image.Image, spr: Image.Image, dx: int = 0):
    ox = (canvas.width - spr.width) // 2 + dx
    oy = canvas.height - spr.height
    canvas.paste(spr, (ox, oy), spr)


def draw_sparkle(px, w: int, h: int, cx: int, cy: int, r: int, col_core=C_WHITE, col_out=C_OUTLINE):
    """Draw a crisp 4-point pixel sparkle."""
    pts = [(cx, cy)]
    for d in range(1, r + 1):
        pts.extend([(cx + d, cy), (cx - d, cy), (cx, cy + d), (cx, cy - d)])
    if col_out is not None:
        for x, y in pts:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                    px[nx, ny] = rgba(col_out)
    for x, y in pts:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = rgba(col_core)


def draw_mini_blob(px, w: int, h: int, cx: int, cy: int, rx: float, ry: float, col_fill, col_hi=None, col_out=C_OUTLINE):
    """Draw a tidy outlined 16-bit droplet/puff."""
    mask = set()
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                mask.add((x, y))
    for x, y in mask:
        is_e = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_e and col_out is not None:
            px[x, y] = rgba(col_out)
        else:
            if col_hi is not None and (x - cx) + (y - cy) < -0.2:
                px[x, y] = rgba(col_hi)
            else:
                px[x, y] = rgba(col_fill)


def draw_starburst(px, w: int, h: int, cx: int, cy: int, r_outer: float, r_inner: float, n_pts: int, col_core, col_mid, col_out=C_OUTLINE):
    """Draw a chunky comic 16-bit starburst puff."""
    mask = set()
    for y in range(max(0, int(cy - r_outer - 2)), min(h, int(cy + r_outer + 3))):
        for x in range(max(0, int(cx - r_outer - 2)), min(w, int(cx + r_outer + 3))):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Smooth star radius
            wave = 0.5 + 0.5 * math.cos(n_pts * ang)
            rad = r_inner + (r_outer - r_inner) * (wave ** 1.4)
            if d <= rad:
                mask.add((x, y))
    for x, y in mask:
        is_e = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_e and col_out is not None:
            px[x, y] = rgba(col_out)
        else:
            d = math.hypot(x - cx, y - cy)
            px[x, y] = rgba(col_core if d <= r_inner * 0.85 else col_mid)


# ==============================================================================
# 1. BALLOON (64x48, 3 frames -> 192x48)
#    Air sac trampoline: breathed out (low & wrinkled), breathed in (full & round), pressed
# ==============================================================================
def build_balloon():
    raw_in = Image.open(os.path.join(RAW_B_DIR, "balloon_in_raw.jpg"))
    raw_out = Image.open(os.path.join(RAW_B_DIR, "balloon_out_raw.jpg"))
    cut_in = remove_chroma_bg(raw_in, key_mode="green", tol=70, erode_halo=2, remove_interior_key=True)
    cut_out = remove_chroma_bg(raw_out, key_mode="green", tol=70, erode_halo=2, remove_interior_key=True)

    # Crop BOTH to their own horizontal/vertical content bbox, keeping exact same width scale so pedestal feet match!
    bb_in = cut_in.getbbox()
    bb_out = cut_out.getbbox()
    crop_in = cut_in.crop(bb_in)
    crop_out = cut_out.crop(bb_out)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM, C_BLUSH,
        C_LUNG_CORAL_LT, C_LUNG_CORAL, C_LUNG_CORAL_MID, C_LUNG_CORAL_DK, C_LUNG_CORAL_UND,
        C_RED_MID, C_RED_DK,
    ]

    # Target width ~58px for full inflated balloon (leaving 3px margin each side for pressed widen!)
    target_w = 56
    in_h = int(round(target_w * crop_in.height / crop_in.width))
    in_h = min(43, in_h)
    spr_in = sample_grid_clean(crop_in, target_w, in_h, allowed, alpha_thresh=110, boost_outline=0.28, boost_white=0.30)
    spr_in = despike_rgba(remove_orphans(spr_in))

    # Deflated balloon: slightly wider/floppier (58px) and visibly lower (~29px tall) with identical foot baseline!
    out_w = 58
    out_h = min(31, int(round(out_w * crop_out.height / crop_out.width)))
    spr_out = sample_grid_clean(crop_out, out_w, out_h, allowed, alpha_thresh=110, boost_outline=0.28, boost_white=0.30)
    spr_out = despike_rgba(remove_orphans(spr_out))

    # Frame 1 (breathed in: full & round)
    f1 = Image.new("RGBA", (64, 48), TRANS)
    paste_grounded(f1, spr_in)
    f1 = ensure_outline(f1, C_OUTLINE)
    fbb = f1.getbbox()
    if fbb and fbb[3] < 48:
        tmp = Image.new("RGBA", (64, 48), TRANS)
        tmp.paste(f1, (0, 48 - fbb[3]))
        f1 = tmp

    # Frame 0 (breathed out: low & wrinkled)
    f0 = Image.new("RGBA", (64, 48), TRANS)
    paste_grounded(f0, spr_out)
    f0 = ensure_outline(f0, C_OUTLINE)
    fbb0 = f0.getbbox()
    if fbb0 and fbb0[3] < 48:
        tmp = Image.new("RGBA", (64, 48), TRANS)
        tmp.paste(f0, (0, 48 - fbb0[3]))
        f0 = tmp

    # Frame 2 (pressed): Built directly from Frame 1 keeping the exact pedestal feet (y=39..47) anchored
    # while squashing the plump air-sac dome down ~10px and widening it 4px with a bouncy concave dimple on top!
    f2 = Image.new("RGBA", (64, 48), TRANS)
    px1 = f1.load()
    px2 = f2.load()
    feet_y = 39  # bottom 9 rows hold the pedestal feet!
    # Copy pedestal feet strictly untouched so zero ground drift!
    for y in range(feet_y, 48):
        for x in range(64):
            px2[x, y] = px1[x, y]

    # Squash the inflated sac body (y=4..39 in f1) down into y=15..41 in f2 (wider by 1.07x, center top dips +3px!)
    f1_top = f1.getbbox()[1]
    body_h_src = feet_y - f1_top
    body_h_dst = int(round(body_h_src * 0.72))  # ~28% vertical squash!
    dst_base_y = feet_y + 1

    for y in range(8, dst_base_y + 1):
        for x in range(64):
            # Horizontal bulge outward around center x=31.5
            src_x = int(round(31.5 + (x - 31.5) / 1.075))
            # Center top dimple from Hemo's weight!
            dx_norm = abs(x - 31.5) / 26.0
            dimple = 3.5 * max(0.0, 1.0 - dx_norm * dx_norm)
            # Map y upward from dst_base_y
            local_h = body_h_dst - dimple
            if local_h < 10:
                local_h = 10
            t_from_bot = (dst_base_y - y) / local_h  # 0 at feet_y, 1 at squashed top
            if 0.0 <= t_from_bot <= 1.02:
                src_y = int(round(feet_y - t_from_bot * body_h_src))
                if 0 <= src_x < 64 and f1_top <= src_y < feet_y:
                    p = px1[src_x, src_y]
                    if p[3] > 0:
                        px2[x, y] = p

    f2 = remove_orphans(f2)
    f2 = ensure_outline(f2, C_OUTLINE)
    fbb2 = f2.getbbox()
    if fbb2 and fbb2[3] < 48:
        tmp = Image.new("RGBA", (64, 48), TRANS)
        tmp.paste(f2, (0, 48 - fbb2[3]))
        f2 = tmp

    sheet = Image.new("RGBA", (192, 48), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (64, 0))
    sheet.paste(f2, (128, 0))

    out_path = os.path.join(ASSETS_DIR, "balloon.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "balloon", scale=4, frame_w=64)
    verify_asset(out_path, 192, 48)


# ==============================================================================
# 2. BUBBLE (64x32, 3 frames -> 192x32)
#    Stand-on bubble, FLAT TOP AT y=4: solid, wobbling, popping
# ==============================================================================
def build_bubble():
    raw = Image.open(os.path.join(RAW_B_DIR, "bubble_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="magenta", tol=70, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS,
        C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
        C_CREAM_AP, C_PEACH, C_BLUSH,
    ]
    spr = sample_grid_clean(cut, 58, 26, allowed, alpha_thresh=110, boost_outline=0.28, boost_white=0.32)
    spr = despike_rgba(remove_orphans(spr))

    f0 = Image.new("RGBA", (64, 32), TRANS)
    f0.paste(spr, (3, 4), spr)
    f0 = ensure_outline(f0, C_OUTLINE)
    px0 = f0.load()
    for x in range(64):
        if px0[x, 3][3] > 0:
            px0[x, 3] = TRANS
            if px0[x, 4][3] > 0:
                px0[x, 4] = rgba(C_OUTLINE)
    for x in range(16, 48):
        px0[x, 4] = rgba(C_OUTLINE)
        if px0[x, 5][:3] == C_OUTLINE:
            px0[x, 5] = rgba(C_CYAN_LT)

    # Frame 1 (wobbling): Clean elastic jelly wobble anchored at flat top y=4!
    f1 = Image.new("RGBA", (64, 32), TRANS)
    px1 = f1.load()
    for y in range(4, 31):
        t = (y - 4) / 26.0
        # Gentle slosh right on upper half, left on lower half, slightly wider mid-belly
        sx_shift = 1.8 * math.sin(t * math.pi * 1.6)
        scale_x = 1.0 + 0.045 * math.sin(t * math.pi)
        for x in range(64):
            src_x = int(round(31.5 + (x - 31.5 - sx_shift) / scale_x))
            edge_w = max(0.0, (abs(x - 31.5) - 16.0) / 16.0)
            dy_rip = int(round(0.8 * edge_w * math.sin((x / 64.0) * math.pi * 2.5)))
            src_y = y - dy_rip
            if 0 <= src_x < 64 and 4 <= src_y < 32:
                px1[x, y] = px0[src_x, src_y]
    f1 = ensure_outline(remove_orphans(f1), C_OUTLINE)
    for x in range(64):
        if px1[x, 3][3] > 0:
            px1[x, 3] = TRANS
            if px1[x, 4][3] > 0:
                px1[x, 4] = rgba(C_OUTLINE)

    # Frame 2 (popping): Clean curved broken soap-bubble ring shards + round glistening droplets + crisp sparkles!
    f2 = Image.new("RGBA", (64, 32), TRANS)
    px2 = f2.load()
    # Curved thin soap-film rim arcs bursting outward around the bubble's ellipse
    arc_mask = set()
    acx, acy = 31.5, 16.5
    arx, ary = 24.5, 11.0
    # Four clean broken arc segments (skipping gaps so it reads as a bursting shell!)
    arc_ranges = [(-2.65, -1.95), (-1.15, -0.45), (0.45, 1.15), (1.95, 2.65)]
    for a0, a1 in arc_ranges:
        for i in range(40):
            ang = a0 + (a1 - a0) * (i / 39.0)
            for dr in (-0.8, 0.0, 0.8):
                ax = int(round(acx + (arx + dr) * math.cos(ang)))
                ay = int(round(acy + (ary + dr * 0.8) * math.sin(ang)))
                if 2 <= ax < 62 and 2 <= ay < 30:
                    arc_mask.add((ax, ay))
    # Outline and fill curved bursting arcs
    for (x, y) in arc_mask:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + ox, y + oy
            if 0 <= nx < 64 and 0 <= ny < 32 and (nx, ny) not in arc_mask:
                px2[nx, ny] = rgba(C_OUTLINE)
    for (x, y) in arc_mask:
        col = C_WHITE if y < acy - 4 else (C_PEACH if y > acy + 5 else C_CYAN_LT)
        px2[x, y] = rgba(col)

    # Chunky crisp flying droplets
    drops = [
        (8,  11, 2.8, 2.5, C_CYAN,     C_WHITE),
        (29, 5,  2.5, 2.0, C_CYAN_LT,  C_WHITE),
        (55, 12, 2.8, 2.5, C_CYAN,     C_WHITE),
        (10, 23, 2.5, 2.1, C_CYAN_MID, C_CYAN_LT),
        (33, 27, 2.6, 2.1, C_PEACH,    C_WHITE),
        (53, 23, 2.5, 2.2, C_CYAN_LT,  C_WHITE),
    ]
    for (dx, dy, rx, ry, cf, ch) in drops:
        draw_mini_blob(px2, 64, 32, dx, dy, rx, ry, cf, ch, C_OUTLINE)

    # Center crisp 16-bit white-and-cyan comic pop burst + side glints!
    draw_starburst(px2, 64, 32, 32, 16, 8.2, 3.6, 6, C_WHITE, C_CYAN_LT, C_OUTLINE)
    draw_sparkle(px2, 64, 32, 18, 16, 2, C_WHITE, C_OUTLINE)
    draw_sparkle(px2, 64, 32, 46, 16, 2, C_WHITE, C_OUTLINE)

    sheet = Image.new("RGBA", (192, 32), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (64, 0))
    sheet.paste(f2, (128, 0))

    out_path = os.path.join(ASSETS_DIR, "bubble.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "bubble", scale=4, frame_w=64, y_guide=4)
    verify_asset(out_path, 192, 32)


# ==============================================================================
# 3. OXYGEN (96x96, 2 frames -> 192x96)
#    Glowing air sac archway full of oxygen, the same spent. Grounded at y=96!
# ==============================================================================
def build_oxygen():
    raw = Image.open(os.path.join(RAW_B_DIR, "oxygen_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="green", tol=70, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_PLUM_DARK, C_WHITE,
        C_LUNG_CORAL_LT, C_LUNG_CORAL, C_LUNG_CORAL_MID, C_LUNG_CORAL_DK, C_LUNG_CORAL_UND,
        C_BLUSH, C_CREAM,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
        C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
    ]
    sw, sh = cut.size
    scale = min(92 / sw, 90 / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    spr = sample_grid_clean(cut, nw, nh, allowed, alpha_thresh=110, boost_outline=0.28, boost_white=0.34)
    spr = despike_rgba(remove_orphans(spr))

    f0 = Image.new("RGBA", (96, 96), TRANS)
    paste_grounded(f0, spr)
    f0 = ensure_outline(f0, C_OUTLINE)
    fbb = f0.getbbox()
    if fbb and fbb[3] < 96:
        tmp = Image.new("RGBA", (96, 96), TRANS)
        tmp.paste(f0, (0, 96 - fbb[3]))
        f0 = tmp

    # Frame 1 (spent): IDENTICAL archway frame, replace glowing cyan/white portal with curved arched recessed shadow!
    f1 = f0.copy()
    px0 = f0.load()
    px1 = f1.load()

    cyan_set = {C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK}
    portal = [[False] * 96 for _ in range(96)]
    seed = (48, 66)
    stack = [seed]
    portal[seed[1]][seed[0]] = True
    while stack:
        cx, cy = stack.pop()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < 96 and 0 <= ny < 96 and not portal[ny][nx]:
                p = px0[nx, ny]
                if p[3] > 0 and (p[:3] in cyan_set or p[:3] in (C_WHITE, C_CREAM)):
                    if 28 <= nx <= 67 and 26 <= ny <= 95:
                        portal[ny][nx] = True
                        stack.append((nx, ny))

    # Compute exact pixel distance from archway walls (BFS distance inward from non-portal border!)
    # That makes the recessed interior shadow follow the TRUE ROUNDED ARCH silhouette organically!
    dist_wall = [[999] * 96 for _ in range(96)]
    q = []
    for y in range(96):
        for x in range(96):
            if portal[y][x]:
                # Border pixel touches archway pillar/top arch (ignore bottom floor y=95!)
                touches_arch = any(
                    0 <= x + ox < 96 and 0 <= y + oy < 95 and not portal[y + oy][x + ox]
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if touches_arch:
                    dist_wall[y][x] = 0
                    q.append((x, y))
    head = 0
    while head < len(q):
        cx, cy = q[head]
        head += 1
        nd = dist_wall[cy][cx] + 1
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + ox, cy + oy
            if 0 <= nx < 96 and 0 <= ny < 96 and portal[ny][nx] and nd < dist_wall[ny][nx]:
                dist_wall[ny][nx] = nd
                q.append((nx, ny))

    for y in range(96):
        for x in range(96):
            if portal[y][x]:
                dw = dist_wall[y][x]
                if y == 95:
                    col = C_OUTLINE
                elif dw <= 2:
                    col = C_PLUM
                elif dw <= 5:
                    col = C_PLUM_DARK
                elif dw <= 9 or y < 48:
                    col = C_PLUMGRAY
                else:
                    col = C_LAV_DEEP
                px1[x, y] = rgba(col)
            else:
                p = px1[x, y]
                if p[3] > 0:
                    if p[:3] == C_GOLD_LT:
                        px1[x, y] = rgba(C_GOLD)
                    elif p[:3] in (C_CYAN_LT, C_CYAN):
                        px1[x, y] = rgba(C_PLUMGRAY)

    sheet = Image.new("RGBA", (192, 96), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (96, 0))

    out_path = os.path.join(ASSETS_DIR, "oxygen.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "oxygen", scale=3, frame_w=96)
    verify_asset(out_path, 192, 96)


# ==============================================================================
# 4. VIRUS (40x40, 3 frames -> 120x40)
#    Spiky virus floating 1, floating 2, popping. Spikes say "do not jump on me". Centred!
# ==============================================================================
def build_virus():
    raw = Image.open(os.path.join(RAW_B_DIR, "virus_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="green", tol=70, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM,
        C_VIRUS_LT, C_VIRUS_MID, C_VIRUS_DK, C_VIRUS_DEEP,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    ]
    sw, sh = cut.size
    scale = min(36 / sw, 36 / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    spr = sample_grid_clean(cut, nw, nh, allowed, alpha_thresh=105, boost_outline=0.28, boost_white=0.30)
    spr = despike_rgba(remove_orphans(spr))

    f0 = Image.new("RGBA", (40, 40), TRANS)
    paste_centered(f0, spr)
    f0 = ensure_outline(f0, C_OUTLINE)
    # Restore crisp bright warning-gold pixels on the 3-o'clock right spike tip so EVERY radial spike gleams!
    px_v0 = f0.load()
    for (vx, vy, vc) in [(34, 19, C_GOLD), (35, 19, C_GOLD_LT), (34, 20, C_GOLD_MID)]:
        if px_v0[vx, vy][3] > 0:
            px_v0[vx, vy] = rgba(vc)

    # Frame 1 (floating 2): Built directly from f0 — lively menacing pulse!
    # Shift body up 1px and gently expand spikes outward by ~4% while keeping centered in 40x40!
    f1 = Image.new("RGBA", (40, 40), TRANS)
    px0 = f0.load()
    px1 = f1.load()
    for y in range(40):
        for x in range(40):
            # Subtle radial throb (+4% outward on spikes, inner face shifts cleanly up 1px)
            dx = x - 19.5
            dy = (y + 0.6) - 19.5
            d = math.hypot(dx, dy)
            if d > 10.0:
                # Outer spikes extend slightly for unmistakable pulsing danger!
                s = 1.05
                sx = int(round(19.5 + dx / s))
                sy = int(round(19.5 + dy / s))
            else:
                sx = x
                sy = y + 1
            if 0 <= sx < 40 and 0 <= sy < 40:
                px1[x, y] = px0[sx, sy]
    f1 = ensure_outline(remove_orphans(f1), C_OUTLINE)

    # Frame 2 (popping): Purple virus fragments + detached sharp golden spikes + crisp comic starburst, centred in 40x40!
    f2 = Image.new("RGBA", (40, 40), TRANS)
    px2 = f2.load()
    # Flying detached golden sharp spike tips (pointing outward!)
    spike_dirs = [(0, -1), (0.75, -0.68), (1, 0), (0.72, 0.72), (0, 1), (-0.72, 0.72), (-1, 0), (-0.75, -0.68)]
    for (ux, uy) in spike_dirs:
        sx = int(round(19.5 + ux * 14.5))
        sy = int(round(19.5 + uy * 14.5))
        draw_mini_blob(px2, 40, 40, sx, sy, 2.3, 2.3, C_GOLD, C_WHITE, C_OUTLINE)
    # Chunky flying purple shell blobs
    for (bx, by, cf, ch) in [
        (11, 11, C_VIRUS_MID, C_VIRUS_LT),
        (29, 12, C_VIRUS_MID, C_VIRUS_LT),
        (12, 28, C_VIRUS_DK,  C_VIRUS_MID),
        (28, 28, C_VIRUS_DK,  C_VIRUS_MID),
    ]:
        draw_mini_blob(px2, 40, 40, bx, by, 3.0, 2.8, cf, ch, C_OUTLINE)
    # Bright central comic pop starburst!
    draw_starburst(px2, 40, 40, 20, 20, 9.2, 4.4, 8, C_WHITE, C_GOLD_LT, C_OUTLINE)

    sheet = Image.new("RGBA", (120, 40), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (40, 0))
    sheet.paste(f2, (80, 0))

    out_path = os.path.join(ASSETS_DIR, "virus.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "virus", scale=4, frame_w=40)
    verify_asset(out_path, 120, 40)


# ==============================================================================
# 5. BCELL (40x40, 2 frames -> 80x40)
#    B cell friend holding Y-shaped antibodies, blinking. Grounded on bottom edge!
# ==============================================================================
def build_bcell():
    raw = Image.open(os.path.join(RAW_B_DIR, "bcell_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="magenta", tol=70, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS, C_SILVER, C_CYAN_LT, C_CYAN, C_CYAN_MID,
        C_BLUSH, C_ROSE, C_RED_MID, C_RED_DK,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    ]
    sw, sh = cut.size
    scale = min(38 / sw, 36 / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    spr = sample_grid_clean(cut, nw, nh, allowed, alpha_thresh=110, boost_outline=0.28, boost_white=0.32)
    spr = despike_rgba(remove_orphans(spr))

    f0 = Image.new("RGBA", (40, 40), TRANS)
    paste_grounded(f0, spr)
    f0 = ensure_outline(f0, C_OUTLINE)
    fbb = f0.getbbox()
    if fbb and fbb[3] < 40:
        tmp = Image.new("RGBA", (40, 40), TRANS)
        tmp.paste(f0, (0, 40 - fbb[3]))
        f0 = tmp

    px0 = f0.load()
    # Pixel-clean the adorable eyes in Frame 0 (inspect_bcell_stage1 showed eyes around x=12..25, y=22..29)!
    # First clear the messy raw eye region (x=12..24, y=22..28) back to crisp sunlit pearl-white
    for y in range(22, 29):
        for x in range(12, 25):
            if px0[x, y][3] > 0 and px0[x, y][:3] in (C_OUTLINE, C_PLUM, C_GLASS):
                # Only clear interior pixels safely inside the white face (not outer contour!)
                if x <= 24:
                    px0[x, y] = rgba(C_WHITE)

    # Draw two super crisp, expressive Stage-1-style sparkling dark plum cartoon eyes facing right!
    # Left eye: x=14..16, y=23..27; Right eye: x=20..22, y=23..27
    for ex in (14, 20):
        for dy in range(5):
            for dx in range(3):
                # Rounded oval eye (skip outer corners)
                if (dy in (0, 4)) and (dx in (0, 2)):
                    continue
                px0[ex + dx, 23 + dy] = rgba(C_OUTLINE)
        # Sparkling white catchlight at upper-left of each eye + warm plum shine lower-right!
        px0[ex + 1, 24] = rgba(C_WHITE)
        px0[ex + 2, 26] = rgba(C_PLUM)

    # Frame 1 (blinking): Pixel-for-pixel identical body, smile, cheeks, and held antibody — ONLY eyes blink into happy ^ ^ arcs!
    f1 = f0.copy()
    px1 = f1.load()
    for y in range(23, 28):
        for x in range(13, 24):
            if px1[x, y][3] > 0:
                px1[x, y] = rgba(C_WHITE)
    # Happy smiling closed curved eyelids (^ ^) at y=25..26!
    for ex in (14, 20):
        px1[ex,     26] = rgba(C_OUTLINE)
        px1[ex + 1, 25] = rgba(C_OUTLINE)
        px1[ex + 2, 26] = rgba(C_OUTLINE)

    sheet = Image.new("RGBA", (80, 40), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (40, 0))

    out_path = os.path.join(ASSETS_DIR, "bcell.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "bcell", scale=5, frame_w=40)
    verify_asset(out_path, 80, 40)


# ==============================================================================
# 6. ANTIBODY (20x20, 2 frames -> 40x20)
#    One flying Y-shaped antibody, turning. Centred.
# ==============================================================================
def build_antibody():
    def draw_capsule(mask_fill, x0, y0, x1, y1, rad):
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 4), 1)
        for i in range(steps + 1):
            t = i / steps
            px_f = x0 + (x1 - x0) * t
            py_f = y0 + (y1 - y0) * t
            for y in range(20):
                for x in range(20):
                    if math.hypot(x - px_f, y - py_f) <= rad:
                        mask_fill.add((x, y))

    def make_y_frame(angle_deg: float) -> Image.Image:
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        cx, cy = 9.5, 9.5

        def rot(lx, ly):
            return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

        stem_bot = rot(0.0, 5.6)
        hub = rot(0.0, 0.2)
        arm_l_mid = rot(-3.4, -3.2)
        arm_l_tip = rot(-5.2, -5.0)
        arm_r_mid = rot(3.4, -3.2)
        arm_r_tip = rot(5.2, -5.0)

        cyan_set = set()
        gold_set = set()
        draw_capsule(cyan_set, *stem_bot, *hub, 1.45)
        draw_capsule(cyan_set, *hub, *arm_l_mid, 1.35)
        draw_capsule(cyan_set, *hub, *arm_r_mid, 1.35)
        draw_capsule(gold_set, *arm_l_mid, *arm_l_tip, 1.55)
        draw_capsule(gold_set, *arm_r_mid, *arm_r_tip, 1.55)

        # Clean symmetrical cup notches at both golden tips
        tip_l_notch = rot(-6.3, -6.1)
        tip_r_notch = rot(6.3, -6.1)
        for nx, ny in (tip_l_notch, tip_r_notch):
            gold_set = {(x, y) for (x, y) in gold_set if math.hypot(x - nx, y - ny) > 1.25}

        body = cyan_set | gold_set
        fr = Image.new("RGBA", (20, 20), TRANS)
        px = fr.load()

        for (x, y) in body:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if 0 <= nx < 20 and 0 <= ny < 20 and (nx, ny) not in body:
                    px[nx, ny] = rgba(C_OUTLINE)

        for (x, y) in body:
            is_low_edge = ((x + 1, y) not in body) or ((x, y + 1) not in body)
            is_hi_edge = ((x - 1, y) not in body) or ((x, y - 1) not in body)
            if (x, y) in gold_set:
                col = C_GOLD_LT if (is_hi_edge and not is_low_edge) else (C_GOLD_MID if is_low_edge else C_GOLD)
            else:
                if is_hi_edge and not is_low_edge:
                    col = C_WHITE if (x + y) % 2 == 0 else C_CYAN_LT
                elif is_low_edge:
                    col = C_CYAN_MID
                else:
                    col = C_CYAN
            px[x, y] = rgba(col)

        return fr

    # Frame 0: crisp upright Y (0 deg, super iconic!), Frame 1: turned +45 deg (clean diagonal spin!)
    f0 = make_y_frame(0.0)
    f1 = make_y_frame(45.0)

    sheet = Image.new("RGBA", (40, 20), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (20, 0))

    out_path = os.path.join(ASSETS_DIR, "antibody.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "antibody", scale=6, frame_w=20)
    verify_asset(out_path, 40, 20)


# ==============================================================================
# 7. CLOT (96x96, 1 frame -> 96x96)
#    Huge rolling clot, grumpy, PERFECTLY ROUND and centred (game rotates it)
# ==============================================================================
def build_clot():
    raw = Image.open(os.path.join(RAW_B_DIR, "clot_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="green", tol=75, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS,
        C_RED_DEEP, C_RED_DK, C_RED_MID, C_RED, C_RED_LT, C_BLUSH,
        C_GOLD_DK, C_GOLD_MID, C_GOLD, C_GOLD_LT, C_CREAM,
    ]
    inner = sample_grid_clean(cut, 90, 90, allowed, alpha_thresh=100, boost_outline=0.28, boost_white=0.35)
    inner = despike_rgba(inner)

    frame = Image.new("RGBA", (96, 96), TRANS)
    frame.paste(inner, (3, 3), inner)
    px = frame.load()

    cx, cy = 47.5, 47.5
    r_outer = 45.6
    r_inner = 43.9
    for y in range(96):
        for x in range(96):
            d = math.hypot(x - cx, y - cy)
            if d > r_outer:
                px[x, y] = TRANS
            elif d >= r_inner:
                px[x, y] = rgba(C_OUTLINE)
            else:
                if px[x, y][3] == 0:
                    px[x, y] = rgba(C_RED_DK)
                elif d >= r_inner - 1.4 and px[x, y][:3] not in (C_OUTLINE, C_PLUM, C_GOLD_MID, C_GOLD, C_GOLD_LT, C_CREAM):
                    if px[x, y][:3] in (C_RED, C_RED_LT):
                        px[x, y] = rgba(C_RED_MID)

    out_path = os.path.join(ASSETS_DIR, "clot.png")
    frame.save(out_path)
    save_inspect_4x(frame, "clot", scale=4, frame_w=96)
    verify_asset(out_path, 96, 96)


# ==============================================================================
# 8. MALARIA (44x36, 4 frames -> 176x36)
#    Cheeky malaria parasite flying 1, flying 2, flying 3, popping. Centred. Faces right!
# ==============================================================================
def build_malaria():
    raw = Image.open(os.path.join(RAW_B_DIR, "malaria_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="magenta", tol=68, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_GLASS, C_CYAN_LT, C_CYAN,
        C_MAL_LT, C_MAL_MID, C_MAL_DK, C_MAL_DEEP,
        C_GOLD_LT, C_GOLD, C_GOLD_MID,
    ]
    base = sample_grid_clean(cut, 38, 30, allowed, alpha_thresh=105, boost_outline=0.28, boost_white=0.32)
    base = despike_rgba(remove_orphans(base))

    # Extract ONLY the teal-and-gold body cleanly (erasing EVERY wing pixel above y=16 in base!)
    body = Image.new("RGBA", (44, 36), TRANS)
    bpx = body.load()
    spx = base.load()
    wing_cols = {C_WHITE, C_GLASS, C_CYAN_LT, C_CYAN}
    for y in range(30):
        for x in range(38):
            p = spx[x, y]
            if p[3] == 0:
                continue
            if y <= 13 and x < 28:
                continue
            if y <= 16 and x < 27 and p[:3] in wing_cols:
                continue
            # Smooth round head dome: entire sleek body starts cleanly at y>=14!
            if y <= 13:
                continue
            if y == 14 and x < 31:
                continue
            bpx[x + 3, y + 4] = p
    body = remove_orphans(body)
    body = ensure_outline(body, C_OUTLINE)

    # Pixel-clean the cheeky sly face on the right side of body!
    # Look at inspect_malaria: body sits x=3..40, y=17..33; cheeky half-lidded eyes sit at y=22..26, x=28..38!
    # Crisp up the eyes & smirk so they pop with personality at 1x!
    for y in range(21, 29):
        for x in range(28, 39):
            if bpx[x, y][3] > 0 and bpx[x, y][:3] in (C_OUTLINE, C_WHITE, C_CYAN_LT, C_GOLD_LT, C_GOLD):
                # Keep outer right silhouette intact
                if x < 38 and y < 29:
                    bpx[x, y] = rgba(C_MAL_MID)
    # Left sly half-lidded eye (x=29..32, y=22..25)
    for x in range(29, 33):
        bpx[x, 22] = rgba(C_OUTLINE)  # sly flat half-lid!
    bpx[29, 23] = rgba(C_GOLD_LT); bpx[30, 23] = rgba(C_WHITE); bpx[31, 23] = rgba(C_OUTLINE); bpx[32, 23] = rgba(C_OUTLINE)
    bpx[29, 24] = rgba(C_GOLD_LT); bpx[30, 24] = rgba(C_WHITE); bpx[31, 24] = rgba(C_OUTLINE); bpx[32, 24] = rgba(C_GOLD_LT)
    bpx[30, 25] = rgba(C_OUTLINE); bpx[31, 25] = rgba(C_OUTLINE)
    # Right sly half-lidded eye (x=35..37, y=22..25)
    for x in range(35, 38):
        bpx[x, 22] = rgba(C_OUTLINE)
    bpx[35, 23] = rgba(C_WHITE); bpx[36, 23] = rgba(C_OUTLINE); bpx[37, 23] = rgba(C_OUTLINE)
    bpx[35, 24] = rgba(C_GOLD_LT); bpx[36, 24] = rgba(C_OUTLINE); bpx[37, 24] = rgba(C_GOLD_LT)
    bpx[35, 25] = rgba(C_OUTLINE); bpx[36, 25] = rgba(C_OUTLINE)
    # Cheeky smug grin (curved up-left corner at x=28, y=26 -> flat smile -> corner at x=35, y=27)
    for (mx, my) in [(28, 26), (29, 27), (30, 27), (31, 27), (32, 27), (33, 27), (34, 27), (35, 26)]:
        bpx[mx, my] = rgba(C_OUTLINE)

    def draw_wing_pair(canvas: Image.Image, pose: int, dy_body: int):
        """Draw crisp 16-bit fluttering pearly wings with dark plum outlines attached cleanly at shoulder (23, 21+dy_body)."""
        ax, ay = 23, 21 + dy_body
        if pose == 0:  # flying 1: wings HIGH up!
            wings = [
                (-1, -9,  3.9, 6.8, -12),   # far wing high
                (-7, -8,  4.3, 7.2, -34),   # near wing swept high-left
            ]
        elif pose == 1:  # flying 2: wings MID spread — root overlaps shoulder cleanly!
            wings = [
                (-4, -4, 6.0, 3.6, -16),
                (-8, -1, 6.6, 3.5, +8),
            ]
        else:  # pose == 2: flying 3: wings SWEPT DOWN!
            wings = [
                (-4, 0, 5.2, 3.3, +24),
                (-8, 3, 6.0, 3.5, +40),
            ]
        px = canvas.load()
        for wi, (ox, oy, rx, ry, deg) in enumerate(wings):
            ang = math.radians(deg)
            ca, sa = math.cos(ang), math.sin(ang)
            wcx, wcy = ax + ox, ay + oy
            wmask = set()
            for y in range(36):
                for x in range(44):
                    dx, dy = x - wcx, y - wcy
                    lx = dx * ca + dy * sa
                    ly = -dx * sa + dy * ca
                    if (lx / rx) ** 2 + (ly / ry) ** 2 <= 1.0:
                        wmask.add((x, y))
            for (x, y) in wmask:
                is_e = any((x + ex, y + ey) not in wmask for ex, ey in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if is_e:
                    px[x, y] = rgba(C_OUTLINE)
                else:
                    if wi == 0:
                        col = C_CYAN_LT if ((x + y) % 4 != 0) else C_WHITE
                    else:
                        col = C_WHITE if y < wcy else C_CYAN_LT
                        if abs((x - wcx) - (y - wcy) * 0.5) < 0.7:
                            col = C_CYAN
                    px[x, y] = rgba(col)

    frames = []
    for pose, dy_b in [(0, +1), (1, 0), (2, -1)]:
        fr = Image.new("RGBA", (44, 36), TRANS)
        if pose in (0, 1):
            draw_wing_pair(fr, pose, dy_b)
            fr.paste(body, (0, dy_b), body)
        else:
            fr.paste(body, (0, dy_b), body)
            draw_wing_pair(fr, pose, dy_b)
        frames.append(fr)

    # Frame 3 (popping): Clean cheerful comic pop puff + teal/gold droplets + fluttering popped wing!
    f3 = Image.new("RGBA", (44, 36), TRANS)
    px3 = f3.load()
    chunks = [
        (10, 11, 3.2, 2.8, C_MAL_MID, C_MAL_LT),
        (33, 10, 3.0, 2.6, C_GOLD,    C_GOLD_LT),
        (10, 26, 3.0, 2.5, C_MAL_DK,  C_MAL_MID),
        (33, 25, 3.2, 2.8, C_MAL_MID, C_MAL_LT),
        (22, 6,  3.2, 2.4, C_WHITE,   C_CYAN_LT),  # popped wing puff!
        (22, 29, 2.6, 2.1, C_GOLD,    C_GOLD_LT),
        (5,  18, 2.2, 2.0, C_MAL_LT,  C_WHITE),
        (38, 18, 2.3, 2.0, C_CYAN_LT, C_WHITE),
    ]
    for (cx_c, cy_c, rx, ry, cf, ch) in chunks:
        draw_mini_blob(px3, 44, 36, cx_c, cy_c, rx, ry, cf, ch, C_OUTLINE)
    draw_starburst(px3, 44, 36, 22, 18, 8.6, 4.0, 6, C_WHITE, C_GOLD_LT, C_OUTLINE)
    frames.append(f3)

    sheet = Image.new("RGBA", (176, 36), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * 44, 0))

    out_path = os.path.join(ASSETS_DIR, "malaria.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "malaria", scale=4, frame_w=44)
    verify_asset(out_path, 176, 36)


# ==============================================================================
# 9. REDCELL (64x32, 3 frames -> 192x32)
#    Friendly red blood cell from side, FLAT TOP AT y=4: gliding 1, gliding 2, with someone on it
# ==============================================================================
def build_redcell():
    raw = Image.open(os.path.join(RAW_B_DIR, "redcell_raw.jpg"))
    cut = remove_chroma_bg(raw, key_mode="green", tol=70, erode_halo=2, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    # Sunny cheerful coral-cherry red ramp (warm & inviting, distinct from Hemo's blazing scarlet!)
    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_BLUSH,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
        C_LUNG_CORAL_LT, C_LUNG_CORAL, C_LUNG_CORAL_MID, C_LUNG_CORAL_DK,
    ]
    spr = sample_grid_clean(cut, 58, 24, allowed, alpha_thresh=110, boost_outline=0.28, boost_white=0.30)
    spr = despike_rgba(remove_orphans(spr))

    f0 = Image.new("RGBA", (64, 32), TRANS)
    f0.paste(spr, (3, 4), spr)
    f0 = ensure_outline(f0, C_OUTLINE)
    px0 = f0.load()
    # Keep top flat strictly at y=4!
    for x in range(64):
        if px0[x, 3][3] > 0:
            px0[x, 3] = TRANS
            if px0[x, 4][3] > 0:
                px0[x, 4] = rgba(C_OUTLINE)

    # Pixel-polish the cute friendly face on the right end (x=44..58, y=10..23) so BOTH eyes have crisp white glints
    # and zero remnant dark brow specks remain!
    for y in range(10, 23):
        for x in range(43, 59):
            if px0[x, y][3] > 0 and px0[x, y][:3] in (C_OUTLINE, C_PLUM, C_BLUSH, C_WHITE):
                # Do not erase the right outer contour or top highlight (check right neighbor & y>=11!)
                if y >= 11 and x < 58 and px0[x + 1, y][3] > 0 and px0[x + 2, y][3] > 0:
                    px0[x, y] = rgba(C_LUNG_CORAL if y < 19 else C_LUNG_CORAL_MID)

    def paint_redcell_face(im: Image.Image, happy_squish: bool = False, dy: int = 0):
        px = im.load()
        if not happy_squish:
            # Cute sparkling eyes (left x=46..48, right x=53..55, y=14..17)
            for ex in (46, 53):
                for r in range(4):
                    for c in range(3):
                        if r in (0, 3) and c == 2:
                            continue
                        px[ex + c, 14 + dy + r] = rgba(C_OUTLINE)
                px[ex, 14 + dy] = rgba(C_WHITE)
                px[ex + 1, 15 + dy] = rgba(C_WHITE)
            # Soft rosy blush cheeks
            px[44, 18 + dy] = rgba(C_BLUSH); px[45, 18 + dy] = rgba(C_BLUSH)
            px[56, 18 + dy] = rgba(C_BLUSH); px[57, 18 + dy] = rgba(C_BLUSH)
            # Cheerful open smile (x=49..52, y=18..20)
            for x in range(49, 53):
                px[x, 18 + dy] = rgba(C_OUTLINE)
            px[49, 19 + dy] = rgba(C_OUTLINE); px[50, 19 + dy] = rgba(C_RED_MID); px[51, 19 + dy] = rgba(C_RED_MID); px[52, 19 + dy] = rgba(C_OUTLINE)
            px[50, 20 + dy] = rgba(C_OUTLINE); px[51, 20 + dy] = rgba(C_OUTLINE)
        else:
            # Carrying Hemo: joyful closed curved ^ ^ happy eyes + rosy blushed cheeks + proud beaming smile!
            for ex in (46, 53):
                px[ex,     16 + dy] = rgba(C_OUTLINE)
                px[ex + 1, 15 + dy] = rgba(C_OUTLINE)
                px[ex + 2, 16 + dy] = rgba(C_OUTLINE)
            px[44, 18 + dy] = rgba(C_BLUSH); px[45, 18 + dy] = rgba(C_BLUSH)
            px[56, 18 + dy] = rgba(C_BLUSH); px[57, 18 + dy] = rgba(C_BLUSH)
            for x in range(49, 53):
                px[x, 18 + dy] = rgba(C_OUTLINE)
            px[49, 19 + dy] = rgba(C_OUTLINE); px[50, 19 + dy] = rgba(C_BLUSH); px[51, 19 + dy] = rgba(C_BLUSH); px[52, 19 + dy] = rgba(C_OUTLINE)
            px[50, 20 + dy] = rgba(C_OUTLINE); px[51, 20 + dy] = rgba(C_OUTLINE)

    # Save clean faceless base before painting faces so warps never smear eyes!
    base_no_face = f0.copy()
    paint_redcell_face(f0, happy_squish=False, dy=0)

    # Frame 1 (gliding 2): Smooth gentle hover wave (entire bottom subtly lifted 1px with smooth curve, NO corner nubs!)
    # Flat top stays strictly at y=4! Highlight glints shift right 3px for gliding motion!
    f1 = Image.new("RGBA", (64, 32), TRANS)
    pxb = base_no_face.load()
    px1 = f1.load()
    for y in range(4, 31):
        for x in range(64):
            # Map y in [4..26] from [4..27] smoothly (gentle 1px buoyant lift in lower half!)
            src_y = int(round(4.0 + (y - 4.0) * (24.0 / 23.0)))
            if 4 <= src_y < 32:
                px1[x, y] = pxb[x, src_y]
    # Shift top sheen highlight right by 3px along y=5..6
    for y in (5, 6):
        row_copy = [px1[x, y] for x in range(64)]
        for x in range(10, 52):
            if row_copy[x - 3][:3] in (C_WHITE, C_BLUSH) and row_copy[x][:3] in (C_LUNG_CORAL, C_LUNG_CORAL_LT, C_BLUSH, C_WHITE):
                px1[x, y] = row_copy[x - 3]
    f1 = ensure_outline(remove_orphans(f1), C_OUTLINE)
    for x in range(64):
        if px1[x, 3][3] > 0:
            px1[x, 3] = TRANS
            if px1[x, 4][3] > 0:
                px1[x, 4] = rgba(C_OUTLINE)
    paint_redcell_face(f1, happy_squish=False, dy=0)

    # Frame 2 (with someone on it): Cushiony slight squash wider + gentle 1-2px dip in center under rider weight!
    f2 = Image.new("RGBA", (64, 32), TRANS)
    px2 = f2.load()
    for y in range(4, 31):
        for x in range(64):
            src_x = int(round(31.5 + (x - 31.5) / 1.055))
            # Gentle cushion press: +1.6px in middle, tapering smoothly to 0 at edges so shoulders stay smooth!
            cx_d = min(1.0, abs(x - 31.5) / 26.0)
            press = 1.6 * (0.5 * (1.0 + math.cos(math.pi * cx_d))) + 0.6
            src_y = int(round(4.0 + (y - 4.0 - press) / 0.91))
            if 0 <= src_x < 64 and 4 <= src_y < 32:
                px2[x, y] = pxb[src_x, src_y]
    f2 = ensure_outline(remove_orphans(f2), C_OUTLINE)
    for x in range(64):
        for y in range(4):
            px2[x, y] = TRANS
    paint_redcell_face(f2, happy_squish=True, dy=1)

    sheet = Image.new("RGBA", (192, 32), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (64, 0))
    sheet.paste(f2, (128, 0))

    out_path = os.path.join(ASSETS_DIR, "redcell.png")
    sheet.save(out_path)
    save_inspect_4x(sheet, "redcell", scale=4, frame_w=64, y_guide=4)
    verify_asset(out_path, 192, 32)


if __name__ == "__main__":
    build_balloon()
    build_bubble()
    build_oxygen()
    build_virus()
    build_bcell()
    build_antibody()
    build_clot()
    build_malaria()
    build_redcell()
    print("ALL 9 PART B SPRITES BUILT SUCCESSFULLY!")
