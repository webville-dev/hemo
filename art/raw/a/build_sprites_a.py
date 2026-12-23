#!/usr/bin/env python3
"""Build all 10 Part A sprite sheets in web/assets/ from Nano Banana raw concepts + crisp 16-bit pixel work."""

import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_a import (
    ASSETS_DIR,
    RAW_A_DIR,
    TRANS,
    rgba,
    flood_remove_bg,
    sample_clean,
    remove_orphans,
    despike_rgba,
    ensure_outer_outline,
    save_preview_4x,
    verify_png,
    C_OUTLINE,
    C_PLUM,
    C_PLUMGRAY,
    C_SILVER,
    C_GLASS,
    C_WHITE,
    C_CREAM,
    C_CREAM_AP,
    C_PEACH_LT,
    C_PEACH_MID,
    C_PEACH_DK,
    C_GOLD_LT,
    C_GOLD,
    C_GOLD_MID,
    C_GOLD_RUST,
    C_GOLD_DK,
    C_BLUSH,
    C_RED_LT,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_RED_DEEP,
    C_MUSC_HI,
    C_MUSC_LT,
    C_MUSC_MID,
    C_MUSC_DK,
    C_MUSC_DEEP,
    C_SOCK_LT,
    C_SOCK_MID,
    C_SOCK_DK,
    C_STREP_HI,
    C_STREP_LT,
    C_STREP_MID,
    C_STREP_DK,
    C_STREP_DP,
    C_NEUT_HI,
    C_NEUT_LT,
    C_NEUT_MID,
    C_NEUT_DK,
    C_NEUT_DEEP,
    C_WORM_HI,
    C_WORM_LT,
    C_WORM_MID,
    C_WORM_DK,
    C_WORM_DEEP,
)


def paint_pixel_mask(
    im: Image.Image,
    mask: list[list[bool]],
    shade_fn,
    outline_col=C_OUTLINE,
    skip_left: bool = False,
    skip_right: bool = False,
    skip_top: bool = False,
    skip_bottom: bool = False,
):
    """Shade a boolean mask with a crisp 1px dark plum outline on exposed borders."""
    h = len(mask)
    w = len(mask[0])
    px = im.load()
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0:
                    if not skip_left:
                        is_edge = True
                    continue
                if nx >= w:
                    if not skip_right:
                        is_edge = True
                    continue
                if ny < 0:
                    if not skip_top:
                        is_edge = True
                    continue
                if ny >= h:
                    if not skip_bottom:
                        is_edge = True
                    continue
                if not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = rgba(outline_col)
            else:
                px[x, y] = rgba(shade_fn(x, y))


# ==============================================================================
# 1 & 2. VALVE.PNG & VALVE-WEAK.PNG (96x40, 3 frames -> 288x40)
#    0: closed (flat walkable top strictly at y=8)
#    1: half open (curved leaflets hinging upward)
#    2: open (both flaps hanging up and aside)
# ==============================================================================
def build_valve_variant(weak: bool = False):
    W, H = 96, 40

    def draw_sockets(frame: Image.Image):
        """Draw plump plum-rose (or amber-trimmed for weak) wall sockets at left (x=0..8) & right (x=87..95)."""
        mask = [[False] * W for _ in range(H)]
        # Top flush at y=7..8 so walkable surface at y=8 reads completely flat across the full 96px!
        for y in range(7, 27):
            dy = (y - 16.5) / 9.8
            lobe = 0.55 * math.sin((y - 7) * math.pi / 6.3) ** 2
            reach = int(round(7.6 * math.sqrt(max(0.0, 1.0 - dy * dy)) + lobe * 1.1))
            for x in range(0, min(10, reach + 1)):
                mask[y][x] = True
                mask[y][W - 1 - x] = True

        def shade_sock(x, y):
            lx = x if x < W // 2 else (W - 1 - x)
            if weak:
                if lx >= 5 or y <= 9:
                    return C_GOLD_LT if y <= 12 else C_GOLD
                if y <= 13:
                    return C_GOLD_MID
                if y <= 20:
                    return C_SOCK_MID if lx <= 3 else C_GOLD_RUST
                return C_SOCK_DK
            else:
                if y <= 11:
                    return C_MUSC_LT if lx in (2, 3, 4) else C_SOCK_LT
                if y <= 19:
                    return C_SOCK_LT if lx in (3, 4, 5) else C_SOCK_MID
                return C_SOCK_DK

        paint_pixel_mask(frame, mask, shade_sock, skip_left=True, skip_right=True)

    def draw_leaflet_pair(frame: Image.Image, state: int):
        mask_l = [[False] * W for _ in range(H)]
        mask_r = [[False] * W for _ in range(H)]
        meta_l = {}
        meta_r = {}

        thickness_scale = 0.62 if weak else 1.0

        def sample_curve(u: float):
            if state == 0:
                x = 6.0 + u * 41.0
                thick = (12.8 - 5.2 * (u ** 1.45)) * thickness_scale
                if weak:
                    thick -= 0.9 * math.exp(-((u - 0.55) / 0.18) ** 2)
                thick = max(4.4, thick)
                cy = 8.0 + thick * 0.5
                return (x, cy, 0.0, 1.0, thick * 0.5)
            elif state == 1:
                t = u
                omt = 1.0 - t
                x = omt * omt * 7.0 + 2.0 * omt * t * 17.5 + t * t * 30.5
                y = omt * omt * 18.0 + 2.0 * omt * t * 13.0 + t * t * 3.2
                dx = 2.0 * omt * (17.5 - 7.0) + 2.0 * t * (30.5 - 17.5)
                dy = 2.0 * omt * (13.0 - 18.0) + 2.0 * t * (3.2 - 13.0)
                ln = math.hypot(dx, dy)
                nx, ny = -dy / ln, dx / ln
                thick = (11.5 - 5.0 * (u ** 1.3)) * thickness_scale
                thick = max(4.0, thick)
                return (x, y, nx, ny, thick * 0.5)
            else:
                t = u
                omt = 1.0 - t
                x = omt * omt * 7.0 + 2.0 * omt * t * 14.5 + t * t * 11.2
                y = omt * omt * 22.0 + 2.0 * omt * t * 13.0 + t * t * 2.5
                dx = 2.0 * omt * (14.5 - 7.0) + 2.0 * t * (11.2 - 14.5)
                dy = 2.0 * omt * (13.0 - 22.0) + 2.0 * t * (2.5 - 13.0)
                ln = math.hypot(dx, dy)
                nx, ny = -dy / ln, dx / ln
                thick = (9.2 - 3.8 * (u ** 1.2)) * thickness_scale
                thick = max(4.0, thick)
                return (x, y, nx, ny, thick * 0.5)

        steps = 180
        for i in range(steps + 1):
            u = i / steps
            cx, cy, nx, ny, ht = sample_curve(u)
            if u > 0.88:
                tt = (u - 0.88) / 0.12
                ht *= math.sqrt(max(0.05, 1.0 - 0.72 * tt * tt))
            s_steps = max(14, int(ht * 4))
            for j in range(s_steps + 1):
                v = -1.0 + 2.0 * (j / s_steps)
                px_x = int(round(cx + nx * (v * ht)))
                px_y = int(round(cy + ny * (v * ht)))
                if state == 0 and px_y < 8:
                    continue
                if state == 0 and px_x > 47:
                    continue
                if 0 <= px_x < W and 0 <= px_y < H:
                    mask_l[px_y][px_x] = True
                    vn = (v + 1.0) * 0.5
                    if (px_x, px_y) not in meta_l or vn < meta_l[(px_x, px_y)][1]:
                        meta_l[(px_x, px_y)] = (u, vn)
                    rx = W - 1 - px_x
                    mask_r[px_y][rx] = True
                    if (rx, px_y) not in meta_r or vn < meta_r[(rx, px_y)][1]:
                        meta_r[(rx, px_y)] = (u, vn)

        # Clean any 1px protruding bump on mask_l / mask_r
        for m in (mask_l, mask_r):
            for y in range(1, H - 1):
                for x in range(1, W - 1):
                    if m[y][x]:
                        nbr = int(m[y - 1][x]) + int(m[y + 1][x]) + int(m[y][x - 1]) + int(m[y][x + 1])
                        if nbr <= 1:
                            m[y][x] = False

        if state == 0:
            for x in range(7, 48):
                for yy, vn in ((8, 0.0), (9, 0.08), (10, 0.20)):
                    mask_l[yy][x] = True
                    meta_l[(x, yy)] = ((x - 7) / 40.0, vn)
                    rx = W - 1 - x
                    mask_r[yy][rx] = True
                    meta_r[(rx, yy)] = ((x - 7) / 40.0, vn)

        def make_shader(meta, is_right: bool):
            def shade(x, y):
                u, vn = meta.get((x, y), (0.5, 0.5))
                if weak:
                    if vn < 0.25:
                        return C_GOLD_LT if ((u < 0.72 and not is_right) or (u > 0.28 and is_right)) else C_GOLD
                    if vn > 0.72:
                        return C_GOLD_RUST if vn > 0.86 else C_GOLD_MID
                    if state == 0 and ((x in (24, 25) and y == 10) or (x in (25, 26) and y == 11) or (x in (69, 70) and y == 10) or (x in (68, 69) and y == 11)):
                        return C_GOLD_RUST
                    if vn < 0.45:
                        return C_CREAM
                    return C_CREAM_AP
                else:
                    if vn < 0.20:
                        return C_WHITE if (0.12 < u < 0.88) else C_CREAM
                    if vn < 0.46:
                        return C_CREAM
                    if vn < 0.68:
                        return C_CREAM_AP if ((int(u * 16) + y) % 5 != 0) else C_PEACH_LT
                    if vn < 0.86:
                        return C_PEACH_LT if u > 0.3 else C_PEACH_MID
                    return C_PEACH_MID if u > 0.55 else C_PEACH_DK
            return shade

        paint_pixel_mask(frame, mask_l, make_shader(meta_l, False))
        paint_pixel_mask(frame, mask_r, make_shader(meta_r, True))

        if state == 0:
            for y in range(8, 15):
                if frame.getpixel((47, y))[3] > 0:
                    frame.putpixel((47, y), rgba(C_OUTLINE if y <= 13 else C_PEACH_DK))
                if frame.getpixel((48, y))[3] > 0:
                    frame.putpixel((48, y), rgba(C_OUTLINE if y <= 13 else C_PEACH_DK))

    frames = []
    for st in (0, 1, 2):
        fr = Image.new("RGBA", (W, H), TRANS)
        draw_leaflet_pair(fr, st)
        draw_sockets(fr)
        frames.append(fr)

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * W, 0))

    fname = "valve-weak.png" if weak else "valve.png"
    out = os.path.join(ASSETS_DIR, fname)
    sheet.save(out)
    save_preview_4x(sheet, fname[:-4], frame_w=W, scale=3)
    verify_png(out, W * 3, H)


