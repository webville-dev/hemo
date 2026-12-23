#!/usr/bin/env python3
"""Extended sunlit 16-bit palette & pixel-art utilities for Artist C (Part C sprites, screens, wound theme)."""

import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ART_DIR = os.path.join(ROOT, "art")
RAW_DIR = os.path.join(ART_DIR, "raw")
RAW_C_DIR = os.path.join(RAW_DIR, "c")
ASSETS_DIR = os.path.join(ROOT, "web", "assets")
WOUND_DIR = os.path.join(ASSETS_DIR, "wound")

sys.path.insert(0, RAW_DIR)
from palette_util import (
    PALETTE_HEX as STAGE1_HEX,
    PALETTE_RGB as STAGE1_RGB,
    hex_to_rgb,
    color_dist_sq,
    nearest_color,
    rgb_to_hsv,
    flood_remove_bg,
    remove_orphans,
    rgba,
    TRANS,
    # Stage 1 named colors
    C_OUTLINE, C_PLUM, C_PLUMGRAY, C_SILVER, C_GLASS, C_WHITE,
    C_CREAM, C_CREAM_AP, C_SKY, C_PEACH,
    C_ROSE, C_CORAL, C_RIVER, C_BERRY,
    C_LAV_LT, C_LAV_MID, C_LAV_DK, C_LAV_DEEP,
    C_BONE_TOP, C_BONE_LT, C_BONE_MID, C_BONE_AMB, C_BONE_RUST, C_BONE_DK, C_BONE_CAV, C_BONE_UND,
    C_RED_LT, C_RED, C_RED_MID, C_RED_DK, C_RED_DEEP, C_BLUSH,
    C_GOLD_LT, C_GOLD, C_GOLD_MID, C_GOLD_DK,
    C_CYAN_LT, C_CYAN, C_CYAN_MID, C_CYAN_DK,
    C_LIME_LT, C_LIME, C_LIME_MID, C_LIME_DK,
    C_MINT_LT, C_MINT, C_TEAL, C_TEAL_DK,
)

# ==============================================================================
# CURATED PART C & WOUND THEME RAMPS (flat, sunlit, dark-plum harmonized)
# ==============================================================================
C_PLUM_LINE   = hex_to_rgb("#3d1230")  # Core dark plum accent

# Caramel Scab Crust (wound ground, scab.png, wound/ledge.png, ending scab)
C_SCAB_HI     = hex_to_rgb("#ffefc8")  # Sunlit cream-caramel top highlight
C_SCAB_TOP    = hex_to_rgb("#f4cc88")  # Pale golden-caramel walkable crust
C_SCAB_LT     = hex_to_rgb("#de9c52")  # Warm light caramel
C_SCAB_MID    = hex_to_rgb("#bf6d30")  # Rich caramel-toffee body
C_SCAB_DK     = hex_to_rgb("#96441e")  # Deep roasted cinnamon
C_SCAB_DEEP   = hex_to_rgb("#6e271c")  # Dark burnt-caramel crevice
C_SCAB_UND    = hex_to_rgb("#47141e")  # Deep plum-caramel underside

# Wound Golden Evening Sky & Distant Outdoors (pale, low contrast!)
C_ESKY_HI     = hex_to_rgb("#fff7d6")  # Bright pale sunset cream
C_ESKY_LT     = hex_to_rgb("#ffe6a8")  # Warm pale butter-gold sky
C_ESKY_MID    = hex_to_rgb("#ffd185")  # Golden evening sky
C_ESKY_WARM   = hex_to_rgb("#ffba78")  # Warm apricot-gold lower sky
C_ESKY_HORIZ  = hex_to_rgb("#f5a67e")  # Soft golden-peach horizon haze
C_EFAR_LT     = hex_to_rgb("#e8967c")  # Pale dusty coral-gold hill
C_EFAR_MID    = hex_to_rgb("#d48278")  # Muted warm terracotta treeline
C_EFAR_DK     = hex_to_rgb("#bd7272")  # Soft dusk-rose far shadow

