# SPDX-License-Identifier: CC-BY-SA-4.0
"""Tile geometry of the multiply-accumulate operands for widening 1 and 2.

Two panels, (a) widening=1 and (b) widening=2. Each shows the B tile in v17
(MLEN wide, TFOLD or 2×TFOLD high, elements numbered down the columns), the
A tile in v16 (MLEN high, TFOLD or 2×TFOLD wide, SEW or SEW/2 elements
numbered along the rows) and the C tile in v2 and v3 (two MLEN × TFOLD
blocks of SEW elements). Peach rounded outlines mark the SEW-wide slots
(one per cell, or one per pair of SEW/2 elements); blue arrows show the
element order, with thin connectors from the end of one row (column) to the
start of the next.
"""
from imefig import Figure, PEACH_OUTLINE, TRAVERSE_BLUE

CW, CH_B, CH = 36, 32, 31.5  # cell width, B row height, A/C row height
NUM_SIZE = 16                # cell numbers
SIZE = 22                    # labels
DIM_SIZE = 21                # dimension labels
DIM = dict(sw=3, head=(9, 12), size=DIM_SIZE)
ROWS = 8                     # rows of the A and C tiles (MLEN)

# Layout of panel (a); panel (b) is shifted right by its dx_b.
X_BC = 280                   # left edge of the B and C tiles
B_BOTTOM = 320               # bottom edge of the B tile
TOP_AC = 386                 # top of the A and C tiles
A_DIM_Y = 368.5              # A's width arrow (+1 per TFOLD multiple)
C_DIM_Y = 371.5              # C's width arrows
NAME_Y = 664                 # baseline of the bold names A and C
REG_Y = 662                  # baseline of the register names under A and C
WIDTH_Y = 692                # baseline of the element widths (SEW, SEW/2)
CAPTION_Y = 726

fig = Figure(1545, 748, dpi=95.9866)  # PNG pHYs 3779 px/m (~96 dpi)


def tile(x0, y0, cols, rows, ch, number, group=1, down=False):
    """Numbered tile with peach slot outlines and traversal arrows.

    ``number(r, c)`` gives the cell label; ``group`` cells share one
    outline; ``down`` traverses columns top to bottom instead of rows.
    """
    for r in range(rows):
        for g in range(cols // group):
            fig.rect(x0 + g * group * CW + 4.5, y0 + r * ch + 4.5, group * CW - 9, ch - 9,
                     stroke=PEACH_OUTLINE, sw=3, rx=6)
    fig.grid(x0, y0, cols, rows, CW, ch, sw=1.2, outline=3, labels=number, size=NUM_SIZE)
    order = dict(color=TRAVERSE_BLUE, sw=3.5, head=(12, 11), link_sw=1.5)
    if down:
        fig.zigzag(y0 + 0.5 * ch - 6, y0 + (rows - 0.5) * ch, x0 + 0.5 * CW + 2, CW, cols,
                   vertical=True, **order)
    else:
        fig.zigzag(x0 + 0.5 * CW, x0 + (cols - 0.5) * CW, y0 + 0.5 * ch + 3.5, ch, rows,
                   **order)


def panel(dx_b, x_a, tfold, caption, caption_x):
    """One panel; ``tfold`` is the widening factor (TFOLD multiples).

    ``dx_b`` shifts the B and C tiles relative to panel (a), ``x_a`` is the
    left edge of the A tile and ``caption_x`` the caption centre.
    """
    tf = "TFOLD" if tfold == 1 else f"{tfold}×TFOLD"
    w = tfold - 1                       # small per-panel label adjustments
    k = 4 * tfold                       # B rows = A columns
    x_bc = X_BC + dx_b
    # B tile (v17): MLEN = 8 columns, k rows, numbered down the columns.
    xb, yb = x_bc, B_BOTTOM - k * CH_B
    tile(xb, yb, 8, k, CH_B, lambda r, c: c * k + r, down=True)
    fig.dim_h(xb, xb + 8 * CW, yb - 16, "MLEN", **DIM)
    xd = xb - 19.5 + 2 * tfold          # the label hugs the arrow more in (b)
    fig.dim_v(xd, yb, B_BOTTOM, tf, label_x=xd - 10.5 + 3.5 * tfold,
              label_y=(yb + B_BOTTOM) / 2 + 3, **DIM)
    fig.text(xb + 8 * CW + 12, yb + 7, "B", size=28, weight="bold", valign="top")
    fig.text(xb + 8 * CW + 8, yb + 55, "v17", size=SIZE, valign="top")

    # A tile (v16): MLEN rows, 4 SEW slots of `tfold` elements each.
    cols = 4 * tfold
    tile(x_a, TOP_AC, cols, ROWS, CH, lambda r, c: r * cols + c, group=tfold)
    xa1 = x_a + cols * CW
    fig.dim_h(x_a, xa1, A_DIM_Y + tfold, tf, **DIM)
    x_mlen = x_a - 17.5
    fig.dim_v(x_mlen, TOP_AC, TOP_AC + ROWS * CH, "MLEN", label_x=x_mlen - 7.5, **DIM)
    fig.text(x_a + 19, NAME_Y + 4 * w, "A", size=28, weight="bold", anchor="middle")
    fig.text((x_a + xa1) / 2 - 18 + 14 * w, REG_Y - 1 + 4 * w, "v16", size=SIZE)
    fig.text((x_a + xa1) / 2, WIDTH_Y + 5 * w, "SEW" if tfold == 1 else f"SEW/{tfold}",
             size=SIZE, anchor="middle")

    # C tile: two MLEN × TFOLD blocks of SEW elements in v2 and v3.
    for j, reg in enumerate(("v2", "v3")):
        xc = x_bc + j * 4 * CW
        tile(xc, TOP_AC, 4, ROWS, CH, lambda r, c: r * 4 + c)
        fig.dim_h(xc + 3, xc + 4 * CW - 2, C_DIM_Y, "TFOLD", **DIM)
        fig.text(xc + 61, REG_Y + j, reg, size=SIZE)
    fig.text(x_bc + 18, NAME_Y, "C", size=28, weight="bold", anchor="middle")
    fig.text(x_bc + 4 * CW, WIDTH_Y + 4 * w, "SEW", size=SIZE, anchor="middle")

    fig.text(caption_x, CAPTION_Y, caption, size=SIZE, anchor="middle")


panel(0, 64, 1, "(a) widening=1", 317.5)
panel(900, 820, 2, "(b) widening=2", 1145.5)

fig.save()