# ==============================================================================
# 3. MUSCLE.PNG (32x64, 2 frames -> 64x64)
#    0: relaxed, 1: squeezing. Bulges from left edge (x=0). Repeats top to bottom!
# ==============================================================================
def build_muscle():
    W, H = 32, 64
    sheet = Image.new("RGBA", (W * 2, H), TRANS)

    for fi in range(2):
        squeezing = (fi == 1)
        fr = Image.new("RGBA", (W, H), TRANS)
        px = fr.load()

        edge_x = []
        for y in range(H):
            a = 2.0 * math.pi * y / H
            main_swell = 0.5 - 0.5 * math.cos(a)
            ring = 0.5 + 0.5 * math.sin(a * 4.0 - 0.4)
            if not squeezing:
                reach = 11.2 + 5.8 * (main_swell ** 0.85) + 0.85 * ring
            else:
                reach = 14.0 + 14.2 * (main_swell ** 0.72) + 1.3 * ring
            edge_x.append(min(W - 2, int(round(reach))))

        for y in range(H):
            ex = edge_x[y]
            band_f = (y * 4.0) / H
            for x in range(ex + 2):
                ex_up = edge_x[(y - 1) % H]
                ex_dn = edge_x[(y + 1) % H]
                if x == ex + 1 or x > min(ex_up, ex_dn) + 1:
                    px[x, y] = rgba(C_OUTLINE)
                    continue

                t = x / max(1.0, float(ex))
                # Gentle organic curve along the muscle pillow fibers (matches muscle_raw.jpg!)
                arch = 0.16 * (1.0 - (2.0 * t - 1.0) ** 2)
                curved_band = (band_f - arch) % 1.0

                is_crease = (curved_band < 0.085) or (curved_band > 0.945)
                is_stria = (not is_crease) and (abs(curved_band - 0.48) < 0.05) and (0.12 < t < 0.70)

                spec_center = 0.78 if squeezing else 0.74
                spec_w = 0.16 if squeezing else 0.11
                in_spec = abs(t - spec_center) < spec_w and (0.16 < curved_band < 0.78)
                in_core_spec = abs(t - spec_center) < (spec_w * 0.52) and (0.22 < curved_band < 0.68)

                if x == 0:
                    col = C_MUSC_DEEP
                elif x <= 2:
                    col = C_MUSC_DEEP if (is_crease or x == 1) else C_MUSC_DK
                elif is_crease:
                    col = C_MUSC_DK if t > 0.70 else (C_MUSC_DEEP if t > 0.30 else C_PLUM)
                elif in_core_spec and squeezing:
                    col = C_WHITE if (0.28 < curved_band < 0.56 and (0.25 < (y / H) < 0.75)) else C_MUSC_HI
                elif in_spec:
                    col = C_MUSC_HI if (squeezing or curved_band < 0.55) else C_MUSC_LT
                elif t > 0.88:
                    col = C_MUSC_DK if curved_band > 0.65 else C_MUSC_MID
                elif is_stria:
                    col = C_MUSC_DK if t < 0.55 else C_MUSC_MID
                elif t < 0.26:
                    col = C_MUSC_DK
                elif curved_band < 0.34 and t > 0.42:
                    col = C_MUSC_LT
                else:
                    col = C_MUSC_MID if curved_band < 0.76 else C_MUSC_DK

                px[x, y] = rgba(col)

        sheet.paste(fr, (fi * W, 0))

    out = os.path.join(ASSETS_DIR, "muscle.png")
    sheet.save(out)
    save_preview_4x(sheet, "muscle", frame_w=W, scale=4)

    tiled = Image.new("RGBA", (W * 2, H * 2), TRANS)
    f0 = sheet.crop((0, 0, W, H))
    f1 = sheet.crop((W, 0, W * 2, H))
    tiled.paste(f0, (0, 0)); tiled.paste(f0, (0, H))
    tiled.paste(f1, (W, 0)); tiled.paste(f1, (W, H))
    save_preview_4x(tiled, "muscle_tiled", frame_w=W, scale=3)
    verify_png(out, W * 2, H)


