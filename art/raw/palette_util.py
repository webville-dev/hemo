#!/usr/bin/env python3
"""Shared 48-color sunlit 16-bit palette and pixel-art cleanup utilities for the bone marrow demo."""

import math
import os
from collections import Counter
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ART_DIR = os.path.join(ROOT, "art")
RAW_DIR = os.path.join(ART_DIR, "raw")
ASSETS_DIR = os.path.join(ROOT, "web", "assets")

# Exact 48-color palette sampled from chosen-direction.png
PALETTE_HEX = [
    # 0-5: Outlines & Neutrals (6)
    "#1e0a24",  # 00 deep plum outline
    "#4a1432",  # 01 warm plum shadow / dark outline
    "#6e4c6b",  # 02 muted plum-gray
    "#9da3bd",  # 03 cool silver-lavender shadow
    "#d6dce8",  # 04 pale cool silver / glass
    "#fffef7",  # 05 sunlit white
    # 6-9: Sky & Clouds (4)
    "#fef1cc",  # 06 butter cream
    "#fde2b8",  # 07 warm cream-apricot
    "#fdc9b1",  # 08 apricot sky
    "#fcb29a",  # 09 peach-apricot horizon
    # 10-17: Far Mesas, Near Bone Arches, Bg Cells (8)
    "#f796a8",  # 10 soft rose-pink
    "#e87a98",  # 11 dusty coral-rose
    "#d95370",  # 12 muted crimson-rose
    "#b53858",  # 13 deep rose-berry
    "#e9a8c4",  # 14 pale pastel lavender
    "#d68ab6",  # 15 soft lavender-mauve
    "#b96da3",  # 16 medium dusty purple
    "#944e85",  # 17 deeper mauve-plum
    # 18-25: Honey Bone Terrain & Pores (8)
    "#fceab8",  # 18 pale walkable bone edge
    "#fdd475",  # 19 bright sunlit honey
    "#fcb748",  # 20 warm honey-gold
    "#f78c1e",  # 21 rich amber-orange
    "#d94a0c",  # 22 burnt rust-orange
    "#b52408",  # 23 deep rust-crimson
    "#871214",  # 24 dark marrow-red
    "#5c0d1c",  # 25 deep plum-burgundy
    # 26-31: Blood Red, Waterfall, Hemo, Bag, Valve (6)
    "#ff7c88",  # 26 coral-pink highlight
    "#fa2438",  # 27 vibrant blood red
    "#d90f28",  # 28 rich crimson red
    "#a80b22",  # 29 deep ruby shadow
    "#73091d",  # 30 dark claret
    "#ffbec6",  # 31 pale blush pink
    # 32-35: Gold / Yellow (4)
    "#fff07a",  # 32 lemon-gold highlight
    "#fdd212",  # 33 radiant gold-yellow
    "#f59708",  # 34 warm amber-gold
    "#b85206",  # 35 burnished bronze-brown
    # 36-39: Cyan / Blue (4)
    "#b8f2fa",  # 36 ice-cyan highlight
    "#54dcf0",  # 37 bright sky-cyan
    "#1aa8d4",  # 38 deep azure-cyan
    "#1c5f94",  # 39 dark cobalt-teal
    # 40-43: Bacillus Lime Green (4)
    "#d8f524",  # 40 bright chartreuse-lime
    "#9cd40c",  # 41 vivid lime-green
    "#5d9e10",  # 42 leafy mid-green
    "#2f6118",  # 43 deep forest-olive
    # 44-47: Teal Moss & Sickle Heart (4)
    "#78e8a8",  # 44 bright mint-emerald
    "#3ec488",  # 45 fresh emerald-teal
    "#268c78",  # 46 rich sea-teal
    "#1a525c",  # 47 deep ocean-teal
]

def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

PALETTE_RGB = [hex_to_rgb(h) for h in PALETTE_HEX]
PALETTE_SET = set(PALETTE_RGB)

# Convenience named constants
C_OUTLINE   = PALETTE_RGB[0]
C_PLUM      = PALETTE_RGB[1]
C_PLUMGRAY  = PALETTE_RGB[2]
C_SILVER    = PALETTE_RGB[3]
C_GLASS     = PALETTE_RGB[4]
C_WHITE     = PALETTE_RGB[5]

C_CREAM     = PALETTE_RGB[6]
C_CREAM_AP  = PALETTE_RGB[7]
C_SKY       = PALETTE_RGB[8]
C_PEACH     = PALETTE_RGB[9]

