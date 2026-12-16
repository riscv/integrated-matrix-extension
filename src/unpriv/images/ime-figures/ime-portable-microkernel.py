# SPDX-License-Identifier: CC-BY-SA-4.0
"""Portable microkernel: arrangement of the C accumulator registers for
EMUL_C = 16, 8, 4, 2 and 1.

Each panel shows the green C vector registers (one box per register), the
peach A tile to the left of each row of C registers, and a blue B tile
above each column group of C registers. All sizes are multiples of one
unit U; separate blocks are one unit apart.
"""
from imefig import Figure, A_PEACH, B_BLUE, C_GREEN, TILE_LINE

U = 27.5             # unit length
SW = 7               # outline width
MID_Y = 553.5        # vertical centre of all panels
CAPTION_Y = 1197     # caption baseline
SIZE = 50            # caption font size

fig = Figure(3991, 1246, dpi=330)  # PNG pHYs 12992 px/m = 330 dpi


def box(x, y, w, h, fill):
    """Outlined box at (x, y) of ``w`` × ``h`` units."""
    fig.rect(x, y, w * U, h * U, fill=fill, stroke=TILE_LINE, sw=SW)


# (EMUL_C, left x, register width, register height (units),
#  registers per column group, column groups, rows of registers)
panels = [
    (16, 3.5, 1, 16, 16, 1, 1),
    (8, 786.5, 2, 16, 8, 1, 2),
    (4, 1596.5, 2, 8, 4, 2, 2),
    (2, 2434.5, 4, 8, 2, 2, 4),
    (1, 3327.5, 4, 4, 1, 4, 4),
]
for i, (emul_c, x0, rw, rh, per_group, groups, rows) in enumerate(panels):
    group_w = per_group * rw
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
            for k in range(per_group):
                box(gx + k * rw * U, ry, rw, rh, C_GREEN)  # one C register
    for r in range(rows):
        box(x0, cy + r * (rh + 1) * U, rw, rh, A_PEACH)    # A left of each row
    fig.text(x0 + width * U / 2, CAPTION_Y, f"({'abcde'[i]}) EMUL_C={emul_c}", size=SIZE,
             anchor="middle")

fig.save()