# ==============================================================================
# 4. STREP.PNG (24x24, 5 frames -> 120x24)
#    0: head walk 1, 1: head walk 2, 2: body ball 1, 3: body ball 2, 4: popping
# ==============================================================================
def build_strep():
    W, H = 24, 24

    def make_sphere(cx: float, cy: float, rx: float, ry: float, has_face: bool) -> Image.Image:
        im = Image.new("RGBA", (W, H), TRANS)
        mask = [[False] * W for _ in range(H)]
        for y in range(H):
            for x in range(W):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    mask[y][x] = True

        def shade(x, y):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            hd = ((x - (cx - 3.2)) / 2.9) ** 2 + ((y - (cy - 3.3)) / 2.1) ** 2
            if hd <= 0.72:
                return C_STREP_HI
            if hd <= 1.35 or (dx < -0.25 and dy < -0.25 and dx + dy < -0.7):
                return C_STREP_LT
            if dy > 0.56 or (dx > 0.45 and dy > 0.30):
                return C_STREP_DP
            if dy > 0.28 or dx > 0.62:
                return C_STREP_DK
            if dy < -0.35 and dx < 0.2:
                return C_STREP_LT
            return C_STREP_MID

        paint_pixel_mask(im, mask, shade)
        px = im.load()

        if has_face:
            ey = int(round(cy)) - 2
            # Shifted 1px left (x=10..13 and x=15..17) so eyes sit comfortably inside right cheek!
            for ex, ew in ((10, 4), (15, 3)):
                for yy in range(ey, ey + 4):
                    for xx in range(ex, ex + ew):
                        px[xx, yy] = rgba(C_WHITE)
                px[ex + ew - 2, ey + 1] = rgba(C_OUTLINE)
                px[ex + ew - 1, ey + 1] = rgba(C_OUTLINE)
                px[ex + ew - 2, ey + 2] = rgba(C_OUTLINE)
                px[ex + ew - 1, ey + 2] = rgba(C_OUTLINE)
                px[ex + ew - 2, ey + 1] = rgba(C_WHITE)
            # Furrowed cheeky dark plum brows
            for bx, by in [(9, ey - 1), (10, ey - 1), (11, ey), (12, ey), (13, ey),
                           (15, ey), (16, ey), (17, ey - 1), (18, ey - 1)]:
                if 0 <= bx < W and 0 <= by < H:
                    px[bx, by] = rgba(C_OUTLINE)
            # Cheeky upturned smirk
            for mx in (13, 14, 15, 16):
                px[mx, ey + 5] = rgba(C_OUTLINE)
            px[17, ey + 4] = rgba(C_OUTLINE)
        else:
            for dx, dy, col in [
                (2, -1, C_STREP_LT), (3, -1, C_STREP_LT),
                (3, 1, C_STREP_DK), (4, 1, C_STREP_DK), (4, 2, C_STREP_DK),
            ]:
                tx, ty = int(round(cx)) + dx, int(round(cy)) + dy
                if 0 <= tx < W and 0 <= ty < H and mask[ty][tx] and px[tx, ty][:3] != C_OUTLINE:
                    px[tx, ty] = rgba(col)
        return im

    def draw_feet(im: Image.Image, stride: int, body_mode: bool = False):
        d = ImageDraw.Draw(im)
        if not body_mode:
            if stride == 0:
                legs = [(7, 19, 6, 23, 9, 23), (15, 19, 14, 23, 18, 23)]
            else:
                legs = [(9, 19, 8, 22, 11, 22), (13, 19, 12, 23, 16, 23)]
        else:
            if stride == 0:
                legs = [(8, 20, 7, 23, 10, 23), (14, 20, 14, 23, 17, 23)]
            else:
                legs = [(9, 20, 9, 23, 12, 23), (13, 20, 13, 22, 16, 22)]

        for (hx, hy, fx0, fy, fx1, _) in legs:
            d.rectangle([hx - 1, hy - 1, hx + 1, fy], fill=rgba(C_OUTLINE))
            d.rectangle([fx0 - 1, fy - 2, fx1 + 1, fy], fill=rgba(C_OUTLINE))
            d.rectangle([hx, hy - 1, hx, fy - 1], fill=rgba(C_STREP_DK))
            d.rectangle([fx0, fy - 1, fx1, fy - 1], fill=rgba(C_STREP_MID if hx < 12 else C_STREP_DK))

    frames = []
    f0 = Image.new("RGBA", (W, H), TRANS)
    draw_feet(f0, 0, body_mode=False)
    b0 = make_sphere(11.5, 11.5, 8.8, 8.2, has_face=True)
    f0.paste(b0, (0, 0), b0)
    frames.append(f0)

    f1 = Image.new("RGBA", (W, H), TRANS)
    draw_feet(f1, 1, body_mode=False)
    b1 = make_sphere(11.5, 10.5, 8.8, 8.2, has_face=True)
    f1.paste(b1, (0, 0), b1)
    frames.append(f1)

    f2 = Image.new("RGBA", (W, H), TRANS)
    draw_feet(f2, 0, body_mode=True)
    b2 = make_sphere(11.5, 12.2, 8.4, 7.8, has_face=False)
    f2.paste(b2, (0, 0), b2)
    frames.append(f2)

    f3 = Image.new("RGBA", (W, H), TRANS)
    draw_feet(f3, 1, body_mode=True)
    b3 = make_sphere(11.5, 11.4, 8.2, 8.0, has_face=False)
    f3.paste(b3, (0, 0), b3)
    frames.append(f3)

    # 4: Bubbly crisp popping burst (rounded droplets + sunlit white-cyan flash!)
    f4 = Image.new("RGBA", (W, H), TRANS)
    star_mask = [[False] * W for _ in range(H)]
    cx, cy = 11.5, 11.5
    for y in range(H):
        for x in range(W):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            ray = 4.4 + 2.8 * (math.cos(ang * 4.0) ** 2)
            if r <= ray * 0.70:
                star_mask[y][x] = True
    # 6 plump circular pop droplets (radius 2.4 -> clean rounded circles, no boxy squares!)
    drops = [
        (4.5, 5.5, 2.35), (12.0, 3.0, 2.15), (19.0, 6.0, 2.35),
        (19.0, 17.0, 2.35), (11.5, 20.0, 2.15), (4.5, 17.0, 2.35),
    ]
    for (dcx, dcy, dr) in drops:
        for y in range(H):
            for x in range(W):
                if math.hypot(x - dcx, y - dcy) <= dr:
                    star_mask[y][x] = True

    def shade_pop(x, y):
        r = math.hypot(x - cx, y - cy)
        if r < 2.6:
            return C_WHITE
        if r < 4.6:
            return C_STREP_HI
        if r < 6.4:
            return C_STREP_LT
        return C_STREP_MID if y < 14 else C_STREP_DK

    paint_pixel_mask(f4, star_mask, shade_pop)
    frames.append(f4)

    sheet = Image.new("RGBA", (W * 5, H), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * W, 0))

    out = os.path.join(ASSETS_DIR, "strep.png")
    sheet.save(out)
    save_preview_4x(sheet, "strep", frame_w=W, scale=5)
    verify_png(out, W * 5, H)