# Wound Coral Cliff & Fibrin Rigging (near.png — still paler than foreground!)
C_CLIFF_HI    = hex_to_rgb("#ffd0bd")  # Sunlit coral-peach cliff rim
C_CLIFF_LT    = hex_to_rgb("#f2a494")  # Soft salmon-coral cliff light
C_CLIFF_MID   = hex_to_rgb("#dc7d78")  # Warm dusty coral mid
C_CLIFF_DK    = hex_to_rgb("#bd5c66")  # Muted berry-coral shadow
C_FIB_HI      = hex_to_rgb("#fff3cf")  # Pale cream fibrin rope highlight
C_FIB_MID     = hex_to_rgb("#edd39a")  # Soft golden-cream fibrin rope
C_FIB_DK      = hex_to_rgb("#cfab76")  # Shaded fibrin strand

# Violet-Plum (Leech & Mosquito)
C_VIO_LT      = hex_to_rgb("#9b7ec4")  # Soft violet highlight
C_VIO_MID     = hex_to_rgb("#6c4d94")  # Rich plum-violet body
C_VIO_DK      = hex_to_rgb("#4a2d6b")  # Deep violet-indigo shadow
C_VIO_DEEP    = hex_to_rgb("#33194d")  # Dark aubergine band

# Child Skin & Warm Cutaway Neutrals (map.png, ending.png)
C_SKIN_HI     = hex_to_rgb("#ffdfc4")
C_SKIN_LT     = hex_to_rgb("#f5be98")
C_SKIN_MID    = hex_to_rgb("#de946c")
C_SKIN_DK     = hex_to_rgb("#b8684b")
C_SKIN_DEEP   = hex_to_rgb("#854036")

# Map Soft Parchment / Body Cutaway Backdrop
C_MAP_BG      = hex_to_rgb("#fff3dc")  # Warm plain sunlit cream (top/bottom/left text margin)
C_MAP_BG2     = hex_to_rgb("#f7e0be")  # Soft subtle warm card tint
C_MAP_BODY_LT = hex_to_rgb("#f7cfb5")  # Friendly child silhouette pale coral-peach
C_MAP_BODY_MD = hex_to_rgb("#e8b098")  # Child silhouette soft shade
C_MAP_BODY_DK = hex_to_rgb("#cf8d7b")  # Child silhouette outline-tint
C_MAP_HAIR    = hex_to_rgb("#78402e")  # Warm chestnut hair
C_MAP_HAIR_LT = hex_to_rgb("#a86448")  # Warm chestnut highlight

# Denim / Sky Shorts & Grass Accents (ending.png)
C_DENIM_HI    = hex_to_rgb("#8cd2f5")
C_DENIM_MID   = hex_to_rgb("#4aa4e0")
C_DENIM_DK    = hex_to_rgb("#2672b5")
C_DENIM_DEEP  = hex_to_rgb("#1a4678")