C_ROSE      = PALETTE_RGB[10]
C_CORAL     = PALETTE_RGB[11]
C_RIVER     = PALETTE_RGB[12]
C_BERRY     = PALETTE_RGB[13]
C_LAV_LT    = PALETTE_RGB[14]
C_LAV_MID   = PALETTE_RGB[15]
C_LAV_DK    = PALETTE_RGB[16]
C_LAV_DEEP  = PALETTE_RGB[17]

C_BONE_TOP  = PALETTE_RGB[18]
C_BONE_LT   = PALETTE_RGB[19]
C_BONE_MID  = PALETTE_RGB[20]
C_BONE_AMB  = PALETTE_RGB[21]
C_BONE_RUST = PALETTE_RGB[22]
C_BONE_DK   = PALETTE_RGB[23]
C_BONE_CAV  = PALETTE_RGB[24]
C_BONE_UND  = PALETTE_RGB[25]

C_RED_LT    = PALETTE_RGB[26]
C_RED       = PALETTE_RGB[27]
C_RED_MID   = PALETTE_RGB[28]
C_RED_DK    = PALETTE_RGB[29]
C_RED_DEEP  = PALETTE_RGB[30]
C_BLUSH     = PALETTE_RGB[31]

C_GOLD_LT   = PALETTE_RGB[32]
C_GOLD      = PALETTE_RGB[33]
C_GOLD_MID  = PALETTE_RGB[34]
C_GOLD_DK   = PALETTE_RGB[35]

C_CYAN_LT   = PALETTE_RGB[36]
C_CYAN      = PALETTE_RGB[37]
C_CYAN_MID  = PALETTE_RGB[38]
C_CYAN_DK   = PALETTE_RGB[39]

C_LIME_LT   = PALETTE_RGB[40]
C_LIME      = PALETTE_RGB[41]
C_LIME_MID  = PALETTE_RGB[42]
C_LIME_DK   = PALETTE_RGB[43]

C_MINT_LT   = PALETTE_RGB[44]
C_MINT      = PALETTE_RGB[45]
C_TEAL      = PALETTE_RGB[46]
C_TEAL_DK   = PALETTE_RGB[47]

TRANS = (0, 0, 0, 0)

def rgba(rgb: tuple[int, int, int]) -> tuple[int, int, int, int]:
    return (rgb[0], rgb[1], rgb[2], 255)


def save_palette_png():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    im = Image.new("RGB", (len(PALETTE_RGB), 1))
    for i, c in enumerate(PALETTE_RGB):
        im.putpixel((i, 0), c)
    out = os.path.join(ASSETS_DIR, "palette.png")
    im.save(out)
    # Also save a big swatch preview in raw/ for visual verification
    sw = Image.new("RGB", (len(PALETTE_RGB) * 16, 48))
    d = ImageDraw.Draw(sw)
    for i, c in enumerate(PALETTE_RGB):
        d.rectangle([i * 16, 0, (i + 1) * 16 - 1, 47], fill=c)
    sw.save(os.path.join(RAW_DIR, "palette_preview.png"))
    return out


def color_dist_sq(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    # Redmean perceptual distance squared
    rmean = (c1[0] + c2[0]) * 0.5
    dr = c1[0] - c2[0]
    dg = c1[1] - c2[1]
    db = c1[2] - c2[2]
    return (2.0 + rmean / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rmean) / 256.0) * db * db


def nearest_color(rgb: tuple[int, int, int], allowed: list[tuple[int, int, int]] | None = None) -> tuple[int, int, int]:
    pool = allowed if allowed is not None else PALETTE_RGB
    best = pool[0]
    best_d = color_dist_sq(rgb, best)
    for c in pool[1:]:
        d = color_dist_sq(rgb, c)
        if d < best_d:
            best_d = d
            best = c
    return best


def rgb_to_hsv(r: int, g: int, b: int) -> tuple[float, float, float]:
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    mx = max(rf, gf, bf)
    mn = min(rf, gf, bf)
    df = mx - mn
    if df == 0:
        h = 0.0
    elif mx == rf:
        h = (60 * ((gf - bf) / df) + 360) % 360
    elif mx == gf:
        h = (60 * ((bf - rf) / df) + 120) % 360
    else:
        h = (60 * ((rf - gf) / df) + 240) % 360
    s = 0.0 if mx == 0 else df / mx
    return h, s, mx