# ==============================================================================
# 5. NEUTROPHIL.PNG (56x44, 4 frames -> 224x44)
#    0: resting, 1: squashed on landing, 2: stretched on take-off, 3: in the air
# ==============================================================================
def build_neutrophil():
    W, H = 56, 44
    raw = Image.open(os.path.join(RAW_A_DIR, "neutrophil_raw.jpg"))
    cut = flood_remove_bg(raw, tol=76, key_mode="green", erode_halo=1, remove_interior_key=False)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM,
        C_NEUT_HI, C_NEUT_LT, C_NEUT_MID, C_NEUT_DK, C_NEUT_DEEP,
        C_BLUSH, C_RED_LT, C_RED, C_RED_MID,
    ]

    def build_pose(tw: int, th: int, bottom_y: int, expr: str) -> Image.Image:
        spr = sample_clean(cut, tw, th, allowed, alpha_thresh=112, outline_boost=0.26, white_boost=0.30)
        spr = remove_orphans(spr)
        spr = despike_rgba(spr)

        fr = Image.new("RGBA", (W, H), TRANS)
        ox = (W - tw) // 2
        oy = bottom_y - th
        fr.paste(spr, (ox, oy), spr)
        fr = ensure_outer_outline(fr, C_OUTLINE)

        fbb = fr.getbbox()
        if fbb and bottom_y == H and fbb[3] != H:
            shift = H - fbb[3]
            tmp = Image.new("RGBA", (W, H), TRANS)
            tmp.paste(fr, (0, shift))
            fr = tmp
            oy += shift

        px = fr.load()
        # Cleanly wipe ALL raw face + cheek pixels across the entire right-front flank (up to 94% width!)
        fx0 = ox + int(round(tw * 0.54))
        fx1 = ox + int(round(tw * 0.94))
        fy0 = oy + int(round(th * 0.32))
        fy1 = oy + int(round(th * 0.84))

        face_wipe_set = {C_OUTLINE, C_PLUM, C_BLUSH, C_RED_LT, C_RED, C_RED_MID}
        for y in range(max(1, fy0), min(H - 2, fy1)):
            for x in range(max(1, fx0), min(W - 2, fx1)):
                if px[x, y][3] == 0:
                    continue
                touches_trans = any(
                    px[x + dx, y + dy][3] == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if not touches_trans and px[x, y][:3] in face_wipe_set:
                    px[x, y] = rgba(C_NEUT_LT)

        # Draw crisp, bright, joyful 16-bit eyes (with crisp white sclera + shiny pupils!) LOW on right-front!
        fcx = ox + int(round(tw * 0.72))
        fcy = oy + int(round(th * 0.62))
        d = ImageDraw.Draw(fr)

        # Cute rosy oval cheeks
        for chx in (fcx - 7, fcx + 5):
            for cdy in (0, 1):
                for cdx in (0, 1, 2):
                    if 0 <= chx + cdx < W and 0 <= fcy + 2 + cdy < H and px[chx + cdx, fcy + 2 + cdy][3] > 0:
                        if px[chx + cdx, fcy + 2 + cdy][:3] != C_OUTLINE:
                            px[chx + cdx, fcy + 2 + cdy] = rgba(C_BLUSH)

        def draw_big_eye(ex: int, ey: int, h_eye: int = 6):
            # 5px wide x h_eye tall friendly cartoon eye: crisp outline, bright white left sclera, dark plum pupil + shine!
            d.rectangle([ex, ey, ex + 4, ey + h_eye - 1], fill=rgba(C_OUTLINE))
            px[ex, ey] = rgba(C_NEUT_LT)
            px[ex + 4, ey] = rgba(C_NEUT_LT)
            px[ex, ey + h_eye - 1] = rgba(C_NEUT_LT)
            px[ex + 4, ey + h_eye - 1] = rgba(C_NEUT_LT)
            # Left white sclera column
            for yy in range(ey + 1, ey + h_eye - 1):
                px[ex + 1, yy] = rgba(C_WHITE)
            # Dark plum pupil + crisp specular shine dot
            for yy in range(ey + 1, ey + h_eye - 1):
                px[ex + 2, yy] = rgba(C_PLUM)
                px[ex + 3, yy] = rgba(C_OUTLINE)
            px[ex + 2, ey + 1] = rgba(C_WHITE)

        if expr == "resting":
            draw_big_eye(fcx - 6, fcy - 5, h_eye=6)
            draw_big_eye(fcx + 1, fcy - 5, h_eye=6)
            d.rectangle([fcx - 2, fcy + 2, fcx + 2, fcy + 4], fill=rgba(C_OUTLINE))
            d.rectangle([fcx - 1, fcy + 3, fcx + 1, fcy + 3], fill=rgba(C_RED_LT))
            px[fcx - 2, fcy + 4] = rgba(C_NEUT_LT)
            px[fcx + 2, fcy + 4] = rgba(C_NEUT_LT)
        elif expr == "squashed":
            for ex in (fcx - 5, fcx + 1):
                px[ex, fcy - 1] = rgba(C_OUTLINE)
                px[ex + 1, fcy - 2] = rgba(C_OUTLINE)
                px[ex + 2, fcy - 2] = rgba(C_OUTLINE)
                px[ex + 3, fcy - 1] = rgba(C_OUTLINE)
            d.rectangle([fcx - 3, fcy + 1, fcx + 3, fcy + 3], fill=rgba(C_OUTLINE))
            d.rectangle([fcx - 2, fcy + 2, fcx + 2, fcy + 2], fill=rgba(C_RED_LT))
            px[fcx - 3, fcy + 3] = rgba(C_NEUT_LT)
            px[fcx + 3, fcy + 3] = rgba(C_NEUT_LT)
        elif expr == "stretched":
            draw_big_eye(fcx - 5, fcy - 6, h_eye=7)
            draw_big_eye(fcx + 1, fcy - 6, h_eye=7)
            d.rectangle([fcx - 2, fcy + 2, fcx + 2, fcy + 5], fill=rgba(C_OUTLINE))
            d.rectangle([fcx - 1, fcy + 3, fcx + 1, fcy + 4], fill=rgba(C_RED_LT))
            px[fcx - 2, fcy + 5] = rgba(C_NEUT_LT)
            px[fcx + 2, fcy + 5] = rgba(C_NEUT_LT)
        elif expr == "air":
            draw_big_eye(fcx - 6, fcy - 5, h_eye=6)
            draw_big_eye(fcx + 1, fcy - 5, h_eye=6)
            d.rectangle([fcx - 3, fcy + 2, fcx + 3, fcy + 5], fill=rgba(C_OUTLINE))
            d.rectangle([fcx - 2, fcy + 3, fcx + 2, fcy + 4], fill=rgba(C_RED_MID))
            d.rectangle([fcx - 1, fcy + 4, fcx + 1, fcy + 4], fill=rgba(C_BLUSH))
            px[fcx - 3, fcy + 5] = rgba(C_NEUT_LT)
            px[fcx + 3, fcy + 5] = rgba(C_NEUT_LT)

        return fr

    f0 = build_pose(48, 34, bottom_y=44, expr="resting")
    f1 = build_pose(54, 25, bottom_y=44, expr="squashed")
    f2 = build_pose(40, 40, bottom_y=44, expr="stretched")
    f3 = build_pose(46, 33, bottom_y=38, expr="air")

    sheet = Image.new("RGBA", (W * 4, H), TRANS)
    for i, fr in enumerate([f0, f1, f2, f3]):
        sheet.paste(fr, (i * W, 0))

    out = os.path.join(ASSETS_DIR, "neutrophil.png")
    sheet.save(out)
    save_preview_4x(sheet, "neutrophil", frame_w=W, scale=3)
    verify_png(out, W * 4, H)


# ==============================================================================
# 6. DOOR.PNG (32x96, 3 frames -> 96x96)
#    0: closed (solid wall), 1: half open, 2: open (folded away at top & bottom)
# ==============================================================================
def build_door():
    W, H = 32, 96
    raw = Image.open(os.path.join(RAW_A_DIR, "door_raw.jpg"))
    cut = flood_remove_bg(raw, tol=76, key_mode="green", erode_halo=1, remove_interior_key=False)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM, C_CREAM_AP,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_RUST, C_GOLD_DK,
        C_BLUSH, C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
        C_MUSC_LT, C_MUSC_MID, C_MUSC_DK,
    ]

    closed_spr = sample_clean(cut, 30, 96, allowed, alpha_thresh=110, outline_boost=0.28)
    closed_spr = remove_orphans(closed_spr)
    closed_spr = despike_rgba(closed_spr)

    f_closed = Image.new("RGBA", (W, H), TRANS)
    f_closed.paste(closed_spr, (1, 0), closed_spr)
    f_closed = ensure_outer_outline(f_closed, C_OUTLINE, skip_edges={"top", "bottom"})

    top_cap = f_closed.crop((0, 0, W, 17))
    bot_cap = f_closed.crop((0, 79, W, H))

    # Extract clean coral valve pillar slices (strictly avoiding the golden center heart at y=42..54!)
    upper_clean = f_closed.crop((0, 17, W, 41))  # 24px tall pure twin coral cusps!
    lower_clean = f_closed.crop((0, 55, W, 79))  # 24px tall pure twin coral cusps!

    # Frame 1 (HALF OPEN): upper cusp folded upward to y=16..34, lower cusp folded downward to y=62..80
    # with subtle delicate pale ivory tendon chords curving softly on the sides!
    f_half = Image.new("RGBA", (W, H), TRANS)
    upper_half = upper_clean.resize((W, 18), Image.Resampling.NEAREST)
    lower_half = lower_clean.resize((W, 18), Image.Resampling.NEAREST)

    uh_px = upper_half.load()
    lh_px = lower_half.load()
    for x in range(W):
        dist_mid = abs(x - 15.5)
        if dist_mid < 5.0:
            cut_n = int(round(3.0 * (1.0 - dist_mid / 5.0)))
            for dy in range(cut_n):
                uh_px[x, 17 - dy] = TRANS
                lh_px[x, dy] = TRANS

    # Delicate 1px pale cream tendon strings softly connecting the opening valve cusps
    for y in range(32, 64):
        bow = int(round(1.4 * math.sin(math.pi * (y - 32) / 32.0)))
        col = C_CREAM if (y % 2 == 0) else C_CREAM_AP
        f_half.putpixel((6 + bow, y), rgba(col))
        f_half.putpixel((25 - bow, y), rgba(col))

    f_half.paste(upper_half, (0, 16), upper_half)
    f_half.paste(lower_half, (0, 62), lower_half)
    f_half.paste(top_cap, (0, 0), top_cap)
    f_half.paste(bot_cap, (0, 79), bot_cap)
    # Outline cusps cleanly without turning the delicate 1px tendons into thick black bars
    # (just ensure outer outline on upper/lower regions y<=36 and y>=60!)
    h_outlined = ensure_outer_outline(f_half, C_OUTLINE, skip_edges={"top", "bottom"})
    hpx = f_half.load()
    opx = h_outlined.load()
    for y in range(H):
        for x in range(W):
            if y <= 35 or y >= 61:
                hpx[x, y] = opx[x, y]

    # Frame 2 (OPEN): pure coral cusps folded tightly away into top (y=16..22) and bottom (y=74..80)!
    f_open = Image.new("RGBA", (W, H), TRANS)
    upper_tuck = upper_clean.resize((W, 6), Image.Resampling.NEAREST)
    lower_tuck = lower_clean.resize((W, 6), Image.Resampling.NEAREST)
    f_open.paste(upper_tuck, (0, 16), upper_tuck)
    f_open.paste(lower_tuck, (0, 74), lower_tuck)
    f_open.paste(top_cap, (0, 0), top_cap)
    f_open.paste(bot_cap, (0, 79), bot_cap)
    f_open = ensure_outer_outline(f_open, C_OUTLINE, skip_edges={"top", "bottom"})

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f_closed, (0, 0))
    sheet.paste(f_half, (W, 0))
    sheet.paste(f_open, (W * 2, 0))

    out = os.path.join(ASSETS_DIR, "door.png")
    sheet.save(out)
    save_preview_4x(sheet, "door", frame_w=W, scale=3)
    verify_png(out, W * 3, H)


