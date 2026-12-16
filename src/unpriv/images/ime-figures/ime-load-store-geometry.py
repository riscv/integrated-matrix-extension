# SPDX-License-Identifier: CC-BY-SA-4.0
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
"""
from imefig import Figure, WHITE, MAGENTA, REG_GREY, TRAVERSE_BLUE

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


def number_grid(x, y, cols, rows, ch, number, tile_cols, tile_rows, tile_fill):
    """Matrix in memory: grid with cells numbered ``number(r, c)``; the
    top-left tile_cols × tile_rows block is shaded and outlined."""
    fig.grid(x, y, cols, rows, CW, ch, sw=THIN, outline=THICK, labels=number, size=NUM_SIZE,
             fill=lambda r, c: tile_fill if r < tile_rows and c < tile_cols else WHITE)
    fig.rect(x, y, tile_cols * CW, tile_rows * ch, sw=THICK)


def tile_register(x, y, cols, rows, ch, number, fill):
    """Vector register holding the tile: uniformly shaded grid with cells
    numbered ``number(r, c)`` (the elements' memory indices)."""
    fig.grid(x, y, cols, rows, CW, ch, fill=fill, sw=THIN, outline=THICK, labels=number,
             size=NUM_SIZE)


def map_arrow(x1, y1, x2, y2):
    """Thick magenta arrow mapping the tile from memory into the register."""
    fig.arrow(x1, y1, x2, y2, color=MAGENTA, sw=6, head=(16, 16))


# ---------------------------------------------------------------------------
# (a) row-major order
# ---------------------------------------------------------------------------
A_X, A_Y = 56, 84
A_COLS, A_ROWS, A_CH = 24, 10, 27.2     # LD = 24
A_TFOLD, A_MLEN = 4, 8
REG_A_Y, REG_A_CH = 438, 27
A_MLEN_X, A_MLEN_LABEL_X = 40.5, 31     # MLEN arrows and their label baseline

number_grid(A_X, A_Y, A_COLS, A_ROWS, A_CH, lambda r, c: r * A_COLS + c,
            A_TFOLD, A_MLEN, TILE_GREY_A)
# Memory order: every row left to right.
fig.zigzag(A_X + 12, A_X + A_COLS * CW - 18, A_Y + 17, A_CH, A_ROWS, **MEM_ORDER)

fig.dim_h(A_X + 1, A_X + A_TFOLD * CW - 2, 59, "TFOLD", label_y=49, **DIM)
fig.dim_h(A_X, A_X + A_COLS * CW - 1, 74, "leading dimension LD", label_y=61, **DIM)
fig.dim_v(A_MLEN_X, A_Y + 3, A_Y + A_MLEN * A_CH, "MLEN", label_x=A_MLEN_LABEL_X, **DIM)
fig.text(440, 382, "matrix in memory", size=LABEL, anchor="middle")

map_arrow(117, A_Y + A_MLEN * A_CH + 2, 117, REG_A_Y + 5)

# Vector register: the tile rows one after the other.
tile_register(A_X, REG_A_Y, A_TFOLD, A_MLEN, REG_A_CH,
              lambda r, c: r * A_COLS + c, TILE_GREY_A)
fig.zigzag(A_X + 14, A_X + 106, REG_A_Y + 14.5, REG_A_CH, A_MLEN,
           link_from=(-7, 4), link_to=(6, -4), **REG_ORDER)
fig.dim_v(A_MLEN_X, REG_A_Y + 3, REG_A_Y + A_MLEN * REG_A_CH, "MLEN",
          label_x=A_MLEN_LABEL_X, **DIM)
fig.text(191, 540, "vector", size=LABEL)
fig.text(191, 565, "register", size=LABEL)

fig.text(476.5, 698, "(a) row-major-order", size=CAPTION, anchor="middle")

# ---------------------------------------------------------------------------
# (b) column-major order
# ---------------------------------------------------------------------------
B_X, B_Y = 955, 84
B_COLS, B_ROWS, B_CH = 10, 18, 27.11    # LD = 18
B_TFOLD, B_MLEN = 4, 8
REG_B_X = 1358
B_MLEN_Y, B_MLEN_LABEL_Y = 70, 60       # MLEN arrows and their label baseline

number_grid(B_X, B_Y, B_COLS, B_ROWS, B_CH, lambda r, c: c * B_ROWS + r,
            B_MLEN, B_TFOLD, REG_GREY)
# Memory order: every column top to bottom.
fig.zigzag(B_Y + 9, B_Y + B_ROWS * B_CH - 19, B_X + 18, CW, B_COLS, vertical=True,
           **MEM_ORDER)

fig.dim_h(B_X + 2, B_X + B_MLEN * CW - 1, B_MLEN_Y, "MLEN", label_y=B_MLEN_LABEL_Y, **DIM)
fig.dim_v(928.5, B_Y + 4, B_Y + B_TFOLD * B_CH + 1, "TFOLD", label_x=922, **DIM)
fig.dim_v(943, B_Y + 5, B_Y + B_ROWS * B_CH, "leading dimension LD", label_x=933, **DIM)
fig.text(1113, 598, "matrix in memory", size=LABEL, anchor="middle")

map_arrow(B_X + B_MLEN * CW + 2, 138, REG_B_X - 2, 138)

# Vector register: the tile columns one after the other.
tile_register(REG_B_X, B_Y, B_MLEN, B_TFOLD, B_CH,
              lambda r, c: c * B_ROWS + r, REG_GREY)
fig.zigzag(B_Y + 10, B_Y + 95, REG_B_X + 17.5, CW, B_MLEN, vertical=True,
           link_from=(5, -13), link_to=(-3, -1), **REG_ORDER)
fig.dim_h(REG_B_X + 2, REG_B_X + B_MLEN * CW - 1, B_MLEN_Y, "MLEN", label_y=B_MLEN_LABEL_Y,
          **DIM)
fig.text(1458, 213, "vector", size=LABEL)
fig.text(1458, 238, "register", size=LABEL)

fig.text(1311.5, 698, "(b) column-major-order", size=CAPTION, anchor="middle")

fig.save()
