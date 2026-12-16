# SPDX-License-Identifier: CC-BY-SA-4.0
"""Tile layout for LMUL=2 and LMUL=4.

A register group of LMUL registers holds an MLEN × (LMUL × TFOLD) tile: one
MLEN × TFOLD block (8 rows × 4 columns, elements numbered row by row) per
register, placed side by side. Blue arrows show the element order: along
each row of a block, back to the start of the next row, and from the last
element of one block to the first element of the next block.
"""
from imefig import Figure, TRAVERSE_MID

TOP = 117
ROWS, BCOLS = 8, 4       # rows and columns of one block (one register)
CW, CH = 53, 46.5        # cell size
NUM_SIZE = 22            # cell number font size
LABEL_SIZE = 31          # dimension labels and captions
HEAD = (19, 19)          # dimension arrowheads
DIM_Y = 69.5             # width dimension arrows
CAPTION_Y = 535          # LMUL=... captions
MLEN_X = 48.5            # MLEN dimension arrow
MLEN_LABEL = (41, 299)   # MLEN label baseline x and centre y (slightly above centre)

fig = Figure(1609, 561, dpi=95.9866)  # PNG pHYs 3779 px/m (~96 dpi)


def tile(x0, lmul):
    """LMUL blocks side by side, starting at x0; returns the right edge."""
    cols = lmul * BCOLS
    # Heavier separators between the registers of the group.
    fig.grid(x0, TOP, cols, ROWS, CW, CH, sw=1.5, outline=3, col_groups=BCOLS,
             labels=lambda r, c: (c // BCOLS) * ROWS * BCOLS + r * BCOLS + c % BCOLS,
             size=NUM_SIZE)
    # Traversal: thick arrow along each row, thin connector from the end of a
    # row to the start of the next one (or of the next block).
    exit_ = None
    for b in range(lmul):
        xs = x0 + (b * BCOLS + 0.5) * CW
        _, exit_ = fig.zigzag(xs, xs + (BCOLS - 1) * CW, TOP + 0.5 * CH + 10, CH, ROWS,
                              color=TRAVERSE_MID, sw=4, head=(36, 18), link_sw=2.5,
                              link_in=exit_)
    return x0 + cols * CW


for x0, lmul in [(102, 2), (685, 4)]:
    x1 = tile(x0, lmul)
    fig.dim_h(x0, x1, DIM_Y, f"{lmul}×TFOLD", sw=4, size=LABEL_SIZE, gap=8, head=HEAD)
    fig.text((x0 + x1) / 2, CAPTION_Y, f"LMUL={lmul}", size=LABEL_SIZE, anchor="middle")

fig.dim_v(MLEN_X, TOP, TOP + ROWS * CH, "MLEN", sw=4.5, head=HEAD, size=LABEL_SIZE,
          label_x=MLEN_LABEL[0], label_y=MLEN_LABEL[1])

fig.save()