# ==============================================================================
# 7. PUMP.PNG (64x40, 3 frames -> 192x40)
#    0: resting, 1: charged (pressed down and glowing), 2: fired (sprung up)
# ==============================================================================
def build_pump():
    W, H = 64, 40
    raw = Image.open(os.path.join(RAW_A_DIR, "pump_raw.jpg"))
    cut = flood_remove_bg(raw, tol=76, key_mode="green", erode_halo=1, remove_interior_key=False)
    bb = cut.getbbox()
    cut = cut.crop(bb)  # Full ornate cathedral pump pad!
    cw, ch = cut.size

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM, C_CREAM_AP,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_RUST, C_GOLD_DK,
        C_BLUSH, C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
        C_MUSC_HI, C_MUSC_LT, C_MUSC_MID, C_MUSC_DK,
    ]

    # Split pump_raw cleanly into its 3 anatomical parts so base stays 100% locked on floor y=39:
    # Top scalloped ruby-coral & gold cushion: rows 0% .. 43% of cut
    # Middle golden accordion bellows: rows 42% .. 73% of cut
    # Bottom ornate gold cathedral baseplate: rows 72% .. 100% of cut
    cap_raw = cut.crop((0, 0, cw, int(ch * 0.44)))
    bel_raw = cut.crop((int(cw * 0.14), int(ch * 0.42), int(cw * 0.86), int(ch * 0.74)))
    bas_raw = cut.crop((0, int(ch * 0.72), cw, ch))

    # Build locked ornate baseplate (58x9 anchored strictly at x=3..60, y=31..39!)
    base_spr = sample_clean(bas_raw, 58, 9, allowed, alpha_thresh=105, outline_boost=0.28)
    base_spr = remove_orphans(base_spr)
    base_spr = ensure_outer_outline(base_spr, C_OUTLINE, skip_edges={"bottom"})

    def compose_pump_frame(
        cap_w: int,
        cap_h: int,
        cap_y: int,
        bel_w: int,
        bel_y0: int,
        bel_y1: int,
        glowing: bool = False,
        fired: bool = False,
    ) -> Image.Image:
        fr = Image.new("RGBA", (W, H), TRANS)
        # 1. Draw accordion bellows between cap underside and baseplate
        bel_h = max(4, bel_y1 - bel_y0)
        if bel_h >= 4:
            # Draw crisp golden accordion ribs matching pump_raw.jpg!
            n_ribs = 2 if glowing else (5 if fired else 3)
            bel_im = Image.new("RGBA", (W, H), TRANS)
            bpx = bel_im.load()
            bx0 = (W - bel_w) // 2
            bx1 = bx0 + bel_w - 1
            for y in range(bel_y0, bel_y1):
                phase = ((y - bel_y0) * n_ribs) / max(1.0, float(bel_h))
                f = phase - math.floor(phase)  # 0..1 within one accordion rib
                # Rib juts 1px wider at crest, pinches 1px in at trough
                inset = 0 if (0.20 <= f <= 0.65) else 1
                lx0 = bx0 + inset
                lx1 = bx1 - inset
                for x in range(lx0, lx1 + 1):
                    if x == lx0 or x == lx1:
                        col = C_OUTLINE
                    else:
                        tx = (x - lx0) / max(1.0, float(lx1 - lx0))
                        if f < 0.22:
                            col = C_GOLD_DK if not glowing else C_GOLD_MID
                        elif f < 0.56:
                            if glowing:
                                col = C_WHITE if (0.18 < tx < 0.62) else C_GOLD_LT
                            else:
                                col = C_CREAM if (0.18 < tx < 0.52) else (C_GOLD_LT if tx < 0.78 else C_GOLD_MID)
                        elif f < 0.80:
                            col = C_GOLD_LT if glowing else (C_GOLD if tx < 0.68 else C_GOLD_MID)
                        else:
                            col = C_GOLD_MID if glowing else C_GOLD_RUST
                    bpx[x, y] = rgba(col)
            fr.paste(bel_im, (0, 0), bel_im)

        # 2. Paste pixel-locked ornate gold cathedral baseplate at bottom (y=31..39)
        fr.paste(base_spr, (3, 31), base_spr)

        # 3. Sample & paste scalloped ruby-coral & gold cushion cap!
        cap_spr = sample_clean(cap_raw, cap_w, cap_h, allowed, alpha_thresh=108, outline_boost=0.26)
        cap_spr = remove_orphans(cap_spr)
        cap_spr = despike_rgba(cap_spr)
        cap_spr = ensure_outer_outline(cap_spr, C_OUTLINE)

        if glowing:
            # Make charged state GLOW unmistakably bright lemon-gold & sunlit white along rim & center!
            cpx = cap_spr.load()
            glow_remap = {
                C_GOLD_DK:   C_GOLD_MID,
                C_GOLD_RUST: C_GOLD,
                C_GOLD_MID:  C_GOLD_LT,
                C_GOLD:      C_WHITE,
                C_GOLD_LT:   C_WHITE,
                C_CREAM_AP:  C_WHITE,
                C_CREAM:     C_WHITE,
                C_MUSC_DK:   C_RED,
                C_RED_DK:    C_RED,
                C_RED_MID:   C_RED_LT,
                C_MUSC_MID:  C_RED_LT,
                C_MUSC_LT:   C_BLUSH,
                C_RED_LT:    C_BLUSH,
            }
            for y in range(cap_spr.height):
                for x in range(cap_spr.width):
                    p = cpx[x, y]
                    if p[3] > 0 and p[:3] in glow_remap:
                        cpx[x, y] = rgba(glow_remap[p[:3]])

        cap_ox = (W - cap_w) // 2
        fr.paste(cap_spr, (cap_ox, cap_y), cap_spr)

        # Glowing charge sparkle glints around charged cushion rim!
        if glowing:
            fpx = fr.load()
            for sx, sy in [(8, cap_y - 2), (32, cap_y - 3), (55, cap_y - 2), (4, 24), (59, 24)]:
                if 1 <= sx < W - 1 and 1 <= sy < H - 1:
                    fpx[sx, sy] = rgba(C_WHITE)
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if fpx[sx + ox, sy + oy][3] == 0:
                            fpx[sx + ox, sy + oy] = rgba(C_GOLD_LT)

        # Crisp launch glint streaks under the fired cushion!
        if fired:
            fpx = fr.load()
            for lx, ly0, ly1 in [(9, 17, 23), (54, 17, 23)]:
                for ly in range(ly0, ly1):
                    fpx[lx, ly] = rgba(C_WHITE if ly == ly0 else C_GOLD_LT)

        # Ensure flush bottom row y=39
        fbb = fr.getbbox()
        if fbb and fbb[3] < H:
            sh = H - fbb[3]
            tmp = Image.new("RGBA", (W, H), TRANS)
            tmp.paste(fr, (0, sh))
            fr = tmp
        return fr

    # 0: resting (cushion 56x14 at y=10..23, bellows y=21..33, base y=31..39)
    f0 = compose_pump_frame(cap_w=56, cap_h=14, cap_y=10, bel_w=38, bel_y0=21, bel_y1=33, glowing=False)
    # 1: charged (pressed down & glowing! cushion 60x11 at y=18..28, compressed bellows y=26..33)
    f1 = compose_pump_frame(cap_w=60, cap_h=11, cap_y=18, bel_w=42, bel_y0=26, bel_y1=33, glowing=True)
    # 2: fired (sprung up high! cushion 54x14 at y=1..14, extended tall bellows y=12..33)
    f2 = compose_pump_frame(cap_w=54, cap_h=14, cap_y=1,  bel_w=34, bel_y0=12, bel_y1=33, glowing=False, fired=True)

    sheet = Image.new("RGBA", (W * 3, H), TRANS)
    sheet.paste(f0, (0, 0))
    sheet.paste(f1, (W, 0))
    sheet.paste(f2, (W * 2, 0))

    out = os.path.join(ASSETS_DIR, "pump.png")
    sheet.save(out)
    save_preview_4x(sheet, "pump", frame_w=W, scale=3)
    verify_png(out, W * 3, H)


