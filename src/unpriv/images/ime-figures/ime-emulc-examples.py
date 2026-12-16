# SPDX-License-Identifier: CC-BY-4.0
"""Tile shapes of A, B^T and C for VLEN/SEW = 16 and different TFOLD.

Three panels: (a) TFOLD=1, MLEN=16, EMUL_C=16; (b) TFOLD=2, MLEN=8,
EMUL_C=4; (c) TFOLD=4, MLEN=4, EMUL_C=1. In each panel the peach A tile
(MLEN rows × TFOLD columns) sits left of the green MLEN × MLEN C tile and
the blue B^T tile (TFOLD rows × MLEN columns) sits above it. Thick lines in
C separate the EMUL_C vector registers, each holding TFOLD columns of C.

The panels are the architecturally permissible TFOLD values for L =
VLEN/SEW, and MLEN and EMUL_C follow from L and TFOLD (see spec_rules.py).
"""
from imefig import Figure, A_PEACH, B_BLUE, C_GREEN, TILE_LINE
import spec_rules as spec

L = 16               # VLEN/SEW
CELL = 82.5          # cell pitch
# Line widths in px. The figure is shown at about 0.4 of its 330 dpi size,
# so THICK (~1.4 pt on the page) must be clearly heavier than THIN (~0.3 pt):
# it outlines the A, B^T and C tiles and separates the TFOLD-wide vector
# registers that make up C.
THIN, THICK = 3, 16
TILE = dict(stroke=TILE_LINE, sw=THIN, outline=THICK)
BOTTOM = 1504        # bottom edge of the A and C tiles
LABEL = 66           # A, B^T, C font size
CAPTION = 74         # caption font size
CAPTION_Y = 1622     # caption baseline

fig = Figure(4224, 1696, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi

# Panel layout per TFOLD: (C left edge, caption x).
LAYOUT = {1: (190, 205), 2: (2005, 1634), 4: (3642, 2995)}
assert sorted(LAYOUT) == spec.permissible_tfolds(L)

for n, tfold in enumerate(spec.permissible_tfolds(L)):
    tag = f"({chr(ord('a') + n)})"
    cx, capx = LAYOUT[tfold]
    mlen = spec.mlen(L, tfold)
    emul_c = spec.emul_c(L, tfold)
    cy = BOTTOM - mlen * CELL
    ax = cx - CELL - tfold * CELL          # one empty cell between A and C
    by = cy - CELL - tfold * CELL          # one empty cell between B^T and C
    fig.grid(ax, cy, tfold, mlen, CELL, CELL, fill=A_PEACH, **TILE)
    fig.grid(cx, by, mlen, tfold, CELL, CELL, fill=B_BLUE, **TILE)
    fig.grid(cx, cy, mlen, mlen, CELL, CELL, fill=C_GREEN, col_groups=tfold, **TILE)
    # A and B^T are centred in their (single-register) tiles.
    mid_long, mid_short = (mlen - 1) / 2, (tfold - 1) / 2
    fig.cell_text(ax, cy, CELL, CELL, mid_long, mid_short, "A", size=LABEL, weight="bold")
    fig.cell_text(cx, by, CELL, CELL, mid_short, mid_long, "B^{T}", size=LABEL,
                  weight="bold")
    # C at the height of A, near the tile centre. With several registers the
    # centre is a register border, so C goes in the cell just left of it.
    c_col = mid_long if emul_c == 1 else mlen // 2 - 1
    fig.cell_text(cx, cy, CELL, CELL, mid_long, c_col, "C", size=LABEL, weight="bold")
    fig.text(capx, CAPTION_Y, f"{tag} TFOLD={tfold}, MLEN={mlen}, EMUL_C={emul_c}",
             size=CAPTION)

fig.save()
