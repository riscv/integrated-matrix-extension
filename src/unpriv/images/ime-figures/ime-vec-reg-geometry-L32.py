# SPDX-License-Identifier: CC-BY-4.0
"""Geometry of matrix tiles in a single vector register, VLEN/SEW = 32.

Two tile shapes: (a) TFOLD=2, MLEN=16; (b) TFOLD=4, MLEN=8. The panels are
the architecturally permissible TFOLD values for L = VLEN/SEW, and
MLEN = L / TFOLD (see spec_rules.py).
"""
from imefig import Figure, A_PEACH, TILE_LINE
from spec_rules import mlen, permissible_tfolds

L = 32          # VLEN/SEW
CELL = 82.5
BOTTOM = 1439
SIZE = 74       # label font size
LABEL_GAP = 41  # gap between the MLEN label and the grid

fig = Figure(2104, 1604, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi

# Panel layout per TFOLD: left x.
LAYOUT = {2: 430, 4: 1750}
assert sorted(LAYOUT) == permissible_tfolds(L)

for n, tfold in enumerate(permissible_tfolds(L)):
    x = LAYOUT[tfold]
    rows = mlen(L, tfold)
    top = BOTTOM - rows * CELL
    fig.grid(x, top, tfold, rows, CELL, CELL, fill=A_PEACH, stroke=TILE_LINE, sw=3, outline=7)
    xm = x + tfold * CELL / 2
    fig.text(xm, top - 19, f"TFOLD={tfold}", size=SIZE, anchor="middle")
    fig.text(x - LABEL_GAP, (top + BOTTOM) / 2, f"MLEN={rows}", size=SIZE, anchor="end",
             valign="middle")
    fig.text(xm, 1510, f"({chr(ord('a') + n)})", size=SIZE, anchor="middle", valign="middle")

fig.save()
