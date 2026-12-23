#!/usr/bin/env python3
"""Build web/assets/terrain.png as a 12-frame (384x32) transparent edge overlay for bone.png."""

import math
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from palette_util import (
    ASSETS_DIR,
    TRANS,
    rgba,
    save_preview_4x,
    assert_sprite_valid,
    C_OUTLINE,
    C_PLUM,
    C_CREAM,
    C_BONE_TOP,
    C_BONE_LT,
    C_BONE_MID,
    C_BONE_AMB,
    C_BONE_RUST,
    C_BONE_DK,
    C_BONE_CAV,
    C_BONE_UND,
)


def make_overlay_tile(
    top: bool = False,
    top_variant: int = 0,
    left: bool = False,
    right: bool = False,
    bot: bool = False,
    bot_variant: int = 0,
) -> Image.Image:
    """Create one 32x32 transparent edge-overlay tile (strictly 1-bit alpha)."""
    im = Image.new("RGBA", (32, 32), TRANS)
    if not (top or left or right or bot):
        # Inside A / B / C: 100% fully transparent!
        return im

    px = im.load()

    # Precompute smooth, organic uneven inner profiles (broad natural bone swells, NOT rapid sawtooth zig-zags!)
    # Top rim depth: 6..8px (pinned at 7px at x=0 and x=31 so TL / top A / top B / TR join seamlessly!)
    top_depth = [7] * 32
    if top:
        if top_variant == 0:
            # Top A / TL: broad gentle organic wave (7 -> 8 -> 7 -> 6 -> 7)
            offsets = [0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, -1, -1, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, 0, 0, 0]
        elif top_variant == 1:
            # Top B / TR: shifted broader organic wave (7 -> 6 -> 7 -> 8 -> 7)
            offsets = [0, 0, -1, -1, -1, -1, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0]
        else:
            offsets = [0] * 32
        top_depth = [7 + o for o in offsets]

    # Left lit wall width: 3..5px (broad gentle swell, pinned at 4px at y=0 and y=31)
    left_w = [4 + o for o in [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 0, 0]]

    # Right shaded wall width: 3..5px (broad gentle swell, pinned at 4px at y=0 and y=31)
    right_w = [4 + o for o in [0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]]

    # Ragged dark underside height from bottom edge y=31: 5..9px (chunky organic ragged lumps, pinned at 6px at x=0 and x=31!)
    if bot_variant == 0:
        bot_off = [0, 0, 0, 1, 2, 2, 2, 1, 1, 0, -1, -1, -1, 0, 1, 2, 3, 2, 2, 1, 0, 0, -1, -1, 0, 1, 1, 2, 1, 0, 0, 0]
    else:
        bot_off = [0, 0, -1, -1, 0, 1, 2, 2, 3, 2, 1, 0, 0, -1, -1, 0, 0, 1, 2, 2, 1, 1, 0, -1, -1, 0, 1, 2, 1, 0, 0, 0]
    bot_h = [6 + o for o in bot_off]

    # 1. Paint thin lit LEFT wall first (so top cream crust & dark underside cleanly layer on top at corners!)
    if left:
        for y in range(32):
            w = left_w[y]
            px[0, y] = rgba(C_OUTLINE)
            for x in range(1, w):
                if x == 1:
                    col = C_BONE_TOP
                elif x == 2:
                    col = C_BONE_LT if (y % 5 != 0) else C_BONE_TOP
                elif x == w - 1:
                    col = C_BONE_MID if ((x + y) % 3 == 0) else C_BONE_LT
                else:
                    col = C_BONE_LT
                px[x, y] = rgba(col)

    # 2. Paint shaded RIGHT wall
    if right:
        for y in range(32):
            w = right_w[y]
            px[31, y] = rgba(C_OUTLINE)
            for dx in range(1, w):
                x = 31 - dx
                if dx == 1:
                    col = C_BONE_DK if (y % 4 == 0) else C_BONE_RUST
                elif dx == 2:
                    col = C_BONE_RUST if (y % 3 == 0) else C_BONE_AMB
                else:
                    col = C_BONE_AMB
                px[x, y] = rgba(col)

    # 3. Paint TOP walkable pale cream rim (6-8px deep, uneven organic inner edge!)
    if top:
        for x in range(32):
            d = top_depth[x]
            # Crisp dark warm-plum top outline right at y=0
            px[x, 0] = rgba(C_OUTLINE if (left and x <= 1) or (right and x >= 30) else C_BONE_UND)
            for y in range(1, d):
                # Keep left/right vertical outline intact at x=0 / x=31
                if left and x == 0:
                    continue
                if right and x == 31:
                    continue
                if y == 1:
                    col = C_CREAM
                elif y == 2:
                    col = C_CREAM if ((x + y) % 4 != 0) else C_BONE_TOP
                elif y <= d - 3:
                    col = C_BONE_TOP
                elif y == d - 2:
                    col = C_BONE_TOP if ((x * 3 + y) % 4 == 0) else C_BONE_LT
                else:
                    # Soft uneven inner lip pixel transitioning into bone.png
                    col = C_BONE_LT if ((x + y) % 3 != 0) else C_BONE_MID
                # Warm shading right near right corner edge
                if right and x >= 29 and y >= 2:
                    col = C_BONE_LT if x == 29 else C_BONE_AMB
                px[x, y] = rgba(col)
        # Subtle inner dark corner bevel pixel for crisp rounded feel (without leaking bone.png at outer corner!)
        if left:
            px[1, 1] = rgba(C_BONE_UND)
        if right:
            px[30, 1] = rgba(C_OUTLINE)

    # 4. Paint RAGGED DARK UNDERSIDE (5-8px ragged organic dark edge flush at y=31!)
    if bot:
        for x in range(32):
            h = bot_h[x]
            # Extend slightly taller near left/right underside corners so corner shadow wraps cleanly
            if left and x <= 5:
                h = max(h, 8 - x // 2)
            if right and x >= 26:
                h = max(h, 8 - (31 - x) // 2)
            y_start = 32 - h
            px[x, 31] = rgba(C_OUTLINE)
            for y in range(y_start, 31):
                if left and x == 0:
                    px[x, y] = rgba(C_OUTLINE)
                    continue
                if right and x == 31:
                    px[x, y] = rgba(C_OUTLINE)
                    continue
                dist_bot = 31 - y  # 1 at y=30, increasing upward
                if dist_bot == 1:
                    col = C_OUTLINE if ((x + bot_variant) % 7 == 0) else C_BONE_UND
                elif dist_bot == 2:
                    col = C_BONE_UND if (x % 4 != 0) else C_PLUM
                elif dist_bot == 3:
                    col = C_BONE_CAV if (x % 5 != 0) else C_BONE_UND
                elif dist_bot <= h - 3:
                    col = C_BONE_DK if (dist_bot == 4) else C_BONE_RUST
                elif dist_bot == h - 2:
                    col = C_BONE_RUST
                else:
                    # Smoothly blending ragged underside upper rim into bone.png
                    col = C_BONE_AMB if ((x + y) % 3 != 0) else C_BONE_RUST
                px[x, y] = rgba(col)
        if left:
            px[1, 30] = rgba(C_OUTLINE)
        if right:
            px[30, 30] = rgba(C_OUTLINE)

    return im


def build_terrain_overlay():
    # Exact 12-frame order:
    # 0: TL, 1: top A, 2: top B, 3: TR,
    # 4: left wall, 5: inside A, 6: inside B, 7: right wall,
    # 8: inside C, 9: under left, 10: under mid, 11: under right
    tiles = [
        make_overlay_tile(top=True,  top_variant=0, left=True),   # 0: TL
        make_overlay_tile(top=True,  top_variant=0),              # 1: top A
        make_overlay_tile(top=True,  top_variant=1),              # 2: top B
        make_overlay_tile(top=True,  top_variant=1, right=True),  # 3: TR
        make_overlay_tile(left=True),                             # 4: left wall
        make_overlay_tile(),                                      # 5: inside A (fully transparent)
        make_overlay_tile(),                                      # 6: inside B (fully transparent)
        make_overlay_tile(right=True),                            # 7: right wall
        make_overlay_tile(),                                      # 8: inside C (fully transparent)
        make_overlay_tile(left=True,  bot=True, bot_variant=0),   # 9: under left (carries left wall!)
        make_overlay_tile(bot=True,   bot_variant=1),             # 10: under mid
        make_overlay_tile(right=True, bot=True, bot_variant=0),   # 11: under right (carries right wall!)
    ]

    sheet = Image.new("RGBA", (32 * 12, 32), TRANS)
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 32, 0))

    out = os.path.join(ASSETS_DIR, "terrain.png")
    sheet.save(out)
    save_preview_4x(sheet, "terrain_overlay", frame_w=32, scale=3)
    assert_sprite_valid(out, 384, 32)
    print("Built transparent overlay terrain.png (384x32)!")


if __name__ == "__main__":
    build_terrain_overlay()