def flood_remove_bg(
    im: Image.Image,
    tol: float = 48.0,
    key_mode: str = "corner",
    erode_halo: int = 0,
    remove_interior_key: bool = False,
) -> Image.Image:
    """Remove flat chroma background cleanly via border flood-fill, returning RGBA with hard 1-bit alpha."""
    rgb_im = im.convert("RGB")
    w, h = rgb_im.size
    px = rgb_im.load()

    # Sample border corners for key color
    corners = [
        px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3],
        px[w // 2, 2], px[2, h // 2], px[w - 3, h // 2], px[w // 2, h - 3],
    ]
    # Pick median-like most common cluster
    key = Counter(corners).most_common(1)[0][0]
    kh, ks, kv = rgb_to_hsv(*key)

    def is_bg(r, g, b):
        if key_mode == "magenta":
            # Broad magenta detection (hue 275-335, decent sat)
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if (275 <= hh <= 335 or hh >= 340 and r > 180 and b > 160 and g < 120) and ss > 0.35 and vv > 0.35:
                return True
            if r > 170 and b > 150 and g < min(r, b) * 0.65:
                return True
        elif key_mode == "green":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if 85 <= hh <= 155 and ss > 0.38 and vv > 0.35 and g > max(r, b) * 1.25:
                return True
        elif key_mode == "blue":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if 200 <= hh <= 265 and ss > 0.45 and vv > 0.35 and b > max(r, g) * 1.3:
                return True
        dist = math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
        return dist <= tol

    bg = [[False] * w for _ in range(h)]
    stack = []
    for x in range(w):
        for y in (0, h - 1):
            if is_bg(*px[x, y]):
                bg[y][x] = True
                stack.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not bg[y][x] and is_bg(*px[x, y]):
                bg[y][x] = True
                stack.append((x, y))

    while stack:
        cx, cy = stack.pop()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx]:
                if is_bg(*px[nx, ny]):
                    bg[ny][nx] = True
                    stack.append((nx, ny))

    if remove_interior_key:
        for y in range(h):
            for x in range(w):
                if not bg[y][x] and is_bg(*px[x, y]):
                    bg[y][x] = True

    # Optional 1px+ halo erosion against bg-tinted edge pixels
    for _ in range(erode_halo):
        to_clear = []
        for y in range(h):
            for x in range(w):
                if not bg[y][x]:
                    touches_bg = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                            touches_bg = True
                            break
                    if touches_bg:
                        r, g, b = px[x, y]
                        dist = math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
                        if dist <= tol * 1.85:
                            to_clear.append((x, y))
        for x, y in to_clear:
            bg[y][x] = True

    out = Image.new("RGBA", (w, h), TRANS)
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if not bg[y][x]:
                r, g, b = px[x, y]
                opx[x, y] = (r, g, b, 255)
    return out


def tight_bbox(im: Image.Image) -> tuple[int, int, int, int] | None:
    return im.getbbox()


def fit_and_quantize(
    im: Image.Image,
    target_w: int,
    target_h: int,
    allowed_colors: list[tuple[int, int, int]],
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bottom: int = 0,
    anchor_bottom: bool = True,
    alpha_thresh: int = 140,
    add_outline: bool = True,
    outline_color: tuple[int, int, int] = C_OUTLINE,
    crop_first: bool = True,
) -> Image.Image:
    """Crop tight, scale crisply into target frame, snap to exact palette, and clean 1-bit alpha."""
    if crop_first:
        bb = im.getbbox()
        if bb is None:
            return Image.new("RGBA", (target_w, target_h), TRANS)
        im = im.crop(bb)

    # Reserve 1px border if adding outline
    extra = 1 if add_outline else 0
    avail_w = max(1, target_w - pad_x * 2 - extra * 2)
    avail_h = max(1, target_h - pad_top - pad_bottom - extra * (1 if anchor_bottom else 2))

    sw, sh = im.size
    scale = min(avail_w / sw, avail_h / sh)
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))

    # Box/Lanczos downsample RGB premultiplied-free: use separate alpha + RGB via nearest/box/bicubic
    # For crisp pixel sprites from large concepts, LANCZOS on alpha + median-like color selection per cell avoids muddy averages
    scaled_w, scaled_h = nw, nh
    out_sprite = Image.new("RGBA", (scaled_w, scaled_h), TRANS)
    spx = im.load()
    opx = out_sprite.load()

    cache = {}
    for ty in range(scaled_h):
        y0 = int(ty * sh / scaled_h)
        y1 = max(y0 + 1, int((ty + 1) * sh / scaled_h))
        for tx in range(scaled_w):
            x0 = int(tx * sw / scaled_w)
            x1 = max(x0 + 1, int((tx + 1) * sw / scaled_w))
            opaque_cols = []
            total = (y1 - y0) * (x1 - x0)
            for sy in range(y0, min(sh, y1)):
                for sx in range(x0, min(sw, x1)):
                    r, g, b, a = spx[sx, sy]
                    if a >= 128:
                        opaque_cols.append((r, g, b))
            if len(opaque_cols) * 255 >= total * alpha_thresh:
                # Pick dominant quantized color in this cell (much crisper than averaging dark+light into mud!)
                qcounts = Counter()
                for c in opaque_cols:
                    # Coarse bucket key for speed
                    bk = (c[0] >> 2, c[1] >> 2, c[2] >> 2)
                    qc = cache.get(bk)
                    if qc is None:
                        qc = nearest_color(c, allowed_colors)
                        cache[bk] = qc
                    qcounts[qc] += 1
                # Slightly boost dark outline pixels if they make up >= 30% of the cell so interior lines survive
                best_col = qcounts.most_common(1)[0][0]
                if outline_color in qcounts and qcounts[outline_color] >= len(opaque_cols) * 0.34:
                    best_col = outline_color
                opx[tx, ty] = rgba(best_col)

    # Remove isolated single-pixel specks (orphans with 0 orthogonal neighbors)
    out_sprite = remove_orphans(out_sprite)

    # Compose onto target frame
    frame = Image.new("RGBA", (target_w, target_h), TRANS)
    ox = (target_w - scaled_w) // 2
    if anchor_bottom:
        oy = target_h - pad_bottom - scaled_h - (1 if add_outline else 0)
    else:
        oy = pad_top + (target_h - pad_top - pad_bottom - scaled_h) // 2
    frame.paste(out_sprite, (ox, oy), out_sprite)

    if add_outline:
        frame = ensure_outer_outline(frame, outline_color)

    return frame


