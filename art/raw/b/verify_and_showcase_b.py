#!/usr/bin/env python3
"""Strict verification of all 30 Part B assets + build art/sheet-b.png & art/scene-{lungs,arteries,capillaries}.png."""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from part_b_util import (
    ART_DIR,
    ASSETS_DIR,
    RAW_B_DIR,
    TRANS,
    rgba,
    C_OUTLINE,
    C_WHITE,
    C_RED,
    C_RED_MID,
    C_RED_DK,
    C_BLUSH,
)

# All 9 Part B sprites + 3x7 = 21 theme files = 30 exact Part B assets in web/assets/
SPRITE_SPECS = [
    # (filename, fw, fh, nframes, opaque, grounded, flat_top_y, desc)
    ("balloon.png",   64, 48, 3, False, True,  None, "breathed out, breathed in, pressed"),
    ("bubble.png",    64, 32, 3, False, False, 4,    "flat top y=4: solid, wobbling, popping"),
    ("oxygen.png",    96, 96, 2, False, True,  None, "full of oxygen, spent"),
    ("virus.png",     40, 40, 3, False, False, None, "floating 1, floating 2, popping (centred)"),
    ("bcell.png",     40, 40, 2, False, True,  None, "holding antibodies, blinking"),
    ("antibody.png",  20, 20, 2, False, False, None, "flying Y-shaped, turning (centred)"),
    ("clot.png",      96, 96, 1, False, False, None, "rolling boulder, round & centred"),
    ("malaria.png",   44, 36, 4, False, False, None, "flying 1-3, popping (centred)"),
    ("redcell.png",   64, 32, 3, False, False, 4,    "flat top y=4: gliding 1-2, carrying"),
]

THEME_NAMES = ["lungs", "arteries", "capillaries"]
THEME_SPECS = [
    ("sky.png",      640, 360,  1, True),
    ("far.png",     1280, 200,  1, False),
    ("near.png",    1280, 280,  1, False),
    ("bone.png",     256, 256,  1, True),
    ("terrain.png",   32,  32, 12, False),
    ("ledge.png",     32,  24,  3, False),
    ("moss.png",      32,  24,  3, False),
]


def col_top_y(im: Image.Image, col: int) -> int:
    for y in range(im.height):
        if im.getpixel((col, y))[3] > 0:
            return y
    return im.height


