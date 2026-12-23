#!/usr/bin/env python3
"""Shared Part A palettes and crisp 16-bit pixel-art utilities (matching Stage 1 Bone Marrow)."""

import math
import os
from collections import Counter
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ART_DIR = os.path.join(ROOT, "art")
RAW_A_DIR = os.path.join(ART_DIR, "raw", "a")
ASSETS_DIR = os.path.join(ROOT, "web", "assets")

TRANS = (0, 0, 0, 0)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgba(rgb: tuple[int, int, int]) -> tuple[int, int, int, int]:
    return (rgb[0], rgb[1], rgb[2], 255)


# ==============================================================================
# SHARED CORE COLORS (harmonized with Stage 1 web/assets/palette.png)
# ==============================================================================
C_OUTLINE   = hex_to_rgb("#1e0a24")  # deep plum outline (Stage 1 exact)
C_PLUM      = hex_to_rgb("#4a1432")  # warm plum dark shadow
C_PLUMGRAY  = hex_to_rgb("#6e4c6b")  # muted plum-gray
C_SILVER    = hex_to_rgb("#9da3bd")  # cool silver-lavender
C_GLASS     = hex_to_rgb("#d6dce8")  # pale cool silver
C_WHITE     = hex_to_rgb("#fffef7")  # sunlit white

C_CREAM     = hex_to_rgb("#fef1cc")  # butter cream
C_CREAM_AP  = hex_to_rgb("#fde2b8")  # warm cream-apricot
C_PEACH_LT  = hex_to_rgb("#f5cca4")  # warm peach-tan
C_PEACH_MID = hex_to_rgb("#e0a47e")  # muted peach-tan shadow
C_PEACH_DK  = hex_to_rgb("#b8755c")  # deeper fibrous tan

# Gold / Amber (Complement, Heart arches, Pump, Weak Valve rim)
C_GOLD_LT   = hex_to_rgb("#fff07a")
C_GOLD      = hex_to_rgb("#fdd212")
C_GOLD_MID  = hex_to_rgb("#f59708")
C_GOLD_RUST = hex_to_rgb("#d9530c")
C_GOLD_DK   = hex_to_rgb("#a84208")

# Blood Reds & Corals
C_BLUSH     = hex_to_rgb("#ffbec6")
C_RED_LT    = hex_to_rgb("#ff7c88")
C_RED       = hex_to_rgb("#fa2438")
C_RED_MID   = hex_to_rgb("#d90f28")
C_RED_DK    = hex_to_rgb("#a80b22")
C_RED_DEEP  = hex_to_rgb("#73091d")

# Muscle / Valve Socket Berry-Rose
C_MUSC_HI   = hex_to_rgb("#ffd4d8")
C_MUSC_LT   = hex_to_rgb("#f796a8")
C_MUSC_MID  = hex_to_rgb("#e66480")
C_MUSC_DK   = hex_to_rgb("#c23b5d")
C_MUSC_DEEP = hex_to_rgb("#8c2046")
C_SOCK_LT   = hex_to_rgb("#cf6992")
C_SOCK_MID  = hex_to_rgb("#a63c6b")
C_SOCK_DK   = hex_to_rgb("#73204a")

# Strep Turquoise-Mint
C_STREP_HI  = hex_to_rgb("#d4fff8")
C_STREP_LT  = hex_to_rgb("#7cf5dc")
C_STREP_MID = hex_to_rgb("#30d4b8")
C_STREP_DK  = hex_to_rgb("#1ca392")
C_STREP_DP  = hex_to_rgb("#156e70")

# Neutrophil Marshmallow White / Pale Lavender
C_NEUT_HI   = hex_to_rgb("#fffef7")
C_NEUT_LT   = hex_to_rgb("#f7f2f7")
C_NEUT_MID  = hex_to_rgb("#e3dae8")
C_NEUT_DK   = hex_to_rgb("#c5b8d4")
C_NEUT_DEEP = hex_to_rgb("#9a8bb0")

# Hookworm Royal Violet / Orchid
C_WORM_HI   = hex_to_rgb("#ecc4ff")
C_WORM_LT   = hex_to_rgb("#c46ef2")
C_WORM_MID  = hex_to_rgb("#9940d4")
C_WORM_DK   = hex_to_rgb("#6f24a3")
C_WORM_DEEP = hex_to_rgb("#481470")

# ==============================================================================
# VEINS THEME PALETTE (tall plum & slate-rose canyon, cream valves, dusky pink light)
# ==============================================================================
V_SKY_TOP   = hex_to_rgb("#fce4ea")  # bright dusky pink glow from above
V_SKY_HI    = hex_to_rgb("#f5cedb")  # soft pale rose-pink
V_SKY_MID   = hex_to_rgb("#e8b6cb")  # dusky rose-mauve
V_SKY_LOW   = hex_to_rgb("#d89fb9")  # warm mauve mist

