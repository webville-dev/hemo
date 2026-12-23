#!/usr/bin/env python3
"""Shared palettes, chroma-key extraction, pixel-art quantization, and verification utilities for Part B."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ART_DIR = os.path.join(ROOT, "art")
RAW_B_DIR = os.path.join(ART_DIR, "raw", "b")
ASSETS_DIR = os.path.join(ROOT, "web", "assets")

sys.path.insert(0, os.path.join(ART_DIR, "raw"))
from palette_util import (
    PALETTE_RGB as STAGE1_PALETTE,
    hex_to_rgb,
    rgba,
    color_dist_sq,
    nearest_color,
    rgb_to_hsv,
    remove_orphans,
    TRANS,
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
    C_LAV_LT,
    C_LAV_MID,
    C_LAV_DK,
    C_LAV_DEEP,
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
    C_LIME_LT,
    C_LIME,
    C_LIME_MID,
    C_LIME_DK,
    C_MINT_LT,
    C_MINT,
    C_TEAL,
    C_TEAL_DK,
)

# Extended Part B theme & sprite colors — ALL harmonized with Stage 1's #1e0a24/#3d1230 dark plum outline family!
# Lungs sky & mint-white coral ground ramp
C_PLUM_DARK      = hex_to_rgb("#3d1230")  # classic dark plum outline variant
C_LUNG_SKY_TOP   = hex_to_rgb("#a8dff5")  # pale sunny sky blue
C_LUNG_SKY_MID   = hex_to_rgb("#c6eef7")  # soft pale blue-mint sky
C_LUNG_SKY_BOT   = hex_to_rgb("#ddf8f0")  # airy mint horizon
C_LUNG_CLOUD     = hex_to_rgb("#f7fffc")  # crisp mint-white cloud
C_LUNG_FAR_LT    = hex_to_rgb("#e8f4fa")  # distant pale pearly air sac highlight
C_LUNG_FAR_MID   = hex_to_rgb("#c9dce8")  # distant soft blue-rose haze
C_LUNG_FAR_ROSE  = hex_to_rgb("#e5c4d2")  # pale distant blush-rose sac
C_LUNG_FAR_DK    = hex_to_rgb("#b2a8c4")  # pale cool mauve-blue shadow
C_LUNG_NEAR_LT   = hex_to_rgb("#f6d9e2")  # nearer pale rosy air sac lit
C_LUNG_NEAR_MID  = hex_to_rgb("#e6b3c6")  # nearer soft rose-pink sac
C_LUNG_NEAR_DK   = hex_to_rgb("#cc8ba8")  # nearer dusty rose shadow
C_LUNG_NEAR_NET  = hex_to_rgb("#d67396")  # delicate pale rosy net vessel
C_LUNG_TOP_HI    = hex_to_rgb("#f2fff8")  # mint-white walkable top glint
C_LUNG_TOP_MID   = hex_to_rgb("#ccf2e4")  # soft mint-white walkable crust
C_LUNG_TOP_SH    = hex_to_rgb("#96d6c4")  # mint edge transition
C_LUNG_CORAL_LT  = hex_to_rgb("#ffaeb8")  # bright soft rosy-coral highlight
C_LUNG_CORAL     = hex_to_rgb("#f27993")  # soft rosy-coral ground body
C_LUNG_CORAL_MID = hex_to_rgb("#d64d72")  # warm rose-berry shading
C_LUNG_CORAL_DK  = hex_to_rgb("#a62952")  # deep coral-berry crevice
C_LUNG_CORAL_UND = hex_to_rgb("#6e183c")  # deep plum-rose underside

# Virus purple / violet ramp
C_VIRUS_LT       = hex_to_rgb("#c87cf5")  # bright orchid-lavender highlight
C_VIRUS_MID      = hex_to_rgb("#923ed4")  # vivid royal-violet body
C_VIRUS_DK       = hex_to_rgb("#621f99")  # deep royal-purple shadow
C_VIRUS_DEEP     = hex_to_rgb("#3e1063")  # deepest plum-indigo core

# Arteries speedway ramp (scarlet walls banded with creamy gold elastic rings)
C_ART_SKY_TOP    = hex_to_rgb("#ffd6cc")  # pale warm salmon-cream upper air
C_ART_SKY_MID    = hex_to_rgb("#f7b2aa")  # pale rosy-scarlet speedway haze
C_ART_SKY_BOT    = hex_to_rgb("#f29694")  # soft sunlit crimson-rose horizon
C_ART_STREAK     = hex_to_rgb("#ffe8db")  # pale creamy speed-wind streak
C_ART_FAR_LT     = hex_to_rgb("#f7b5b0")  # far pale coral-scarlet rib
C_ART_FAR_MID    = hex_to_rgb("#e58a8c")  # far dusty scarlet wall
C_ART_FAR_GOLD   = hex_to_rgb("#fce2b2")  # far pale creamy-gold band
C_ART_FAR_DK     = hex_to_rgb("#c96574")  # far soft berry-crimson recess
C_ART_NEAR_LT    = hex_to_rgb("#f09494")  # near pale coral wall
C_ART_NEAR_MID   = hex_to_rgb("#d96a74")  # near muted scarlet sweep
C_ART_NEAR_GOLD  = hex_to_rgb("#f7ce88")  # near soft cream-gold elastic ring
C_ART_NEAR_DK    = hex_to_rgb("#b04358")  # near dusty ruby shadow
C_ART_TOP_HI     = hex_to_rgb("#fff6d4")  # creamy-gold walkable top highlight
C_ART_TOP_MID    = hex_to_rgb("#fde096")  # creamy-gold walkable crust
C_ART_TOP_SH     = hex_to_rgb("#e8a84a")  # warm gold band bevel
C_ART_WALL_LT    = hex_to_rgb("#ff5c66")  # bright scarlet highlight
C_ART_WALL       = hex_to_rgb("#e02438")  # rich scarlet artery wall
C_ART_WALL_MID   = hex_to_rgb("#b8142c")  # deep scarlet mid-shadow
C_ART_WALL_DK    = hex_to_rgb("#870d26")  # dark claret recess
C_ART_WALL_UND   = hex_to_rgb("#540a22")  # deep plum-crimson underside

# Capillaries glowing glass tunnels ramp (honey & amber stained glass, warm garden tissue behind)
C_CAP_SKY_TOP    = hex_to_rgb("#fff2cc")  # pale sunlit honey mist
C_CAP_SKY_MID    = hex_to_rgb("#fce1a8")  # warm luminous amber haze
C_CAP_SKY_BOT    = hex_to_rgb("#f7cb8b")  # golden-peach warm glow
C_CAP_GARDEN_LT  = hex_to_rgb("#d6e6b8")  # pale warm sunlit tissue-garden sage
C_CAP_GARDEN_MID = hex_to_rgb("#b5cf99")  # soft botanical sage-olive
C_CAP_GARDEN_DK  = hex_to_rgb("#8cb07d")  # muted warm moss-sage depth
C_CAP_TISSUE_LT  = hex_to_rgb("#f5d2b8")  # warm pale peach tissue garden
C_CAP_TISSUE_MID = hex_to_rgb("#e3ad94")  # dusty apricot tissue bed
C_CAP_TISSUE_DK  = hex_to_rgb("#c78878")  # soft terracotta tissue shade
C_CAP_GLASS_HI   = hex_to_rgb("#fffbe0")  # specular stained-glass cream-white
C_CAP_GLASS_LT   = hex_to_rgb("#ffe28a")  # glowing translucent honey glass
C_CAP_GLASS_MID  = hex_to_rgb("#f5b642")  # rich luminous amber glass
C_CAP_GLASS_DEEP = hex_to_rgb("#d97e1c")  # deep warm honey-amber pane
C_CAP_GLASS_SH   = hex_to_rgb("#a64b14")  # burnt caramel glass lead/recess
C_CAP_GLASS_UND  = hex_to_rgb("#69241a")  # dark plum-mahogany stained-glass lead

# Malaria cool teal-indigo accent
C_MAL_LT         = hex_to_rgb("#7cf2d8")  # bright aqua-mint highlight
C_MAL_MID        = hex_to_rgb("#22b8a8")  # vivid turquoise-teal body
C_MAL_DK         = hex_to_rgb("#137882")  # deep teal-cobalt shadow
C_MAL_DEEP       = hex_to_rgb("#11455c")  # dark marine-indigo crease


def remove_chroma_bg(
    im: Image.Image,
    key_mode: str = "green",
    tol: float = 65.0,
    erode_halo: int = 2,
    remove_interior_key: bool = True,
) -> Image.Image:
    """Remove flat chroma background (#00FF00 green or #FF00FF magenta) cleanly with hard 1-bit alpha."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    # Sample border corners for exact key color
    corners = [
        px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3],
        px[w // 2, 2], px[2, h // 2], px[w - 3, h // 2], px[w // 2, h - 3],
    ]
    key = Counter(corners).most_common(1)[0][0]

    def is_bg(r: int, g: int, b: int) -> bool:
        if key_mode == "green":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if 80 <= hh <= 160 and ss > 0.32 and vv > 0.30 and g > max(r, b) * 1.18:
                return True
            if g > 110 and g > max(r, b) * 1.25:
                return True
        elif key_mode == "magenta":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if (272 <= hh <= 338) and ss > 0.35 and vv > 0.30 and min(r, b) > g * 1.25:
                return True
            if r > 150 and b > 140 and g < min(r, b) * 0.65:
                return True
        elif key_mode == "blue":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if 200 <= hh <= 265 and ss > 0.40 and vv > 0.30 and b > max(r, g) * 1.25:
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

    # Erode anti-aliased fringe pixels tinted by the chroma key
    for _ in range(erode_halo):
        to_clear = []
        for y in range(h):
            for x in range(w):
                if not bg[y][x]:
                    touches = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                            touches = True
                            break
                    if touches:
                        r, g, b = px[x, y]
                        dist = math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
                        tinted = (
                            (key_mode == "green" and g > max(r, b) + 12)
                            or (key_mode == "magenta" and min(r, b) > g + 22)
                            or (dist <= tol * 1.9)
                        )
                        if tinted:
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


def sample_grid_clean(
    im_rgba: Image.Image,
    target_w: int,
    target_h: int,
    allowed: list[tuple[int, int, int]],
    outline_col: tuple[int, int, int] = C_OUTLINE,
    alpha_thresh: int = 115,
    boost_outline: float = 0.30,
    boost_white: float = 0.36,
) -> Image.Image:
    """Cell-mode downsample RGBA image onto exact pixel grid & limited palette with hard 1-bit alpha."""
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
                if outline_col in cnt and cnt[outline_col] >= len(opaque) * boost_outline:
                    best = outline_col
                elif C_WHITE in cnt and cnt[C_WHITE] >= len(opaque) * boost_white:
                    best = C_WHITE
                opx[tx, ty] = rgba(best)
    return out


def ensure_outline(
    im: Image.Image,
    outline_color: tuple[int, int, int] = C_OUTLINE,
    dark_set: set[tuple[int, int, int]] | None = None,
) -> Image.Image:
    """Add crisp 1px dark plum outline around any non-dark opaque pixel bordering transparency."""
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    if dark_set is None:
        dark_set = {outline_color, C_PLUM, C_PLUM_DARK, C_BONE_UND, C_RED_DEEP, C_LUNG_CORAL_UND, C_ART_WALL_UND, C_CAP_GLASS_UND}
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        if px[nx, ny][:3] not in dark_set:
                            opx[x, y] = rgba(outline_color)
                            break
    return out


def despike_rgba(im: Image.Image, wrap_x: bool = False) -> Image.Image:
    """Remove isolated single-pixel color speckles inside flat 16-bit clusters."""
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            me = px[x, y]
            if me[3] == 0:
                continue
            nbrs = []
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx = (x + dx) % w if wrap_x else x + dx
                ny = y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                    nbrs.append(px[nx, ny])
            if me not in nbrs and len(nbrs) >= 3:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    opx[x, y] = top_n
    return out


def save_inspect_4x(
    im: Image.Image,
    name: str,
    scale: int = 4,
    frame_w: int | None = None,
    bg_color: tuple[int, int, int] = (140, 128, 136),
    y_guide: int | None = None,
) -> str:
    """Save enlarged nearest-neighbor inspection PNG in art/raw/b/inspect_<name>.png."""
    os.makedirs(RAW_B_DIR, exist_ok=True)
    w, h = im.size
    pad = 8
    canvas = Image.new("RGB", (w * scale + pad * 2, h * scale + pad * 2), bg_color)
    cpx = canvas.load()
    bg2 = (max(0, bg_color[0] - 12), max(0, bg_color[1] - 12), max(0, bg_color[2] - 12))
    for y in range(canvas.height):
        for x in range(canvas.width):
            if ((x // 8) + (y // 8)) % 2 == 1:
                cpx[x, y] = bg2
    up = im.convert("RGBA").resize((w * scale, h * scale), Image.Resampling.NEAREST)
    canvas.paste(up, (pad, pad), up)
    d = ImageDraw.Draw(canvas)
    if frame_w is not None:
        for fx in range(0, w + 1, frame_w):
            xl = pad + fx * scale
            d.line([(xl, 0), (xl, canvas.height - 1)], fill=(60, 220, 255))
    if y_guide is not None:
        yl = pad + y_guide * scale
        d.line([(0, yl), (canvas.width - 1, yl)], fill=(255, 80, 180))
    d.rectangle([pad - 1, pad - 1, pad + w * scale, pad + h * scale], outline=(255, 220, 80))
    out = os.path.join(RAW_B_DIR, f"inspect_{name}.png")
    canvas.save(out)
    return out


def verify_asset(
    path: str,
    expected_w: int,
    expected_h: int,
    opaque: bool = False,
    max_colors: int = 48,
):
    """Verify exact size, 1-bit or opaque alpha, and bounded color count."""
    im = Image.open(path)
    assert im.size == (expected_w, expected_h), f"{path}: expected {(expected_w, expected_h)}, got {im.size}"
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
    assert bad_alpha == 0, f"{path}: found {bad_alpha} invalid alpha pixels"
    assert len(colors) <= max_colors, f"{path}: {len(colors)} colors exceeds max {max_colors}"
    print(f"OK {os.path.relpath(path, ASSETS_DIR):28s} {expected_w:4d}x{expected_h:<3d} colors={len(colors):2d} opaque={opaque}")
