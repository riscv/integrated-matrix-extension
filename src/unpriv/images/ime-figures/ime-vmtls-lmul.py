# SPDX-License-Identifier: CC-BY-SA-4.0
"""Tile loads/stores with LMUL > 1 (vmtl.v / vmts.v).

(a) LMUL=2, row-major order: a 10 × 24 element memory array (elements
0..239, row-major, leading dimension LD along the rows). The tile is the
8 × 8 block in the top-left corner; its left half (columns 0..3) maps to
register vd and its right half (columns 4..7) to vd+1. Light blue zigzag
arrows show the element order in memory and in the registers.

(b) LMUL=4, column-major order: an 18 × 10 element memory array (elements
0..179, column-major, leading dimension LD along the columns). The tile is
the 16 × 8 block in the top-left corner; each group of TFOLD=4 rows maps to
one of the registers vd..vd+3.
"""
from imefig import Figure, MAGENTA, REG_GREY, REG_YELLOW, TRAVERSE_LIGHT

# Register colours vd, vd+1, vd+2, vd+3 (sampled from the original figure).
REG_FILLS = [REG_GREY, "#ccffcc", REG_YELLOW, "#ccecff"]

NUM_SIZE = 13.5         # cell numbers
LABEL_SIZE = 17         # labels
CAPTION_SIZE = 18
CW = 31                 # cell width (all grids)
THICK = 3               # outline / tile border width
TRAV_HEAD = (9, 10)     # arrowhead of the traversal arrows
ORDER = dict(color=TRAVERSE_LIGHT, sw=3, head=TRAV_HEAD, link_sw=3)
DIM = dict(sw=2, head=(10, 11), size=LABEL_SIZE)

