# SPDX-License-Identifier: CC-BY-4.0
"""Portable microkernel: arrangement of the C accumulator registers for
EMUL_C = 16, 8, 4, 2 and 1.

Each panel shows the green C vector registers (one box per register), the
peach A tile to the left of each row of C registers, and a blue B tile
above each column group of C registers. All sizes are multiples of one
unit U (one element); separate blocks are one unit apart.

The panels are the members of EMUL_C_SET in descending order. Each is drawn
for L = VLEN/SEW = 16 (EMUL_C = 16, 4, 1) or 32 (EMUL_C = 8, 2), with the
permissible TFOLD that gives this EMUL_C: a register is TFOLD units wide
and MLEN units high, and a C tile is EMUL_C registers side by side (see
spec_rules.py). The 16 accumulator registers hold 16 / EMUL_C C tiles.
"""
from imefig import Figure, A_PEACH, B_BLUE, C_GREEN, TILE_LINE
from spec_rules import EMUL_C_SET, emul_c, mlen, permissible_tfolds

ACC_REGS = 16        # accumulator registers v16..v31
U = 27.5             # unit length
SW = 7               # outline width
MID_Y = 553.5        # vertical centre of all panels
CAPTION_Y = 1197     # caption baseline
SIZE = 50            # caption font size

fig = Figure(3991, 1246, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi


def box(x, y, w, h, fill):
    """Outlined box at (x, y) of ``w`` × ``h`` units."""
    fig.rect(x, y, w * U, h * U, fill=fill, stroke=TILE_LINE, sw=SW)


# Per EMUL_C: (left x, L = VLEN/SEW, column groups (C tiles side by side),
# rows of C tiles).
LAYOUT = {
    16: (3.5, 16, 1, 1),
    8: (786.5, 32, 1, 2),
    4: (1596.5, 16, 2, 2),
    2: (2434.5, 32, 2, 4),
    1: (3327.5, 16, 4, 4),
}
assert sorted(LAYOUT) == sorted(EMUL_C_SET)

for i, e in enumerate(sorted(EMUL_C_SET, reverse=True)):
    x0, l, groups, rows = LAYOUT[e]
    (tfold,) = [t for t in permissible_tfolds(l) if emul_c(l, t) == e]
    rw, rh = tfold, mlen(l, tfold)                         # register width, height
    assert groups * rows * e == ACC_REGS
    group_w = e * rw                                       # one C tile
    width = rw + 1 + groups * group_w + (groups - 1)       # A, gap, C groups
    height = rw + 1 + rows * rh + (rows - 1)               # B, gap, C rows
    top = MID_Y - height * U / 2
    cx = x0 + (rw + 1) * U                                 # left edge of C
    cy = top + (rw + 1) * U                                # top edge of C
    for g in range(groups):
        gx = cx + g * (group_w + 1) * U
        box(gx, top, group_w, rw, B_BLUE)                  # B above the group
        for r in range(rows):
            ry = cy + r * (rh + 1) * U
            for k in range(e):
                box(gx + k * rw * U, ry, rw, rh, C_GREEN)  # one C register
    for r in range(rows):
        box(x0, cy + r * (rh + 1) * U, rw, rh, A_PEACH)    # A left of each row
    fig.text(x0 + width * U / 2, CAPTION_Y, f"({'abcde'[i]}) EMUL_C={e}", size=SIZE,
             anchor="middle")

fig.save()