def verify_all_b():
    print("=== STRICT PART B ASSET VERIFICATION (30 FILES) ===")
    errors = []

    # 1. Verify all 9 Part B sprites
    for fn, fw, fh, nf, opaque, grounded, flat_y, _ in SPRITE_SPECS:
        path = os.path.join(ASSETS_DIR, fn)
        if not os.path.exists(path):
            errors.append(f"MISSING sprite: {fn}")
            continue
        im = Image.open(path)
        exp = (fw * nf, fh)
        if im.size != exp:
            errors.append(f"{fn}: size {im.size} != {exp}")
            continue
        rgba_im = im.convert("RGBA")
        data = list(rgba_im.get_flattened_data() if hasattr(rgba_im, "get_flattened_data") else rgba_im.getdata())
        bad_a = sum(1 for _, _, _, a in data if (a != 255 if opaque else a not in (0, 255)))
        if bad_a:
            errors.append(f"{fn}: {bad_a} invalid alpha pixels")
        colors = {(r, g, b) for r, g, b, a in data if a == 255}
        for fi in range(nf):
            fr = rgba_im.crop((fi * fw, 0, (fi + 1) * fw, fh))
            bb = fr.getbbox()
            if bb is None:
                errors.append(f"{fn} frame {fi}: empty")
            else:
                if grounded and bb[3] != fh:
                    errors.append(f"{fn} frame {fi}: bottom y={bb[3]} != {fh}")
                if flat_y is not None and fi in (0, 1) and bb[1] != flat_y:
                    errors.append(f"{fn} frame {fi}: flat top y={bb[1]} != {flat_y}")
        print(f"  PASS  {fn:24s} {exp[0]:4d}x{exp[1]:<3d} ({nf:2d}x {fw}x{fh}) colors={len(colors):2d}")

    # 2. Verify all 3 themes x 7 files
    for theme in THEME_NAMES:
        tdir = os.path.join(ASSETS_DIR, theme)
        for fn, fw, fh, nf, opaque in THEME_SPECS:
            rel = f"{theme}/{fn}"
            path = os.path.join(tdir, fn)
            if not os.path.exists(path):
                errors.append(f"MISSING theme file: {rel}")
                continue
            im = Image.open(path)
            exp = (fw * nf, fh)
            if im.size != exp:
                errors.append(f"{rel}: size {im.size} != {exp}")
                continue
            rgba_im = im.convert("RGBA")
            data = list(rgba_im.get_flattened_data() if hasattr(rgba_im, "get_flattened_data") else rgba_im.getdata())
            bad_a = sum(1 for _, _, _, a in data if (a != 255 if opaque else a not in (0, 255)))
            if bad_a:
                errors.append(f"{rel}: {bad_a} invalid alpha pixels")
            colors = {(r, g, b) for r, g, b, a in data if a == 255}
            for fi in range(nf):
                fr = rgba_im.crop((fi * fw, 0, (fi + 1) * fw, fh))
                bb = fr.getbbox()
                if fn == "terrain.png" and fi in (5, 6, 8):
                    if bb is not None:
                        errors.append(f"{rel} frame {fi}: inside tile must be transparent!")
                else:
                    if bb is None:
                        errors.append(f"{rel} frame {fi}: empty")
                    if fn == "moss.png" and bb and bb[3] != fh:
                        errors.append(f"{rel} frame {fi}: moss bottom y={bb[3]} != {fh}")
            # Wrap seam check on far.png and near.png
            if fn in ("far.png", "near.png"):
                t0, t1 = col_top_y(rgba_im, 0), col_top_y(rgba_im, rgba_im.width - 1)
                if abs(t0 - t1) > 3:
                    errors.append(f"{rel}: horizontal seam ridge delta={abs(t0 - t1)}px")
            print(f"  PASS  {rel:24s} {exp[0]:4d}x{exp[1]:<3d} ({nf:2d}x {fw}x{fh}) colors={len(colors):2d}")

    if errors:
        print("\nFAILURES:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("\nALL 30 PART B FILES PASSED 100% OF BRIEF CHECKS!")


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
# BUILD art/sheet-b.png (all Part B sprites enlarged 3x on plain mid-tone, labelled, plus theme showcase!)
# ==============================================================================
def build_sheet_b():
    BG = (118, 108, 118)
    CARD = (132, 122, 132)
    BORDER = (86, 76, 88)
    HEADER_COL = (254, 241, 204)
    LABEL_COL = (255, 254, 247)
    SUB_COL = (224, 212, 224)

    font_title = load_font(20)
    font_sec = load_font(15)
    font_lbl = load_font(12)

    SCALE = 3
    MARGIN = 24
    GAP_X = 20
    GAP_Y = 20
    SHEET_W = 1328

    sprite_rows = [
        ("PART B SPRITES — LUNGS (3x NEAREST-NEIGHBOUR)", [
            ("balloon.png",  "balloon.png  64x48 x3  (out, in, pressed)"),
            ("bubble.png",   "bubble.png  64x32 x3  (flat top y=4: solid, wobble, pop)"),
        ]),
        (None, [
            ("oxygen.png",   "oxygen.png  96x96 x2  (full of oxygen, spent)"),
            ("virus.png",    "virus.png  40x40 x3  (float 1, float 2, pop)"),
            ("bcell.png",    "bcell.png  40x40 x2  (holding Y, blink)"),
        ]),
        (None, [
            ("antibody.png", "antibody.png  20x20 x2  (turning)"),
        ]),
        ("PART B SPRITES — ARTERIES & CAPILLARIES (3x NEAREST-NEIGHBOUR)", [
            ("clot.png",     "clot.png  96x96 x1  (round & centred)"),
            ("malaria.png",  "malaria.png  44x36 x4  (fly 1-3, pop)"),
        ]),
        (None, [
            ("redcell.png",  "redcell.png  64x32 x3  (flat top y=4: glide 1-2, carrying)"),
        ]),
    ]

    # Measure layout height for sprites + 3 themes tiles/ledges/moss at 3x!
    y = MARGIN + 40
    layouts = []
    for sec, items in sprite_rows:
        if sec:
            y += 28
        max_h = 0
        placed = []
        x = MARGIN
        for fn, lbl in items:
            im = Image.open(os.path.join(ASSETS_DIR, fn)).convert("RGBA")
            up = im.resize((im.width * SCALE, im.height * SCALE), Image.Resampling.NEAREST)
            cw = max(up.width + 16, len(lbl) * 7 + 18)
            ch = up.height + 34
            placed.append((x, cw, ch, up, lbl))
            x += cw + GAP_X
            max_h = max(max_h, ch)
        layouts.append((sec, y, max_h, placed))
        y += max_h + GAP_Y

    # Add 3 Theme strips (terrain 3x + ledge 3x + moss 3x + bone 1x preview per theme!)
    theme_sec_y = y + 12
    per_theme_h = 32 * 3 + 34 + 14 + 160 + 24  # terrain row + ledge/moss/bone row
    total_h = theme_sec_y + 34 + len(THEME_NAMES) * per_theme_h + MARGIN

    canvas = Image.new("RGB", (SHEET_W, total_h), BG)
    d = ImageDraw.Draw(canvas)

    d.text((MARGIN, MARGIN), "PART B — ASSET SHEET (SPRITES & THEME TILES 3x NEAREST-NEIGHBOUR)", fill=HEADER_COL, font=font_title)

    for sec, ry, max_h, placed in layouts:
        if sec:
            d.text((MARGIN, ry - 24), sec, fill=HEADER_COL, font=font_sec)
            d.line([(MARGIN, ry - 5), (SHEET_W - MARGIN, ry - 5)], fill=BORDER)
        for (cx, cw, ch, up, lbl) in placed:
            d.rectangle([cx, ry, cx + cw, ry + ch], fill=CARD, outline=BORDER)
            d.text((cx + 8, ry + 6), lbl, fill=LABEL_COL, font=font_lbl)
            canvas.paste(up, (cx + 8, ry + 26), up)

    # Theme kit rows (lungs, arteries, capillaries)
    ty = theme_sec_y
    d.text((MARGIN, ty), "PART B THEMES — TERRAIN, LEDGE, MOSS (3x) & GROUND FILL + SKY PREVIEW", fill=HEADER_COL, font=font_sec)
    d.line([(MARGIN, ty + 20), (SHEET_W - MARGIN, ty + 20)], fill=BORDER)
    ty += 34

    for theme in THEME_NAMES:
        tdir = os.path.join(ASSETS_DIR, theme)
        # Row A: terrain.png 3x (384*3 = 1152x96)
        terr = Image.open(os.path.join(tdir, "terrain.png")).convert("RGBA")
        terr3 = terr.resize((terr.width * SCALE, terr.height * SCALE), Image.Resampling.NEAREST)
        d.rectangle([MARGIN, ty, MARGIN + terr3.width + 16, ty + terr3.height + 34], fill=CARD, outline=BORDER)
        d.text((MARGIN + 8, ty + 6), f"{theme}/terrain.png  32x32 x12 edge overlay (3x)", fill=LABEL_COL, font=font_lbl)
        canvas.paste(terr3, (MARGIN + 8, ty + 26), terr3)
        ty += terr3.height + 34 + 12

        # Row B: ledge.png 3x + moss.png 3x + bone.png (128x128 0.5x crop/preview) + sky+far+near mini composite!
        ledge = Image.open(os.path.join(tdir, "ledge.png")).convert("RGBA")
        ledge3 = ledge.resize((ledge.width * SCALE, ledge.height * SCALE), Image.Resampling.NEAREST)
        moss = Image.open(os.path.join(tdir, "moss.png")).convert("RGBA")
        moss3 = moss.resize((moss.width * SCALE, moss.height * SCALE), Image.Resampling.NEAREST)
        bone = Image.open(os.path.join(tdir, "bone.png")).convert("RGB")
        bone_half = bone.crop((0, 0, 128, 128))
        sky = Image.open(os.path.join(tdir, "sky.png")).convert("RGB")
        far = Image.open(os.path.join(tdir, "far.png")).convert("RGBA")
        near = Image.open(os.path.join(tdir, "near.png")).convert("RGBA")
        bg_comp = sky.copy().convert("RGBA")
        bg_comp.paste(far.crop((0, 0, 640, 200)), (0, 160), far.crop((0, 0, 640, 200)))
        bg_comp.paste(near.crop((0, 0, 640, 280)), (0, 80), near.crop((0, 0, 640, 280)))
        bg_mini = bg_comp.convert("RGB").resize((228, 128), Image.Resampling.NEAREST)

        x = MARGIN
        for im_box, lbl in [
            (ledge3, f"{theme}/ledge.png  32x24 x3 (3x)"),
            (moss3,  f"{theme}/moss.png  32x24 x3 (3x)"),
            (bone_half, f"{theme}/bone.png (1x crop)"),
            (bg_mini, f"{theme}/sky+far+near"),
        ]:
            cw = max(im_box.width + 16, len(lbl) * 7 + 16)
            ch = 160
            d.rectangle([x, ty, x + cw, ty + ch], fill=CARD, outline=BORDER)
            d.text((x + 8, ty + 6), lbl, fill=LABEL_COL, font=font_lbl)
            if im_box.mode == "RGBA":
                canvas.paste(im_box, (x + 8, ty + 26), im_box)
            else:
                canvas.paste(im_box, (x + 8, ty + 26))
            x += cw + GAP_X
        ty += 160 + 26

    out = os.path.join(ART_DIR, "sheet-b.png")
    canvas.save(out)
    print("Saved sheet-b.png:", canvas.size, out)


# ==============================================================================
# SCENE RENDERER HELPERS (640x360 scenes built ONLY from finished files + Stage 1 Hemo, coin & hoop!)
# ==============================================================================
def draw_liquid_hemo(scene: Image.Image, cx: int, cy: int, rx: int = 15, ry: int = 13, facing_jump: bool = True, bright: bool = True):
    """Draw Hemo's procedural liquid drop body (bright red with oxygen, dark red before oxygen) + Stage 1 face.png!"""
    w, h = scene.size
    mask = set()
    for dy in range(-ry - 2, ry + 3):
        for dx in range(-rx - (12 if facing_jump else 2), rx + 3):
            x, y = cx + dx, cy + dy
            in_main = (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0
            in_tail = False
            if facing_jump and -rx - 10 <= dx <= -4:
                t = (-dx - 4) / (rx + 6.0)
                tail_cy = 3.5 * t + 1.8 * (t * t)
                tail_r = (ry * 0.68) * ((1.0 - t) ** 1.15)
                if abs(dy - tail_cy) <= tail_r:
                    in_tail = True
            if in_main or in_tail:
                mask.add((x, y))

    c_main = C_RED if bright else C_RED_MID
    c_mid  = C_RED_MID if bright else C_RED_DK
    c_dk   = C_RED_DK if bright else (90, 9, 26)

    for (x, y) in mask:
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            scene.putpixel((x, y), rgba(C_OUTLINE))
        else:
            dx, dy = x - cx, y - cy
            if dy > ry * 0.55 or (dx < -rx * 0.5 and dy > 3):
                col = c_dk
            elif dy > ry * 0.25 or dx > rx * 0.65:
                col = c_mid
            else:
                col = c_main
            scene.putpixel((x, y), rgba(col))

    for (hx, hy) in [(-7, -7), (-6, -7), (-5, -7), (-4, -7), (-8, -6), (-7, -6), (-6, -6), (-9, -5), (-8, -5)]:
        if (cx + hx, cy + hy) in mask:
            scene.putpixel((cx + hx, cy + hy), rgba(C_WHITE))
    for (hx, hy) in [(-10, -2), (-9, -2), (-10, -1)]:
        if (cx + hx, cy + hy) in mask:
            scene.putpixel((cx + hx, cy + hy), rgba(C_BLUSH))

    if facing_jump:
        for (tx, ty, tr) in [(cx - 14, cy + 17, 2), (cx - 21, cy + 27, 1)]:
            for dy in range(-tr - 1, tr + 2):
                for dx in range(-tr - 1, tr + 2):
                    d2 = dx * dx + dy * dy
                    if d2 <= (tr + 0.8) ** 2:
                        col = C_OUTLINE if d2 > (tr - 0.1) ** 2 else (C_WHITE if dx < 0 and dy < 0 else c_main)
                        if 0 <= tx + dx < w and 0 <= ty + dy < h:
                            scene.putpixel((tx + dx, ty + dy), rgba(col))


def put_ground_tile(scene: Image.Image, bone: Image.Image, terrain: Image.Image, tid: int, gx: int, gy: int):
    W, H = scene.size
    for ty in range(32):
        by = (gy + ty) % 256
        for tx in range(32):
            bx = (gx + tx) % 256
            if 0 <= gx + tx < W and 0 <= gy + ty < H:
                scene.putpixel((gx + tx, gy + ty), bone.getpixel((bx, by)))
    ov = terrain.crop((tid * 32, 0, (tid + 1) * 32, 32))
    scene.paste(ov, (gx, gy), ov)


def load_asset(rel_path: str) -> Image.Image:
    return Image.open(os.path.join(ASSETS_DIR, rel_path)).convert("RGBA")


def crop_frame(im: Image.Image, fw: int, fh: int, idx: int) -> Image.Image:
    return im.crop((idx * fw, 0, (idx + 1) * fw, fh))


# ==============================================================================
# SCENE 1: art/scene-lungs.png (640x360)
# ==============================================================================
def build_scene_lungs():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    sky = load_asset("lungs/sky.png")
    far = load_asset("lungs/far.png")
    near = load_asset("lungs/near.png")
    bone = load_asset("lungs/bone.png")
    terrain = load_asset("lungs/terrain.png")
    ledge = load_asset("lungs/ledge.png")
    moss = load_asset("lungs/moss.png")

    balloon = load_asset("balloon.png")
    bubble = load_asset("bubble.png")
    oxygen = load_asset("oxygen.png")
    virus = load_asset("virus.png")
    bcell = load_asset("bcell.png")
    antibody = load_asset("antibody.png")

    face = load_asset("face.png")
    coin = load_asset("coin.png")
    hoop = load_asset("hoop.png")

    # 1. Backdrop layers
    scene.paste(sky, (0, 0))
    scene.paste(far.crop((300, 0, 940, 200)), (0, H - 200), far.crop((300, 0, 940, 200)))
    scene.paste(near.crop((480, 0, 1120, 280)), (0, H - 280), near.crop((480, 0, 1120, 280)))

    # 2. Sky-island rosy-coral ground with mint-white top!
    # Left sky island (cols 0..5, y=264, 296, 328)
    for c, tid in enumerate([1, 2, 1, 2, 1, 3]):
        put_ground_tile(scene, bone, terrain, tid, c * 32, 264)
    for c, tid in enumerate([5, 6, 8, 5, 6, 7]):
        put_ground_tile(scene, bone, terrain, tid, c * 32, 296)
    for c, tid in enumerate([10, 10, 10, 10, 10, 11]):
        put_ground_tile(scene, bone, terrain, tid, c * 32, 328)

    # Right sky island holding the glowing Oxygen Archway (cols 12..19, y=264, 296, 328)
    for idx, c in enumerate(range(12, 20)):
        put_ground_tile(scene, bone, terrain, [0, 1, 2, 1, 2, 1, 2, 1][idx], c * 32, 264)
        put_ground_tile(scene, bone, terrain, [4, 5, 6, 8, 5, 6, 8, 5][idx], c * 32, 296)
        put_ground_tile(scene, bone, terrain, [9, 10, 10, 10, 10, 10, 10, 10][idx], c * 32, 328)

    # Floating rosy net-bridge ledge high above the gap!
    scene.paste(crop_frame(ledge, 32, 24, 0), (256, 174), crop_frame(ledge, 32, 24, 0))
    scene.paste(crop_frame(ledge, 32, 24, 1), (288, 174), crop_frame(ledge, 32, 24, 1))
    scene.paste(crop_frame(ledge, 32, 24, 2), (320, 174), crop_frame(ledge, 32, 24, 2))

    # Ground moss tufts
    scene.paste(crop_frame(moss, 32, 24, 0), (14, 264 - 24), crop_frame(moss, 32, 24, 0))
    scene.paste(crop_frame(moss, 32, 24, 1), (154, 264 - 24), crop_frame(moss, 32, 24, 1))
    scene.paste(crop_frame(moss, 32, 24, 2), (392, 264 - 24), crop_frame(moss, 32, 24, 2))

    # 3. Lungs sprites!
    # B-cell buddy standing on left island offering Y-antibodies!
    bc0 = crop_frame(bcell, 40, 40, 0)
    scene.paste(bc0, (36, 264 - 40), bc0)

    # Full inflated Air-Sac Balloon trampoline on left island launch edge!
    bl1 = crop_frame(balloon, 64, 48, 1)
    scene.paste(bl1, (92, 264 - 48), bl1)
    # Deflated balloon resting on far-right island!
    bl0 = crop_frame(balloon, 64, 48, 0)
    scene.paste(bl0, (552, 264 - 48), bl0)

    # Stand-on stepping-stone oxygen Bubbles floating in the sky gap!
    scene.paste(crop_frame(bubble, 64, 32, 0), (204, 246), crop_frame(bubble, 64, 32, 0))
    scene.paste(crop_frame(bubble, 64, 32, 1), (304, 224), crop_frame(bubble, 64, 32, 1))

    # Grand Glowing Oxygen Archway standing on the right island!
    ox0 = crop_frame(oxygen, 96, 96, 0)
    scene.paste(ox0, (438, 264 - 96), ox0)

    # Spiky Viruses hovering menacingly over the right gap!
    scene.paste(crop_frame(virus, 40, 40, 0), (366, 134), crop_frame(virus, 40, 40, 0))
    scene.paste(crop_frame(virus, 40, 40, 1), (424, 98), crop_frame(virus, 40, 40, 1))

    # Flying Y-shaped Antibodies zipping right toward the spiky viruses!
    scene.paste(crop_frame(antibody, 20, 20, 0), (298, 128), crop_frame(antibody, 20, 20, 0))
    scene.paste(crop_frame(antibody, 20, 20, 1), (332, 132), crop_frame(antibody, 20, 20, 1))

    # 4. Stage 1 Hoop + Coins + Hemo leaping through the hoop!
    gf = crop_frame(hoop, 36, 84, 0)
    gn = crop_frame(hoop, 36, 84, 1)
    hx, hy = 224, 82
    scene.paste(gf, (hx, hy), gf)

    for (cx, cy, cfi) in [(268, 92, 0), (296, 86, 1), (324, 92, 2), (288, 148, 3), (316, 148, 4)]:
        scene.paste(crop_frame(coin, 16, 16, cfi), (cx, cy), crop_frame(coin, 16, 16, cfi))

    # Hemo leaping joyfully through the gold hoop!
    draw_liquid_hemo(scene, 212, 130, rx=15, ry=13, facing_jump=True, bright=True)
    hf = crop_frame(face, 22, 14, 3)
    scene.paste(hf, (212 - 7, 130 - 6), hf)
    scene.paste(gn, (hx, hy), gn)

    out = os.path.join(ART_DIR, "scene-lungs.png")
    scene.convert("RGB").save(out)
    scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST).save(
        os.path.join(RAW_B_DIR, "inspect_scene_lungs_2x.png")
    )
    print("Saved scene-lungs.png (640x360)")


# ==============================================================================
# SCENE 2: art/scene-arteries.png (640x360)
# ==============================================================================
def build_scene_arteries():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    sky = load_asset("arteries/sky.png")
    far = load_asset("arteries/far.png")
    near = load_asset("arteries/near.png")
    bone = load_asset("arteries/bone.png")
    terrain = load_asset("arteries/terrain.png")
    ledge = load_asset("arteries/ledge.png")
    moss = load_asset("arteries/moss.png")

    clot = load_asset("clot.png")
    face = load_asset("face.png")
    coin = load_asset("coin.png")
    hoop = load_asset("hoop.png")

    # 1. Backdrop layers
    scene.paste(sky, (0, 0))
    scene.paste(far.crop((540, 0, 1180, 200)), (0, H - 200), far.crop((540, 0, 1180, 200)))
    scene.paste(near.crop((40, 0, 680, 280)), (0, H - 280), near.crop((40, 0, 680, 280)))

    # 2. Downhill stepped arterial speedway track (sweeping briskly down & right!)
    # High terrace left (cols 0..6, y=232), mid terrace (cols 7..13, y=264), low fast track right (cols 14..19, y=296)
    for c in range(20):
        if c <= 6:
            put_ground_tile(scene, bone, terrain, 3 if c == 6 else (1 if c % 2 == 0 else 2), c * 32, 232)
            put_ground_tile(scene, bone, terrain, 5, c * 32, 264)
            put_ground_tile(scene, bone, terrain, 6, c * 32, 296)
            put_ground_tile(scene, bone, terrain, 8, c * 32, 328)
        elif c <= 13:
            put_ground_tile(scene, bone, terrain, 3 if c == 13 else (1 if c % 2 == 0 else 2), c * 32, 264)
            put_ground_tile(scene, bone, terrain, 5, c * 32, 296)
            put_ground_tile(scene, bone, terrain, 6, c * 32, 328)
        else:
            put_ground_tile(scene, bone, terrain, 1 if c % 2 == 0 else 2, c * 32, 296)
            put_ground_tile(scene, bone, terrain, 5, c * 32, 328)

    # High-speed chevron ledge overpass on upper right!
    scene.paste(crop_frame(ledge, 32, 24, 0), (416, 174), crop_frame(ledge, 32, 24, 0))
    scene.paste(crop_frame(ledge, 32, 24, 1), (448, 174), crop_frame(ledge, 32, 24, 1))
    scene.paste(crop_frame(ledge, 32, 24, 1), (480, 174), crop_frame(ledge, 32, 24, 1))
    scene.paste(crop_frame(ledge, 32, 24, 2), (512, 174), crop_frame(ledge, 32, 24, 2))

    # Wind-swept elastic tufts leaning right!
    scene.paste(crop_frame(moss, 32, 24, 0), (168, 232 - 24), crop_frame(moss, 32, 24, 0))
    scene.paste(crop_frame(moss, 32, 24, 1), (242, 264 - 24), crop_frame(moss, 32, 24, 1))
    scene.paste(crop_frame(moss, 32, 24, 2), (562, 296 - 24), crop_frame(moss, 32, 24, 2))

    # 3. HUGE GRUMPY ROLLING CLOT barreling downhill behind Hemo on the left speedway terrace!
    scene.paste(clot, (58, 232 - 94), clot)

    # 4. Already-passed Blue Hoop behind + Gold Hoop ahead + stream of Iron Coins!
    scene.paste(crop_frame(hoop, 36, 84, 2), (218, 144), crop_frame(hoop, 36, 84, 2))
    scene.paste(crop_frame(hoop, 36, 84, 3), (218, 144), crop_frame(hoop, 36, 84, 3))

    gf = crop_frame(hoop, 36, 84, 0)
    gn = crop_frame(hoop, 36, 84, 1)
    hx, hy = 358, 152
    scene.paste(gf, (hx, hy), gf)

    for (cx, cy, cfi) in [(278, 198, 0), (308, 190, 1), (398, 176, 2), (434, 150, 3), (468, 150, 4), (502, 150, 5), (540, 234, 0), (570, 250, 1)]:
        scene.paste(crop_frame(coin, 16, 16, cfi), (cx, cy), crop_frame(coin, 16, 16, cfi))

    # Hemo sprinting/vaulting downhill through the gold hoop away from the rolling clot!
    draw_liquid_hemo(scene, 346, 198, rx=15, ry=13, facing_jump=True, bright=True)
    hf = crop_frame(face, 22, 14, 3)  # excited!
    scene.paste(hf, (346 - 7, 198 - 6), hf)
    scene.paste(gn, (hx, hy), gn)

    out = os.path.join(ART_DIR, "scene-arteries.png")
    scene.convert("RGB").save(out)
    scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST).save(
        os.path.join(RAW_B_DIR, "inspect_scene_arteries_2x.png")
    )
    print("Saved scene-arteries.png (640x360)")


