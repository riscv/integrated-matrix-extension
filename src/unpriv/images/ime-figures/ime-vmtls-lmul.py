# SPDX-License-Identifier: CC-BY-4.0
"""Tile loads/stores with LMUL > 1 (vmtl.v / vmts.v).

(a) LMUL=2, row-major order: a 10 × 24 element memory array (elements
0..239, row-major, leading dimension LD along the rows). The tile is the
8 × 8 block in the top-left corner; its left half (columns 0..3) maps to
register vd and its right half (columns 4..7) to vd+1. Light blue zigzag
arrows show the element order in memory and in the registers.

(b) LMUL=4, column-major order: an 18 × 10 element memory array (elements
0..179, column-major, leading dimension LD along the columns). The tile is
the 16 × 8 block in the top-left corner; each group of TFOLD=4 rows maps to
one of the registers vd..vd+3.

VLEN/SEW = 32, TFOLD = 4, VL = LMUL × 32. Which memory cells belong to
which register, and each register element's label (its memory offset), are
computed from the vmtl.v address rule and the Sail function tile_reg_idx
(see spec_rules.py); the arrows follow the memory offsets and the register
element indices.
"""
from imefig import (Figure, MAGENTA, REG_GREY, REG_YELLOW, TRAVERSE_LIGHT, cell_box, in_order,
                    zigzags)
from spec_rules import mlen, tile_reg_idx, vmtl_offset

# Configuration
L = 32                  # VLEN/SEW: SEW-bit elements per register
TFOLD = 4
MLEN = mlen(L, TFOLD)   # 8

# Register colours vd, vd+1, vd+2, vd+3 (sampled from the original figure).
REG_FILLS = [REG_GREY, "#ccffcc", REG_YELLOW, "#ccecff"]

NUM_SIZE = 13.5         # cell numbers
LABEL_SIZE = 17         # labels
CAPTION_SIZE = 18
CW = 31                 # cell width (all grids)
THICK = 3               # outline / tile border width
TRAV_HEAD = (9, 10)     # arrowhead of the traversal arrows
DIM = dict(sw=2, head=(10, 11), size=LABEL_SIZE)

