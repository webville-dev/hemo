#!/usr/bin/env python3
"""Build Part C full-screen assets: map.png (640x360), map-stops.json, and ending.png (640x360)."""

import json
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
    nearest_color,
    remove_orphans,
    despike_rgba,
    save_inspect_4x,
    verify_png_basic,
    C_OUTLINE, C_PLUM, C_PLUM_LINE, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
    C_CREAM, C_CREAM_AP, C_SKY, C_PEACH,
    C_ROSE, C_CORAL, C_RIVER, C_BERRY,
    C_LAV_LT, C_LAV_MID, C_LAV_DK,
    C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST, C_BONE_DK,
    C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP, C_BLUSH,
    C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
    C_LIME_LT, C_LIME, C_LIME_MID, C_LIME_DK,
    C_MINT_LT, C_MINT, C_TEAL, C_TEAL_DK,
    C_SCAB_HI, C_SCAB_TOP, C_SCAB_LT, C_SCAB_MID, C_SCAB_DK, C_SCAB_DEEP, C_SCAB_UND,
    C_SKIN_HI, C_SKIN_LT, C_SKIN_MID, C_SKIN_DK, C_SKIN_DEEP,
    C_MAP_BG, C_MAP_BG2, C_MAP_BODY_LT, C_MAP_BODY_MD, C_MAP_BODY_DK, C_MAP_HAIR, C_MAP_HAIR_LT,
    C_DENIM_HI, C_DENIM_MID, C_DENIM_DK, C_DENIM_DEEP,
    C_ESKY_HI, C_ESKY_LT, C_ESKY_MID,
)


def quantize_rgb_clean(im_rgb: Image.Image, target_w: int, target_h: int, allowed: list[tuple[int, int, int]], outline_boost: float = 0.28) -> Image.Image:
    """Crisp cell-mode downsampling of an opaque RGB scene directly onto allowed palette (zero dithering!)."""
    sw, sh = im_rgb.size
    spx = im_rgb.load()
    out = Image.new("RGB", (target_w, target_h))
    opx = out.load()
    cache = {}
    for ty in range(target_h):
        y0 = int(ty * sh / target_h)
        y1 = max(y0 + 1, int((ty + 1) * sh / target_h))
        for tx in range(target_w):
            x0 = int(tx * sw / target_w)
            x1 = max(x0 + 1, int((tx + 1) * sw / target_w))
            cnt = Counter()
            total = 0
            for sy in range(y0, min(sh, y1)):
                for sx in range(x0, min(sw, x1)):
                    c = spx[sx, sy]
                    bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
                    qc = cache.get(bk)
                    if qc is None:
                        qc = nearest_color(c, allowed)
                        cache[bk] = qc
                    cnt[qc] += 1
                    total += 1
            best = cnt.most_common(1)[0][0]
            if C_OUTLINE in cnt and cnt[C_OUTLINE] >= total * outline_boost:
                best = C_OUTLINE
            elif C_PLUM in cnt and cnt[C_PLUM] >= total * (outline_boost + 0.04):
                best = C_PLUM
            opx[tx, ty] = best

    # Light despike of single-pixel isolated noise dots
    qpx = out.load()
    clean = out.copy()
    cpx = clean.load()
    keep = {C_OUTLINE, C_PLUM, C_WHITE}
    for y in range(1, target_h - 1):
        for x in range(1, target_w - 1):
            me = qpx[x, y]
            if me in keep:
                continue
            nbrs = [qpx[x - 1, y], qpx[x + 1, y], qpx[x, y - 1], qpx[x, y + 1]]
            if me not in nbrs:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    cpx[x, y] = top_n
    return clean


