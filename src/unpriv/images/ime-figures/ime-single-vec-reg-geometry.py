# SPDX-License-Identifier: CC-BY-SA-4.0
"""Geometry of matrix tiles in a single vector register, VLEN/SEW = 16.

Three tile shapes: (a) TFOLD=1, MLEN=16; (b) TFOLD=2, MLEN=8;
(c) TFOLD=4, MLEN=4.
"""
from imefig import Figure, A_PEACH, TILE_LINE

CELL = 82.5
BOTTOM = 1437.5
SIZE = 76  # label font size

fig = Figure(2105, 1602, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi

# (left x, columns, rows, caption x, MLEN label right edge)
panels = [
    (430.5, 1, 16, "(a)", 390),
    (1090.5, 2, 8, "(b)", 1050),
    (1750.5, 4, 4, "(c)", 1710),
]
for x, cols, rows, tag, mlen_right in panels:
    top = BOTTOM - rows * CELL
    fig.grid(x, top, cols, rows, CELL, CELL, fill=A_PEACH, stroke=TILE_LINE, sw=3, outline=7)
    xm = x + cols * CELL / 2
    fig.text(xm, top - 16, f"TFOLD={cols}", size=SIZE, anchor="middle")
    fig.text(mlen_right, (top + BOTTOM) / 2, f"MLEN={rows}", size=SIZE, anchor="end",
             valign="middle")
    fig.text(xm, 1509, tag, size=SIZE, anchor="middle", valign="middle")

fig.save()
