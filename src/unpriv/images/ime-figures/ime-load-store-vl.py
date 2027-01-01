# SPDX-License-Identifier: CC-BY-4.0
"""Tile register contents for different vector lengths.

Four tiles of 8 columns (MLEN) by TFOLD = 4 rows, filled column by column:
VL=32, VL=16 and VL=4 with LMUL=1 (only the first VL elements are present),
and VL=32 with LMUL=2, where the tile spans two registers stacked vertically
(each TFOLD rows high) and every column holds 2 × TFOLD elements.

Present elements are drawn as numbered, outlined cells; blue arrows show the
element order (down each column, then on to the top of the next column).

The numbers are the tile element indices i < VL of the tile load/store
instructions (VLEN/SEW = 32, TFOLD = 4); the cell of element i is computed
with the Sail function tile_reg_idx (see spec_rules.py): register
tile_reg_idx // L, drawn as one column per line of TFOLD elements. The
arrows follow i.
"""
from imefig import Figure, WHITE, PEACH_OUTLINE, TRAVERSE_MID, in_order
from spec_rules import mlen, tile_reg_idx

ORDER_LIGHT = "#87ccea"    # element order, LMUL=1 panels (sampled from the original)

# Configuration
L = 32                     # VLEN/SEW: SEW-bit elements per register
TFOLD = 4
MLEN = mlen(L, TFOLD)      # 8 columns

CW = 45                    # cell width
SIZE = 25                  # label / caption font size
NUM_SIZE = 22              # element number font size
DIM = dict(sw=4, head=(15, 16), size=SIZE)   # dimension arrows

fig = Figure(2162, 508, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def elements(vl, lmul):
    """{cell: i} for the tile elements i < vl of an LMUL-register group.

    Register reg = e // L of the group is drawn as rows reg × TFOLD ..
    (reg + 1) × TFOLD - 1; its element e % L lies in column (line) e % L //
    TFOLD, row e % TFOLD of that register.
    """
    cells = {}
    for i in range(vl):
        reg, e = divmod(tile_reg_idx(i, lmul, TFOLD, L), L)
        line, k = divmod(e, TFOLD)
        cells[reg * TFOLD + k, line] = i
    return cells


def panel(x, y, ch, lmul, vl, color, tfold_x, tfold_label_x, mlen_y, mlen_label, caption):
    """One tile with VL elements and LMUL registers.

    (x, y) is the tile's top-left corner and ``ch`` its row height;
    ``color`` is the colour of the element-order arrows. The TFOLD arrows
    are at x = ``tfold_x`` with their labels' baseline at ``tfold_label_x``;
    the MLEN arrow is at y = ``mlen_y`` with its label centred at
    ``mlen_label`` (x, baseline). ``caption`` is the (centre x, baseline)
    of the caption.
    """
    fig.grid(x, y, MLEN, TFOLD * lmul, CW, ch, fill=WHITE, sw=1, outline=3, row_groups=TFOLD)

    # Present elements: numbered, outlined cells.
    cells = elements(vl, lmul)
    order = in_order(cells)
    for r, c in order:
        cx, cy = x + c * CW, y + r * ch
        fig.rect(cx + 6, cy + 5, CW - 10, ch - 7, stroke=PEACH_OUTLINE, sw=4, rx=8)
        fig.text(cx + CW / 2 + 1, cy + ch / 2 + 1.5, str(cells[r, c]), size=NUM_SIZE,
                 anchor="middle", valign="middle")

    # Element order: down each used column, then back up to the next one.
    fig.order_arrows(x, y, CW, ch, order, inset=(10, 20), across=24.5, color=color, sw=4,
                     head=(15, 16), link_sw=2.5, link_from=(8, -12), link_to=(-3, 2))

    # Dimensions: MLEN across, one TFOLD per register down the left side.
    fig.dim_h(x + 3, x + MLEN * CW - 2, mlen_y, "MLEN", label_x=mlen_label[0],
              label_y=mlen_label[1], **DIM)
    for k in range(lmul):
        y1 = y + k * TFOLD * ch + 3
        y2 = y + (k + 1) * TFOLD * ch - 3
        fig.dim_v(tfold_x, y1, y2, "TFOLD", label_x=tfold_label_x, label_y=(y1 + y2) / 2 + 2,
                  **DIM)

    fig.text(*caption, f"SEW VL={vl} LMUL={lmul}", size=SIZE, anchor="middle")


PANELS = [
    dict(x=81, y=162, ch=40, lmul=1, vl=32, color=ORDER_LIGHT, tfold_x=52, tfold_label_x=42,
         mlen_y=137.5, mlen_label=(263.5, 116), caption=(265.5, 381)),
    dict(x=621, y=162, ch=40, lmul=1, vl=16, color=ORDER_LIGHT, tfold_x=595,
         tfold_label_x=585, mlen_y=135.5, mlen_label=(781.5, 115), caption=(804.5, 383)),
    dict(x=1161, y=162, ch=40, lmul=1, vl=4, color=ORDER_LIGHT, tfold_x=1140,
         tfold_label_x=1130, mlen_y=141, mlen_label=(1341.5, 128), caption=(1351.5, 379)),
    dict(x=1746, y=82.5, ch=39.94, lmul=2, vl=32, color=TRAVERSE_MID, tfold_x=1723,
         tfold_label_x=1709, mlen_y=59.5, mlen_label=(1931.5, 48), caption=(1923.5, 471)),
]
for p in PANELS:
    panel(**p)

fig.save()
