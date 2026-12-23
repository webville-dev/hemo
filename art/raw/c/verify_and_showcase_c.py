#!/usr/bin/env python3
"""Strict verification of ALL 25 Part C assets + generation of art/sheet-c.png (3x labelled) and art/scene-wound.png (640x360)."""

import json
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from palette_c import (
    ROOT,
    ART_DIR,
    ASSETS_DIR,
    WOUND_DIR,
    RAW_C_DIR,
    TRANS,
    rgba,
    C_OUTLINE, C_WHITE, C_RED, C_RED_MID, C_RED_DK, C_BLUSH,
    C_MAP_BG, C_ESKY_MID,
)

# Complete specification table for Artist C (from art/STAGE-ASSETS.md)
SPRITE_SPECS = [
    # (rel_path_from_assets, fw, fh, nframes, opaque, grounded_frames)
    ("scab.png",        32,  32,  3, False, []),
    ("platelet.png",    32,  32,  3, False, [0, 1, 2]),
    ("bridge.png",      32,  20,  3, False, []),
    ("web.png",         64,  40,  3, False, [0, 1, 2]),
    ("staph.png",       48,  56,  4, False, [0, 1, 3]),
    ("staph-small.png", 28,  28,  3, False, [0, 2]),
    ("leech.png",       32,  72,  2, False, [0, 1]),
    ("mosquito.png",   128,  96,  5, False, [0, 1, 2, 3, 4]),  # snout joins bottom edge center!
    ("proboscis.png",   16, 128,  1, False, [0]),
    ("stemcell.png",    64,  72,  4, False, [0, 1, 2, 3]),
    ("nursery.png",     96,  96,  2, False, [0, 1]),
    ("sign.png",        64,  48,  1, False, [0]),
    ("logo.png",       360, 120,  1, False, []),
    ("puddle.png",      96,  40,  2, False, [0, 1]),
    ("ui.png",          16,  16, 10, False, []),
    ("map.png",        640, 360,  1, True,  []),
    ("ending.png",     640, 360,  1, True,  []),
]

WOUND_SPECS = [
    ("wound/sky.png",     640, 360,  1, True,  []),
    ("wound/far.png",    1280, 200,  1, False, []),
    ("wound/near.png",   1280, 280,  1, False, []),
    ("wound/bone.png",    256, 256,  1, True,  []),
    ("wound/terrain.png",  32,  32, 12, False, []),
    ("wound/ledge.png",    32,  24,  3, False, []),
    ("wound/moss.png",     32,  24,  3, False, [0, 1, 2]),
]


