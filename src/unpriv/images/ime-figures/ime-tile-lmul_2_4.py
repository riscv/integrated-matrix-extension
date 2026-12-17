# SPDX-License-Identifier: CC-BY-4.0
"""Tile layout for LMUL=2 and LMUL=4.

A register group of LMUL registers holds an MLEN × (LMUL × TFOLD) tile: one
MLEN × TFOLD block (8 rows × 4 columns, elements numbered row by row) per
register, placed side by side (VLEN/SEW = 32, TFOLD = 4). Blue arrows show
the element order: along each row of a block, back to the start of the next
row, and from the last element of one block to the first element of the
next block.

The element numbers are the register-group element indices of the tile
elements given by the Sail function mat_A_idx (see spec_rules.py), and the
arrows follow these numbers.
"""
from imefig import Figure, TRAVERSE_MID, in_order
from spec_rules import mat_A_idx, mlen

# Configuration
L = 32                   # VLEN/SEW: SEW-bit elements per register
TFOLD = 4
MLEN = mlen(L, TFOLD)    # 8 rows
W = 1

TOP = 117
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
    """The tile of an LMUL-register group, starting at x0; returns the
    right edge."""
    k_eff = TFOLD * W * lmul
    numbers = {(i, k): mat_A_idx(i, k, k_eff, lmul, TFOLD, W, L)
               for i in range(MLEN) for k in range(k_eff)}
    # Heavier separators between the registers of the group.
    fig.grid(x0, TOP, k_eff, MLEN, CW, CH, sw=1.5, outline=3, col_groups=TFOLD,
             labels=numbers, size=NUM_SIZE)
    # Element order: thick arrow along each row, thin connector from the end
    # of a row to the start of the next one (or of the next register).
    fig.order_arrows(x0, TOP, CW, CH, in_order(numbers), inset=(CW / 2, CW / 2),
                     across=CH / 2 + 10, color=TRAVERSE_MID, sw=4, head=(36, 18), link_sw=2.5)
    return x0 + k_eff * CW


for x0, lmul in [(102, 2), (685, 4)]:
    x1 = tile(x0, lmul)
    fig.dim_h(x0, x1, DIM_Y, f"{lmul}×TFOLD", sw=4, size=LABEL_SIZE, gap=8, head=HEAD)
    fig.text((x0 + x1) / 2, CAPTION_Y, f"LMUL={lmul}", size=LABEL_SIZE, anchor="middle")

fig.dim_v(MLEN_X, TOP, TOP + MLEN * CH, "MLEN", sw=4.5, head=HEAD, size=LABEL_SIZE,
          label_x=MLEN_LABEL[0], label_y=MLEN_LABEL[1])

fig.save()