# ==============================================================================
# 8 & 9. HOOKWORM-HEAD.PNG (48x48 x 3) & HOOKWORM-BODY.PNG (32x32 x 2)
#    All frames CENTRED in the frame!
# ==============================================================================
def build_hookworm():
    W, H = 48, 48
    raw = Image.open(os.path.join(RAW_A_DIR, "hookworm_raw.jpg"))
    cut = flood_remove_bg(raw, tol=76, key_mode="green", erode_halo=1, remove_interior_key=False)
    bb = cut.getbbox()
    cut = cut.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM, C_CREAM_AP,
        C_GOLD_LT, C_GOLD, C_GOLD_MID,
        C_WORM_HI, C_WORM_LT, C_WORM_MID, C_WORM_DK, C_WORM_DEEP,
        C_BLUSH, C_RED_LT, C_RED, C_RED_MID, C_RED_DK,
    ]
    base = sample_clean(cut, 42, 40, allowed, alpha_thresh=110, outline_boost=0.28, white_boost=0.30)
    base = remove_orphans(base)
    base = despike_rgba(base)

    f_norm = Image.new("RGBA", (W, H), TRANS)
    ox = (W - 42) // 2
    oy = (H - 40) // 2
    f_norm.paste(base, (ox, oy), base)
    f_norm = ensure_outer_outline(f_norm, C_OUTLINE)

    # Polish crisp white shine dot in BOTH mischievous yellow eyes (matching hookworm_raw.jpg!)
    npx = f_norm.load()
    # Left pupil around x=26..28, y=19..22; right pupil around x=35..36, y=19..22
    npx[26, 20] = rgba(C_WHITE)
    npx[35, 20] = rgba(C_WHITE)
    # Give right eye a clean bright yellow sclera pixel on its right side so both eyes read vibrantly!
    npx[37, 20] = rgba(C_GOLD)
    npx[37, 21] = rgba(C_GOLD)
    npx[36, 22] = rgba(C_GOLD_MID)

    # Frame 1: MOUTH OPEN
    f_open = f_norm.copy()
    opx = f_open.load()
    for y in range(25, 38):
        for x in range(19, 42):
            if opx[x, y][3] > 0 and opx[x, y][:3] in (C_OUTLINE, C_PLUM, C_WHITE, C_CREAM, C_CREAM_AP, C_WORM_DEEP):
                touches_t = any(
                    0 <= x + dx < W and 0 <= y + dy < H and opx[x + dx, y + dy][3] == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if not touches_t and y <= 36:
                    opx[x, y] = rgba(C_WORM_MID)
    for y in range(26, 37):
        for x in range(21, 41):
            dx = (x - 30.5) / 9.2
            dy = (y - 31.0) / 5.2
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy >= 0.72:
                    opx[x, y] = rgba(C_OUTLINE)
                elif y >= 33 and abs(x - 31) <= 5:
                    opx[x, y] = rgba(C_RED_LT if y == 33 else C_RED)
                else:
                    opx[x, y] = rgba(C_RED_DEEP if y <= 30 else C_RED_DK)
    for fx in (24, 36):
        opx[fx, 27] = rgba(C_WHITE); opx[fx + 1, 27] = rgba(C_CREAM)
        opx[fx, 28] = rgba(C_WHITE); opx[fx + 1, 28] = rgba(C_CREAM)
        opx[fx + (1 if fx == 24 else 0), 29] = rgba(C_CREAM_AP)
    for fx in (26, 34):
        opx[fx, 34] = rgba(C_WHITE); opx[fx + 1, 34] = rgba(C_CREAM)
        opx[fx, 33] = rgba(C_CREAM)
    for y in range(16, 20):
        for x in (24, 25, 34, 35):
            if opx[x, y][:3] == C_OUTLINE and opx[x, y + 1][:3] in (C_GOLD, C_GOLD_LT):
                opx[x, y] = rgba(C_GOLD_LT)

    # Frame 2: HURT
    f_hurt = f_norm.copy()
    hpx = f_hurt.load()
    for y in range(14, 38):
        for x in range(19, 42):
            if hpx[x, y][3] == 0:
                continue
            touches_t = any(
                0 <= x + dx < W and 0 <= y + dy < H and hpx[x + dx, y + dy][3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1))
            )
            if not touches_t and hpx[x, y][:3] in (C_OUTLINE, C_PLUM, C_GOLD_LT, C_GOLD, C_GOLD_MID, C_WHITE, C_CREAM, C_CREAM_AP):
                if y <= 35:
                    hpx[x, y] = rgba(C_WORM_MID)
    # Clean squeezed `> <` eyes
    for (ex, ey) in [
        (21, 17), (22, 17), (23, 18), (24, 18), (25, 19), (26, 20), (25, 21), (24, 22), (23, 22), (22, 23), (21, 23),
        (22, 18), (23, 19), (24, 20), (23, 21), (22, 22),
    ]:
        hpx[ex, ey] = rgba(C_OUTLINE)
    for (ex, ey) in [
        (39, 17), (38, 17), (37, 18), (36, 18), (35, 19), (34, 20), (35, 21), (36, 22), (37, 22), (38, 23), (39, 23),
        (38, 18), (37, 19), (36, 20), (37, 21), (38, 22),
    ]:
        hpx[ex, ey] = rgba(C_OUTLINE)
    for cx_b in (21, 37):
        for dy in (0, 1):
            for dx in (0, 1, 2):
                hpx[cx_b + dx, 25 + dy] = rgba(C_RED_LT)
    mouth_pts = [
        (23, 30), (24, 29), (25, 29), (26, 30), (27, 31), (28, 31),
        (29, 30), (30, 29), (31, 29), (32, 30), (33, 31), (34, 31),
        (35, 30), (36, 29), (37, 29), (38, 30),
    ]
    for mx, my in mouth_pts:
        hpx[mx, my] = rgba(C_OUTLINE)
        hpx[mx, my + 1] = rgba(C_OUTLINE)
    hpx[26, 32] = rgba(C_WHITE); hpx[27, 32] = rgba(C_CREAM)
    hpx[26, 33] = rgba(C_OUTLINE); hpx[27, 33] = rgba(C_OUTLINE)
    hpx[25, 32] = rgba(C_OUTLINE); hpx[28, 32] = rgba(C_OUTLINE)
    for sx, sy in [(8, 8), (41, 9)]:
        hpx[sx, sy] = rgba(C_WHITE)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            hpx[sx + dx, sy + dy] = rgba(C_GOLD_LT)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            if 0 <= sx + dx < W and 0 <= sy + dy < H:
                hpx[sx + dx, sy + dy] = rgba(C_OUTLINE)

    head_sheet = Image.new("RGBA", (W * 3, H), TRANS)
    head_sheet.paste(f_norm, (0, 0))
    head_sheet.paste(f_open, (W, 0))
    head_sheet.paste(f_hurt, (W * 2, 0))

    head_out = os.path.join(ASSETS_DIR, "hookworm-head.png")
    head_sheet.save(head_out)
    save_preview_4x(head_sheet, "hookworm-head", frame_w=W, scale=3)
    verify_png(head_out, W * 3, H)

    # --- BODY (32x32 x 2 -> 64x32): round body segment, tail tip. Centred! ---
    BW, BH = 32, 32

    # Frame 0: plump round body segment centered at (15.5, 15.5) with smooth spherical 3D shading!
    seg = Image.new("RGBA", (BW, BH), TRANS)
    smask = [[False] * BW for _ in range(BH)]
    scx, scy, sr = 15.5, 15.5, 12.6
    for y in range(BH):
        for x in range(BW):
            if math.hypot(x - scx, y - scy) <= sr:
                smask[y][x] = True

    def shade_seg(x, y):
        dx = (x - scx) / sr
        dy = (y - scy) / sr
        r2 = dx * dx + dy * dy
        dz = math.sqrt(max(0.0, 1.0 - r2))
        # Upper-left light direction (-0.42, -0.58, 0.70)
        ndotl = -0.42 * dx - 0.58 * dy + 0.70 * dz
        # Butter-cream belly crescent at bottom matching hookworm_raw.jpg!
        if dy > 0.62 and abs(dx) < 0.72:
            return C_CREAM if dy < 0.78 else C_CREAM_AP
        # Curved lavender gloss highlight arc at upper-left
        hd = ((dx + 0.34) / 0.30) ** 2 + ((dy + 0.38) / 0.18) ** 2
        if hd <= 0.88:
            return C_WORM_HI
        if ndotl > 0.66:
            return C_WORM_LT
        if ndotl > 0.32:
            return C_WORM_MID
        if ndotl > 0.12:
            return C_WORM_DK
        return C_WORM_DEEP

    paint_pixel_mask(seg, smask, shade_seg)

    # Frame 1: cute smoothly-rounded tapered tail tip pointing left, centered cleanly at (16, 16)!
    tail = Image.new("RGBA", (BW, BH), TRANS)
    tmask = [[False] * BW for _ in range(BH)]
    # Tip at x=4, rounded base hemisphere centered at (20.5, 15.5) with radius 7.4 -> smooth join with zero 1px bump!
    for y in range(BH):
        for x in range(BW):
            if 4 <= x <= 29:
                if x <= 20:
                    t = (x - 4.0) / 16.5
                    r_here = 1.9 + 5.5 * (t ** 0.72)
                    cy_here = 15.5 - 1.4 * ((1.0 - t) ** 1.8)
                    if abs(y - cy_here) <= r_here:
                        tmask[y][x] = True
                else:
                    if math.hypot(x - 20.5, y - 15.5) <= 7.4:
                        tmask[y][x] = True
    # Smooth any isolated 1px protruding pixels on tmask
    for y in range(1, BH - 1):
        for x in range(1, BW - 1):
            if tmask[y][x]:
                nbr = int(tmask[y - 1][x]) + int(tmask[y + 1][x]) + int(tmask[y][x - 1]) + int(tmask[y][x + 1])
                if nbr <= 1:
                    tmask[y][x] = False

    def shade_tail(x, y):
        t = max(0.0, min(1.0, (x - 4.0) / 16.5))
        cy_here = 15.5 - 1.4 * ((1.0 - t) ** 1.8) if x <= 20 else 15.5
        r_here = max(1.9, 1.9 + 5.7 * (t ** 0.72)) if x <= 20 else 7.6
        dy = (y - cy_here) / r_here
        dx = (x - 20.5) / 7.6 if x > 20 else 0.0
        if dy > 0.56 and 10 <= x <= 24:
            return C_CREAM if dy < 0.76 else C_CREAM_AP
        # Curved lavender upper highlight
        if 11 <= x <= 20 and -0.78 <= dy <= -0.36:
            return C_WORM_HI
        # Smooth spherical/cylindrical lighting along tail!
        dz = math.sqrt(max(0.0, 1.0 - min(1.0, dy * dy + max(0.0, dx) ** 2)))
        ndotl = -0.35 * max(0.0, dx) - 0.62 * dy + 0.68 * dz
        if ndotl > 0.68:
            return C_WORM_LT
        if ndotl > 0.34:
            return C_WORM_MID
        if ndotl > 0.14:
            return C_WORM_DK
        return C_WORM_DEEP

    paint_pixel_mask(tail, tmask, shade_tail)

    body_sheet = Image.new("RGBA", (BW * 2, BH), TRANS)
    body_sheet.paste(seg, (0, 0))
    body_sheet.paste(tail, (BW, 0))

    body_out = os.path.join(ASSETS_DIR, "hookworm-body.png")
    body_sheet.save(body_out)
    save_preview_4x(body_sheet, "hookworm-body", frame_w=BW, scale=4)
    verify_png(body_out, BW * 2, BH)