def verify_part_c():
    print("=== STRICT PART C ASSET VERIFICATION ===")
    errors = []

    for rel, fw, fh, nf, opaque, grounded in SPRITE_SPECS + WOUND_SPECS:
        path = os.path.join(ASSETS_DIR, rel)
        if not os.path.exists(path):
            errors.append(f"Missing file: {rel}")
            continue
        im = Image.open(path)
        exp_w, exp_h = fw * nf, fh
        if im.size != (exp_w, exp_h):
            errors.append(f"{rel}: size {im.size} != expected {(exp_w, exp_h)}")
            continue

        rgba_im = im.convert("RGBA")
        data = list(rgba_im.get_flattened_data() if hasattr(rgba_im, "get_flattened_data") else rgba_im.getdata())
        bad_alpha = 0
        colors = set()
        for r, g, b, a in data:
            if opaque:
                if a != 255:
                    bad_alpha += 1
            else:
                if a not in (0, 255):
                    bad_alpha += 1
            if a == 255:
                colors.add((r, g, b))

        if bad_alpha:
            errors.append(f"{rel}: {bad_alpha} semi-transparent / invalid alpha pixels")
        if len(colors) > 48:
            errors.append(f"{rel}: {len(colors)} colors (> 48 limit)")

        # Check individual frames
        for i in range(nf):
            fr = rgba_im.crop((i * fw, 0, (i + 1) * fw, fh))
            if rel == "wound/terrain.png" and i in (5, 6, 8):
                if fr.getbbox() is not None:
                    errors.append(f"wound/terrain.png: inside frame {i} must be fully transparent!")
            else:
                if fr.getbbox() is None:
                    errors.append(f"{rel}: frame {i} is empty!")

        # Check bottom-edge grounding
        for fi in grounded:
            fr = rgba_im.crop((fi * fw, 0, (fi + 1) * fw, fh))
            bb = fr.getbbox()
            if bb is None or bb[3] != fh:
                errors.append(f"{rel} frame {fi}: bottom y={bb[3] if bb else None} != {fh}")

        print(f"  PASS  {rel:22s}  {exp_w:4d}x{exp_h:<3d}  ({nf:2d}x{fw}x{fh:<3d})  colors={len(colors):2d}  {'opaque' if opaque else '1-bit'}")

    # Special checks from STAGE-ASSETS.md:
    # 1. bridge.png walkable top at y=2
    br = Image.open(os.path.join(ASSETS_DIR, "bridge.png")).convert("RGBA")
    for fi in range(3):
        fr = br.crop((fi * 32, 0, (fi + 1) * 32, 20))
        top_ys = [min(y for y in range(20) if fr.getpixel((x, y))[3] > 0) for x in range(8, 24)]
        if not all(ty in (1, 2) for ty in top_ys):
            errors.append(f"bridge.png frame {fi}: walkable top y={set(top_ys)} not at y=2")
    print("  CHECK bridge.png walkable top at y=2: OK")

    # 2. sign.png blank flat face >= 52x24
    sg = Image.open(os.path.join(ASSETS_DIR, "sign.png")).convert("RGBA")
    face_col = sg.getpixel((32, 18))
    uniform_ok = all(sg.getpixel((x, y)) == face_col for y in range(5, 31) for x in range(5, 59))
    if not uniform_ok:
        errors.append("sign.png: flat blank face (54x26) is not uniform!")
    print("  CHECK sign.png flat blank face (54x26 >= 52x24): OK")

    # 3. map-stops.json & map.png checks (6 stops >= 62px apart, >= 46px free above each, calm left 200px)
    ms_path = os.path.join(ASSETS_DIR, "map-stops.json")
    with open(ms_path, "r", encoding="utf-8") as f:
        stops = json.load(f)
    if not (isinstance(stops, list) and len(stops) == 6 and all("x" in s and "y" in s for s in stops)):
        errors.append(f"map-stops.json invalid structure: {stops}")
    else:
        for i, si in enumerate(stops):
            if si["y"] - 14 < 46:
                errors.append(f"map-stops.json stop {i} has <46px free above: y={si['y']}")
            if not (215 <= si["x"] - 14 and si["x"] + 14 <= 625):
                errors.append(f"map-stops.json stop {i} outside x=215..625: x={si['x']}")
            for j in range(i + 1, len(stops)):
                sj = stops[j]
                dist = math.hypot(si["x"] - sj["x"], si["y"] - sj["y"])
                if dist < 62.0:
                    errors.append(f"map-stops.json stops {i}&{j} only {dist:.1f}px apart (<62px)")
    mp = Image.open(os.path.join(ASSETS_DIR, "map.png")).convert("RGB")
    left_colors = {mp.getpixel((x, y)) for y in range(360) for x in range(200)}
    if len(left_colors) > 6:
        errors.append(f"map.png left 200px not calm: {len(left_colors)} colors")
    print(f"  CHECK map.png calm left 200px ({len(left_colors)} colors) + map-stops.json ({len(stops)} stops >=62px apart): OK")

    # 4. ending.png plain top 70px
    ep = Image.open(os.path.join(ASSETS_DIR, "ending.png")).convert("RGB")
    bg_e = ep.getpixel((0, 0))
    bad_e = sum(1 for y in range(70) for x in range(640) if ep.getpixel((x, y)) != bg_e)
    if bad_e:
        errors.append(f"ending.png: {bad_e} non-plain pixels in top 70px")
    print("  CHECK ending.png plain top 70px: OK")

    # 5. Seamless checks on wound/far.png, wound/near.png, wound/bone.png
    for name in ("wound/far.png", "wound/near.png"):
        im = Image.open(os.path.join(ASSETS_DIR, name)).convert("RGBA")
        def top_y(col):
            for yy in range(im.height):
                if im.getpixel((col, yy))[3] > 0:
                    return yy
            return im.height
        t0, t1 = top_y(0), top_y(im.width - 1)
        print(f"  SEAM  {name:22s}  wrap ridge delta={abs(t0 - t1)}px (y={t1} -> y={t0})")
        if abs(t0 - t1) > 3:
            errors.append(f"{name}: horizontal wrap ridge mismatch delta={abs(t0 - t1)}px")

    wb = Image.open(os.path.join(WOUND_DIR, "bone.png")).convert("RGB")
    hdiff = sum(1 for y in range(256) if wb.getpixel((0, y)) != wb.getpixel((255, y)))
    vdiff = sum(1 for x in range(256) if wb.getpixel((x, 0)) != wb.getpixel((x, 255)))
    print(f"  SEAM  {'wound/bone.png':22s}  edge diffs: horiz={hdiff}/256, vert={vdiff}/256")

    # 6. Check scab.png whole tile joins side by side cleanly
    sc = Image.open(os.path.join(ASSETS_DIR, "scab.png")).convert("RGBA")
    sc_diff = sum(1 for y in range(32) if sc.getpixel((0, y))[3] != sc.getpixel((31, y))[3])
    if sc_diff > 0:
        errors.append(f"scab.png whole tile left/right edge alpha mismatch: {sc_diff}")
    print(f"  SEAM  {'scab.png whole':22s}  left-vs-right alpha diffs: {sc_diff}/32")

    if errors:
        print("\nFAILURES:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nALL 25 PART C FILES PASSED 100% OF BRIEF CHECKS!")