fig = Figure(1702, 675, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def grid(x, y, cols, rows, ch, number):
    """Grid of ``CW`` × ``ch`` cells numbered ``number(r, c)``, thick outline."""
    fig.grid(x, y, cols, rows, CW, ch, outline=THICK, labels=number, size=NUM_SIZE)


def row_order(x, y, cols, rows, ch, margin=13):
    """Row-major element order: left to right along each row, then back
    diagonally to the start of the next row."""
    fig.zigzag(x + margin, x + cols * CW - margin, y + 0.5 * ch, ch, rows,
               link_from=(-TRAV_HEAD[0], 2), **ORDER)


def col_order(x, y, cols, rows, ch, margin=9):
    """Column-major element order: top to bottom along each column, then
    back diagonally to the top of the next column."""
    fig.zigzag(y + margin, y + rows * ch - margin, x + 0.5 * CW, CW, cols, vertical=True,
               link_from=(2, -TRAV_HEAD[0]), **ORDER)


def mapping(x1, y1, x2, y2):
    """Double-headed magenta arrow between memory and a register tile."""
    fig.arrow(x1, y1, x2, y2, color=MAGENTA, sw=6, both=True, head=(16, 18))


def reg_name(k):
    """Name of the k-th register of the group."""
    return "vd" if k == 0 else f"vd+{k}"


# ---------------------------------------------------------------------------
# (a) LMUL=2, row-major order
# ---------------------------------------------------------------------------
A_X, A_Y = 27, 42
A_COLS, A_ROWS, A_CH = 24, 10, 27.7
A_TILE_ROWS, A_TILE_COLS = 8, 4        # per register
A_LMUL = 2

# Memory array: register blocks shaded, element order, numbered grid, then
# a thick outline around each register's block.
for k in range(A_LMUL):
    fig.fill_cells(A_X + k * A_TILE_COLS * CW, A_Y, A_TILE_COLS, A_TILE_ROWS, CW, A_CH,
                   REG_FILLS[k])
row_order(A_X, A_Y, A_COLS, A_ROWS, A_CH, margin=14)
grid(A_X, A_Y, A_COLS, A_ROWS, A_CH, lambda r, c: A_COLS * r + c)
for k in range(A_LMUL):
    fig.rect(A_X + k * A_TILE_COLS * CW, A_Y, A_TILE_COLS * CW, A_TILE_ROWS * A_CH, sw=THICK)

# leading dimension LD along the rows
fig.dim_h(A_X, A_X + A_COLS * CW, 31.5, "leading dimension LD", label_x=380, label_y=21,
          **DIM)

# Registers vd, vd+1: 8 × 4 tiles below the memory array.
AT_Y, AT_CH = 404, 28.5
AT_PITCH = 5 * CW                      # tile k starts at column 5k
for k in range(A_LMUL):
    tx = A_X + k * AT_PITCH
    c0 = k * A_TILE_COLS
    fig.fill_cells(tx, AT_Y, A_TILE_COLS, A_TILE_ROWS, CW, AT_CH, REG_FILLS[k])
    row_order(tx, AT_Y, A_TILE_COLS, A_TILE_ROWS, AT_CH)
    grid(tx, AT_Y, A_TILE_COLS, A_TILE_ROWS, AT_CH, lambda r, c: A_COLS * r + c0 + c)
    fig.text(tx + A_TILE_COLS * CW / 2, 658, reg_name(k), size=LABEL_SIZE, anchor="middle")
    # from the bottom of the memory block to the top of the register tile
    bx = A_X + (c0 + A_TILE_COLS / 2) * CW
    mapping(bx - 2, A_Y + A_TILE_ROWS * A_CH + 1, tx + A_TILE_COLS * CW / 2 - 2, AT_Y - 12)

fig.text(579, 520, "(a) LMUL=2 row-major order tile load/store", size=CAPTION_SIZE,
         anchor="middle")

# ---------------------------------------------------------------------------
# (b) LMUL=4, column-major order
# ---------------------------------------------------------------------------
B_X, B_Y = 988, 42
B_COLS, B_ROWS, B_CH = 10, 18, 28.08
TFOLD = 4                              # rows per register
B_TILE_COLS = 8
B_LMUL = 4

for k in range(B_LMUL):
    fig.fill_cells(B_X, B_Y + k * TFOLD * B_CH, B_TILE_COLS, TFOLD, CW, B_CH, REG_FILLS[k])
col_order(B_X, B_Y, B_COLS, B_ROWS, B_CH)
grid(B_X, B_Y, B_COLS, B_ROWS, B_CH, lambda r, c: B_ROWS * c + r)
for k in range(B_LMUL):
    fig.rect(B_X, B_Y + k * TFOLD * B_CH, B_TILE_COLS * CW, TFOLD * B_CH, sw=THICK)

# TFOLD (one register's rows) and leading dimension LD along the columns
fig.dim_v(964, B_Y + 2, B_Y + TFOLD * B_CH + 1, "TFOLD", label_x=955,
          label_y=B_Y + TFOLD * B_CH / 2, **DIM)
fig.dim_v(977.5, B_Y + 2, B_Y + B_ROWS * B_CH + 1, "leading dimension LD", label_x=967,
          label_y=278.5, **DIM)

# Registers vd..vd+3: 4 × 8 tiles to the right of the memory array.
BT_X, BT_PITCH = 1391, 140
for k in range(B_LMUL):
    ty = B_Y + k * BT_PITCH
    r0 = k * TFOLD
    fig.fill_cells(BT_X, ty, B_TILE_COLS, TFOLD, CW, B_CH, REG_FILLS[k])
    col_order(BT_X, ty, B_TILE_COLS, TFOLD, B_CH)
    grid(BT_X, ty, B_TILE_COLS, TFOLD, B_CH, lambda r, c: B_ROWS * c + r0 + r)
    fig.text(1653, ty + 53, reg_name(k), size=LABEL_SIZE)
    # from the right edge of the memory band to the left edge of the tile
    band_y = B_Y + (r0 + TFOLD / 2) * B_CH
    mapping(B_X + B_TILE_COLS * CW + 1, band_y, BT_X - 3, ty + TFOLD * B_CH / 2)

fig.text(1335.5, 621, "(b) LMUL=4 column-major order tile load/store", size=CAPTION_SIZE,
         anchor="middle")

fig.save()