V_FAR_CREAM = hex_to_rgb("#f7e7d8")  # distant pale cream valve highlight
V_FAR_VALVE = hex_to_rgb("#e4cabf")  # distant pale cream valve body
V_FAR_LT    = hex_to_rgb("#d496b4")  # distant rose-mauve ridge
V_FAR_MID   = hex_to_rgb("#c07d9f")  # distant canyon wall
V_FAR_DK    = hex_to_rgb("#a8648a")  # distant canyon shade

V_NEAR_HI   = hex_to_rgb("#dca0bc")  # big soft muscle pillar highlight
V_NEAR_LT   = hex_to_rgb("#c782a3")  # muscle pillar lit face
V_NEAR_MID  = hex_to_rgb("#af668c")  # muscle pillar mid
V_NEAR_DK   = hex_to_rgb("#944d75")  # muscle pillar shade

V_TOP_HI    = hex_to_rgb("#f8e4ee")  # clearly lighter walkable top edge
V_TOP_MID   = hex_to_rgb("#e6c4d6")  # pale rose-slate top crust
V_ROCK_LT   = hex_to_rgb("#bd82a4")  # lit slate-rose rock
V_ROCK_MID  = hex_to_rgb("#9c5c84")  # mid slate-rose canyon rock
V_ROCK_DK   = hex_to_rgb("#7a3c66")  # rich plum canyon rock
V_ROCK_DEEP = hex_to_rgb("#5a234d")  # deep plum crevice
V_ROCK_CAV  = hex_to_rgb("#3e1338")  # darkest plum pocket

V_MOSS_HI   = hex_to_rgb("#b8f5e0")  # pale seafoam-mint vein fronds
V_MOSS_LT   = hex_to_rgb("#6cd9be")
V_MOSS_MID  = hex_to_rgb("#3aa89a")
V_MOSS_DK   = hex_to_rgb("#246e70")

# ==============================================================================
# HEART THEME PALETTE (coral & terracotta cathedral, gold arches, pale tendon pipes)
# ==============================================================================
H_SKY_GLOW  = hex_to_rgb("#fff6d4")  # sunlit warm cathedral window light
H_SKY_TOP   = hex_to_rgb("#fee3b6")  # golden-apricot upper vault
H_SKY_MID   = hex_to_rgb("#f8c9ab")  # warm peach-coral hall light
H_SKY_LOW   = hex_to_rgb("#efb098")  # soft coral-terracotta haze

H_FAR_GOLD  = hex_to_rgb("#f6cf94")  # pale distant gold arch
H_FAR_LT    = hex_to_rgb("#eab096")  # far lit coral hall
H_FAR_MID   = hex_to_rgb("#d9937e")  # far terracotta hall
H_FAR_DK    = hex_to_rgb("#c27768")  # far vaulted shadow

H_NEAR_TEND_HI = hex_to_rgb("#fbf0db")  # pale tendon organ-pipe highlight
H_NEAR_TEND_MD = hex_to_rgb("#e8d3ba")  # pale tendon pipe mid
H_NEAR_TEND_DK = hex_to_rgb("#cfb299")  # pale tendon pipe shade
H_NEAR_ARCH_LT = hex_to_rgb("#ebad86")  # near soft coral-gold arch
H_NEAR_ARCH_MD = hex_to_rgb("#d4866c")  # near terracotta arch
H_NEAR_ARCH_DK = hex_to_rgb("#ba6856")  # near arch shade

H_TOP_HI    = hex_to_rgb("#fff2cc")  # clearly lighter sunlit cream-gold floor top
H_TOP_MID   = hex_to_rgb("#f7d89c")  # pale warm gold-peach crust
H_HALL_LT   = hex_to_rgb("#ef966e")  # lit warm coral stone
H_HALL_MID  = hex_to_rgb("#d96b52")  # rich coral-terracotta stone
H_HALL_DK   = hex_to_rgb("#b8483c")  # deep terracotta stone
H_HALL_DEEP = hex_to_rgb("#8f2c2e")  # deep burgundy-terracotta recess
H_HALL_CAV  = hex_to_rgb("#631826")  # darkest carved shadow

H_MOSS_HI   = hex_to_rgb("#fff099")  # golden-coral floor buds / filigree
H_MOSS_LT   = hex_to_rgb("#f7c84d")
H_MOSS_MID  = hex_to_rgb("#e08834")
H_MOSS_DK   = hex_to_rgb("#a84a28")


def color_dist_sq(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    rmean = (c1[0] + c2[0]) * 0.5
    dr = c1[0] - c2[0]
    dg = c1[1] - c2[1]
    db = c1[2] - c2[2]
    return (2.0 + rmean / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rmean) / 256.0) * db * db


