# SPDX-License-Identifier: CC-BY-SA-4.0
"""Geometry of matrix tiles in a single vector register, VLEN/SEW = 32.

Two tile shapes: (a) TFOLD=2, MLEN=16; (b) TFOLD=4, MLEN=8.
"""
from imefig import Figure, A_PEACH, TILE_LINE

CELL = 82.5
BOTTOM = 1439
SIZE = 74       # label font size
LABEL_GAP = 41  # gap between the MLEN label and the grid
VL = 32         # VLEN/SEW

fig = Figure(2104, 1604, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi

# (left x, TFOLD, caption)
panels = [
    (430, 2, "(a)"),
    (1750, 4, "(b)"),
]
for x, cols, tag in panels:
    rows = VL // cols
    top = BOTTOM - rows * CELL
    fig.grid(x, top, cols, rows, CELL, CELL, fill=A_PEACH, stroke=TILE_LINE, sw=3, outline=7)
    xm = x + cols * CELL / 2
    fig.text(xm, top - 19, f"TFOLD={cols}", size=SIZE, anchor="middle")
    fig.text(x - LABEL_GAP, (top + BOTTOM) / 2, f"MLEN={rows}", size=SIZE, anchor="end",
             valign="middle")
    fig.text(xm, 1510, tag, size=SIZE, anchor="middle", valign="middle")

fig.save()
