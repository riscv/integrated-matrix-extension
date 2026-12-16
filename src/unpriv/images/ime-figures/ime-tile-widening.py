# SPDX-License-Identifier: CC-BY-SA-4.0
"""Tile shapes for widening factors 1, 2 and 4.

Three numbered MLEN × (TFOLD, 2×TFOLD, 4×TFOLD) tiles of 8 rows with
4, 8 and 16 columns, holding SEW, SEW/2 and SEW/4 elements. Cells are
numbered row by row; a peach rounded outline groups the 1, 2 or 4 narrow
elements that occupy one SEW-wide slot. Blue arrows show the traversal
order: along each row, with a thin connector back to the start of the next
row.
"""
from imefig import Figure, PEACH_OUTLINE, TRAVERSE_BLUE

X0 = (97, 412, 907)      # left edge of each tile
TOP = 114
ROWS = 8
CW, CH = 45, 38.5        # cell size
NUM_SIZE = 20            # cell number font size
LABEL_SIZE = 25          # dimension labels and captions
DIM_Y = 73.5             # width dimension arrows
CAPTION_Y = 451.5        # centre of the captions below the tiles
MLEN_X = 51.5            # MLEN dimension arrow

fig = Figure(1684, 496, dpi=95.9866)  # PNG pHYs 3779 px/m (~96 dpi)


def tile(x0, cols, group):
    """Numbered tile at x0; ``group`` cells share one peach outline."""
    # Peach rounded outlines, inset from the grid lines.
    for r in range(ROWS):
        for g in range(cols // group):
            fig.rect(x0 + g * group * CW + 6, TOP + r * CH + 6, group * CW - 12, CH - 12,
                     stroke=PEACH_OUTLINE, sw=4, rx=7)
    fig.grid(x0, TOP, cols, ROWS, CW, CH, sw=1.5, outline=3,
             labels=lambda r, c: r * cols + c, size=NUM_SIZE)
    # Traversal: thick arrow along each row, thin connector from the end of
    # one row to the start of the next.
    fig.zigzag(x0 + CW / 2, x0 + (cols - 0.5) * CW, TOP + 0.5 * CH + 2.5, CH, ROWS,
               color=TRAVERSE_BLUE, sw=4, head=(15, 14), link_sw=2)


for i, (x0, cols, top_label, caption) in enumerate([
        (X0[0], 4, "TFOLD", "SEW"),
        (X0[1], 8, "2×TFOLD", "SEW/2"),
        (X0[2], 16, "4×TFOLD", "SEW/4")]):
    tile(x0, cols, 2 ** i)
    x1 = x0 + cols * CW
    fig.dim_h(x0, x1, DIM_Y, top_label, sw=4, size=LABEL_SIZE, gap=6, head=(16, 16))
    fig.text((x0 + x1) / 2, CAPTION_Y, caption, size=LABEL_SIZE, anchor="middle",
             valign="middle")

# MLEN: height of all three tiles.
fig.dim_v(MLEN_X, TOP, TOP + ROWS * CH, "MLEN", sw=4, size=23, head=(16, 16))

fig.save()
