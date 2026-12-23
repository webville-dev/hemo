#!/usr/bin/env python3
"""Strict verification of all 24 Part A assets + generation of art/sheet-a.png, art/scene-veins.png, art/scene-heart.png."""

import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from palette_a import (
    ART_DIR,
    ASSETS_DIR,
    RAW_A_DIR,
    TRANS,
    rgba,
    C_OUTLINE,
    C_WHITE,
    C_BLUSH,
    C_RED_LT,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_RED_DEEP,
    V_SKY_MID,
    H_SKY_MID,
)

# Exact Part A specification table from art/STAGE-ASSETS.md
SPECS = [
    # (relpath under web/assets, frame_w, frame_h, num_frames, opaque)
    ("valve.png",         96,  40,  3, False),
    ("valve-weak.png",    96,  40,  3, False),
    ("muscle.png",        32,  64,  2, False),
    ("strep.png",         24,  24,  5, False),
    ("neutrophil.png",    56,  44,  4, False),
    ("door.png",          32,  96,  3, False),
    ("pump.png",          64,  40,  3, False),
    ("hookworm-head.png", 48,  48,  3, False),
    ("hookworm-body.png", 32,  32,  2, False),
    ("complement.png",    36,  36,  4, False),
    # Theme: veins
    ("veins/sky.png",    640, 360,  1, True),
    ("veins/far.png",    640, 720,  1, False),
    ("veins/near.png",   640, 720,  1, False),
    ("veins/bone.png",   256, 256,  1, True),
    ("veins/terrain.png", 32,  32, 12, False),
    ("veins/ledge.png",   32,  24,  3, False),
    ("veins/moss.png",    32,  24,  3, False),
    # Theme: heart
    ("heart/sky.png",    640, 360,  1, True),
    ("heart/far.png",   1280, 200,  1, False),
    ("heart/near.png",  1280, 280,  1, False),
    ("heart/bone.png",   256, 256,  1, True),
    ("heart/terrain.png", 32,  32, 12, False),
    ("heart/ledge.png",   32,  24,  3, False),
    ("heart/moss.png",    32,  24,  3, False),
]