def remove_chroma(im: Image.Image, mode: str = "magenta", tol: float = 68.0, erode_halo: int = 2, remove_interior: bool = False) -> Image.Image:
    """Cleanly remove flat chroma key (magenta or green) from Nano Banana image with optional interior key removal."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    corners = [
        px[3, 3], px[w - 4, 3], px[3, h - 4], px[w - 4, h - 4],
        px[w // 2, 3], px[3, h // 2], px[w - 4, h // 2], px[w // 2, h - 4],
    ]
    key = Counter(corners).most_common(1)[0][0]

    def is_bg(r: int, g: int, b: int) -> bool:
        hh, ss, vv = rgb_to_hsv(r, g, b)
        if mode == "magenta":
            if (272 <= hh <= 338) and ss > 0.32 and vv > 0.35:
                return True
            if r > 155 and b > 140 and g < min(r, b) * 0.68:
                return True
        elif mode == "green":
            if (78 <= hh <= 162) and ss > 0.35 and vv > 0.30 and g > max(r, b) * 1.18:
                return True
            if g > 120 and g > max(r, b) * 1.25:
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

    if remove_interior:
        for y in range(h):
            for x in range(w):
                if not bg[y][x] and is_bg(*px[x, y]):
                    bg[y][x] = True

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
                        if mode == "green" and g > max(r, b) + 12:
                            to_clear.append((x, y))
                        elif mode == "magenta" and (r + b) * 0.5 > g + 35 and b > g + 20:
                            to_clear.append((x, y))
                        else:
                            dist = math.sqrt((r - key[0]) ** 2 + (g - key[1]) ** 2 + (b - key[2]) ** 2)
                            if dist <= tol * 1.65:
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


def keep_largest_components(im: Image.Image, min_ratio: float = 0.015) -> Image.Image:
    """Remove tiny detached background flecks while preserving all real sprite parts."""
    w, h = im.size
    px = im.load()
    vis = [[False] * w for _ in range(h)]
    comps = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0 and not vis[y][x]:
                comp = []
                st = [(x, y)]
                vis[y][x] = True
                while st:
                    cx, cy = st.pop()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h and not vis[ny][nx] and px[nx, ny][3] > 0:
                            vis[ny][nx] = True
                            st.append((nx, ny))
                comps.append(comp)
    if not comps:
        return im
    max_sz = max(len(c) for c in comps)
    thresh = max(4, int(max_sz * min_ratio))
    out = Image.new("RGBA", (w, h), TRANS)
    opx = out.load()
    for c in comps:
        if len(c) >= thresh:
            for (x, y) in c:
                opx[x, y] = px[x, y]
    return out


def sample_grid_clean(
    im_rgba: Image.Image,
    target_w: int,
    target_h: int,
    allowed: list[tuple[int, int, int]],
    outline_col: tuple[int, int, int] = C_OUTLINE,
    alpha_thresh: int = 115,
    outline_boost: float = 0.30,
    white_boost: float = 0.36,
) -> Image.Image:
    """Crisp cell-mode downsampling directly onto an allowed palette with hard 1-bit alpha."""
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
                if outline_col in cnt and cnt[outline_col] >= len(opaque) * outline_boost:
                    best = outline_col
                elif C_WHITE in cnt and C_WHITE in allowed and cnt[C_WHITE] >= len(opaque) * white_boost:
                    best = C_WHITE
                opx[tx, ty] = rgba(best)
    return out


def ensure_outline_c(im: Image.Image, outline_color: tuple[int, int, int] = C_OUTLINE, extra_dark=()) -> Image.Image:
    """Add crisp 1px dark plum outline around any non-dark opaque pixel bordering transparency."""
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    dark_set = {outline_color, C_PLUM, C_PLUM_LINE, C_BONE_UND, C_RED_DEEP, C_SCAB_UND, C_VIO_DEEP} | set(extra_dark)
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                needs = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        if px[nx, ny][:3] not in dark_set:
                            needs = True
                            break
                if needs:
                    opx[x, y] = rgba(outline_color)
    return out


def despike_rgba(im: Image.Image, wrap_x: bool = False) -> Image.Image:
    """Clean isolated 1px color noise specks while preserving intentional outlines & eyes."""
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    keep_cols = {C_OUTLINE, C_PLUM, C_PLUM_LINE, C_WHITE}
    for y in range(h):
        for x in range(w):
            me = px[x, y]
            if me[3] == 0 or me[:3] in keep_cols:
                continue
            nbrs = []
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx = (x + ox) % w if wrap_x else x + ox
                ny = y + oy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                    nbrs.append(px[nx, ny])
            if me not in nbrs and len(nbrs) >= 3:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    opx[x, y] = top_n
    return out


def save_inspect_4x(im: Image.Image, name: str, scale: int = 4, frame_w: int | None = None, bg_color=(138, 126, 136)) -> str:
    """Save enlarged nearest-neighbour inspection PNG into art/raw/c/inspect_<name>.png."""
    os.makedirs(RAW_C_DIR, exist_ok=True)
    w, h = im.size
    pad = 8
    canvas = Image.new("RGB", (w * scale + pad * 2, h * scale + pad * 2), bg_color)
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
            xl = pad + fx * scale
            d.line([(xl, 0), (xl, canvas.height - 1)], fill=(60, 220, 255))
        d.rectangle([pad - 1, pad - 1, pad + w * scale, pad + h * scale], outline=(255, 220, 80))
    out = os.path.join(RAW_C_DIR, f"inspect_{name}.png")
    canvas.save(out)
    return out


def verify_png_basic(path: str, exp_w: int, exp_h: int, opaque: bool = False, max_colors: int = 48):
    """Assert exact dimensions, 1-bit or opaque alpha, and clean limited color count."""
    im = Image.open(path)
    assert im.size == (exp_w, exp_h), f"{path}: expected {(exp_w, exp_h)}, got {im.size}"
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
    assert bad_alpha == 0, f"{path}: {bad_alpha} invalid alpha pixels"
    assert len(colors) <= max_colors, f"{path}: too many colors ({len(colors)} > {max_colors})"
    print(f"OK {os.path.relpath(path, ROOT):32s} {exp_w:4d}x{exp_h:<3d} colors={len(colors):2d} opaque={opaque}")
