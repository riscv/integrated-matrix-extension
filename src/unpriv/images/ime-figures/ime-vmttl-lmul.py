# SPDX-License-Identifier: CC-BY-4.0
"""Transposed tile loads/stores with LMUL=1 and LMUL=2 (vmttl.v / vmtts.v).

Each panel shows a 10 × 24 element memory array (elements 0..239,
row-major, leading dimension LD along the rows) and the register tile it is
loaded into. The tile is MLEN=8 elements wide; with LMUL=1 it is TFOLD=4
rows deep and fills one register (VR), with LMUL=2 it is TFOLD × LMUL = 8
rows deep and fills two registers. The highlighted (yellow) memory rows are
copied unchanged into the tile; light blue zigzag arrows show the element
order in memory (along the rows) and in the registers (down the columns).

VLEN/SEW = 32, VL = LMUL × 32. The highlighted memory cells, which of them
belong to which register, and each register element's label (its memory
offset) are computed from the vmttl.v address rule and the Sail function
tile_reg_idx (see spec_rules.py); the arrows follow the memory offsets and
the register element indices.
"""
from imefig import Figure, MAGENTA, REG_YELLOW, TRAVERSE_LIGHT, cell_box, in_order
from spec_rules import mlen, tile_reg_idx, vmttl_offset

# Configuration
L = 32                  # VLEN/SEW: SEW-bit elements per register
TFOLD = 4               # rows per register
MLEN = mlen(L, TFOLD)   # 8: tile width in elements

NUM_SIZE = 13           # cell numbers
LABEL_SIZE = 17
MEMORY_SIZE = 14.5      # "memory"
LMUL_SIZE = 23          # "LMUL=1" / "LMUL=2"
THICK = 3               # outline / tile border width
TRAV_HEAD = (9, 10)     # arrowhead of the traversal arrows
ORDER = dict(color=TRAVERSE_LIGHT, sw=3, head=TRAV_HEAD, link_sw=3)
DIM = dict(sw=2, head=(9, 9), size=LABEL_SIZE)

CW = 28                 # cell width (memory and registers)
MEM_Y, MEM_CH = 57, 24.6
MEM_LD, MEM_ROWS = 24, 10               # 10 rows of LD = 24 elements
REG_Y, REG_CH = 353, 24.5
MLEN_DIM_Y, MLEN_LABEL_Y = 28.5, 17     # MLEN arrow and label baseline
LD_DIM_Y, LD_LABEL_Y = 43, 33           # leading dimension arrow and label baseline
MAP_Y0, MAP_Y1 = 159, 350               # memory -> register arrow

PANEL_DX = 812          # horizontal offset of the LMUL=2 panel
# Per panel: LMUL, x offset, "memory" baseline, "LMUL=n" label (x, baseline).
PANELS = [
    dict(lmul=1, dx=0, memory_y=326, lmul_label=(389, 409)),
    dict(lmul=2, dx=PANEL_DX, memory_y=329, lmul_label=(1200, 412)),
]

fig = Figure(1548, 565, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def vmttl(lmul):
    """The tile transferred by vmttl.v with LMUL ``lmul`` and leading
    dimension MEM_LD, per register k of the group: a list of (memory cells,
    {register cell: memory offset}, {register cell: e}), where element e of
    a register is drawn in row e % TFOLD, column e // TFOLD."""
    regs = [([], {}, {}) for _ in range(lmul)]
    for i in range(L * lmul):
        off = vmttl_offset(i, TFOLD * lmul, MEM_LD)
        k, e = divmod(tile_reg_idx(i, lmul, TFOLD, L), L)
        mem, labels, elems = regs[k]
        mem.append(divmod(off, MEM_LD))
        labels[e % TFOLD, e // TFOLD] = off
        elems[e % TFOLD, e // TFOLD] = e
    return regs


def grid(x, y, cols, rows, ch, numbers):
    """Grid of ``CW`` × ``ch`` cells numbered by ``numbers``, thick outline."""
    fig.grid(x, y, cols, rows, CW, ch, outline=THICK, labels=numbers, size=NUM_SIZE)


mem = {(r, c): r * MEM_LD + c for r in range(MEM_ROWS) for c in range(MEM_LD)}

for p in PANELS:
    lmul = p["lmul"]
    mx = 41 + p["dx"]               # left edge of the memory array
    regs = vmttl(lmul)
    boxes = [cell_box(cells) for cells, _, _ in regs]
    r0, c0, tile_rows, tile_cols = cell_box([c for cells, _, _ in regs for c in cells])

    # Memory array; the tile is highlighted and outlined, one thick box per
    # register. Element order along the rows.
    fig.fill_cells(mx + c0 * CW, MEM_Y + r0 * MEM_CH, tile_cols, tile_rows, CW, MEM_CH,
                   REG_YELLOW)
    fig.order_arrows(mx, MEM_Y, CW, MEM_CH, in_order(mem), inset=(14, 14), across=MEM_CH / 2,
                     link_from=(-TRAV_HEAD[0], 2), **ORDER)
    grid(mx, MEM_Y, MEM_LD, MEM_ROWS, MEM_CH, mem)
    for br0, bc0, rows, cols in boxes:
        fig.rect(mx + bc0 * CW, MEM_Y + br0 * MEM_CH, cols * CW, rows * MEM_CH, sw=THICK)
    fig.text(mx + MEM_LD * CW - 3, p["memory_y"], "memory", size=MEMORY_SIZE,
             anchor="end")

    # MLEN (tile width) and leading dimension LD
    fig.dim_h(mx + 2, mx + MLEN * CW - 2, MLEN_DIM_Y, "MLEN", label_y=MLEN_LABEL_Y, **DIM)
    fig.dim_h(mx + 1, mx + MEM_LD * CW - 1, LD_DIM_Y, "leading dimension LD",
              label_y=LD_LABEL_Y, **DIM)

    # Register tile: one TFOLD × MLEN block (VR) per register, stacked. The
    # element order runs down the columns and continues from the end of one
    # register into the next.
    exit_ = None
    for k, (_, labels, elems) in enumerate(regs):
        ty = REG_Y + k * TFOLD * REG_CH
        fig.fill_cells(mx, ty, MLEN, TFOLD, CW, REG_CH, REG_YELLOW)
        exit_ = fig.order_arrows(mx, ty, CW, REG_CH, in_order(elems), inset=(14, 10),
                                 across=CW / 2, link_from=(2, -TRAV_HEAD[0]),
                                 link_in=exit_, **ORDER)
        grid(mx, ty, MLEN, TFOLD, REG_CH, labels)
        fig.text(mx + MLEN * CW + 11, ty + 20, "VR", size=LABEL_SIZE)

    # Tile depth TFOLD (× LMUL), label reads bottom-to-top.
    ax = 25.5 + p["dx"]
    fig.dim_v(ax, REG_Y + 3, REG_Y + tile_rows * REG_CH - 2,
              "TFOLD" if lmul == 1 else "TFOLD×LMUL", label_x=ax - 8.5,
              label_y=REG_Y + tile_rows * REG_CH / 2 + 0.5, **DIM)

    # memory -> register
    fig.arrow(mx + MLEN * CW / 2, MAP_Y0, mx + MLEN * CW / 2, MAP_Y1, color=MAGENTA, sw=4.5,
              head=(14, 14))

    fig.text(*p["lmul_label"], f"LMUL={lmul}", size=LMUL_SIZE)

fig.save()