def draw_catmull_path(im: Image.Image, pts: list[tuple[float, float]], core_col, hi_col, outline_col=C_OUTLINE, radius: int = 3):
    """Draw a smooth chunky 16-bit curved path tube with crisp dark plum outline & glossy highlight."""
    w, h = im.size
    # Dense polyline via Catmull-Rom / quadratic spline subdivision
    dense = []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        steps = 48
        for s in range(steps + 1):
            t = s / steps
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            dense.append((x, y))

    # Build solid pixel mask of the tube (exact pixel distance)
    outer_r2 = (radius + 1.15) ** 2
    inner_r2 = (radius - 0.15) ** 2
    outer_set = set()
    inner_set = set()
    hi_set = set()
    for (fx, fy) in dense:
        ix, iy = int(round(fx)), int(round(fy))
        for dy in range(-radius - 2, radius + 3):
            for dx in range(-radius - 2, radius + 3):
                px_x, px_y = ix + dx, iy + dy
                if not (0 <= px_x < w and 0 <= px_y < h):
                    continue
                d2 = (px_x - fx) ** 2 + (px_y - fy) ** 2
                if d2 <= outer_r2:
                    outer_set.add((px_x, px_y))
                if d2 <= inner_r2:
                    inner_set.add((px_x, px_y))
                # Glossy top-left sheen bead along the path
                if (px_x - (fx - 0.8)) ** 2 + (px_y - (fy - 0.8)) ** 2 <= 1.25:
                    hi_set.add((px_x, px_y))

    px = im.load()
    for (x, y) in outer_set:
        px[x, y] = outline_col
    for (x, y) in inner_set:
        px[x, y] = core_col
    for (x, y) in hi_set:
        if (x, y) in inner_set:
            px[x, y] = hi_col


def draw_blank_stop_28x28(im: Image.Image, cx: int, cy: int, rim_col, accent_col):
    """Draw a pixel-exact 28x28 (diameter=28px, bbox [cx-14..cx+13, cy-14..cy+13]) blank round stage stop!"""
    # Exact 28x28 pixel circle centered at (cx - 0.5, cy - 0.5) so bounding box is strictly 28 wide x 28 tall!
    px = im.load()
    fcx = cx - 0.5
    fcy = cy - 0.5
    for dy in range(-14, 14):
        for dx in range(-14, 14):
            x, y = cx + dx, cy + dy
            dist = math.sqrt((x - fcx) ** 2 + (y - fcy) ** 2)
            if dist <= 13.85:
                if dist >= 12.15:
                    col = C_OUTLINE
                elif dist >= 10.1:
                    # Glossy warm sunlit rim (highlight upper-left, shaded lower-right)
                    col = C_WHITE if (dx + dy < -9) else (accent_col if (dx + dy < 4) else rim_col)
                elif dist >= 9.0:
                    col = C_PLUM
                else:
                    # Clean blank pale sunlit cream medallion center (18px inner diameter!)
                    col = C_WHITE if (dy < -5 and dx < 3) else C_CREAM
                px[x, y] = col