def verify_all():
    print("=== STRICT PART A VERIFICATION ===")
    errors = []

    for rel, fw, fh, nf, opaque in SPECS:
        path = os.path.join(ASSETS_DIR, rel)
        if not os.path.exists(path):
            errors.append(f"Missing: {rel}")
            continue
        im = Image.open(path)
        exp_w, exp_h = fw * nf, fh
        if im.size != (exp_w, exp_h):
            errors.append(f"{rel}: size {im.size} != {(exp_w, exp_h)}")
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
            errors.append(f"{rel}: {bad_alpha} invalid alpha pixels")
        if len(colors) > 48:
            errors.append(f"{rel}: too many colors ({len(colors)})")

        for i in range(nf):
            fr = rgba_im.crop((i * fw, 0, (i + 1) * fw, fh))
            if rel.endswith("terrain.png") and i in (5, 6, 8):
                if fr.getbbox() is not None:
                    errors.append(f"{rel}: inside frame {i} must be fully transparent")
            else:
                if fr.getbbox() is None:
                    errors.append(f"{rel}: frame {i} is empty")

        # Grounding & geometry contract checks
        if rel in ("valve.png", "valve-weak.png"):
            f0 = rgba_im.crop((0, 0, 96, 40))
            # Check walkable top across center span x=14..82 is strictly at y=8!
            for x in range(14, 82):
                top_y = next((y for y in range(40) if f0.getpixel((x, y))[3] > 0), None)
                if top_y != 8:
                    errors.append(f"{rel} frame 0: walkable top at x={x} is y={top_y}, expected 8")
                    break
        elif rel == "strep.png":
            for fi in (0, 1, 2, 3):
                bb = rgba_im.crop((fi * 24, 0, (fi + 1) * 24, 24)).getbbox()
                if not bb or bb[3] != 24:
                    errors.append(f"strep.png frame {fi}: bottom {bb[3] if bb else None} != 24")
        elif rel == "neutrophil.png":
            for fi in (0, 1, 2):
                bb = rgba_im.crop((fi * 56, 0, (fi + 1) * 56, 44)).getbbox()
                if not bb or bb[3] != 44:
                    errors.append(f"neutrophil.png frame {fi}: bottom {bb[3] if bb else None} != 44")
        elif rel == "pump.png":
            for fi in (0, 1, 2):
                bb = rgba_im.crop((fi * 64, 0, (fi + 1) * 64, 40)).getbbox()
                if not bb or bb[3] != 40:
                    errors.append(f"pump.png frame {fi}: bottom {bb[3] if bb else None} != 40")
        elif rel == "door.png":
            bb0 = rgba_im.crop((0, 0, 32, 96)).getbbox()
            if not bb0 or bb0[1] != 0 or bb0[3] != 96:
                errors.append(f"door.png frame 0: vertical span {bb0} must cover 0..96")
        elif rel.endswith("moss.png"):
            for fi in (0, 1, 2):
                bb = rgba_im.crop((fi * 32, 0, (fi + 1) * 32, 24)).getbbox()
                if not bb or bb[3] != 24:
                    errors.append(f"{rel} frame {fi}: bottom {bb[3] if bb else None} != 24")
        elif rel == "veins/near.png":
            # Verify open middle third!
            mid_opaque = sum(
                1 for y in range(720) for x in range(230, 410)
                if rgba_im.getpixel((x, y))[3] > 0
            )
            if mid_opaque > 0:
                errors.append(f"veins/near.png: middle third has {mid_opaque} opaque pixels")

        print(f"  PASS  {rel:22s}  {exp_w:4d}x{exp_h:<3d}  ({nf:2d} x {fw}x{fh})  colors={len(colors):2d}  alpha={'opaque' if opaque else '1-bit'}")

    # Seam continuity checks!
    for rel, axis in [
        ("muscle.png", "v"),
        ("veins/far.png", "v"),
        ("veins/near.png", "v"),
        ("heart/far.png", "h"),
        ("heart/near.png", "h"),
    ]:
        im = Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGBA")
        w, h = im.size
        if axis == "v":
            # Compare silhouette presence between row 0 and row h-1
            diff = sum(1 for x in range(w) if (im.getpixel((x, 0))[3] > 0) != (im.getpixel((x, h - 1))[3] > 0))
            print(f"  SEAM  {rel:22s}  vertical silhouette diffs: {diff}/{w} px")
            if diff > 10:
                errors.append(f"{rel}: vertical wrap silhouette mismatch ({diff}px)")
        else:
            t0 = next((y for y in range(h) if im.getpixel((0, y))[3] > 0), h)
            t1 = next((y for y in range(h) if im.getpixel((w - 1, y))[3] > 0), h)
            print(f"  SEAM  {rel:22s}  horiz wrap top delta: {abs(t0 - t1)} px (y={t1} -> y={t0})")
            if abs(t0 - t1) > 4:
                errors.append(f"{rel}: horiz wrap top delta={abs(t0 - t1)}px")

    if errors:
        print("\nFAILURES:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"\nALL {len(SPECS)} PART A FILES PASSED 100% OF SPEC CHECKS!")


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
# BUILD art/sheet-a.png (all Part A sprites enlarged 3x on plain mid-tone, labelled)
# ==============================================================================
def build_sheet_a():
    BG = (118, 108, 120)
    CARD = (132, 122, 134)
    BORDER = (84, 74, 88)
    HEADER_COL = (254, 241, 204)
    LABEL_COL = (255, 254, 247)

    font_title = load_font(20)
    font_sec = load_font(15)
    font_lbl = load_font(12)

    SCALE = 3
    MARGIN = 24
    GAP_X = 22
    GAP_Y = 20

    rows = [
        ("VEINS SPRITES (3x NEAREST-NEIGHBOUR)", [
            ("valve.png",      "valve.png  96x40 x3  (closed y=8, half, open)"),
            ("muscle.png",     "muscle.png  32x64 x2  (relaxed, squeezing)"),
        ]),
        (None, [
            ("valve-weak.png", "valve-weak.png  96x40 x3  (thinner + amber rim)"),
            ("strep.png",      "strep.png  24x24 x5  (head 1-2, body 1-2, pop)"),
        ]),
        (None, [
            ("neutrophil.png", "neutrophil.png  56x44 x4  (rest, squash, stretch, air)"),
        ]),
        ("HEART SPRITES (3x NEAREST-NEIGHBOUR)", [
            ("pump.png",          "pump.png  64x40 x3  (rest, charged glow, fired)"),
            ("complement.png",    "complement.png  36x36 x4  (golden protein ring)"),
        ]),
        (None, [
            ("door.png",          "door.png  32x96 x3  (closed, half, open)"),
            ("hookworm-head.png", "hookworm-head.png  48x48 x3  (normal, open, hurt)"),
            ("hookworm-body.png", "hookworm-body.png  32x32 x2  (segment, tail)"),
        ]),
        ("VEINS THEME TILES (3x NEAREST-NEIGHBOUR)", [
            ("veins/terrain.png", "veins/terrain.png  32x32 x12 edge overlay"),
        ]),
        (None, [
            ("veins/ledge.png",   "veins/ledge.png  32x24 x3  (left, mid, right)"),
            ("veins/moss.png",    "veins/moss.png  32x24 x3  (seafoam tufts)"),
        ]),
        ("HEART THEME TILES (3x NEAREST-NEIGHBOUR)", [
            ("heart/terrain.png", "heart/terrain.png  32x32 x12 edge overlay"),
        ]),
        (None, [
            ("heart/ledge.png",   "heart/ledge.png  32x24 x3  (left, mid, right)"),
            ("heart/moss.png",    "heart/moss.png  32x24 x3  (golden ornaments)"),
        ]),
    ]

    SHEET_W = 1328
    y_cursor = MARGIN + 42

    row_layouts = []
    for sec_title, items in rows:
        if sec_title:
            y_cursor += 30
        max_h = 0
        placed = []
        x_cursor = MARGIN
        for rel, label in items:
            im = Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGBA")
            up = im.resize((im.width * SCALE, im.height * SCALE), Image.Resampling.NEAREST)
            card_w = max(up.width + 16, len(label) * 7 + 20)
            card_h = up.height + 34
            placed.append((x_cursor, card_w, card_h, up, label))
            x_cursor += card_w + GAP_X
            max_h = max(max_h, card_h)
        row_layouts.append((sec_title, y_cursor, max_h, placed))
        y_cursor += max_h + GAP_Y

    # Add compact 1x previews of bone.png + backdrop layers for both themes at bottom
    bg_y = y_cursor + 12
    total_h = bg_y + 34 + 300 + 230 + 310 + MARGIN

    canvas = Image.new("RGB", (SHEET_W, total_h), BG)
    d = ImageDraw.Draw(canvas)

    d.text((MARGIN, MARGIN), "PART A — VEINS & HEART ASSET SHEET (ALL SPRITES 3x NEAREST-NEIGHBOUR)", fill=HEADER_COL, font=font_title)

    for sec_title, ry, max_h, placed in row_layouts:
        if sec_title:
            d.text((MARGIN, ry - 24), sec_title, fill=HEADER_COL, font=font_sec)
            d.line([(MARGIN, ry - 5), (SHEET_W - MARGIN, ry - 5)], fill=BORDER)
        for (cx, cw, ch, up, label) in placed:
            d.rectangle([cx, ry, cx + cw, ry + ch], fill=CARD, outline=BORDER)
            d.text((cx + 8, ry + 6), label, fill=LABEL_COL, font=font_lbl)
            canvas.paste(up, (cx + 8, ry + 26), up)

    # Seamless bone.png tiles + vertical Veins backdrop previews (0.375x -> 240x270)
    d.text((MARGIN, bg_y), "THEME GROUND TEXTURES (1x) & VEINS VERTICAL BACKDROPS (640x720)", fill=HEADER_COL, font=font_sec)
    d.line([(MARGIN, bg_y + 20), (SHEET_W - MARGIN, bg_y + 20)], fill=BORDER)
    by = bg_y + 30

    vb = Image.open(os.path.join(ASSETS_DIR, "veins/bone.png")).convert("RGB")
    hb = Image.open(os.path.join(ASSETS_DIR, "heart/bone.png")).convert("RGB")
    for idx, (im_b, lbl) in enumerate([
        (vb, "veins/bone.png  256x256 seamless"),
        (hb, "heart/bone.png  256x256 seamless"),
    ]):
        bx = MARGIN + idx * 290
        d.rectangle([bx, by, bx + 272, by + 286], fill=CARD, outline=BORDER)
        d.text((bx + 8, by + 6), lbl, fill=LABEL_COL, font=font_lbl)
        canvas.paste(im_b, (bx + 8, by + 24))

    # Veins far & near vertical thumbnails side by side
    vf = Image.open(os.path.join(ASSETS_DIR, "veins/far.png")).convert("RGBA")
    vn = Image.open(os.path.join(ASSETS_DIR, "veins/near.png")).convert("RGBA")
    vs = Image.open(os.path.join(ASSETS_DIR, "veins/sky.png")).convert("RGB")
    for idx, (layer, lbl) in enumerate([
        (vf, "veins/far.png  640x720 (0.35x)"),
        (vn, "veins/near.png  640x720 (0.35x)"),
    ]):
        comp = Image.new("RGB", (640, 720), V_SKY_MID)
        comp.paste(vs, (0, 0)); comp.paste(vs, (0, 360))
        comp.paste(layer, (0, 0), layer)
        thumb = comp.resize((224, 252), Image.Resampling.NEAREST)
        tx = MARGIN + 590 + idx * 254
        d.rectangle([tx, by, tx + 240, by + 286], fill=CARD, outline=BORDER)
        d.text((tx + 8, by + 6), lbl, fill=LABEL_COL, font=font_lbl)
        canvas.paste(thumb, (tx + 8, by + 26))

    by += 302
    # Heart far (1280x200 at 1x) & Heart near (1280x280 at 1x)
    hf = Image.open(os.path.join(ASSETS_DIR, "heart/far.png")).convert("RGBA")
    hn = Image.open(os.path.join(ASSETS_DIR, "heart/near.png")).convert("RGBA")
    d.rectangle([MARGIN - 4, by - 22, MARGIN + 1280 + 4, by + 204], fill=CARD, outline=BORDER)
    d.text((MARGIN + 4, by - 18), "heart/far.png  1280x200 non-mirrored seamless (1x)", fill=LABEL_COL, font=font_lbl)
    hf_bg = Image.new("RGB", (1280, 200), H_SKY_MID)
    hf_bg.paste(hf, (0, 0), hf)
    canvas.paste(hf_bg, (MARGIN, by))

    by += 232
    d.rectangle([MARGIN - 4, by - 22, MARGIN + 1280 + 4, by + 284], fill=CARD, outline=BORDER)
    d.text((MARGIN + 4, by - 18), "heart/near.png  1280x280 non-mirrored seamless (1x)", fill=LABEL_COL, font=font_lbl)
    hn_bg = Image.new("RGB", (1280, 280), H_SKY_MID)
    hn_bg.paste(hn, (0, 0), hn)
    canvas.paste(hn_bg, (MARGIN, by))

    out = os.path.join(ART_DIR, "sheet-a.png")
    canvas.save(out)
    print("Saved sheet-a.png:", canvas.size, out)


# ==============================================================================
# SHARED HELPER: Draw Hemo (dark red before lungs!) + Stage 1 face.png
# ==============================================================================
def draw_hemo(scene: Image.Image, cx: int, cy: int, face_idx: int = 3, dark_red: bool = True, leap_tail: bool = False):
    """Draw procedural liquid Hemo body (dark red in veins/heart, matching STAGES.md) + Stage 1 face.png."""
    w, h = scene.size
    rx, ry = 14, 13
    c_main = C_RED_DK if dark_red else C_RED
    c_mid  = C_RED_DEEP if dark_red else C_RED_MID
    c_hi   = C_RED if dark_red else C_RED_LT

    mask = set()
    for dy in range(-ry - 2, ry + 3):
        for dx in range(-rx - (12 if leap_tail else 2), rx + 3):
            x, y = cx + dx, cy + dy
            in_main = (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0
            in_tail = False
            if leap_tail and -rx - 10 <= dx <= -4:
                t = (-dx - 4) / (rx + 6.0)
                tail_cy = 3.5 * t + 2.0 * t * t
                tail_r = (ry * 0.68) * ((1.0 - t) ** 1.15)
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
            if dy > ry * 0.45 or dx > rx * 0.7:
                col = c_mid
            elif dy < -ry * 0.42 and dx < 2:
                col = c_hi
            else:
                col = c_main
            scene.putpixel((x, y), rgba(col))

    # Glossy white highlight dot on upper-left
    for (hx, hy) in [(-6, -7), (-5, -7), (-4, -7), (-7, -6), (-6, -6), (-5, -6), (-8, -5), (-7, -5)]:
        if (cx + hx, cy + hy) in mask:
            scene.putpixel((cx + hx, cy + hy), rgba(C_WHITE))

    face_sheet = Image.open(os.path.join(ASSETS_DIR, "face.png")).convert("RGBA")
    f_im = face_sheet.crop((face_idx * 22, 0, (face_idx + 1) * 22, 14))
    scene.paste(f_im, (cx - 8, cy - 6), f_im)


def draw_ground_grid(scene: Image.Image, grid: list[list[int]], bone: Image.Image, terrain: Image.Image, ox: int = 0, oy: int = 0):
    """Exact replica of web/src/scene.ts drawBone() + trimBone()!"""
    W, H = scene.size
    rows = len(grid)
    cols = len(grid[0])

    def is_solid(c, r):
        return 0 <= r < rows and 0 <= c < cols and grid[r][c] == 1

    def pick(c, r, n):
        return abs((c * 73856093) ^ (r * 19349663)) % n

    def tframe(c, r):
        left = is_solid(c - 1, r)
        right = is_solid(c + 1, r)
        if not is_solid(c, r - 1):
            return 0 if not left else (3 if not right else 1 + pick(c, r, 2))
        if not is_solid(c, r + 1):
            return 9 if not left else (11 if not right else 10)
        if not left:
            return 4
        return [5, 6, 8][pick(c, r, 3)] if right else 7

    for r in range(rows):
        for c in range(cols):
            if not is_solid(c, r):
                continue
            gx, gy = ox + c * 32, oy + r * 32
            tid = tframe(c, r)
            ov = terrain.crop((tid * 32, 0, (tid + 1) * 32, 32))
            for ty in range(32):
                py = gy + ty
                if not (0 <= py < H):
                    continue
                by = py % 256
                for tx in range(32):
                    px = gx + tx
                    if not (0 <= px < W):
                        continue
                    bx = px % 256
                    scene.putpixel((px, py), bone.getpixel((bx, by)))
            scene.paste(ov, (gx, gy), ov)


# ==============================================================================
# BUILD art/scene-veins.png (640x360 exact, made ONLY from finished files + Stage 1 Hemo/coin/hoop)
# ==============================================================================
def build_scene_veins():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    def load(rel):
        return Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGBA")

    def frame(im, fw, fh, idx):
        return im.crop((idx * fw, 0, (idx + 1) * fw, fh))

    sky = load("veins/sky.png")
    far = load("veins/far.png")
    near = load("veins/near.png")
    bone = load("veins/bone.png")
    terrain = load("veins/terrain.png")
    ledge = load("veins/ledge.png")
    moss = load("veins/moss.png")

    valve = load("valve.png")
    valve_weak = load("valve-weak.png")
    muscle = load("muscle.png")
    strep = load("strep.png")
    neut = load("neutrophil.png")
    coin = load("coin.png")
    hoop = load("hoop.png")

    # 1. Backdrop stack: sky -> far (640x360 window of 640x720) -> near (640x360 window of 640x720)
    scene.paste(sky, (0, 0))
    fv = far.crop((0, 140, 640, 500))
    scene.paste(fv, (0, 0), fv)
    nv = near.crop((0, 90, 640, 450))
    scene.paste(nv, (0, 0), nv)

    # 2. Vein canyon vertical climb terrain (20 cols x 12 rows, oy=-24 -> row 10 top = y=296, row 5 top = y=136!)
    # Every valve spans cleanly between two solid rock walls!
    grid = [[0] * 20 for _ in range(12)]
    # Left tall canyon wall (cols 0..1 full height) + lower shelf (rows 8..11, cols 2..4 -> right wall at x=160)
    for r in range(12):
        grid[r][0] = 1; grid[r][1] = 1
    for r in range(8, 12):
        for c in range(2, 5):
            grid[r][c] = 1
    # Upper-left rock perch (rows 4..5, cols 2..4 -> top y=104, right wall at x=160)
    for r in range(4, 6):
        for c in range(2, 5):
            grid[r][c] = 1
    # Central mid-upper rock pillar/island (rows 4..5, cols 8..9 -> x=256..320, anchoring BOTH upper valves!)
    for r in range(4, 6):
        grid[r][8] = 1; grid[r][9] = 1
    # Right canyon wall (cols 18..19 full height) + mid-upper terrace (rows 5..6, cols 13..17 -> left wall at x=416!)
    # + lower right floor (rows 10..11, cols 8..17 -> left wall at x=256!)
    for r in range(12):
        grid[r][18] = 1; grid[r][19] = 1
    for r in range(5, 7):
        for c in range(13, 18):
            grid[r][c] = 1
    for r in range(10, 12):
        for c in range(8, 18):
            grid[r][c] = 1

    draw_ground_grid(scene, grid, bone, terrain, ox=0, oy=-24)

    # 3. Wall Muscles (muscle.png) bulging seamlessly from left canyon wall (x=64)!
    m_sq = frame(muscle, 32, 64, 1)
    m_rx = frame(muscle, 32, 64, 0)
    scene.paste(m_sq, (64, 168), m_sq)
    scene.paste(m_rx, (64, 0), m_rx)

    # 4. Floating canyon ledge (veins/ledge.png) in mid-left shaft (3-wide at x=176, y=200)
    ll, lm, lr = frame(ledge, 32, 24, 0), frame(ledge, 32, 24, 1), frame(ledge, 32, 24, 2)
    scene.paste(ll, (176, 200), ll)
    scene.paste(lm, (208, 200), lm)
    scene.paste(lr, (240, 200), lr)

    # 5. Vein Valves — ALL THREE anchored cleanly between solid rock walls!
    # Lower sturdy valve closed (x=160..256 between col 4 and col 8, walkable top at y=296 -> paste y=288!)
    v_closed = frame(valve, 96, 40, 0)
    scene.paste(v_closed, (160, 288), v_closed)
    # Upper-left weak amber-rimmed valve closed (x=160..256 between col 4 and col 8, walkable top at y=104 -> paste y=96!)
    vw_closed = frame(valve_weak, 96, 40, 0)
    scene.paste(vw_closed, (160, 96), vw_closed)
    # Upper-right sturdy valve HALF-OPEN (x=320..416 between central island col 9 and right terrace col 13, y=128!)
    v_half = frame(valve, 96, 40, 1)
    scene.paste(v_half, (320, 128), v_half)

    # 6. Vein Moss tufts (veins/moss.png) anchored cleanly on ledges!
    m0, m1, m2 = frame(moss, 32, 24, 0), frame(moss, 32, 24, 1), frame(moss, 32, 24, 2)
    scene.paste(m0, (98, 232 - 23), m0)
    scene.paste(m1, (526, 296 - 23), m1)
    scene.paste(m2, (74, 104 - 23), m2)

    # 7. Strep chain crawling along the right mid-upper terrace (y=136 -> bottom at 136 -> paste at y=112)!
    s_head = frame(strep, 24, 24, 0)
    s_b1 = frame(strep, 24, 24, 2)
    s_b2 = frame(strep, 24, 24, 3)
    scene.paste(s_b2, (426, 112), s_b2)
    scene.paste(s_b1, (443, 112), s_b1)
    scene.paste(s_b2, (460, 112), s_b2)
    scene.paste(s_head, (478, 112), s_head)

    # 8. Gold Oxygen Hoop (FAR half) & spinning Iron Coins rising up the open central shaft!
    gf = frame(hoop, 36, 84, 0)
    gn = frame(hoop, 36, 84, 1)
    hx, hy = 352, 18
    scene.paste(gf, (hx, hy), gf)
    for cx, cy, fi in [(280, 74, 0), (312, 62, 1), (344, 52, 2), (402, 54, 4)]:
        cf = frame(coin, 16, 16, fi)
        scene.paste(cf, (cx, cy), cf)

    # 9. Friendly Neutrophil carrying dark-red Hemo up the wide open central chasm (x=330, y=224 -> plenty of headroom!)
    n_air = frame(neut, 56, 44, 3)
    nx, ny = 330, 224
    scene.paste(n_air, (nx, ny), n_air)
    draw_hemo(scene, nx + 26, ny - 6, face_idx=2, dark_red=True, leap_tail=False)

    # Gold hoop NEAR half drawn on top
    scene.paste(gn, (hx, hy), gn)

    # Second resting neutrophil on lower-right floor (x=442, y=296-44=252)
    n_rest = frame(neut, 56, 44, 0)
    scene.paste(n_rest, (442, 252), n_rest)

    out = os.path.join(ART_DIR, "scene-veins.png")
    scene.convert("RGB").save(out)
    # Also save 2x inspection in art/raw/a/ so we can inspect every pixel!
    scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_A_DIR, "inspect_scene_veins_2x.png"))
    print("Saved scene-veins.png:", scene.size, out)