# ==============================================================================
# SCENE 3: art/scene-capillaries.png (640x360)
# ==============================================================================
def build_scene_capillaries():
    W, H = 640, 360
    scene = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    sky = load_asset("capillaries/sky.png")
    far = load_asset("capillaries/far.png")
    near = load_asset("capillaries/near.png")
    bone = load_asset("capillaries/bone.png")
    terrain = load_asset("capillaries/terrain.png")
    ledge = load_asset("capillaries/ledge.png")
    moss = load_asset("capillaries/moss.png")

    redcell = load_asset("redcell.png")
    malaria = load_asset("malaria.png")
    face = load_asset("face.png")
    coin = load_asset("coin.png")
    hoop = load_asset("hoop.png")

    # 1. Backdrop layers (sunlit conservatory -> warm sage-and-peach garden -> stained-glass arches!)
    scene.paste(sky, (0, 0))
    scene.paste(far.crop((140, 0, 780, 200)), (0, H - 200), far.crop((140, 0, 780, 200)))
    scene.paste(near.crop((30, 0, 670, 280)), (0, H - 280), near.crop((30, 0, 670, 280)))

    # 2. Glowing stained-glass capillary tunnel floor + upper low ceiling overhang (showing squeeze tunnel feel!)
    # Top stained-glass overhang ceiling on left (cols 0..6, y=0..63 with ragged underside!)
    for c in range(7):
        put_ground_tile(scene, bone, terrain, 7 if c == 6 else 5, c * 32, 0)
        put_ground_tile(scene, bone, terrain, 11 if c == 6 else 10, c * 32, 32)
    # Upper stained-glass wall shelf on far right (cols 16..19, y=0..95)
    for c in range(16, 20):
        put_ground_tile(scene, bone, terrain, 4 if c == 16 else 5, c * 32, 0)
        put_ground_tile(scene, bone, terrain, 4 if c == 16 else 6, c * 32, 32)
        put_ground_tile(scene, bone, terrain, 9 if c == 16 else 10, c * 32, 64)

    # Bottom stained-glass tunnel floor (left ledge cols 0..3 at y=264, glowing open capillary channel cols 4..14 at y=296, right rise cols 15..19 at y=264)
    for c in range(20):
        if c <= 3:
            put_ground_tile(scene, bone, terrain, 3 if c == 3 else (1 if c % 2 == 0 else 2), c * 32, 264)
            put_ground_tile(scene, bone, terrain, 5, c * 32, 296)
            put_ground_tile(scene, bone, terrain, 6, c * 32, 328)
        elif c <= 14:
            put_ground_tile(scene, bone, terrain, 1 if c % 2 == 0 else 2, c * 32, 296)
            put_ground_tile(scene, bone, terrain, 5, c * 32, 328)
        else:
            put_ground_tile(scene, bone, terrain, 0 if c == 15 else (1 if c % 2 == 0 else 2), c * 32, 264)
            put_ground_tile(scene, bone, terrain, 6, c * 32, 296)
            put_ground_tile(scene, bone, terrain, 8, c * 32, 328)

    # Floating translucent stained-glass shelf ledge mid-high!
    scene.paste(crop_frame(ledge, 32, 24, 0), (224, 152), crop_frame(ledge, 32, 24, 0))
    scene.paste(crop_frame(ledge, 32, 24, 1), (256, 152), crop_frame(ledge, 32, 24, 1))
    scene.paste(crop_frame(ledge, 32, 24, 2), (288, 152), crop_frame(ledge, 32, 24, 2))

    # Tissue-garden sage & amber-dew moss tufts!
    scene.paste(crop_frame(moss, 32, 24, 0), (24, 264 - 24), crop_frame(moss, 32, 24, 0))
    scene.paste(crop_frame(moss, 32, 24, 1), (496, 264 - 24), crop_frame(moss, 32, 24, 1))
    scene.paste(crop_frame(moss, 32, 24, 2), (576, 264 - 24), crop_frame(moss, 32, 24, 2))

    # 3. Single-file friendly Red Blood Cell queue gliding smoothly through the capillary!
    rc0 = crop_frame(redcell, 64, 32, 0)
    rc1 = crop_frame(redcell, 64, 32, 1)
    rc2 = crop_frame(redcell, 64, 32, 2)  # carrying Hemo!
    scene.paste(rc0, (148, 250), rc0)
    scene.paste(rc2, (254, 248), rc2)
    scene.paste(rc1, (366, 250), rc1)

    # Hemo happily nestled right on the cushioned top deck of the middle Red Blood Cell!
    draw_liquid_hemo(scene, 286, 242, rx=14, ry=12, facing_jump=False, bright=True)
    hf_happy = crop_frame(face, 22, 14, 2)  # happy smiling face!
    scene.paste(hf_happy, (286 - 9, 242 - 6), hf_happy)

    # 4. Cheeky Malaria Parasites fluttering overhead in the glass corridor!
    scene.paste(crop_frame(malaria, 44, 36, 0), (350, 126), crop_frame(malaria, 44, 36, 0))
    scene.paste(crop_frame(malaria, 44, 36, 2), (144, 108), crop_frame(malaria, 44, 36, 2))

    # 5. Gold Hoop + Iron Coins guiding Hemo along the high glass shelf & queue!
    scene.paste(crop_frame(hoop, 36, 84, 0), (452, 174), crop_frame(hoop, 36, 84, 0))
    scene.paste(crop_frame(hoop, 36, 84, 1), (452, 174), crop_frame(hoop, 36, 84, 1))
    for (cx, cy, cfi) in [(238, 126, 0), (266, 126, 1), (294, 126, 2), (392, 214, 3), (422, 206, 4)]:
        scene.paste(crop_frame(coin, 16, 16, cfi), (cx, cy), crop_frame(coin, 16, 16, cfi))

    out = os.path.join(ART_DIR, "scene-capillaries.png")
    scene.convert("RGB").save(out)
    scene.convert("RGB").resize((W * 2, H * 2), Image.Resampling.NEAREST).save(
        os.path.join(RAW_B_DIR, "inspect_scene_capillaries_2x.png")
    )
    print("Saved scene-capillaries.png (640x360)")


if __name__ == "__main__":
    verify_all_b()
    build_sheet_b()
    build_scene_lungs()
    build_scene_arteries()
    build_scene_capillaries()
    print("ALL PART B SHOWCASE DELIVERABLES COMPLETE!")
