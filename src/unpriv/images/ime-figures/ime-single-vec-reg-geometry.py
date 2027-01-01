# SPDX-License-Identifier: CC-BY-4.0
"""Geometry of matrix tiles in a single vector register, VLEN/SEW = 16.

Three tile shapes: (a) TFOLD=1, MLEN=16; (b) TFOLD=2, MLEN=8;
(c) TFOLD=4, MLEN=4. The panels are the architecturally permissible TFOLD
values for L = VLEN/SEW, and MLEN = L / TFOLD (see spec_rules.py).
"""
from imefig import Figure, A_PEACH, TILE_LINE
from spec_rules import mlen, permissible_tfolds

L = 16          # VLEN/SEW
CELL = 82.5
BOTTOM = 1437.5
SIZE = 76  # label font size

fig = Figure(2105, 1602, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi

# Panel layout per TFOLD: (left x, MLEN label right edge).
LAYOUT = {1: (430.5, 390), 2: (1090.5, 1050), 4: (1750.5, 1710)}
assert sorted(LAYOUT) == permissible_tfolds(L)

for n, tfold in enumerate(permissible_tfolds(L)):
    x, mlen_right = LAYOUT[tfold]
    rows = mlen(L, tfold)
    top = BOTTOM - rows * CELL
    fig.grid(x, top, tfold, rows, CELL, CELL, fill=A_PEACH, stroke=TILE_LINE, sw=3, outline=7)
    xm = x + tfold * CELL / 2
    fig.text(xm, top - 16, f"TFOLD={tfold}", size=SIZE, anchor="middle")
    fig.text(mlen_right, (top + BOTTOM) / 2, f"MLEN={rows}", size=SIZE, anchor="end",
             valign="middle")
    fig.text(xm, 1509, f"({chr(ord('a') + n)})", size=SIZE, anchor="middle", valign="middle")

fig.save()