def nearest_color(rgb: tuple[int, int, int], allowed: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    best = allowed[0]
    best_d = color_dist_sq(rgb, best)
    for c in allowed[1:]:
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
    tol: float = 68.0,
    key_mode: str = "green",
    erode_halo: int = 1,
    remove_interior_key: bool = False,
) -> Image.Image:
    """Remove flat chroma background via border flood-fill with hard 1-bit alpha."""
    rgb_im = im.convert("RGB")
    w, h = rgb_im.size
    px = rgb_im.load()

    corners = [
        px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3],
        px[w // 2, 2], px[2, h // 2], px[w - 3, h // 2], px[w // 2, h - 3],
    ]
    key = Counter(corners).most_common(1)[0][0]

    def is_bg(r, g, b):
        if key_mode == "green":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if 82 <= hh <= 158 and ss > 0.36 and vv > 0.32 and g > max(r, b) * 1.22:
                return True
        elif key_mode == "magenta":
            hh, ss, vv = rgb_to_hsv(r, g, b)
            if (272 <= hh <= 338 or (hh >= 340 and r > 175 and b > 155 and g < 120)) and ss > 0.34 and vv > 0.32:
                return True
            if r > 165 and b > 145 and g < min(r, b) * 0.68:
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
                        if key_mode == "green" and g > max(r, b) + 14:
                            to_clear.append((x, y))
                        elif key_mode == "magenta" and min(r, b) > g + 22:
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


def sample_clean(
    im_rgba: Image.Image,
    target_w: int,
    target_h: int,
    allowed: list[tuple[int, int, int]],
    outline_col: tuple[int, int, int] = C_OUTLINE,
    alpha_thresh: int = 115,
    outline_boost: float = 0.28,
    white_boost: float = 0.34,
) -> Image.Image:
    """Crisp cell-mode downsampling directly onto an allowed color ramp with 1-bit alpha."""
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
                elif C_WHITE in cnt and cnt[C_WHITE] >= len(opaque) * white_boost:
                    best = C_WHITE
                opx[tx, ty] = rgba(best)
    return out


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


def despike_rgba(im: Image.Image, wrap_x: bool = False, wrap_y: bool = False) -> Image.Image:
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
                nx, ny = x + dx, y + dy
                if wrap_x:
                    nx %= w
                if wrap_y:
                    ny %= h
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                    nbrs.append(px[nx, ny])
            if len(nbrs) >= 3 and me not in nbrs:
                top_n, cnt_n = Counter(nbrs).most_common(1)[0]
                if cnt_n >= 3:
                    opx[x, y] = top_n
    return out


def ensure_outer_outline(
    im: Image.Image,
    outline_color: tuple[int, int, int] = C_OUTLINE,
    dark_set: set[tuple[int, int, int]] | None = None,
    skip_edges: set[str] | None = None,
) -> Image.Image:
    """Add 1px crisp dark plum outline around opaque pixels bordering transparency."""
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    if dark_set is None:
        dark_set = {outline_color, C_PLUM}
    skip = skip_edges or set()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                if ("left" in skip and x == 0) or ("right" in skip and x == w - 1):
                    continue
                if ("top" in skip and y == 0) or ("bottom" in skip and y == h - 1):
                    continue
                needs = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        if px[nx, ny][:3] not in dark_set:
                            needs = True
                            break
                if needs:
                    opx[x, y] = rgba(outline_color)
    return out


def save_preview_4x(
    im: Image.Image,
    name: str,
    bg_color: tuple[int, int, int] = (126, 114, 128),
    scale: int = 4,
    frame_w: int | None = None,
) -> str:
    """Save enlarged nearest-neighbour inspection preview into art/raw/a/inspect_<name>.png."""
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
    if frame_w is not None:
        d = ImageDraw.Draw(canvas)
        for fx in range(0, w + 1, frame_w):
            xline = pad + fx * scale
            d.line([(xline, 0), (xline, canvas.height - 1)], fill=(60, 220, 255))
        d.rectangle([pad - 1, pad - 1, pad + w * scale, pad + h * scale], outline=(255, 220, 80))
    os.makedirs(RAW_A_DIR, exist_ok=True)
    out = os.path.join(RAW_A_DIR, f"inspect_{name}.png")
    canvas.save(out)
    return out


def verify_png(path: str, exp_w: int, exp_h: int, opaque: bool = False, max_colors: int = 48):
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
    assert len(colors) <= max_colors, f"{path}: {len(colors)} colors > {max_colors}"
    print(f"OK {os.path.relpath(path, ASSETS_DIR):24s} {exp_w:4d}x{exp_h:<3d}  colors={len(colors):2d}  opaque={opaque}")
