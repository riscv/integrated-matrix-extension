# SPDX-License-Identifier: CC-BY-4.0
"""Tile geometry of the multiply-accumulate operands for widening 1 and 2.

Two panels, (a) widening=1 and (b) widening=2, for VLEN/SEW = 32 and
TFOLD = 4 (MLEN = 8, EMUL_C = 2). Each shows the B^T tile in v17 (MLEN wide,
TFOLD or 2×TFOLD high, elements numbered down the columns), the A tile in
v16 (MLEN high, TFOLD or 2×TFOLD wide, SEW or SEW/2 elements numbered along
the rows) and the C tile in v2 and v3 (two MLEN × TFOLD blocks of SEW
elements). Peach rounded outlines mark the SEW-wide slots (one per cell, or
one per pair of SEW/2 elements); blue arrows show the element order, with
thin connectors from the end of one row (column) to the start of the next.

The element numbers are the register element indices given by the Sail
functions mat_B_idx, mat_A_idx and mat_C_idx (see spec_rules.py), and the
arrows follow these numbers.
"""
from imefig import Figure, PEACH_OUTLINE, TRAVERSE_BLUE, cell_box, in_order, zigzags
from spec_rules import emul_c, mat_A_idx, mat_B_idx, mat_C_idx, mlen

# Configuration
L = 32                       # VLEN/SEW: SEW-bit elements per register
TFOLD = 4
MLEN = mlen(L, TFOLD)        # 8: rows of A and C, columns of B^T and C
EMUL_C = emul_c(L, TFOLD)    # 2: registers of the C group
LMUL = 1
C_BASE = 2                   # C is held in v2, v3

CW, CH_B, CH = 36, 32, 31.5  # cell width, B row height, A/C row height
NUM_SIZE = 16                # cell numbers
SIZE = 22                    # labels
DIM_SIZE = 21                # dimension labels
DIM = dict(sw=3, head=(9, 12), size=DIM_SIZE)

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


def tile(x0, y0, ch, numbers, group=1):
    """Numbered tile with peach slot outlines and element-order arrows.

    ``numbers`` maps the cells (r, c) of the tile to their element numbers;
    ``group`` cells share one outline. The arrows follow the numbers.
    """
    _, _, rows, cols = cell_box(numbers)
    order = in_order(numbers)
    vertical = zigzags(order)[0].vertical
    # One SEW-wide position spans consecutive K indices, down a column
    # of B^T or across a row of A. C has one element per position.
    dr, dc = (group, 1) if vertical else (1, group)
    assert rows % dr == 0 and cols % dc == 0
    for r in range(0, rows, dr):
        for c in range(0, cols, dc):
            fig.rect(x0 + c * CW + 4.5, y0 + r * ch + 4.5, dc * CW - 9, dr * ch - 9,
                     stroke=PEACH_OUTLINE, sw=3, rx=6)
    fig.grid(x0, y0, cols, rows, CW, ch, sw=1.2, outline=3, labels=numbers, size=NUM_SIZE)
    if vertical:                        # down the columns
        place = dict(inset=(ch / 2 - 6, ch / 2), across=CW / 2 + 2)
    else:                               # along the rows
        place = dict(inset=(CW / 2, CW / 2), across=ch / 2 + 3.5)
    fig.order_arrows(x0, y0, CW, ch, order, color=TRAVERSE_BLUE, sw=3.5, head=(12, 11),
                     link_sw=1.5, **place)


def panel(dx_b, x_a, w, caption, caption_x):
    """One panel for widening factor ``w``.

    ``dx_b`` shifts the B and C tiles relative to panel (a), ``x_a`` is the
    left edge of the A tile and ``caption_x`` the caption centre.
    """
    k_eff = TFOLD * w * LMUL            # A columns = B^T rows
    epr = L * w                         # SEW/w-bit elements per register
    tf = "TFOLD" if w == 1 else f"{w}×TFOLD"
    nudge = w - 1                       # small per-panel label adjustments
    x_bc = X_BC + dx_b

    # B tile (v17), shown as B^T: k_eff rows, MLEN columns.
    b = {(k, j): mat_B_idx(k, j, k_eff, LMUL, TFOLD, w, epr)
         for k in range(k_eff) for j in range(MLEN)}
    xb, yb = x_bc, B_BOTTOM - k_eff * CH_B
    tile(xb, yb, CH_B, b, group=w)
    fig.dim_h(xb, xb + MLEN * CW, yb - 16, "MLEN", **DIM)
    xd = xb - 19.5 + 2 * w              # the label hugs the arrow more in (b)
    fig.dim_v(xd, yb, B_BOTTOM, tf, label_x=xd - 10.5 + 3.5 * w,
              label_y=(yb + B_BOTTOM) / 2 + 3, **DIM)
    fig.text(xb + MLEN * CW + 12, yb + 7, "B^{T}", size=28, weight="bold", valign="top")
    fig.text(xb + MLEN * CW + 8, yb + 55, "v17", size=SIZE, valign="top")

    # A tile (v16): MLEN rows, k_eff columns; w elements per SEW-wide slot.
    a = {(i, k): mat_A_idx(i, k, k_eff, LMUL, TFOLD, w, epr)
         for i in range(MLEN) for k in range(k_eff)}
    tile(x_a, TOP_AC, CH, a, group=w)
    xa1 = x_a + k_eff * CW
    fig.dim_h(x_a, xa1, A_DIM_Y + w, tf, **DIM)
    x_mlen = x_a - 17.5
    fig.dim_v(x_mlen, TOP_AC, TOP_AC + MLEN * CH, "MLEN", label_x=x_mlen - 7.5, **DIM)
    fig.text(x_a + 19, NAME_Y + 4 * nudge, "A", size=28, weight="bold", anchor="middle")
    fig.text((x_a + xa1) / 2 - 18 + 14 * nudge, REG_Y - 1 + 4 * nudge, "v16", size=SIZE)
    fig.text((x_a + xa1) / 2, WIDTH_Y + 5 * nudge, "SEW" if w == 1 else f"SEW/{w}",
             size=SIZE, anchor="middle")

    # C tile: EMUL_C registers of MLEN × TFOLD SEW elements, numbered
    # within each register.
    c = {(i, j): mat_C_idx(i, j, MLEN, EMUL_C, TFOLD, L)
         for i in range(MLEN) for j in range(MLEN)}
    for reg in range(EMUL_C):
        cells = [cell for cell in c if c[cell] // L == reg]
        _, c0, _, _ = cell_box(cells)
        xc = x_bc + c0 * CW
        tile(xc, TOP_AC, CH, {(i, j - c0): c[i, j] % L for i, j in cells})
        fig.dim_h(xc + 3, xc + TFOLD * CW - 2, C_DIM_Y, "TFOLD", **DIM)
        fig.text(xc + 61, REG_Y + reg, f"v{C_BASE + reg}", size=SIZE)
    fig.text(x_bc + 18, NAME_Y, "C", size=28, weight="bold", anchor="middle")
    fig.text(x_bc + MLEN * CW / 2, WIDTH_Y + 4 * nudge, "SEW", size=SIZE, anchor="middle")

    fig.text(caption_x, CAPTION_Y, caption, size=SIZE, anchor="middle")


panel(0, 64, 1, "(a) widening=1", 317.5)
panel(900, 820, 2, "(b) widening=2", 1145.5)

fig.save()
