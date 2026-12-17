# SPDX-License-Identifier: CC-BY-4.0
"""Layout of the microscaling scales in v0.

Top: v0 as a linear sequence of 16-bit elements, split into rows of row
stride R (here 4 elements, 8 cells). Each row starts with alternating
A-scale (pink) and B-scale (yellow) cells forming scale pairs; the rest of
the row is unused scale space. Bottom: the same v0 contents viewed as a
matrix tile, one v0 row per tile row, with red lines every fourth row
(between lanes).

Each cell is one 8-bit scale, i.e. half of a 16-bit (pw) scale pair. The
layout is computed with the microscaling rules (spec_rules.Mx) for the
configuration of the lanes figure (ime-mx-v0-lanes): VLEN = 1024, SEW = 16,
TFOLD = 4, W = 4, LMUL = 2, block size 16, giving MLEN = 16 rows, row
stride R = 4 pairs (8 cells) and S_blocks = 2 active pairs per row; the
register is split into 4 lanes of MLEN/4 rows.
"""
from imefig import Figure, WHITE, BLACK, ARROW_BLUE, A_SCALE_PINK, B_SCALE_YELLOW, LANE_RED
from spec_rules import PW, Mx

MX = Mx(vlen=1024, sew=16, tfold=4, w=4, lmul=2, block_size=16)
LANES = 4                   # example implementation: lanes of MLEN/LANES rows
ROW_CELLS = 2 * MX.r        # 8: cells (8-bit scales) per row stride of R pairs
N_ROWS_STRIP = 4            # rows drawn in the linear strip
SCALE_FILL = {"A": A_SCALE_PINK, "B": B_SCALE_YELLOW}
CW, CH = 27, 24             # element size

# Linear strip
STRIP_X, STRIP_Y = 46, 72
ROW_W = ROW_CELLS * CW
# Matrix tile
TILE_X, TILE_Y = 370, 313
TILE_ROWS = MX.mlen
TILE_RH = (700 - TILE_Y) / TILE_ROWS

TEXT = 16.5
SMALL = 14
BRACE = dict(depth=14, color=ARROW_BLUE, sw=2)

fig = Figure(967, 715, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def elem_fill(c):
    """Fill of cell c (0-based) within a row: A or B scale, or padding."""
    scale = MX.v0_byte(c)
    return SCALE_FILL[scale[0]] if scale else WHITE


# --- linear strip ------------------------------------------------------------
n = ROW_CELLS * N_ROWS_STRIP
fig.grid(STRIP_X, STRIP_Y, n, 1, CW, CH, fill=lambda r, c: elem_fill(c % ROW_CELLS))
for k in range(N_ROWS_STRIP + 1):           # blue row boundaries
    x = STRIP_X + k * ROW_W
    fig.line(x - 0.5, 34, x - 0.5, 121, stroke=ARROW_BLUE, sw=2)
for k in range(N_ROWS_STRIP):
    fig.text(STRIP_X + k * ROW_W + 6, 66, f"row {k}", size=TEXT)
fig.text(18, 92, "v0", size=20)
# continuation dots
fig.line(916, 89.5, 943, 89.5, stroke=BLACK, sw=2, dash="1 4")

# row stride dimension (label left-aligned, not centred)
fig.arrow(STRIP_X, 44, STRIP_X + ROW_W, 44, sw=3, both=True, head=(9, 9))
fig.text(69, 31.5, f"row stride R × {PW}b elements", size=SMALL)

# scale-pair braces under row 0, one per active pair
PAIR_LABELS = [("first", "scale", "pair"), ("2nd", "scale", "pair")]
assert len(PAIR_LABELS) == MX.s_blocks
for i, lines in enumerate(PAIR_LABELS):
    x1 = STRIP_X + 2 * i * CW
    x2 = x1 + 2 * CW
    fig.brace_h(x1, x2, 106, **BRACE)
    for j, s in enumerate(lines):
        fig.text((x1 + x2) / 2, 134.5 + 18 * j, s, size=SMALL, anchor="middle")

# row scale-space braces under row 0 and row 3
for k in (0, N_ROWS_STRIP - 1):
    x1 = STRIP_X + k * ROW_W
    fig.brace_h(x1 + 1, x1 + ROW_W, 185, **BRACE)
    fig.text(x1 + ROW_W / 2 + 6, 227.5, f"row {k} scale space", size=TEXT + 0.5,
             anchor="middle")

# --- legend ------------------------------------------------------------------
for x, col, s in [(343, A_SCALE_PINK, "A scale"), (505, B_SCALE_YELLOW, "B scale")]:
    fig.rect(x + 0.5, 168.5, CW - 1, CH, fill=col)
    fig.text(x + 32, 186.5, s, size=TEXT)

# --- big block arrow down to the tile ------------------------------------------
XC = 483.5           # arrow axis
SHAFT, HEAD_W = 11.5, 22
Y0, Y_HEAD, Y_TIP = 230, 284, 303
fig.polygon([(XC - SHAFT, Y0), (XC + SHAFT, Y0), (XC + SHAFT, Y_HEAD),
             (XC + HEAD_W, Y_HEAD), (XC, Y_TIP), (XC - HEAD_W, Y_HEAD),
             (XC - SHAFT, Y_HEAD)], fill=ARROW_BLUE, stroke=BLACK, sw=2)

# --- matrix tile view ----------------------------------------------------------
fig.grid(TILE_X, TILE_Y, ROW_CELLS, TILE_ROWS, CW, TILE_RH, fill=lambda r, c: elem_fill(c),
         outline=3)
for r in range(MX.mlen // LANES, TILE_ROWS, MX.mlen // LANES):  # red lines between lanes
    y = TILE_Y + r * TILE_RH
    fig.line(358, y, 600, y, stroke=LANE_RED, sw=2)
for r in range(4):
    fig.text(295, TILE_Y + (r + 0.5) * TILE_RH + 7, f"row {r}", size=TEXT)
fig.text(611, 346, "v0", size=18, weight="bold")
fig.text(635, 346, "in matrix", size=18)
fig.text(611, 370, "tile representation", size=18)

fig.save()
