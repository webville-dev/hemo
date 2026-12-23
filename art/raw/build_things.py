#!/usr/bin/env python3
"""Build all 9 Thing/Item/Hazard sprite sheets from Nano Banana raw designs + pixel-grid cleanup."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
from palette_util import (
    ASSETS_DIR,
    RAW_DIR,
    TRANS,
    rgba,
    nearest_color,
    flood_remove_bg,
    remove_orphans,
    ensure_outer_outline,
    save_preview_4x,
    assert_sprite_valid,
    C_OUTLINE,
    C_PLUM,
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
    C_BONE_TOP,
    C_BONE_LT,
    C_BONE_MID,
    C_BONE_AMB,
    C_BONE_RUST,
    C_BONE_DK,
    C_BONE_CAV,
    C_BONE_UND,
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
)


def sample_clean(im_rgba: Image.Image, target_w: int, target_h: int, allowed: list, outline_col=C_OUTLINE, alpha_thresh=115, boost_white=0.35):
    sw, sh = im_rgba.size
    spx = im_rgba.load()
    out = Image.new("RGBA", (target_w, target_h), TRANS)
    opx = out.load()
    cache = {}
    for ty in range(target_h):
        y0 = int(ty * sh / target_h)
        y1 = max(y0 + 1, int((ty + 1) * sh / target_h))
        for tx in range(target_w):
            x0 = int(tx * sw / target_w)
            x1 = max(x0 + 1, int((tx + 1) * sw / target_w))
            opaque = []
            total = (y1 - y0) * (x1 - x0)
            for sy in range(y0, min(sh, y1)):
                for sx in range(x0, min(sw, x1)):
                    r, g, b, a = spx[sx, sy]
                    if a >= 128:
                        opaque.append((r, g, b))
            if len(opaque) * 255 >= total * alpha_thresh:
                cnt = Counter()
                for c in opaque:
                    bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
                    qc = cache.get(bk)
                    if qc is None:
                        qc = nearest_color(c, allowed)
                        cache[bk] = qc
                    cnt[qc] += 1
                best = cnt.most_common(1)[0][0]
                if outline_col in cnt and cnt[outline_col] >= len(opaque) * 0.30:
                    best = outline_col
                elif C_WHITE in cnt and cnt[C_WHITE] >= len(opaque) * boost_white:
                    best = C_WHITE
                opx[tx, ty] = rgba(best)
    return out


# ==============================================================================
# 1. COIN (16x16, 6 frames -> 96x16): one full spin of an iron/gold coin
# ==============================================================================
def build_coin():
    sheet = Image.new("RGBA", (16 * 6, 16), TRANS)
    # 6 rotation frames: (rx, edge_side: -1 left, 0 none, +1 right, show_shine)
    specs = [
        (6.4,  0, True),   # 0: full front face
        (5.0, +1, True),   # 1: 3/4 turn right
        (3.1, +1, True),   # 2: narrow turning
        (1.6,  0, False),  # 3: edge-on glint
        (3.1, -1, False),  # 4: narrow turning back
        (5.0, -1, True),   # 5: 3/4 turn back
    ]
    cx, cy = 7.5, 7.5
    ry = 6.4

    for fi, (rx, edge_side, show_shine) in enumerate(specs):
        fr = Image.new("RGBA", (16, 16), TRANS)
        px = fr.load()
        mask = [[False] * 16 for _ in range(16)]
        for y in range(16):
            for x in range(16):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    mask[y][x] = True

        for y in range(16):
            for x in range(16):
                if not mask[y][x]:
                    continue
                is_edge = any(
                    not (0 <= x + dx < 16 and 0 <= y + dy < 16 and mask[y + dy][x + dx])
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    px[x, y] = rgba(C_OUTLINE)
                else:
                    # Side rim thickness on turning frames
                    if edge_side == +1 and x >= int(cx + rx - 2.2):
                        col = C_GOLD_DK if y >= 9 else C_GOLD_MID
                    elif edge_side == -1 and x <= int(cx - rx + 2.2):
                        col = C_GOLD_DK if y >= 9 else C_GOLD_MID
                    else:
                        # Inner bevel shading + diagonal gleam matching chosen-direction.png
                        nd = ((x - cx) / max(1.0, rx - 1.5)) ** 2 + ((y - cy) / (ry - 1.5)) ** 2
                        if y <= 3 and x <= cx + 1:
                            col = C_GOLD_LT
                        elif y >= 11 or (x >= cx + rx * 0.45 and y >= 8):
                            col = C_GOLD_DK if nd > 0.72 else C_GOLD_MID
                        elif nd > 0.72 and x > cx:
                            col = C_GOLD_MID
                        else:
                            col = C_GOLD
                        # Crisp diagonal sunlit gleam stripe (like coins in chosen-direction.png!)
                        if show_shine:
                            s = (x - cx) * (6.0 / rx) + (y - cy)
                            if -1.3 <= s <= 0.3 and 3 <= y <= 11:
                                col = C_WHITE if y <= 7 else C_GOLD_LT
                            elif -2.5 <= s < -1.3 and 3 <= y <= 9:
                                col = C_GOLD_LT
                    px[x, y] = rgba(col)

        # Frame 3: crisp full-height 4px-wide edge-on gleaming gold rim!
        if fi == 3:
            fr = Image.new("RGBA", (16, 16), TRANS)
            epx = fr.load()
            for y in range(1, 15):
                if y in (1, 14):
                    epx[7, y] = rgba(C_OUTLINE)
                    epx[8, y] = rgba(C_OUTLINE)
                else:
                    epx[6, y] = rgba(C_OUTLINE)
                    epx[9, y] = rgba(C_OUTLINE)
                    if y in (2, 3):
                        epx[7, y] = rgba(C_GOLD_LT); epx[8, y] = rgba(C_GOLD)
                    elif 4 <= y <= 7:
                        epx[7, y] = rgba(C_WHITE); epx[8, y] = rgba(C_GOLD_LT)
                    elif 8 <= y <= 10:
                        epx[7, y] = rgba(C_GOLD); epx[8, y] = rgba(C_GOLD_MID)
                    else:
                        epx[7, y] = rgba(C_GOLD_MID); epx[8, y] = rgba(C_GOLD_DK)

        sheet.paste(fr, (fi * 16, 0))

    out = os.path.join(ASSETS_DIR, "coin.png")
    sheet.save(out)
    save_preview_4x(sheet, "coin", frame_w=16, scale=6)
    assert_sprite_valid(out, 96, 16)


# ==============================================================================
# 2. HOOP (36x84, 4 frames -> 144x84):
#    gold far half, gold near half, blue far half, blue near half
#    Drawing far then near at the same position yields one complete seamless hoop.
# ==============================================================================
def build_hoop():
    w, h = 36, 84
    cx, cy = 17.5, 41.5
    # Slight perspective tilt (top leaning right, bottom leaning left, just like gold hoop in chosen-direction.png!)
    tilt = +0.11  # ux = (x - cx) + tilt*(y - cy) -> at top (y<cy), ux=0 when x > cx (leaning top-right!)
    rx_out, ry_out = 13.8, 39.2
    rx_in, ry_in = 7.7, 32.0

    def make_hoop_pair(ramp):
        # ramp = (spec, light, mid, dark, deep)
        c_spec, c_lt, c_mid, c_dk, c_deep = ramp
        full = Image.new("RGBA", (w, h), TRANS)
        px = full.load()

        ring = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                ux = (x - cx) + tilt * (y - cy)
                uy = (y - cy)
                d_out = (ux / rx_out) ** 2 + (uy / ry_out) ** 2
                d_in = (ux / rx_in) ** 2 + (uy / ry_in) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    ring[y][x] = True

        for y in range(h):
            for x in range(w):
                if not ring[y][x]:
                    continue
                is_edge = any(
                    not (0 <= x + dx < w and 0 <= y + dy < h and ring[y + dy][x + dx])
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    px[x, y] = rgba(C_OUTLINE)
                else:
                    ux = (x - cx) + tilt * (y - cy)
                    uy = (y - cy)
                    # Normalized radial position across tube cross-section (0 = inner hole edge, 1 = outer edge)
                    r_out = math.sqrt((ux / rx_out) ** 2 + (uy / ry_out) ** 2)
                    r_in = math.sqrt((ux / rx_in) ** 2 + (uy / ry_in) ** 2)
                    # Blend parameter t in [0, 1] from inner rim to outer rim
                    t = (r_in - 1.0) / max(0.001, (r_in - r_out) + (1.0 - r_out))
                    # Tube center ridge (glossy round 3D cylinder shading!)
                    # Sun from upper-left: highlight slightly shifted toward upper-left of tube
                    tube_pos = (r_out - 0.72) / 0.28  # roughly 0 at inner, 1 at outer
                    # Smooth glossy shading around the ring angle
                    ang = math.atan2(uy / ry_out, ux / rx_out)  # -pi..pi
                    light = -0.6 * math.cos(ang) - 0.8 * math.sin(ang)  # bright at top-left (-3pi/4)
                    # Radial cylindrical core highlight near middle of tube thickness
                    dist_from_ridge = abs(tube_pos - 0.48)
                    val = light * 0.45 + (1.0 - dist_from_ridge * 2.2)

                    if val > 0.82 and (uy < 10 or (ux > 0 and uy < 20)):
                        col = c_spec if val > 1.05 and uy < -5 else c_lt
                    elif val > 0.36:
                        col = c_mid
                    elif val > -0.05:
                        col = c_dk
                    else:
                        col = c_deep
                    px[x, y] = rgba(col)

        # Crisp specular glint spots along upper-left & mid-right outer ridge
        for y in range(6, h - 6):
            for x in range(2, w - 2):
                if px[x, y][3] == 255 and px[x, y][:3] == c_lt:
                    ux = (x - cx) + tilt * (y - cy)
                    uy = y - cy
                    if (-24 <= uy <= -12 and ux < -6) or (4 <= uy <= 14 and ux > 8):
                        if px[x - 1, y][:3] not in (C_OUTLINE,) and px[x + 1, y][:3] not in (C_OUTLINE,):
                            px[x, y] = rgba(c_spec)

        # Split cleanly along the tilted vertical axis: ux < 0 -> FAR (left), ux >= 0 -> NEAR (right)!
        far = Image.new("RGBA", (w, h), TRANS)
        near = Image.new("RGBA", (w, h), TRANS)
        fpx, npx = far.load(), near.load()
        for y in range(h):
            for x in range(w):
                if px[x, y][3] == 0:
                    continue
                ux = (x - cx) + tilt * (y - cy)
                if ux < 0:
                    fpx[x, y] = px[x, y]
                else:
                    npx[x, y] = px[x, y]

        # Sanity verification: compositing far then near equals full pixel-for-pixel!
        check = Image.alpha_composite(far, near)
        assert list(check.get_flattened_data()) == list(full.get_flattened_data()), "Hoop split mismatch!"
        return far, near

    gold_far, gold_near = make_hoop_pair((C_WHITE, C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK))
    blue_far, blue_near = make_hoop_pair((C_WHITE, C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK))

    sheet = Image.new("RGBA", (w * 4, h), TRANS)
    for i, fr in enumerate([gold_far, gold_near, blue_far, blue_near]):
        sheet.paste(fr, (i * w, 0))

    out = os.path.join(ASSETS_DIR, "hoop.png")
    sheet.save(out)
    save_preview_4x(sheet, "hoop", frame_w=w, scale=3)
    # Also save a composite check showing far+near overlaid side by side!
    comp = Image.new("RGBA", (w * 2, h), TRANS)
    comp.paste(Image.alpha_composite(gold_far, gold_near), (0, 0))
    comp.paste(Image.alpha_composite(blue_far, blue_near), (w, 0))
    save_preview_4x(comp, "hoop_combined", frame_w=w, scale=3)
    assert_sprite_valid(out, 144, 84)


# ==============================================================================
# 3. BAG (28x34, 1 frame -> 28x34): blood bag power-up
# ==============================================================================
def build_bag():
    raw = Image.open(os.path.join(RAW_DIR, "bag_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="green", erode_halo=1, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)  # ~540x640 (ratio 0.844 vs 26/32 = 0.8125!)

    allowed = [C_OUTLINE, C_PLUM, C_SILVER, C_GLASS, C_WHITE, C_CREAM, C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_BLUSH]
    spr = sample_clean(cut, 26, 32, allowed, alpha_thresh=115, boost_white=0.30)
    spr = remove_orphans(spr)

    frame = Image.new("RGBA", (28, 34), TRANS)
    frame.paste(spr, (1, 1), spr)

    # Polish crisp symmetrical white medical plus cross (+) right in the center of the red blood (x=11..16, y=15..22)!
    # Scan actual red box to ensure cross is centered & ultra crisp
    px = frame.load()
    # First check bounding box of red region inside bag
    red_set = {C_RED_LT, C_RED, C_RED_MID, C_RED_DK}
    # Clean any stray dark pixels in top hanger hole & verify crisp 2px-thick symmetrical '+' cross
    # Looking at bag_raw.jpg: pouch is x=2..25, y=7..27; red fill is y=13..25; center x=13..14, y=18..19
    # Let's make sure the white '+' cross is crisp and symmetrical (6x6 with 2px arms centered at x=13..14, y=18..19)
    # Clear ALL stray raw cross pixels inside x=10..17, y=13..23 to C_RED before drawing crisp symmetrical '+' cross
    for yy in range(13, 24):
        for xx in range(10, 18):
            if px[xx, yy][3] > 0 and px[xx, yy][:3] in (C_WHITE, C_GLASS, C_BLUSH):
                px[xx, yy] = rgba(C_RED)
    # Draw razor-sharp 2px-thick white '+' cross centered at x=13..14, y=18..19
    for yy in range(16, 22):
        px[13, yy] = rgba(C_WHITE)
        px[14, yy] = rgba(C_WHITE)
    for xx in range(11, 17):
        px[xx, 18] = rgba(C_WHITE)
        px[xx, 19] = rgba(C_WHITE)

    # Ensure crisp outer outline and remove stray exterior corner specks
    frame = ensure_outer_outline(frame, C_OUTLINE)
    for sx, sy in [(25, 8), (11, 27), (16, 27)]:
        if 0 <= sx < 28 and 0 <= sy < 34:
            frame.putpixel((sx, sy), TRANS)

    out = os.path.join(ASSETS_DIR, "bag.png")
    frame.save(out)
    save_preview_4x(frame, "bag", scale=5)
    assert_sprite_valid(out, 28, 34)


# ==============================================================================
# 4. SPRING (64x40, 3 frames -> 192x40):
#    platelet pad at rest, pressed down, sprung up
# ==============================================================================
def build_spring():
    raw = Image.open(os.path.join(RAW_DIR, "spring_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="green", erode_halo=1, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)  # 774x356

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM,
        C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
        C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_BLUSH,
    ]
    # Extract the rest pad cleanly at 60x28 (exact proportion 774:356 -> 60:27.6)
    rest_full = sample_clean(cut, 60, 28, allowed, alpha_thresh=110)
    rest_full = remove_orphans(rest_full)

    # Split rest_full into:
    # - Top platelet cushion (rows 0..17 of rest_full, wiping out the spring coils below rows 15..16)
    # In spring_raw.jpg, the cushion is top 58% of height (~16 rows of 28), springs + feet are bottom 42% (~12 rows)!
    pad_crop_raw = cut.crop((0, 0, cut.width, int(cut.height * 0.59)))
    pad_rest = sample_clean(pad_crop_raw, 60, 17, allowed, alpha_thresh=110)
    pad_rest = remove_orphans(pad_rest)
    # Trim any tiny coil stubs dangling at the very bottom left/right under the outer platelets (rows 15..16, x=8..18 and x=42..52)
    ppx = pad_rest.load()
    # Keep the smooth scalloped bottom contour cleanly
    pad_rest = ensure_outer_outline(pad_rest, C_OUTLINE)

    # Also build squashed cushion (62x13, flatter & slightly wider) and stretched/sprung cushion (58x18, perked up!)
    pad_pressed = sample_clean(pad_crop_raw, 62, 13, allowed, alpha_thresh=110)
    pad_pressed = remove_orphans(pad_pressed)
    pad_pressed = ensure_outer_outline(pad_pressed, C_OUTLINE)

    pad_sprung = sample_clean(pad_crop_raw, 58, 17, allowed, alpha_thresh=110)
    pad_sprung = remove_orphans(pad_sprung)
    pad_sprung = ensure_outer_outline(pad_sprung)

    def draw_coil_and_foot(canvas: Image.Image, cx: int, y_top: int, y_bottom: int, coils: int = 3):
        """Draw a crisp 16-bit coiled spring with clean transparent gaps between coils, resting on a flat red foot."""
        d = ImageDraw.Draw(canvas)
        # Draw onto temporary coil layer so we outline cleanly without filling gaps!
        coil_im = Image.new("RGBA", (64, 40), TRANS)
        cpx = coil_im.load()

        coil_h = max(4, (y_bottom - 3) - y_top)
        hw = 5  # half-width of coil

        # Back struts (darker bronze, 1px wire) going left-to-right slightly downward
        for i in range(coils):
            ya = y_top + int(round((i + 0.15) * coil_h / coils))
            yb = y_top + int(round((i + 0.55) * coil_h / coils))
            for s in range(10):
                t = s / 9.0
                sx = int(round((cx - hw + 1) + t * (2 * hw - 2)))
                sy = int(round(ya + t * (yb - ya)))
                if 0 <= sx < 64 and 0 <= sy < 40:
                    cpx[sx, sy] = rgba(C_GOLD_DK if s > 4 else C_BONE_RUST)

        # Front gleaming coil arcs (2px-thick bright gold-cream wire) going right-to-left downward
        for i in range(coils):
            ya = y_top + int(round((i + 0.42) * coil_h / coils))
            yb = y_top + int(round((i + 0.90) * coil_h / coils))
            for s in range(12):
                t = s / 11.0
                sx = int(round((cx + hw) - t * (2 * hw)))
                sy = int(round(ya + t * (yb - ya)))
                col_top = C_CREAM if 3 <= s <= 8 else C_GOLD_LT
                col_bot = C_GOLD if 2 <= s <= 7 else C_GOLD_MID
                if 0 <= sx < 64 and 0 <= sy < 40:
                    cpx[sx, sy] = rgba(col_top)
                if 0 <= sx < 64 and 0 <= sy + 1 < 40:
                    cpx[sx, sy + 1] = rgba(col_bot)

        # Crisp 1px dark plum outline ONLY around actual coil wire pixels (preserves transparent gaps!)
        coil_im = ensure_outer_outline(coil_im, C_OUTLINE)
        canvas.paste(coil_im, (0, 0), coil_im)

        # Flat red foot resting flush on y_bottom (rows y_bottom-3 .. y_bottom, width 13px centered at cx)
        fx0, fx1 = cx - 6, cx + 6
        d.rectangle([fx0 + 1, y_bottom - 3, fx1 - 1, y_bottom], fill=rgba(C_OUTLINE))
        d.rectangle([fx0, y_bottom - 2, fx1, y_bottom - 1], fill=rgba(C_OUTLINE))
        d.rectangle([fx0 + 1, y_bottom - 2, fx1 - 1, y_bottom - 1], fill=rgba(C_RED_MID))
        d.rectangle([fx0 + 2, y_bottom - 2, fx1 - 2, y_bottom - 2], fill=rgba(C_RED))
        canvas.putpixel((fx0 + 2, y_bottom - 2), rgba(C_RED_LT))
        canvas.putpixel((fx0 + 3, y_bottom - 2), rgba(C_RED_LT))

    # Build 3 frames (64x40 each, feet anchored at exact same x=17 and x=46 on y=39!)
    frames = []

    # Frame 0: at rest (pad at y=12..28, springs y=25..39)
    f0 = Image.new("RGBA", (64, 40), TRANS)
    draw_coil_and_foot(f0, 17, 25, 39, coils=3)
    draw_coil_and_foot(f0, 46, 25, 39, coils=3)
    f0.paste(pad_rest, (2, 12), pad_rest)
    frames.append(f0)

    # Frame 1: pressed down (pad squashed at y=22..34, coils compressed tightly y=31..39)
    f1 = Image.new("RGBA", (64, 40), TRANS)
    draw_coil_and_foot(f1, 17, 31, 39, coils=2)
    draw_coil_and_foot(f1, 46, 31, 39, coils=2)
    f1.paste(pad_pressed, (1, 21), pad_pressed)
    frames.append(f1)

    # Frame 2: sprung up (pad bounced high at y=1..17, coils extended tall y=14..39)
    f2 = Image.new("RGBA", (64, 40), TRANS)
    draw_coil_and_foot(f2, 17, 14, 39, coils=4)
    draw_coil_and_foot(f2, 46, 14, 39, coils=4)
    f2.paste(pad_sprung, (3, 1), pad_sprung)
    frames.append(f2)

    sheet = Image.new("RGBA", (64 * 3, 40), TRANS)
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * 64, 0))

    out = os.path.join(ASSETS_DIR, "spring.png")
    sheet.save(out)
    save_preview_4x(sheet, "spring", frame_w=64, scale=3)
    assert_sprite_valid(out, 192, 40)


# ==============================================================================
# 5. BUMPER (32x32, 1 frame -> 32x32):
#    striped triangle filling the lower-left half of the tile, right angle at bottom left
# ==============================================================================
def build_bumper():
    im = Image.new("RGBA", (32, 32), TRANS)
    px = im.load()

    # Exact lower-left half triangle: x <= y (vertices (0,0), (0,31), (31,31))
    # Stripes run perpendicular to hypotenuse (bottom-left to top-right -> constant x + y!)
    # Matches ref_bumper.png in chosen-direction.png!
    for y in range(32):
        for x in range(32):
            if x > y:
                continue
            # Crisp 1px dark plum outline on all 3 edges (plus subtle rounded corner pixel at (0,0) and (31,31))
            if x == 0 or y == 31 or x == y:
                px[x, y] = rgba(C_OUTLINE)
                continue
            # Diagonal stripes based on (x + y)
            s = x + y
            band = (s // 5) % 2  # 0 = red, 1 = gold (5px crisp diagonal stripes!)
            pos_in_band = s % 5
            # Highlight rim right under the diagonal bounce face (y - x <= 3)!
            near_hyp = (y - x) <= 3
            near_base = (y >= 29) or (x <= 2)

            if band == 0:  # Red stripe
                if near_hyp and (y - x) == 1:
                    col = C_BLUSH if pos_in_band in (1, 2) else C_RED_LT
                elif near_hyp:
                    col = C_RED_LT if pos_in_band <= 2 else C_RED
                elif near_base:
                    col = C_RED_DK
                else:
                    col = C_RED if pos_in_band <= 2 else C_RED_MID
            else:  # Gold stripe
                if near_hyp and (y - x) == 1:
                    col = C_WHITE if pos_in_band in (1, 2) else C_GOLD_LT
                elif near_hyp:
                    col = C_GOLD_LT
                elif near_base:
                    col = C_GOLD_MID
                else:
                    col = C_GOLD_LT if pos_in_band == 0 else (C_GOLD if pos_in_band <= 3 else C_GOLD_MID)
            px[x, y] = rgba(col)

    # Extra crisp specular dots along the bouncy hypotenuse face (just like ref_bumper.png!)
    for i in (5, 11, 17, 23):
        px[i, i + 1] = rgba(C_WHITE)

    out = os.path.join(ASSETS_DIR, "bumper.png")
    im.save(out)
    save_preview_4x(im, "bumper", scale=6)
    assert_sprite_valid(out, 32, 32)


# ==============================================================================
# 6. NEEDLE (24x48, 1 frame -> 24x48): upright needle hazard
# ==============================================================================
def build_needle():
    raw_path = os.path.join(RAW_DIR, "needle_raw.jpg")
    if not os.path.exists(raw_path):
        print("Skipping needle.png for now (needle_raw.jpg not yet ready)")
        return
    # Faithful to needle_raw.jpg & chosen-direction.png: crisp 1px-outline gleaming silver syringe needle on a sky-cyan hub base!
    # Built on exact pixel symmetry inside 24x48 resting flush on y=47!
    frame = Image.new("RGBA", (24, 48), TRANS)
    px = frame.load()
    d = ImageDraw.Draw(frame)

    # Cyan plastic hub base (rows y=40..47, x=5..18, centered at 11.5)
    d.rectangle([6, 40, 17, 47], fill=rgba(C_OUTLINE))
    d.rectangle([5, 41, 18, 46], fill=rgba(C_OUTLINE))
    d.rectangle([6, 41, 17, 46], fill=rgba(C_CYAN_MID))
    d.rectangle([6, 41, 13, 45], fill=rgba(C_CYAN))
    d.rectangle([6, 41, 10, 44], fill=rgba(C_CYAN_LT))
    # Bright white specular corner on left of hub (matches needle_raw.jpg & ref_needle.png!)
    for wx, wy in [(7, 41), (8, 41), (9, 41), (7, 42), (8, 42), (7, 43), (7, 44)]:
        px[wx, wy] = rgba(C_WHITE)
    # Dark cobalt bottom-right rim on hub
    d.rectangle([15, 42, 17, 46], fill=rgba(C_CYAN_DK))
    d.rectangle([7, 46, 17, 46], fill=rgba(C_CYAN_DK))
    px[6, 46] = rgba(C_CYAN_MID)

    # Tapered metallic needle shaft sections (center x=11..12, tapering up to razor sharp point at y=2!)
    # Lower collar (y=34..40, inner x=10..13, outline x=9 and x=14)
    for y in range(34, 40):
        px[9, y] = rgba(C_OUTLINE)
        px[10, y] = rgba(C_WHITE if y <= 38 else C_GLASS)
        px[11, y] = rgba(C_GLASS)
        px[12, y] = rgba(C_SILVER)
        px[13, y] = rgba(C_SILVER if y <= 37 else C_PLUMGRAY)
        px[14, y] = rgba(C_OUTLINE)
    px[9, 33] = rgba(C_OUTLINE); px[14, 33] = rgba(C_OUTLINE)
    px[10, 40] = rgba(C_CYAN_DK); px[11, 40] = rgba(C_CYAN_DK); px[12, 40] = rgba(C_CYAN_DK); px[13, 40] = rgba(C_CYAN_DK)

    # Mid main needle barrel (y=19..33, inner x=10..13 -> 4px inner tapering to 3px)
    for y in range(19, 34):
        px[10, y] = rgba(C_OUTLINE)
        px[11, y] = rgba(C_WHITE if y % 7 != 4 else C_CYAN_LT)
        px[12, y] = rgba(C_GLASS if y < 25 else C_SILVER)
        px[13, y] = rgba(C_OUTLINE)

    # Upper needle taper (y=9..18, inner x=11..12)
    for y in range(9, 19):
        px[10, y] = rgba(C_OUTLINE)
        px[11, y] = rgba(C_WHITE)
        px[12, y] = rgba(C_SILVER)
        px[13, y] = rgba(C_OUTLINE)

    # Sharp upper tip (y=3..8, inner 1px gleaming white/glass at x=11, outlined x=10 & x=12, razor point at y=1!)
    for y in range(4, 9):
        px[10, y] = rgba(C_OUTLINE)
        px[11, y] = rgba(C_WHITE if y >= 5 else C_GLASS)
        px[12, y] = rgba(C_OUTLINE)
    px[10, 3] = rgba(C_OUTLINE)
    px[11, 3] = rgba(C_WHITE)
    px[12, 3] = rgba(C_OUTLINE)
    px[11, 2] = rgba(C_OUTLINE)
    # Crisp sunlit pinpoint metallic glint right at the needle tip (matches ref_needle.png!)
    px[11, 1] = rgba(C_WHITE)

    out = os.path.join(ASSETS_DIR, "needle.png")
    frame.save(out)
    save_preview_4x(frame, "needle", scale=4)
    assert_sprite_valid(out, 24, 48)


# ==============================================================================
# 7. CHECKPOINT (32x64, 2 frames -> 64x64):
#    drip stand with an empty bag, with a full red bag
# ==============================================================================
def build_checkpoint():
    raw = Image.open(os.path.join(RAW_DIR, "checkpoint_raw.jpg"))
    cut = flood_remove_bg(raw, tol=78, key_mode="green", erode_halo=1, remove_interior_key=True)
    bb = cut.getbbox()
    cut = cut.crop(bb)  # 420x1060 -> ratio 0.396 -> 25x62 inside 32x64!

    allowed = [
        C_OUTLINE, C_PLUM, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE, C_CREAM,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP, C_BLUSH,
    ]
    # Scale to 25x62 centered horizontally at x=3, bottom strictly flush on y=63 (rows 2..63)!
    full_spr = sample_clean(cut, 26, 62, allowed, alpha_thresh=105, boost_white=0.30)
    full_spr = remove_orphans(full_spr)

    f_full = Image.new("RGBA", (32, 64), TRANS)
    f_full.paste(full_spr, (3, 2), full_spr)

    # Polish metal pole & wheeled base to clean neutral silver (no warm pinkish/cream artifacts on base/pole!)
    px_f = f_full.load()
    metal_remap = {
        C_BLUSH: C_GLASS,
        C_CREAM: C_GLASS,
        C_RED_LT: C_SILVER,
    }
    for y in range(64):
        for x in range(32):
            # Everything outside the hanging bag & dangling blood tube (bag is x>=16, y=7..25; tube is x>=14, y=24..36)
            in_bag_or_tube = (x >= 16 and 7 <= y <= 25) or (x >= 13 and 24 <= y <= 36)
            if not in_bag_or_tube and px_f[x, y][3] > 0 and px_f[x, y][:3] in metal_remap:
                px_f[x, y] = rgba(metal_remap[px_f[x, y][:3]])

    # Clean & draw ONE centered crisp 3x3 white '+' cross in the middle of the red pouch (x=18..26, y=13..22)
    for y in range(13, 23):
        for x in range(18, 27):
            if px_f[x, y][3] > 0 and px_f[x, y][:3] in (C_WHITE, C_GLASS, C_BLUSH):
                px_f[x, y] = rgba(C_RED)
    mcx, mcy = 22, 17
    for dxy in (-1, 0, 1):
        px_f[mcx + dxy, mcy] = rgba(C_WHITE)
        px_f[mcx, mcy + dxy] = rgba(C_WHITE)

    f_full = ensure_outer_outline(f_full, C_OUTLINE)
    bb_f = f_full.getbbox()
    shift = (64 - bb_f[3]) if (bb_f and bb_f[3] < 64) else 0
    if shift > 0:
        shifted = Image.new("RGBA", (32, 64), TRANS)
        shifted.paste(f_full, (0, shift))
        f_full = shifted

    # Build Frame 0 (EMPTY BAG) from exact pixel-locked f_full!
    f_empty = f_full.copy()
    epx = f_empty.load()
    remap_empty = {
        C_RED_LT:   C_GLASS,
        C_BLUSH:    C_GLASS,
        C_RED:      C_GLASS,
        C_RED_MID:  C_SILVER,
        C_RED_DK:   C_SILVER,
        C_RED_DEEP: C_PLUMGRAY,
    }
    for y in range(64):
        for x in range(32):
            p = epx[x, y]
            if p[3] > 0 and p[:3] in remap_empty:
                epx[x, y] = rgba(remap_empty[p[:3]])
    # Dim the '+' cross inside the empty bag cleanly so full vs empty reads instantly!
    mcy_s = mcy + shift
    for dxy in (-1, 0, 1):
        epx[mcx + dxy, mcy_s] = rgba(C_PLUMGRAY)
        epx[mcx, mcy_s + dxy] = rgba(C_PLUMGRAY)

    # Order: 0 = empty bag, 1 = full red bag
    sheet = Image.new("RGBA", (32 * 2, 64), TRANS)
    sheet.paste(f_empty, (0, 0))
    sheet.paste(f_full, (32, 0))

    out = os.path.join(ASSETS_DIR, "checkpoint.png")
    sheet.save(out)
    save_preview_4x(sheet, "checkpoint", frame_w=32, scale=4)
    assert_sprite_valid(out, 64, 64)


# ==============================================================================
# 8. EXIT (64x96, 2 frames -> 128x96): heart valve doorway closed, open
# ==============================================================================
def build_exit():
    raw_c = Image.open(os.path.join(RAW_DIR, "exit_raw.jpg"))
    raw_o = Image.open(os.path.join(RAW_DIR, "exit_open_raw.jpg"))

    cut_c = flood_remove_bg(raw_c, tol=78, key_mode="green", erode_halo=1, remove_interior_key=False)
    cut_o = flood_remove_bg(raw_o, tol=78, key_mode="green", erode_halo=1, remove_interior_key=False)

    # Use the EXACT same bounding box crop for both so closed & open never shift by even 1px!
    bbc = cut_c.getbbox()
    bbo = cut_o.getbbox()
    bb = (min(bbc[0], bbo[0]), min(bbc[1], bbo[1]), max(bbc[2], bbo[2]), max(bbc[3], bbo[3]))
    cut_c = cut_c.crop(bb)
    cut_o = cut_o.crop(bb)

    allowed = [
        C_OUTLINE, C_PLUM, C_WHITE, C_CREAM, C_CREAM_AP,
        C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST, C_BONE_DK, C_BONE_CAV,
        C_GOLD_LT, C_GOLD, C_GOLD_MID,
        C_BLUSH, C_ROSE, C_CORAL, C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
    ]
    # 698x865 -> fits cleanly into 62x78..82 inside 64x96! Let's scale to 62x80 (or slightly taller 62x84 to fill 64x96 heroically!)
    nw, nh = 62, 84
    spr_c = sample_clean(cut_c, nw, nh, allowed, alpha_thresh=110)
    spr_o = sample_clean(cut_o, nw, nh, allowed, alpha_thresh=110)
    spr_c = remove_orphans(spr_c)
    spr_o = remove_orphans(spr_o)

    f_closed = Image.new("RGBA", (64, 96), TRANS)
    f_open = Image.new("RGBA", (64, 96), TRANS)
    ox = (64 - nw) // 2
    oy = 96 - nh  # sits flush on bottom edge y=95!
    f_closed.paste(spr_c, (ox, oy), spr_c)
    f_open.paste(spr_o, (ox, oy), spr_o)

    # Lock the exact bone archway frame from closed onto open (for pixels outside the inner doorway)
    # so there is ZERO shimmer when the valve opens!
    # Inner doorway spans roughly x=17..46, y=31..94
    cpx = f_closed.load()
    opx = f_open.load()
    for y in range(96):
        for x in range(64):
            # Inside inner arch doorway?
            in_door = (17 <= x <= 46 and 32 <= y <= 94)
            if in_door:
                # Top arch curve inside doorway
                if y < 44:
                    dx = (x - 31.5) / 14.5
                    dy = (y - 44.0) / 13.0
                    if dx * dx + dy * dy > 1.0:
                        in_door = False
            if not in_door:
                opx[x, y] = cpx[x, y]

    f_closed = ensure_outer_outline(f_closed, C_OUTLINE)
    f_open = ensure_outer_outline(f_open, C_OUTLINE)

    # Clean tiny stray 1px exterior outline nubs along right margin x=62..63 above base foot (y<86)
    for fr in (f_closed, f_open):
        for yy in range(40, 86):
            if fr.getpixel((61, yy))[3] == 0:
                fr.putpixel((62, yy), TRANS)
                fr.putpixel((63, yy), TRANS)
            elif fr.getpixel((60, yy))[3] == 0:
                fr.putpixel((61, yy), TRANS)
                fr.putpixel((62, yy), TRANS)
                fr.putpixel((63, yy), TRANS)

    # Ensure flush bottom row y=95
    sheet = Image.new("RGBA", (64 * 2, 96), TRANS)
    sheet.paste(f_closed, (0, 0))
    sheet.paste(f_open, (64, 0))

    out = os.path.join(ASSETS_DIR, "exit.png")
    sheet.save(out)
    save_preview_4x(sheet, "exit", frame_w=64, scale=3)
    assert_sprite_valid(out, 128, 96)


# ==============================================================================
# 9. ICONS (16x16, 5 frames -> 80x16): life, lost life, hoop, coin, sickle cell
# ==============================================================================
def build_icons():
    sheet = Image.new("RGBA", (16 * 5, 16), TRANS)

    def draw_art(fi: int, rows: list[str], cmap: dict):
        assert len(rows) == 16
        for y, line in enumerate(rows):
            assert len(line) == 16, f"icon {fi} row {y} len {len(line)}"
            for x, ch in enumerate(line):
                if ch in cmap:
                    sheet.putpixel((fi * 16 + x, y), rgba(cmap[ch]))

    # 0: life (glossy red blood droplet matching top-left HUD of chosen-direction.png)
    drop_art = [
        ".......OO.......",
        "......OrRO......",
        ".....OrrRRO.....",
        ".....OrRRRO.....",
        "....OwrRRRRO....",
        "....OwwRRRRO....",
        "...OwwRRRRRRO...",
        "...OwrRRRRRDO...",
        "...OrRRRRRRDO...",
        "...OrRRRRRDDO...",
        "...OrRRRRRDDO...",
        "....ORRRRDDO....",
        "....ORRRDDDO....",
        ".....ODDDDO.....",
        "......OOOO......",
        "................",
    ]
    draw_art(0, drop_art, {
        "O": C_OUTLINE, "w": C_WHITE, "r": C_RED_LT, "R": C_RED, "D": C_RED_DK,
    })

    # 1: lost life (same droplet silhouette, muted dim hollow plum-gray!)
    draw_art(1, drop_art, {
        "O": C_OUTLINE, "w": C_SILVER, "r": C_PLUMGRAY, "R": C_PLUM, "D": C_OUTLINE,
    })

    # 2: hoop (mini tilted golden hoop with CRISP TRANSPARENT CENTER HOLE matching HUD next to 3/5!)
    hoop_art = [
        "........OOOO....",
        "......OOwLLGO...",
        ".....OwLLGGMGO..",
        "....OwLGOOOGDO..",
        "....OLGO..OGDO..",
        "...OwGO...OGMDO.",
        "...OLGO...OGMDO.",
        "...OGGO..OOGMDO.",
        "..OLGO...OGGDDO.",
        "..OGMO..OGGDDO..",
        "..OGMO..OGDDO...",
        "..OGMOOOGDDO....",
        "..OGMDDGGDO.....",
        "...OODDDDO......",
        ".....OOOO.......",
        "................",
    ]
    draw_art(2, hoop_art, {
        "O": C_OUTLINE, "w": C_WHITE, "L": C_GOLD_LT, "G": C_GOLD, "M": C_GOLD_MID, "D": C_GOLD_DK,
    })

    # 3: coin (crisp 14x14 shiny gold iron coin matching HUD next to x38!)
    coin_art = [
        "................",
        ".....OOOOOO.....",
        "...OOLLLLGGOO...",
        "..OLLLwLLGGGMO..",
        "..OLwwLGGGGMMO..",
        ".OLLwLGGGGGGMMO.",
        ".OLwLGGGGGGGMMO.",
        ".OwLGGGGGGGGMMO.",
        ".OLGGGGGGGGGMDO.",
        ".OGGGGGGGGGMDDO.",
        ".OGGGGGGGGMMDDO.",
        "..OGGGGGGMMDDO..",
        "..OMGGGGMMDDO...",
        "...OOMMMDDDO....",
        ".....OOOOOO.....",
        "................",
    ]
    draw_art(3, coin_art, {
        "O": C_OUTLINE, "w": C_WHITE, "L": C_GOLD_LT, "G": C_GOLD, "M": C_GOLD_MID, "D": C_GOLD_DK,
    })

    # 4: sickle cell (cute mini pink crescent with crisp happy eyes & cheerful open smile!)
    sickle_art = [
        "................",
        ".......OOOO.....",
        ".....OObbPPO....",
        "....ObPPPOOO....",
        "...ObPPPPO......",
        "..ObPwOPwPO.....",
        "..OPOOOPOOO.....",
        "..OPPPPPPPO.....",
        "..OPPORRPOOO....",
        "..OPPPORPOPPO...",
        "..OPPPPOOPPPO...",
        "...OPPPPPPPPO...",
        "...OCPPPPCCOO...",
        "....OCCCCCOO....",
        "......OOOO......",
        "................",
    ]
    draw_art(4, sickle_art, {
        "O": C_OUTLINE, "w": C_WHITE, "b": C_BLUSH, "P": C_ROSE, "C": C_RIVER, "R": C_RED,
    })

    out = os.path.join(ASSETS_DIR, "icons.png")
    sheet.save(out)
    save_preview_4x(sheet, "icons", frame_w=16, scale=6)
    assert_sprite_valid(out, 80, 16)


if __name__ == "__main__":
    build_coin()
    build_hoop()
    build_bag()
    build_spring()
    build_bumper()
    build_needle()
    build_checkpoint()
    build_exit()
    build_icons()
    print("Things build pass complete!")