# ==============================================================================
# BUILD art/scene-heart.png (640x360 exact, made ONLY from finished files + Stage 1 Hemo/coin/hoop)
# ==============================================================================
def build_scene_heart():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    def load(rel):
        return Image.open(os.path.join(ASSETS_DIR, rel)).convert("RGBA")

    def frame(im, fw, fh, idx):
        return im.crop((idx * fw, 0, (idx + 1) * fw, fh))

    sky = load("heart/sky.png")
    far = load("heart/far.png")
    near = load("heart/near.png")
    bone = load("heart/bone.png")
    terrain = load("heart/terrain.png")
    ledge = load("heart/ledge.png")
    moss = load("heart/moss.png")

    door = load("door.png")
    pump = load("pump.png")
    hw_head = load("hookworm-head.png")
    hw_body = load("hookworm-body.png")
    comp = load("complement.png")
    coin = load("coin.png")
    hoop = load("hoop.png")

    # 1. Backdrop stack: sky (round windows + sunbeams!) -> far (golden nave + rose window!) -> near (tendon organ pipes!)
    scene.paste(sky, (0, 0))
    fv = far.crop((570, 0, 1210, 200))
    scene.paste(fv, (0, H - 200), fv)
    nv = near.crop((610, 0, 1250, 280))
    scene.paste(nv, (0, H - 280), nv)

    # 2. Cathedral floor + stepped gallery + ceiling arch for heart valve door!
    # 20 cols x 12 rows, oy=-24 -> row 10 top = y=296, row 7 top = y=200 (right gallery),
    # ceiling lintel over door at cols 16..19, rows 0..3 (bottom at row 4 = y=104 -> 96px tall door sits y=104..200 EXACTLY!)
    grid = [[0] * 20 for _ in range(12)]
    # Left cathedral dais (cols 0..3, rows 9..11 -> top at y=264)
    for r in range(9, 12):
        for c in range(0, 4):
            grid[r][c] = 1
    # Main grand cathedral hall floor (cols 4..15, rows 10..11 -> top at y=296)
    for r in range(10, 12):
        for c in range(4, 16):
            grid[r][c] = 1
    # Right elevated chamber floor (cols 16..19, rows 7..11 -> top at y=200!)
    for r in range(7, 12):
        for c in range(16, 20):
            grid[r][c] = 1
    # Upper cathedral lintel arch over the heart valve door (cols 16..19, rows 0..3 -> bottom at y=104!)
    for r in range(0, 4):
        for c in range(16, 20):
            grid[r][c] = 1

    draw_ground_grid(scene, grid, bone, terrain, ox=0, oy=-24)

    # 3. Floating cathedral balcony ledge (heart/ledge.png, 3-wide at x=256, y=184)
    ll, lm, lr = frame(ledge, 32, 24, 0), frame(ledge, 32, 24, 1), frame(ledge, 32, 24, 2)
    scene.paste(ll, (246, 184), ll)
    scene.paste(lm, (278, 184), lm)
    scene.paste(lr, (310, 184), lr)

    # 4. Golden cathedral ornaments (heart/moss.png)
    m0, m1, m2 = frame(moss, 32, 24, 0), frame(moss, 32, 24, 1), frame(moss, 32, 24, 2)
    scene.paste(m0, (12, 264 - 23), m0)
    scene.paste(m1, (226, 296 - 23), m1)
    scene.paste(m2, (466, 296 - 23), m2)

    # 5. Heart Valve Door (door.png, 32x96) fitted floor-to-ceiling at x=530, y=104..200!
    # Show Frame 0 (closed) or Frame 1 (half-open): Frame 0 shows the iconic golden heart clasp & full solid barrier!
    d_closed = frame(door, 32, 96, 0)
    scene.paste(d_closed, (532, 104), d_closed)

    # 6. Heartbeat Floor Pumps (pump.png, 64x40)!
    # Left pump on main floor FIRED (sprung up frame 2, x=142, y=296-40=256) having just launched Hemo!
    # Right pump CHARGED & GLOWING (frame 1, x=382, y=296-40=256) pulsing on the "lub" beat!
    p_fired = frame(pump, 64, 40, 2)
    p_charged = frame(pump, 64, 40, 1)
    scene.paste(p_fired, (142, 256), p_fired)
    scene.paste(p_charged, (382, 256), p_charged)

    # 7. Complement Invincibility Power-Up (complement.png, 36x36) hovering above the floating balcony!
    c0 = frame(comp, 36, 36, 0)
    scene.paste(c0, (276, 134), c0)

    # 8. Gold Oxygen Hoop (FAR half) & spinning Iron Coin arc!
    gf = frame(hoop, 36, 84, 0)
    gn = frame(hoop, 36, 84, 1)
    hx, hy = 212, 62
    scene.paste(gf, (hx, hy), gf)
    for cx, cy, fi in [(164, 140, 0), (186, 106, 1), (258, 76, 2), (294, 86, 4)]:
        cf = frame(coin, 16, 16, fi)
        scene.paste(cf, (cx, cy), cf)

    # 9. Dark-red Hemo launching joyfully off the fired pump through the Gold Hoop!
    draw_hemo(scene, 202, 112, face_idx=3, dark_red=True, leap_tail=True)
    scene.paste(gn, (hx, hy), gn)

    # 10. Boss HOOKWORM arcing mischievously across the central cathedral hall!
    # Tail tip -> 4 curving round body segments -> mischievous mouth-open Head!
    seg = frame(hw_body, 32, 32, 0)
    tail = frame(hw_body, 32, 32, 1)
    head_open = frame(hw_head, 48, 48, 1)
    # Draw tail-to-head so front segments overlap cleanly toward the head!
    worm_pts = [
        (338, 132, tail),
        (356, 122, seg),
        (376, 112, seg),
        (398, 108, seg),
        (420, 114, seg),
    ]
    for (wx, wy, wspr) in worm_pts:
        scene.paste(wspr, (wx - wspr.width // 2, wy - wspr.height // 2), wspr)
    scene.paste(head_open, (446 - 24, 126 - 24), head_open)

    out = os.path.join(ART_DIR, "scene-heart.png")
    scene.convert("RGB").save(out)
    scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST).save(os.path.join(RAW_A_DIR, "inspect_scene_heart_2x.png"))
    print("Saved scene-heart.png:", scene.size, out)


if __name__ == "__main__":
    verify_all()
    build_sheet_a()
    build_scene_veins()
    build_scene_heart()