def remove_orphans(im: Image.Image) -> Image.Image:
    w, h = im.size
    out = im.copy()
    px = im.load()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0:
                n = 0
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        n += 1
                if n == 0:
                    opx[x, y] = TRANS
    return out


def ensure_outer_outline(im: Image.Image, outline_color: tuple[int, int, int] = C_OUTLINE) -> Image.Image:
    """Add crisp 1px dark plum outline around any opaque pixel bordering transparency that isn't already dark."""
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    dark_set = {outline_color, C_PLUM, C_BONE_UND, C_RED_DEEP}
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                # Check 4-neighbors for non-dark opaque pixel
                needs = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        if px[nx, ny][:3] not in dark_set:
                            needs = True
                            break
                if needs:
                    opx[x, y] = rgba(outline_color)
    return out


def save_preview_4x(im: Image.Image, name: str, bg_color=(140, 128, 136), scale: int = 4, frame_w: int | None = None):
    """Save an enlarged nearest-neighbour inspection image in art/raw/inspect_<name>.png."""
    w, h = im.size
    pad = 8
    canvas = Image.new("RGB", (w * scale + pad * 2, h * scale + pad * 2), bg_color)
    # Checkerboard subtle pattern so transparency is crystal clear
    cpx = canvas.load()
    bg2 = (bg_color[0] - 12, bg_color[1] - 12, bg_color[2] - 12)
    for y in range(canvas.height):
        for x in range(canvas.width):
            if ((x // 8) + (y // 8)) % 2 == 1:
                cpx[x, y] = bg2
    up = im.convert("RGBA").resize((w * scale, h * scale), Image.Resampling.NEAREST)
    canvas.paste(up, (pad, pad), up)
    if frame_w is not None:
        d = ImageDraw.Draw(canvas)
        for fx in range(0, w + 1, frame_w):
            xline = pad + fx * scale
            d.line([(xline, 0), (xline, canvas.height - 1)], fill=(60, 220, 255))
        d.rectangle([pad - 1, pad - 1, pad + w * scale, pad + h * scale], outline=(255, 220, 80))
    out = os.path.join(RAW_DIR, f"inspect_{name}.png")
    canvas.save(out)
    return out


def assert_sprite_valid(path: str, expected_w: int, expected_h: int, opaque: bool = False):
    im = Image.open(path)
    assert im.size == (expected_w, expected_h), f"{path}: expected {(expected_w, expected_h)}, got {im.size}"
    rgba_im = im.convert("RGBA")
    data = list(rgba_im.get_flattened_data() if hasattr(rgba_im, "get_flattened_data") else rgba_im.getdata())
    bad_alpha = 0
    bad_colors = set()
    for r, g, b, a in data:
        if opaque:
            if a != 255:
                bad_alpha += 1
        else:
            if a not in (0, 255):
                bad_alpha += 1
        if a == 255 and (r, g, b) not in PALETTE_SET:
            bad_colors.add((r, g, b))
    assert bad_alpha == 0, f"{path}: found {bad_alpha} invalid alpha pixels"
    assert not bad_colors, f"{path}: found {len(bad_colors)} off-palette colors: {list(bad_colors)[:5]}"
    print(f"OK {os.path.basename(path):16s} {expected_w}x{expected_h} (opaque={opaque})")


if __name__ == "__main__":
    p = save_palette_png()
    print("Saved palette:", p, f"({len(PALETTE_RGB)} colors)")
