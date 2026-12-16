# SPDX-License-Identifier: CC-BY-4.0
"""Geometry of tile loads and stores.

(a) Row-major order: a 10 × 24 matrix in memory (elements numbered in memory
order, leading dimension LD = 24). The MLEN × TFOLD tile in its top-left
corner (8 rows of 4 elements) is loaded into a vector register; rows are
traversed left to right.

(b) Column-major order: an 18 × 10 matrix in memory (columns of LD = 18
elements). The TFOLD × MLEN tile (4 rows of 8 columns) is loaded into a
vector register; columns are traversed top to bottom.

Blue arrows show the memory / register element order, magenta arrows the
mapping of the tile from memory into the vector register.

Both panels are vmtl.v with VLEN/SEW = 32, TFOLD = 4, LMUL = 1 and VL = 32.
The shaded memory cells, and each register element's label (its memory
offset), are computed from the vmtl.v address rule and the Sail function
tile_reg_idx (see spec_rules.py); the arrows follow the memory offsets and
the register element indices.
"""
from imefig import Figure, WHITE, MAGENTA, REG_GREY, TRAVERSE_BLUE, cell_box, in_order
from spec_rules import mlen, tile_reg_idx, vmtl_offset

# Configuration
L = 32                    # VLEN/SEW: SEW-bit elements per register
TFOLD = 4
MLEN = mlen(L, TFOLD)     # 8
LMUL = 1
LINESIZE = TFOLD * LMUL
VL = L * LMUL             # one full register group

# Colours sampled from the original figure.
TILE_GREY_A = "#f2f2f2"   # tile cells, panel (a); panel (b) uses REG_GREY
TRAVERSAL = "#5ca4d7"     # element order inside the matrix in memory
CONNECT = "#5ba1d3"       # thin "carriage return" lines in the register

CW = 31                   # cell width
NUM_SIZE = 14             # cell number font size
LABEL = 18                # label font size
CAPTION = 22              # caption font size
THIN, THICK = 1, 3        # grid line / outline widths
DIM = dict(sw=3, head=(10, 9), size=LABEL)          # dimension arrows
MEM_ORDER = dict(color=TRAVERSAL, sw=3, head=(9, 11))  # element order in memory
REG_ORDER = dict(color=TRAVERSE_BLUE, sw=3, head=(12, 11), link_sw=1.5,
                 link_color=CONNECT)                # element order in the register