# ==============================================================================
# 10. COMPLEMENT.PNG (36x36, 4 frames -> 144x36)
#    Ring of 8 golden protein beads, turning smoothly in a seamless 4-frame loop!
# ==============================================================================
def build_complement():
    W, H = 36, 36
    cx, cy = 17.5, 17.5
    ring_r = 11.2
    bead_r = 4.65
    n_beads = 8

    sheet = Image.new("RGBA", (W * 4, H), TRANS)

    for fi in range(4):
        fr = Image.new("RGBA", (W, H), TRANS)
        base_ang = fi * (2.0 * math.pi / (n_beads * 4))
        beads = []
        for bi in range(n_beads):
            ang = base_ang + bi * (2.0 * math.pi / n_beads)
            bx = cx + ring_r * math.cos(ang)
            by = cy + ring_r * math.sin(ang)
            beads.append((bx, by, ang, bi))

        mask = [[False] * W for _ in range(H)]
        nearest_b = {}
        for y in range(H):
            for x in range(W):
                best_d = 999.0
                best_i = -1
                for bi, (bx, by, ang, _) in enumerate(beads):
                    d = math.hypot(x - bx, y - by)
                    if d < best_d:
                        best_d = d
                        best_i = bi
                if best_d <= bead_r:
                    mask[y][x] = True
                    nearest_b[(x, y)] = (best_i, best_d)

        def shade_bead(x, y):
            bi, d = nearest_b[(x, y)]
            bx, by, _, _ = beads[bi]
            dx = (x - bx) / bead_r
            dy = (y - by) / bead_r
            hd = math.hypot(dx + 0.34, dy + 0.36)
            if hd < 0.28:
                return C_WHITE
            if hd < 0.56:
                return C_GOLD_LT
            if dx + dy > 0.72:
                return C_GOLD_RUST if dx + dy > 1.02 else C_GOLD_MID
            if dy > 0.38 or dx > 0.48:
                return C_GOLD_MID
            return C_GOLD

        paint_pixel_mask(fr, mask, shade_bead)
        px = fr.load()

        for bi in range(n_beads):
            bx1, by1, _, _ = beads[bi]
            bx2, by2, _, _ = beads[(bi + 1) % n_beads]
            mx, my = int(round((bx1 + bx2) * 0.5)), int(round((by1 + by2) * 0.5))
            if 0 <= mx < W and 0 <= my < H and mask[my][mx] and px[mx, my][:3] != C_OUTLINE:
                px[mx, my] = rgba(C_GOLD_RUST)

        # Two crisp twinkling white 4-point glints alternating smoothly on opposite lower-right bead flanks
        for gi in ((fi + 1) % n_beads, (fi + 5) % n_beads):
            bx, by, _, _ = beads[gi]
            sx = int(round(bx + 1.3))
            sy = int(round(by + 1.1))
            if 1 <= sx < W - 1 and 1 <= sy < H - 1:
                px[sx, sy] = rgba(C_WHITE)
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if mask[sy + oy][sx + ox] and px[sx + ox, sy + oy][:3] != C_OUTLINE:
                        px[sx + ox, sy + oy] = rgba(C_WHITE if (fi % 2 == 0) else C_GOLD_LT)

        sheet.paste(fr, (fi * W, 0))

    out = os.path.join(ASSETS_DIR, "complement.png")
    sheet.save(out)
    save_preview_4x(sheet, "complement", frame_w=W, scale=4)
    verify_png(out, W * 4, H)


if __name__ == "__main__":
    build_valve_variant(weak=False)
    build_valve_variant(weak=True)
    build_muscle()
    build_strep()
    build_neutrophil()
    build_door()
    build_pump()
    build_hookworm()
    build_complement()
    print("ALL 10 Part A sprites built successfully!")