# ==============================================================================
# 1. MAP.PNG (640x360 opaque) + MAP-STOPS.JSON
# ==============================================================================
def build_map():
    raw = Image.open(os.path.join(RAW_C_DIR, "map_raw.jpg")).convert("RGB")
    rw, rh = raw.size
    rpx = raw.load()

    # Cut out the plain warm cream background (#fff3dc) cleanly so we can scale & position the child
    # strictly inside the safe region: x >= 216, y in 42..298!
    bg_key = rpx[10, 10]
    mask = Image.new("RGBA", (rw, rh), TRANS)
    mpx = mask.load()
    for y in range(rh):
        for x in range(rw):
            r, g, b = rpx[x, y]
            dist = abs(r - bg_key[0]) + abs(g - bg_key[1]) + abs(b - bg_key[2])
            if dist > 26:
                mpx[x, y] = (r, g, b, 255)
    bb = mask.getbbox()
    assert bb is not None, "Could not find child body in map_raw.jpg"
    child_crop = mask.crop(bb)
    cw, ch = child_crop.size

    # Scale child cleanly to height = 250px (y = 45..294 -> leaves 45px clear at top >= 40, 65px clear at bottom >= 60!)
    target_h = 250
    target_w = int(round(cw * target_h / ch))
    print(f"Child crop: {cw}x{ch} -> scaled: {target_w}x{target_h}")

    map_palette = [
        C_OUTLINE, C_PLUM, C_PLUM_LINE, C_WHITE, C_CREAM, C_MAP_BG, C_MAP_BG2,
        C_SKIN_HI, C_SKIN_LT, C_SKIN_MID, C_SKIN_DK, C_SKIN_DEEP,
        C_MAP_BODY_LT, C_MAP_BODY_MD, C_MAP_BODY_DK,
        C_MAP_HAIR, C_MAP_HAIR_LT,
        C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST,
        C_ROSE, C_CORAL, C_RIVER, C_BERRY,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
        C_MINT_LT, C_MINT, C_CYAN_LT, C_CYAN, C_CYAN_MID,
        C_GOLD_LT, C_GOLD, C_GOLD_MID,
        C_SCAB_LT, C_SCAB_MID, C_SCAB_DK,
    ]

    # Sample child with crisp alpha onto exact map_palette
    from palette_c import sample_grid_clean
    child_px = sample_grid_clean(child_crop, target_w, target_h, map_palette, alpha_thresh=120, outline_boost=0.28, white_boost=0.32)
    child_px = remove_orphans(child_px)
    child_px = despike_rgba(child_px)

    # Compose onto 640x360 plain warm sunlit cream canvas!
    W, H = 640, 360
    canvas = Image.new("RGB", (W, H), C_MAP_BG)

    # Place child centered comfortably in the right 440px (x = 200..640 -> center x = 428)
    # Verify child sits strictly inside x >= 210, y in 44..295!
    ox = 428 - target_w // 2
    oy = 45
    assert ox >= 206, f"Child entered left 200px plain margin: ox={ox}"
    assert oy >= 42 and oy + target_h <= 298, f"Child entered top/bottom margin: y={oy}..{oy + target_h}"
    canvas.paste(child_px, (ox, oy), child_px)

    # Locate anatomical landmarks on the placed child so the 6 stops sit RIGHT on their body parts!
    # Let's inspect relative positions on child_px (width ~255, height 250, placed at ox..ox+tw, oy=45..295):
    # From map_raw.jpg:
    # - Head: top ~35% of height (y = 45..132)
    # - Shoulders/arms: y = 135..195, left hand ~ox+18, right hand ~ox+target_w-20!
    # - Torso: x centered around 428, y = 135..220
    # - Lungs: y = 148..182, left lobe x≈408, right lobe x≈448
    # - Heart: center chest x≈428, y≈166
    # - Belly/vein: viewer's left waist/belly x≈406, y≈202
    # - Left thigh bone (bone marrow): viewer's left thigh x≈402, y≈246
    # - Right outstretched hand (capillaries): viewer's right hand x≈ox+target_w-28, y≈174
    # - Right knee (wound): viewer's right knee x≈456, y≈252
    # Wait: let's check pairwise distances so ZERO 28x28 circles touch or crowd each other!
    # Let's compute exact stop centers with >= 38px center-to-center separation AND right on each body landmark:
    hand_x = ox + target_w - 28   # Right outstretched hand!
    stops = [
        {"name": "bone_marrow", "x": 404, "y": 248},  # 1. Bone marrow (thigh bone, viewer's left leg)
        {"name": "veins",       "x": 398, "y": 206},  # 2. Veins (up the leg to the belly)
        {"name": "heart",       "x": 424, "y": 178},  # 3. Heart (center chest)
        {"name": "lungs",       "x": 454, "y": 156},  # 4. Lungs (upper right chest lung)
        {"name": "capillaries", "x": hand_x, "y": 174},  # 5. Capillaries (viewer's right hand!)
        {"name": "wound",       "x": 456, "y": 248},  # 6. Wound (the other knee — viewer's right knee!)
    ]

    # Verify ALL 6 stops stay strictly outside top 40px, bottom 60px, left 200px (including full 14px radius!)
    for i, s in enumerate(stops):
        sx, sy = s["x"], s["y"]
        assert sx - 14 >= 204, f"Stop {i} enters left 200px: {sx}"
        assert sy - 14 >= 42 and sy + 14 <= 298, f"Stop {i} enters top/bottom margin: {sy}"
        for j in range(i + 1, len(stops)):
            d = math.hypot(sx - stops[j]["x"], sy - stops[j]["y"])
            assert d >= 34.0, f"Stops {i} & {j} too close: {d:.1f}px"
            print(f"  dist({stops[i]['name']}, {stops[j]['name']}) = {d:.1f}px")

    # Draw ONE continuous blood circulation path INSIDE the child's body linking all 6 stops in exact stage order!
    # Half 1 (Venous dark red: 1 Marrow -> 2 Veins -> 3 Heart -> 4 Lungs — NEVER BLUE!)
    venous_pts = [
        (stops[0]["x"], stops[0]["y"]),
        (398, 228),
        (stops[1]["x"], stops[1]["y"]),
        (410, 192),
        (stops[2]["x"], stops[2]["y"]),
        (440, 166),
        (stops[3]["x"], stops[3]["y"]),
    ]
    draw_catmull_path(canvas, venous_pts, core_col=C_RED_DK, hi_col=C_CORAL, outline_col=C_OUTLINE, radius=3)

    # Half 2 (Oxygenated bright blood red: 4 Lungs -> out arm to 5 Capillaries hand -> back inside lower arm & down torso/thigh to 6 Wound knee!)
    arterial_pts = [
        (stops[3]["x"], stops[3]["y"]),
        (482, 162),
        (stops[4]["x"], stops[4]["y"]),
        (480, 178),
        (456, 196),
        (454, 222),
        (stops[5]["x"], stops[5]["y"]),
    ]
    draw_catmull_path(canvas, arterial_pts, core_col=C_RED, hi_col=C_RED_LT, outline_col=C_OUTLINE, radius=3)

    # Draw the SIX pixel-exact 28x28 blank round stops on top of the path!
    stop_styles = [
        (C_BONE_AMB, C_BONE_LT),   # 1. Bone marrow
        (C_RED_DK,   C_CORAL),     # 2. Veins
        (C_RED_MID,  C_RED_LT),    # 3. Heart
        (C_MINT,     C_MINT_LT),   # 4. Lungs (soft mint!)
        (C_GOLD_MID, C_GOLD_LT),   # 5. Capillaries
        (C_SCAB_MID, C_SCAB_TOP),  # 6. Wound
    ]
    for s, (rim, acc) in zip(stops, stop_styles):
        draw_blank_stop_28x28(canvas, s["x"], s["y"], rim_col=rim, accent_col=acc)

    # Strictly assert plain text margins: top 40px (y<40), bottom 60px (y>=300), left 200px (x<200) are 100% uniform C_MAP_BG!
    cpx = canvas.load()
    for y in range(H):
        for x in range(W):
            if y < 40 or y >= H - 60 or x < 200:
                assert cpx[x, y] == C_MAP_BG, f"Non-plain pixel in margin at ({x},{y}): {cpx[x, y]}"

    out_png = os.path.join(ASSETS_DIR, "map.png")
    canvas.save(out_png)
    verify_png_basic(out_png, 640, 360, opaque=True, max_colors=48)

    # Save exact centers to web/assets/map-stops.json!
    stops_json = [{"x": s["x"], "y": s["y"]} for s in stops]
    out_json = os.path.join(ASSETS_DIR, "map-stops.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(stops_json, f, indent=2)
        f.write("\n")
    print(f"OK web/assets/map-stops.json          {stops_json}")

    # Save 2x inspection WITH faint margin guides (x=200, y=40, y=300) + stop center crosshairs in art/raw/c/!
    insp = canvas.copy()
    di = ImageDraw.Draw(insp)
    di.line([(200, 0), (200, H - 1)], fill=(40, 180, 220))
    di.line([(0, 40), (W - 1, 40)], fill=(40, 180, 220))
    di.line([(0, H - 60), (W - 1, H - 60)], fill=(40, 180, 220))
    for i, s in enumerate(stops):
        di.line([(s["x"] - 4, s["y"]), (s["x"] + 4, s["y"])], fill=(40, 180, 220))
        di.line([(s["x"], s["y"] - 4), (s["x"], s["y"] + 4)], fill=(40, 180, 220))
    insp.resize((W * 2, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_C_DIR, "inspect_map_guides.png"))
    canvas.resize((W * 2, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_C_DIR, "inspect_map.png"))


# ==============================================================================
# 2. ENDING.PNG (640x360 opaque)
#    Child's knee in shorts, sitting on sunny grass, small neat scab.
#    CRITICAL: Keep the top 70 pixels plain for text!
# ==============================================================================
def build_ending():
    raw = Image.open(os.path.join(RAW_C_DIR, "ending_raw.jpg")).convert("RGB")
    W, H = 640, 360

    # Add 2 muted sage-meadow tones for the dreamy distant hills on the right, and warm sneaker crimson!
    C_SAGE_LT = (200, 214, 132)
    C_SAGE_MD = (160, 186, 102)
    ending_palette = [
        C_OUTLINE, C_PLUM, C_PLUM_LINE, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
        C_CREAM, C_CREAM_AP, C_SKY, C_PEACH,
        C_ESKY_HI, C_ESKY_LT, C_ESKY_MID,
        C_SKIN_HI, C_SKIN_LT, C_SKIN_MID, C_SKIN_DK, C_SKIN_DEEP,
        C_DENIM_HI, C_DENIM_MID, C_DENIM_DK, C_DENIM_DEEP,
        C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP,
        C_GOLD_LT, C_GOLD, C_GOLD_MID,
        C_LIME_LT, C_LIME, C_LIME_MID, C_LIME_DK,
        C_SAGE_LT, C_SAGE_MD,
        C_MINT_LT, C_MINT, C_TEAL, C_TEAL_DK,
        C_SCAB_LT, C_SCAB_MID, C_SCAB_DK, C_SCAB_DEEP, C_SCAB_UND,
    ]

    out_im = quantize_rgb_clean(raw, W, H, ending_palette, outline_boost=0.28)
    px = out_im.load()

    # Measure the dominant sky color in rows y=0..69 and enforce 100% pure plain flat sky across y=0..69!
    sky_counts = Counter(px[x, y] for y in range(60) for x in range(W))
    plain_sky = sky_counts.most_common(1)[0][0]
    print(f"  ending.png plain top-70px sky color: {plain_sky}")
    for y in range(70):
        for x in range(W):
            px[x, y] = plain_sky
    # Also clean any 1-2px sky-band transition noise at y=70..82 if it was already sky
    for y in range(70, 88):
        for x in range(W):
            if px[x, y] in (C_CREAM, C_CREAM_AP, C_ESKY_HI, C_ESKY_LT, C_SKY):
                px[x, y] = plain_sky

    # Verify top 70 rows are 100% plain uniform sky!
    for y in range(70):
        for x in range(W):
            assert px[x, y] == plain_sky, f"ending.png non-plain pixel in top 70px at ({x},{y})"

    out_path = os.path.join(ASSETS_DIR, "ending.png")
    out_im.save(out_path)
    verify_png_basic(out_path, 640, 360, opaque=True, max_colors=48)
    out_im.resize((W * 2, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_C_DIR, "inspect_ending.png"))


if __name__ == "__main__":
    build_map()
    build_ending()
    print("Built map.png, map-stops.json, and ending.png!")