fig = Figure(1652, 734, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def vmtl(ld, mem_cell, reg_cell):
    """The tile transferred by vmtl.v with leading dimension ``ld``.

    ``mem_cell(offset)`` and ``reg_cell(e)`` give the grid cells of a
    memory offset and of register element e. Returns the memory cells of
    the tile, {register cell: memory offset} and {register cell: e}.
    """
    tile, labels, elems = [], {}, {}
    for i in range(VL):
        off = vmtl_offset(i, LINESIZE, ld)
        e = tile_reg_idx(i, LMUL, TFOLD, L)
        tile.append(mem_cell(off))
        labels[reg_cell(e)] = off
        elems[reg_cell(e)] = e
    return tile, labels, elems


def number_grid(x, y, cols, rows, ch, numbers, tile, tile_fill):
    """Matrix in memory: grid with cells numbered by ``numbers``; the
    ``tile`` cells (a rectangular block) are shaded and outlined."""
    fig.grid(x, y, cols, rows, CW, ch, sw=THIN, outline=THICK, labels=numbers, size=NUM_SIZE,
             fill=lambda r, c: tile_fill if (r, c) in tile else WHITE)
    r0, c0, tile_rows, tile_cols = cell_box(tile)
    fig.rect(x + c0 * CW, y + r0 * ch, tile_cols * CW, tile_rows * ch, sw=THICK)


def tile_register(x, y, cols, rows, ch, numbers, fill):
    """Vector register holding the tile: uniformly shaded grid with cells
    numbered by ``numbers`` (the elements' memory offsets)."""
    fig.grid(x, y, cols, rows, CW, ch, fill=fill, sw=THIN, outline=THICK, labels=numbers,
             size=NUM_SIZE)


def map_arrow(x1, y1, x2, y2):
    """Thick magenta arrow mapping the tile from memory into the register."""
    fig.arrow(x1, y1, x2, y2, color=MAGENTA, sw=6, head=(16, 16))


# ---------------------------------------------------------------------------
# (a) row-major order
# ---------------------------------------------------------------------------
A_X, A_Y = 56, 84
A_LD, A_ROWS, A_CH = 24, 10, 27.2       # 10 rows of LD = 24 elements
REG_A_Y, REG_A_CH = 438, 27
A_MLEN_X, A_MLEN_LABEL_X = 40.5, 31     # MLEN arrows and their label baseline

mem_a = {(r, c): r * A_LD + c for r in range(A_ROWS) for c in range(A_LD)}
# Register: MLEN rows of TFOLD elements.
tile_a, reg_a, elem_a = vmtl(A_LD, lambda off: divmod(off, A_LD),
                             lambda e: divmod(e, TFOLD))

number_grid(A_X, A_Y, A_LD, A_ROWS, A_CH, mem_a, tile_a, TILE_GREY_A)
# Memory order: every row left to right.
fig.order_arrows(A_X, A_Y, CW, A_CH, in_order(mem_a), inset=(12, 18), across=17,
                 **MEM_ORDER)

fig.dim_h(A_X + 1, A_X + TFOLD * CW - 2, 59, "TFOLD", label_y=49, **DIM)
fig.dim_h(A_X, A_X + A_LD * CW - 1, 74, "leading dimension LD", label_y=61, **DIM)
fig.dim_v(A_MLEN_X, A_Y + 3, A_Y + MLEN * A_CH, "MLEN", label_x=A_MLEN_LABEL_X, **DIM)
fig.text(440, 382, "matrix in memory", size=LABEL, anchor="middle")

map_arrow(117, A_Y + MLEN * A_CH + 2, 117, REG_A_Y + 5)

# Vector register: the tile rows one after the other.
tile_register(A_X, REG_A_Y, TFOLD, MLEN, REG_A_CH, reg_a, TILE_GREY_A)
fig.order_arrows(A_X, REG_A_Y, CW, REG_A_CH, in_order(elem_a), inset=(14, 18), across=14.5,
                 link_from=(-7, 4), link_to=(6, -4), **REG_ORDER)
fig.dim_v(A_MLEN_X, REG_A_Y + 3, REG_A_Y + MLEN * REG_A_CH, "MLEN",
          label_x=A_MLEN_LABEL_X, **DIM)
fig.text(191, 540, "vector", size=LABEL)
fig.text(191, 565, "register", size=LABEL)

fig.text(476.5, 698, "(a) row-major-order", size=CAPTION, anchor="middle")

# ---------------------------------------------------------------------------
# (b) column-major order
# ---------------------------------------------------------------------------
B_X, B_Y = 955, 84
B_COLS, B_LD, B_CH = 10, 18, 27.11      # 10 columns of LD = 18 elements
REG_B_X = 1358
B_MLEN_Y, B_MLEN_LABEL_Y = 70, 60       # MLEN arrows and their label baseline

mem_b = {(r, c): c * B_LD + r for r in range(B_LD) for c in range(B_COLS)}
# Register, drawn transposed: TFOLD rows, one column per MLEN line.
tile_b, reg_b, elem_b = vmtl(B_LD, lambda off: divmod(off, B_LD)[::-1],
                             lambda e: divmod(e, TFOLD)[::-1])

number_grid(B_X, B_Y, B_COLS, B_LD, B_CH, mem_b, tile_b, REG_GREY)
# Memory order: every column top to bottom.
fig.order_arrows(B_X, B_Y, CW, B_CH, in_order(mem_b), inset=(9, 19), across=18,
                 **MEM_ORDER)

fig.dim_h(B_X + 2, B_X + MLEN * CW - 1, B_MLEN_Y, "MLEN", label_y=B_MLEN_LABEL_Y, **DIM)
fig.dim_v(928.5, B_Y + 4, B_Y + TFOLD * B_CH + 1, "TFOLD", label_x=922, **DIM)
fig.dim_v(943, B_Y + 5, B_Y + B_LD * B_CH, "leading dimension LD", label_x=933, **DIM)
fig.text(1113, 598, "matrix in memory", size=LABEL, anchor="middle")

map_arrow(B_X + MLEN * CW + 2, 138, REG_B_X - 2, 138)

# Vector register: the tile columns one after the other.
tile_register(REG_B_X, B_Y, MLEN, TFOLD, B_CH, reg_b, REG_GREY)
fig.order_arrows(REG_B_X, B_Y, CW, B_CH, in_order(elem_b), inset=(10, 13.44),
                 across=17.5, link_from=(5, -13), link_to=(-3, -1), **REG_ORDER)
fig.dim_h(REG_B_X + 2, REG_B_X + MLEN * CW - 1, B_MLEN_Y, "MLEN", label_y=B_MLEN_LABEL_Y,
          **DIM)
fig.text(1458, 213, "vector", size=LABEL)
fig.text(1458, 238, "register", size=LABEL)

fig.text(1311.5, 698, "(b) column-major-order", size=CAPTION, anchor="middle")

fig.save()
