# SPDX-License-Identifier: CC-BY-4.0
"""Tile shapes for widening factors 1, 2 and 4.

Three numbered MLEN × (TFOLD, 2×TFOLD, 4×TFOLD) tiles of 8 rows with
4, 8 and 16 columns, holding SEW, SEW/2 and SEW/4 elements (VLEN/SEW = 32,
TFOLD = 4, LMUL = 1). A peach rounded outline groups the 1, 2 or 4 narrow
elements that occupy one SEW-wide slot. Blue arrows show the element order:
along each row, with a thin connector back to the start of the next row.

The element numbers are the register element indices given by the Sail
function mat_A_idx (see spec_rules.py), and the arrows follow these numbers.
"""
from imefig import Figure, PEACH_OUTLINE, TRAVERSE_BLUE, in_order
from spec_rules import mat_A_idx, mlen

# Configuration
L = 32                   # VLEN/SEW: SEW-bit elements per register
TFOLD = 4
MLEN = mlen(L, TFOLD)    # 8 rows
LMUL = 1

X0 = (97, 412, 907)      # left edge of each tile
TOP = 114
CW, CH = 45, 38.5        # cell size
NUM_SIZE = 20            # cell number font size
LABEL_SIZE = 25          # dimension labels and captions
DIM_Y = 73.5             # width dimension arrows
CAPTION_Y = 451.5        # centre of the captions below the tiles
MLEN_X = 51.5            # MLEN dimension arrow

fig = Figure(1684, 496, dpi=95.9866)  # PNG pHYs 3779 px/m (~96 dpi)


def tile(x0, w):
    """Numbered tile for widening factor ``w`` at x0; returns the right
    edge. ``w`` cells share one peach outline (one SEW-wide slot)."""
    k_eff = TFOLD * w * LMUL
    numbers = {(i, k): mat_A_idx(i, k, k_eff, LMUL, TFOLD, w, L * w)
               for i in range(MLEN) for k in range(k_eff)}
    # Peach rounded outlines, inset from the grid lines.
    for r in range(MLEN):
        for g in range(k_eff // w):
            fig.rect(x0 + g * w * CW + 6, TOP + r * CH + 6, w * CW - 12, CH - 12,
                     stroke=PEACH_OUTLINE, sw=4, rx=7)
    fig.grid(x0, TOP, k_eff, MLEN, CW, CH, sw=1.5, outline=3, labels=numbers, size=NUM_SIZE)
    # Element order: thick arrow along each row, thin connector from the end
    # of one row to the start of the next.
    fig.order_arrows(x0, TOP, CW, CH, in_order(numbers), inset=(CW / 2, CW / 2),
                     across=CH / 2 + 2.5, color=TRAVERSE_BLUE, sw=4, head=(15, 14), link_sw=2)
    return x0 + k_eff * CW


for x0, w in zip(X0, (1, 2, 4)):
    x1 = tile(x0, w)
    fig.dim_h(x0, x1, DIM_Y, "TFOLD" if w == 1 else f"{w}×TFOLD", sw=4, size=LABEL_SIZE,
              gap=6, head=(16, 16))
    fig.text((x0 + x1) / 2, CAPTION_Y, "SEW" if w == 1 else f"SEW/{w}", size=LABEL_SIZE,
             anchor="middle", valign="middle")

# MLEN: height of all three tiles.
fig.dim_v(MLEN_X, TOP, TOP + MLEN * CH, "MLEN", sw=4, size=23, head=(16, 16))

fig.save()