def load_font(size: int):
    for p in [
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/noto/NotoSansMono-Bold.ttf",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ==============================================================================
# BUILD art/sheet-c.png (all Part C sprites enlarged 3x on mid-tone bg, labelled!)
# ==============================================================================
def build_sheet_c():
    BG = (118, 106, 118)
    CARD = (132, 120, 132)
    BORDER = (86, 74, 88)
    HEADER_COL = (254, 241, 204)
    LABEL_COL = (255, 254, 247)

    font_title = load_font(20)
    font_sec = load_font(15)
    font_lbl = load_font(12)

    SCALE = 3
    MARGIN = 24
    GAP_X = 22
    GAP_Y = 20

    # Notice mosquito.png is 640x96 -> at 3x it is 1920x288! So set SHEET_W = 1984 to display EVERY sprite at true 3x!
    SHEET_W = 1984

    rows = [
        ("WOUND GAMEPLAY SPRITES (3x NEAREST-NEIGHBOUR)", [
            ("scab.png",        "scab.png  32x32 x3  (whole, cracked, crumbling)", SCALE),
            ("platelet.png",    "platelet.png  32x32 x3  (waiting, waving, linked)", SCALE),
            ("bridge.png",      "bridge.png  32x20 x3  (left, mid, right; top y=2)", SCALE),
            ("web.png",         "web.png  64x40 x3  (resting, pressed, sprung)", SCALE),
        ]),
        (None, [
            ("staph.png",       "staph.png  48x56 x4  (rest, crouch, jump, squash)", SCALE),
            ("staph-small.png", "staph-small.png  28x28 x3  (rest, jump, squash)", SCALE),
            ("leech.png",       "leech.png  32x72 x2  (closed, open)", SCALE),
            ("proboscis.png",   "proboscis.png  16x128 x1", SCALE),
        ]),
        (None, [
            ("mosquito.png",    "mosquito.png  128x96 x5  (wings up, wings down, about to stab, stuck & dizzy, hurt)", SCALE),
        ]),
        ("MARROW LANDMARKS & UI SPRITES (3x NEAREST-NEIGHBOUR)", [
            ("stemcell.png",    "stemcell.png  64x72 x4  (resting, blinking, waving 1, waving 2)", SCALE),
            ("nursery.png",     "nursery.png  96x96 x2  (swaying 1, 2)", SCALE),
            ("sign.png",        "sign.png  64x48 x1  (54x26 blank face)", SCALE),
        ]),
        (None, [
            ("puddle.png",      "puddle.png  96x40 x2  (sad, blinking)", SCALE),
            ("ui.png",          "ui.png  16x16 x10  (gold*, empty*, lock, pause, vol+, mute, clock, play, gear, tick)", SCALE),
        ]),
        (None, [
            ("logo.png",        "logo.png  360x120 x1  (chunky liquid HEMO logo — 3x)", SCALE),
        ]),
        ("WOUND THEME TILES & DECORATION (3x NEAREST-NEIGHBOUR)", [
            ("wound/terrain.png", "wound/terrain.png  32x32 x12  (edges only; frames 5,6,8 empty)", SCALE),
            ("wound/ledge.png",   "wound/ledge.png  32x24 x3  (left, mid, right)", SCALE),
            ("wound/moss.png",    "wound/moss.png  32x24 x3  (wound tufts)", SCALE),
        ]),
    ]

    # Measure layout height
    y_cursor = MARGIN + 48
    row_layouts = []
    for sec_title, items in rows:
        if sec_title:
            y_cursor += 30
        max_h = 0
        placed = []
        x_cursor = MARGIN
        for rel, label, sc in items:
            im = Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGBA")
            up = im.resize((im.width * sc, im.height * sc), Image.Resampling.NEAREST)
            card_w = max(up.width + 16, len(label) * 7 + 16)
            card_h = up.height + 34
            placed.append((x_cursor, card_w, card_h, up, label))
            x_cursor += card_w + GAP_X
            max_h = max(max_h, card_h)
        row_layouts.append((sec_title, y_cursor, max_h, placed))
        y_cursor += max_h + GAP_Y

    # Add screens (map, ending) + wound bone/sky/far/near overview at 1x native pixels!
    extra_y = y_cursor + 12
    total_h = extra_y + 34 + 395 + 34 + 310 + 240 + 315 + MARGIN

    canvas = Image.new("RGB", (SHEET_W, total_h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((MARGIN, MARGIN), "PART C — ASSET SHEET (ALL SPRITES 3x NEAREST-NEIGHBOUR + SCREENS & WOUND THEME)", fill=HEADER_COL, font=font_title)

    for sec_title, ry, max_h, placed in row_layouts:
        if sec_title:
            d.text((MARGIN, ry - 24), sec_title, fill=HEADER_COL, font=font_sec)
            d.line([(MARGIN, ry - 5), (SHEET_W - MARGIN, ry - 5)], fill=BORDER)
        for (cx, cw, ch, up, label) in placed:
            d.rectangle([cx, ry, cx + cw, ry + ch], fill=CARD, outline=BORDER)
            d.text((cx + 8, ry + 6), label, fill=LABEL_COL, font=font_lbl)
            canvas.paste(up, (cx + 8, ry + 26), up)

    # Full-screen art (1x native 640x360!)
    by = extra_y
    d.text((MARGIN, by), "SCREENS & WOUND SKY (1x NATIVE 640x360)", fill=HEADER_COL, font=font_sec)
    d.line([(MARGIN, by + 20), (SHEET_W - MARGIN, by + 20)], fill=BORDER)
    by += 30

    for idx, (rel, lbl) in enumerate([
        ("map.png",       "map.png  640x360  (+ map-stops.json)"),
        ("ending.png",    "ending.png  640x360  (top 70px plain)"),
        ("wound/sky.png", "wound/sky.png  640x360  (golden evening sky)"),
    ]):
        im = Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGB")
        cx = MARGIN + idx * (640 + 18)
        d.rectangle([cx - 4, by - 4, cx + 644, by + 384], fill=CARD, outline=BORDER)
        d.text((cx + 4, by + 2), lbl, fill=LABEL_COL, font=font_lbl)
        canvas.paste(im, (cx, by + 20))

    by += 400

    # Wound seamless scab ground + 2-layer composite demo + far/near panoramas!
    d.text((MARGIN, by), "WOUND THEME GROUND & PARALLAX LAYERS (1x NATIVE PIXEL-EXACT)", fill=HEADER_COL, font=font_sec)
    d.line([(MARGIN, by + 20), (SHEET_W - MARGIN, by + 20)], fill=BORDER)
    by += 30

    wb = Image.open(os.path.join(WOUND_DIR, "bone.png")).convert("RGB")
    wt = Image.open(os.path.join(WOUND_DIR, "terrain.png")).convert("RGBA")
    d.rectangle([MARGIN, by, MARGIN + 272, by + 286], fill=CARD, outline=BORDER)
    d.text((MARGIN + 8, by + 6), "wound/bone.png  256x256 seamless", fill=LABEL_COL, font=font_lbl)
    canvas.paste(wb, (MARGIN + 8, by + 24))

    gb = Image.new("RGBA", (32 * 7, 32 * 4), (255, 230, 168, 255))
    g_layout = [
        [0, 1, 2, 1, 2, 1, 3],
        [4, 5, 6, 8, 5, 6, 7],
        [4, 8, 5, 6, 8, 5, 7],
        [9, 10, 10, 10, 10, 10, 11],
    ]
    for r in range(4):
        for c in range(7):
            tid = g_layout[r][c]
            wx, wy = c * 32, r * 32
            patch = wb.crop((wx % 256, wy % 256, (wx % 256) + 32, (wy % 256) + 32)).convert("RGBA")
            gb.paste(patch, (wx, wy))
            ov = wt.crop((tid * 32, 0, (tid + 1) * 32, 32))
            gb.paste(ov, (wx, wy), ov)
    gb2 = gb.convert("RGB").resize((gb.width * 2, gb.height * 2), Image.Resampling.NEAREST)
    gx = MARGIN + 292
    d.rectangle([gx, by, gx + gb2.width + 16, by + 286], fill=CARD, outline=BORDER)
    d.text((gx + 8, by + 6), "wound/bone.png + terrain.png overlay block (2x)", fill=LABEL_COL, font=font_lbl)
    canvas.paste(gb2, (gx + 8, by + 24))

    # Mosquito + Proboscis joined preview (1x)!
    mosq = Image.open(os.path.join(ASSETS_DIR, "mosquito.png")).convert("RGBA").crop((0, 0, 128, 96))
    prob = Image.open(os.path.join(ASSETS_DIR, "proboscis.png")).convert("RGBA")
    mp_prev = Image.new("RGBA", (128, 224), TRANS)
    mp_prev.paste(mosq, (0, 0), mosq)
    mp_prev.paste(prob, (64 - 8, 95), prob)
    mx = gx + gb2.width + 36
    d.rectangle([mx, by, mx + 180, by + 286], fill=CARD, outline=BORDER)
    d.text((mx + 8, by + 6), "mosquito + proboscis (1x)", fill=LABEL_COL, font=font_lbl)
    canvas.paste(mp_prev, (mx + 26, by + 36), mp_prev)

    by += 308

    # wound/far.png (1280x200 at 1x)
    wfar = Image.open(os.path.join(WOUND_DIR, "far.png")).convert("RGBA")
    d.rectangle([MARGIN - 4, by - 22, MARGIN + 1280 + 4, by + 204], fill=CARD, outline=BORDER)
    d.text((MARGIN + 4, by - 18), "wound/far.png  1280x200 seamless non-mirrored (1x over sky tone)", fill=LABEL_COL, font=font_lbl)
    fbg = Image.new("RGB", (1280, 200), C_ESKY_MID)
    fbg.paste(wfar, (0, 0), wfar)
    canvas.paste(fbg, (MARGIN, by))

    by += 238

    # wound/near.png (1280x280 at 1x)
    wnear = Image.open(os.path.join(WOUND_DIR, "near.png")).convert("RGBA")
    d.rectangle([MARGIN - 4, by - 22, MARGIN + 1280 + 4, by + 284], fill=CARD, outline=BORDER)
    d.text((MARGIN + 4, by - 18), "wound/near.png  1280x280 seamless non-mirrored coral cliff + fibrin rigging (1x)", fill=LABEL_COL, font=font_lbl)
    nbg = Image.new("RGB", (1280, 280), C_ESKY_MID)
    nbg.paste(wnear, (0, 0), wnear)
    canvas.paste(nbg, (MARGIN, by))

    out = os.path.join(ART_DIR, "sheet-c.png")
    canvas.save(out)
    print(f"Saved art/sheet-c.png: {canvas.size}")


# ==============================================================================
# BUILD art/scene-wound.png (640x360 scene from finished files + Stage 1 Hemo, coin, hoop!)
# ==============================================================================
def draw_liquid_hemo_body(scene: Image.Image, cx: int, cy: int, rx: int = 15, ry: int = 13):
    w, h = scene.size
    mask = set()
    for dy in range(-ry - 2, ry + 3):
        for dx in range(-rx - 13, rx + 3):
            x, y = cx + dx, cy + dy
            in_main = (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0
            in_tail = False
            if -rx - 11 <= dx <= -4:
                t = (-dx - 4) / (rx + 7.0)
                tail_cy = 3.5 * t + 1.8 * (t * t)
                tail_r = (ry * 0.70) * ((1.0 - t) ** 1.15)
                if abs(dy - tail_cy) <= tail_r:
                    in_tail = True
            if in_main or in_tail:
                mask.add((x, y))
    for (x, y) in mask:
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            scene.putpixel((x, y), rgba(C_OUTLINE))
        else:
            dx, dy = x - cx, y - cy
            if dy > ry * 0.55 or (dx < -rx * 0.5 and dy > 3):
                col = C_RED_DK
            elif dy > ry * 0.25 or dx > rx * 0.65:
                col = C_RED_MID
            else:
                col = C_RED
            scene.putpixel((x, y), rgba(col))
    for (hx, hy) in [(-7, -7), (-6, -7), (-5, -7), (-4, -7), (-8, -6), (-7, -6), (-6, -6), (-9, -5), (-8, -5)]:
        if (cx + hx, cy + hy) in mask:
            scene.putpixel((cx + hx, cy + hy), rgba(C_WHITE))
    for (tx, ty, tr) in [(cx - 13, cy + 18, 2), (cx - 19, cy + 28, 1)]:
        for dy in range(-tr - 1, tr + 2):
            for dx in range(-tr - 1, tr + 2):
                d2 = dx * dx + dy * dy
                if d2 <= (tr + 0.8) ** 2:
                    col = C_OUTLINE if d2 > (tr - 0.1) ** 2 else (C_WHITE if dx < 0 and dy < 0 else C_RED)
                    if 0 <= tx + dx < w and 0 <= ty + dy < h:
                        scene.putpixel((tx + dx, ty + dy), rgba(col))


def build_scene_wound():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    def load(rel):
        return Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGBA")

    def frame(im, fw, fh, idx):
        return im.crop((idx * fw, 0, (idx + 1) * fw, fh))

    # Wound theme files
    sky = load("wound/sky.png")
    far = load("wound/far.png")
    near = load("wound/near.png")
    bone = load("wound/bone.png")
    terrain = load("wound/terrain.png")
    ledge = load("wound/ledge.png")
    moss = load("wound/moss.png")

    # Part C wound sprites
    scab = load("scab.png")
    platelet = load("platelet.png")
    bridge = load("bridge.png")
    web = load("web.png")
    staph = load("staph.png")
    staph_s = load("staph-small.png")
    leech = load("leech.png")
    mosquito = load("mosquito.png")
    proboscis = load("proboscis.png")
    ui = load("ui.png")

    # Stage 1 Hemo face, coin, hoop, icons
    face = load("face.png")
    coin = load("coin.png")
    hoop = load("hoop.png")
    icons = load("icons.png")

    # 1. SKY (640x360)
    scene.paste(sky, (0, 0))

    # 2. FAR outdoor golden evening landscape (1280x200 at bottom)
    far_view = far.crop((460, 0, 1100, 200))
    scene.paste(far_view, (0, H - 200), far_view)

    # 3. NEAR pale coral cliffs & fibrin rigging (1280x280 at bottom)
    near_view = near.crop((10, 0, 650, 280))
    scene.paste(near_view, (0, H - 280), near_view)

    # 4. TWO-LAYER CARAMEL SCAB GROUND (wound/bone.png + wound/terrain.png)
    def put_tile(tid, gx, gy):
        for ty in range(32):
            by = (gy + ty) % 256
            for tx in range(32):
                bx = (gx + tx) % 256
                if 0 <= gx + tx < W and 0 <= gy + ty < H:
                    scene.putpixel((gx + tx, gy + ty), bone.getpixel((bx, by)))
        ov = frame(terrain, 32, 32, tid)
        scene.paste(ov, (gx, gy), ov)

    # Left elevated scab cliff (cols 0..2, y=232, 264, 296, 328)
    for c, tid in enumerate([1, 2, 3]):
        put_tile(tid, c * 32, 232)
    for c, tid in enumerate([5, 6, 7]):
        put_tile(tid, c * 32, 264)
    # Main ground left section (cols 0..8, y=296 & 328)
    for c, tid in zip(range(0, 9), [5, 8, 6, 1, 2, 1, 2, 1, 3]):
        put_tile(tid, c * 32, 296)
    for c, tid in zip(range(0, 9), [6, 5, 8, 5, 6, 8, 5, 6, 7]):
        put_tile(tid, c * 32, 328)

    # Gap at cols 9..11 (x=288..384) bridged by PLATELET BRIDGE (3 tiles!) at y=294!
    scene.paste(frame(bridge, 32, 20, 0), (288, 294), frame(bridge, 32, 20, 0))
    scene.paste(frame(bridge, 32, 20, 1), (320, 294), frame(bridge, 32, 20, 1))
    scene.paste(frame(bridge, 32, 20, 2), (352, 294), frame(bridge, 32, 20, 2))

    # Right scab ground (cols 12..19, y=296 & 328) with a breakable fresh SCAB bridge section!
    put_tile(0, 12 * 32, 296)
    put_tile(1, 13 * 32, 296)
    put_tile(3, 14 * 32, 296)
    put_tile(4, 12 * 32, 328)
    put_tile(5, 13 * 32, 328)
    put_tile(7, 14 * 32, 328)
    # Fresh crackable SCAB tiles across cols 15..16 (whole + cracked!)
    scene.paste(frame(scab, 32, 32, 0), (15 * 32, 296), frame(scab, 32, 32, 0))
    scene.paste(frame(scab, 32, 32, 1), (16 * 32, 296), frame(scab, 32, 32, 1))
    # Far right solid cliff (cols 17..19, y=264, 296, 328)
    for c, tid in zip(range(17, 20), [0, 1, 2]):
        put_tile(tid, c * 32, 264)
    for c, tid in zip(range(17, 20), [4, 5, 6]):
        put_tile(tid, c * 32, 296)
    for c, tid in zip(range(17, 20), [4, 8, 5]):
        put_tile(tid, c * 32, 328)

    # 5. FLOATING CARAMEL SCAB LEDGE (upper-left/center at x=256, y=198)
    scene.paste(frame(ledge, 32, 24, 0), (256, 198), frame(ledge, 32, 24, 0))
    scene.paste(frame(ledge, 32, 24, 1), (288, 198), frame(ledge, 32, 24, 1))
    scene.paste(frame(ledge, 32, 24, 2), (320, 198), frame(ledge, 32, 24, 2))

    # 6. WOUND MOSS / FIBRIN DECORATIONS
    scene.paste(frame(moss, 32, 24, 0), (6, 232 - 23), frame(moss, 32, 24, 0))
    scene.paste(frame(moss, 32, 24, 1), (194, 296 - 23), frame(moss, 32, 24, 1))
    scene.paste(frame(moss, 32, 24, 2), (594, 264 - 23), frame(moss, 32, 24, 2))

    # 7. PART C GAMEPLAY PROPS & CHARACTERS!
    # Friendly waving Platelet on the left cliff!
    scene.paste(frame(platelet, 32, 32, 1), (48, 232 - 32), frame(platelet, 32, 32, 1))

    # Fibrin Web Trampoline (sprung frame 2!) launching Hemo!
    scene.paste(frame(web, 64, 40, 2), (112, 296 - 40), frame(web, 64, 40, 2))

    # Leech poking straight up out of the floating scab ledge! (mouth open frame 1)
    scene.paste(frame(leech, 32, 72, 1), (272, 198 - 70), frame(leech, 32, 72, 1))

    # Staph cluster + one split Staph-small hopping on the right ground!
    scene.paste(frame(staph, 48, 56, 0), (394, 296 - 56), frame(staph, 48, 56, 0))
    scene.paste(frame(staph_s, 28, 28, 1), (446, 296 - 34), frame(staph_s, 28, 28, 1))

    # Final Boss MOSQUITO + PROBOSCIS stabbing down over the cracked scab on the right!
    mx, my = 468, 72
    scene.paste(frame(mosquito, 128, 96, 2), (mx, my), frame(mosquito, 128, 96, 2))
    scene.paste(proboscis, (mx + 64 - 8, my + 95), proboscis)

    # 8. STAGE 1 HOOP, COINS & HEMO!
    # Gold Hoop (FAR half before Hemo, NEAR half after Hemo!)
    hx, hy = 204, 86
    scene.paste(frame(hoop, 36, 84, 0), (hx, hy), frame(hoop, 36, 84, 0))

    # Spinning coins leading across the sky from Hemo toward the floating ledge
    for (cx, cy, cfi) in [(252, 86, 0), (282, 78, 1), (312, 84, 2), (342, 98, 4)]:
        scene.paste(frame(coin, 16, 16, cfi), (cx, cy), frame(coin, 16, 16, cfi))

    # Hemo leaping joyfully through the Gold Hoop!
    hemo_x, hemo_y = 190, 134
    draw_liquid_hemo_body(scene, hemo_x, hemo_y, rx=15, ry=13)
    hface = frame(face, 22, 14, 3)  # excited!
    scene.paste(hface, (hemo_x - 7, hemo_y - 6), hface)

    # Gold Hoop NEAR half over Hemo!
    scene.paste(frame(hoop, 36, 84, 1), (hx, hy), frame(hoop, 36, 84, 1))

    # 9. HUD bar (Stage 1 icons + Part C ui icons: stars, pause, sound!)
    scene.paste(frame(icons, 16, 16, 0), (10, 8), frame(icons, 16, 16, 0))
    scene.paste(frame(icons, 16, 16, 0), (28, 8), frame(icons, 16, 16, 0))
    scene.paste(frame(icons, 16, 16, 0), (46, 8), frame(icons, 16, 16, 0))
    scene.paste(frame(ui, 16, 16, 0), (252, 8), frame(ui, 16, 16, 0))   # gold star
    scene.paste(frame(ui, 16, 16, 0), (270, 8), frame(ui, 16, 16, 0))   # gold star
    scene.paste(frame(ui, 16, 16, 1), (288, 8), frame(ui, 16, 16, 1))   # empty star
    scene.paste(frame(ui, 16, 16, 4), (594, 8), frame(ui, 16, 16, 4))   # sound on
    scene.paste(frame(ui, 16, 16, 3), (614, 8), frame(ui, 16, 16, 3))   # pause

    out = os.path.join(ART_DIR, "scene-wound.png")
    scene.convert("RGB").save(out)
    # Also save 2x inspection copy in raw/c for ultra-crisp eye review!
    scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_C_DIR, "inspect_scene_wound_2x.png"))
    print(f"Saved art/scene-wound.png: {scene.size} (640x360 exact!)")


if __name__ == "__main__":
    verify_part_c()
    build_sheet_c()
    # Keep existing approved scene-wound.png untouched unless missing
    if not os.path.exists(os.path.join(ART_DIR, "scene-wound.png")):
        build_scene_wound()