fig = Figure(1702, 675, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def vmtl(lmul, ld, mem_cell, reg_cell):
    """The tile transferred by vmtl.v with LMUL ``lmul`` and leading
    dimension ``ld``, per register k of the group: a list of
    (memory cells, {register cell: memory offset}, {register cell: e}).

    ``mem_cell(offset)`` and ``reg_cell(e)`` give the grid cells of a
    memory offset and of element e of a register.
    """
    regs = [([], {}, {}) for _ in range(lmul)]
    for i in range(L * lmul):
        off = vmtl_offset(i, TFOLD * lmul, ld)
        k, e = divmod(tile_reg_idx(i, lmul, TFOLD, L), L)
        mem, labels, elems = regs[k]
        mem.append(mem_cell(off))
        labels[reg_cell(e)] = off
        elems[reg_cell(e)] = e
    return regs


def grid(x, y, cols, rows, ch, numbers):
    """Grid of ``CW`` × ``ch`` cells numbered by ``numbers``, thick outline."""
    fig.grid(x, y, cols, rows, CW, ch, outline=THICK, labels=numbers, size=NUM_SIZE)


def order(x, y, ch, numbers, margin):
    """Element order in increasing ``numbers``: along each row (column),
    then back diagonally to the start of the next one; the arrows keep
    ``margin`` from the ends of the rows (columns)."""
    cells = in_order(numbers)
    if zigzags(cells)[0].vertical:
        place = dict(across=CW / 2, link_from=(2, -TRAV_HEAD[0]))
    else:
        place = dict(across=ch / 2, link_from=(-TRAV_HEAD[0], 2))
    fig.order_arrows(x, y, CW, ch, cells, inset=(margin, margin), color=TRAVERSE_LIGHT,
                     sw=3, head=TRAV_HEAD, link_sw=3, **place)


def mapping(x1, y1, x2, y2):
    """Double-headed magenta arrow between memory and a register tile."""
    fig.arrow(x1, y1, x2, y2, color=MAGENTA, sw=6, both=True, head=(16, 18))


def reg_name(k):
    """Name of the k-th register of the group."""
    return "vd" if k == 0 else f"vd+{k}"


# ---------------------------------------------------------------------------
# (a) LMUL=2, row-major order
# ---------------------------------------------------------------------------
A_X, A_Y = 27, 42
A_LD, A_ROWS, A_CH = 24, 10, 27.7      # 10 rows of LD = 24 elements
A_LMUL = 2

mem_a = {(r, c): r * A_LD + c for r in range(A_ROWS) for c in range(A_LD)}
# Registers: MLEN rows of TFOLD elements.
regs_a = vmtl(A_LMUL, A_LD, lambda off: divmod(off, A_LD), lambda e: divmod(e, TFOLD))
boxes_a = [cell_box(mem) for mem, _, _ in regs_a]

# Memory array: register blocks shaded, element order, numbered grid, then
# a thick outline around each register's block.
for k, (r0, c0, rows, cols) in enumerate(boxes_a):
    fig.fill_cells(A_X + c0 * CW, A_Y + r0 * A_CH, cols, rows, CW, A_CH, REG_FILLS[k])
order(A_X, A_Y, A_CH, mem_a, margin=14)
grid(A_X, A_Y, A_LD, A_ROWS, A_CH, mem_a)
for r0, c0, rows, cols in boxes_a:
    fig.rect(A_X + c0 * CW, A_Y + r0 * A_CH, cols * CW, rows * A_CH, sw=THICK)

# leading dimension LD along the rows
fig.dim_h(A_X, A_X + A_LD * CW, 31.5, "leading dimension LD", label_x=380, label_y=21,
          **DIM)

# Registers vd, vd+1: MLEN × TFOLD tiles below the memory array.
AT_Y, AT_CH = 404, 28.5
AT_PITCH = 5 * CW                      # tile k starts at column 5k
for k, ((_, labels, elems), (_, c0, _, cols)) in enumerate(zip(regs_a, boxes_a)):
    tx = A_X + k * AT_PITCH
    fig.fill_cells(tx, AT_Y, TFOLD, MLEN, CW, AT_CH, REG_FILLS[k])
    order(tx, AT_Y, AT_CH, elems, margin=13)
    grid(tx, AT_Y, TFOLD, MLEN, AT_CH, labels)
    fig.text(tx + TFOLD * CW / 2, 658, reg_name(k), size=LABEL_SIZE, anchor="middle")
    # from the bottom of the memory block to the top of the register tile
    bx = A_X + (c0 + cols / 2) * CW
    mapping(bx - 2, A_Y + MLEN * A_CH + 1, tx + TFOLD * CW / 2 - 2, AT_Y - 12)

fig.text(579, 520, "(a) LMUL=2 row-major order tile load/store", size=CAPTION_SIZE,
         anchor="middle")

# ---------------------------------------------------------------------------
# (b) LMUL=4, column-major order
# ---------------------------------------------------------------------------
B_X, B_Y = 988, 42
B_COLS, B_LD, B_CH = 10, 18, 28.08     # 10 columns of LD = 18 elements
B_LMUL = 4

mem_b = {(r, c): c * B_LD + r for r in range(B_LD) for c in range(B_COLS)}
# Registers, drawn transposed: TFOLD rows, one column per MLEN line.
regs_b = vmtl(B_LMUL, B_LD, lambda off: divmod(off, B_LD)[::-1],
              lambda e: divmod(e, TFOLD)[::-1])
boxes_b = [cell_box(mem) for mem, _, _ in regs_b]

for k, (r0, c0, rows, cols) in enumerate(boxes_b):
    fig.fill_cells(B_X + c0 * CW, B_Y + r0 * B_CH, cols, rows, CW, B_CH, REG_FILLS[k])
order(B_X, B_Y, B_CH, mem_b, margin=9)
grid(B_X, B_Y, B_COLS, B_LD, B_CH, mem_b)
for r0, c0, rows, cols in boxes_b:
    fig.rect(B_X + c0 * CW, B_Y + r0 * B_CH, cols * CW, rows * B_CH, sw=THICK)

# TFOLD (one register's rows) and leading dimension LD along the columns
fig.dim_v(964, B_Y + 2, B_Y + TFOLD * B_CH + 1, "TFOLD", label_x=955,
          label_y=B_Y + TFOLD * B_CH / 2, **DIM)
fig.dim_v(977.5, B_Y + 2, B_Y + B_LD * B_CH + 1, "leading dimension LD", label_x=967,
          label_y=278.5, **DIM)

# Registers vd..vd+3: TFOLD × MLEN tiles to the right of the memory array.
BT_X, BT_PITCH = 1391, 140
for k, ((_, labels, elems), (r0, c0, rows, cols)) in enumerate(zip(regs_b, boxes_b)):
    ty = B_Y + k * BT_PITCH
    fig.fill_cells(BT_X, ty, MLEN, TFOLD, CW, B_CH, REG_FILLS[k])
    order(BT_X, ty, B_CH, elems, margin=9)
    grid(BT_X, ty, MLEN, TFOLD, B_CH, labels)
    fig.text(1653, ty + 53, reg_name(k), size=LABEL_SIZE)
    # from the right edge of the memory band to the left edge of the tile
    band_y = B_Y + (r0 + rows / 2) * B_CH
    mapping(B_X + (c0 + cols) * CW + 1, band_y, BT_X - 3, ty + TFOLD * B_CH / 2)

fig.text(1335.5, 621, "(b) LMUL=4 column-major order tile load/store", size=CAPTION_SIZE,
         anchor="middle")

fig.save()
