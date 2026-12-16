# SPDX-License-Identifier: CC-BY-SA-4.0
"""Transposed tile loads/stores with LMUL=1 and LMUL=2 (vmttl.v / vmtts.v).

Each panel shows a 10 × 24 element memory array (elements 0..239,
row-major, leading dimension LD along the rows) and the register tile it is
loaded into. The tile is MLEN=8 elements wide; with LMUL=1 it is TFOLD=4
rows deep and fills one register (VR), with LMUL=2 it is TFOLD × LMUL = 8
rows deep and fills two registers. The highlighted (yellow) memory rows are
copied unchanged into the tile; light blue zigzag arrows show the element
order in memory (along the rows) and in the registers (down the columns).
"""
from imefig import Figure, MAGENTA, REG_YELLOW, TRAVERSE_LIGHT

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
MEM_COLS, MEM_ROWS = 24, 10
MLEN = 8                # tile width in elements
TFOLD = 4               # rows per register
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


def grid(x, y, cols, rows, ch, number):
    """Grid of ``CW`` × ``ch`` cells numbered ``number(r, c)``, thick outline."""
    fig.grid(x, y, cols, rows, CW, ch, outline=THICK, labels=number, size=NUM_SIZE)


for p in PANELS:
    lmul = p["lmul"]
    mx = 41 + p["dx"]               # left edge of the memory array
    tile_rows = TFOLD * lmul

    # Memory array; the tile rows (first MLEN columns) are highlighted and
    # outlined, one thick box per register. Element order along the rows.
    fig.fill_cells(mx, MEM_Y, MLEN, tile_rows, CW, MEM_CH, REG_YELLOW)
    fig.zigzag(mx + 14, mx + MEM_COLS * CW - 14, MEM_Y + 0.5 * MEM_CH, MEM_CH, MEM_ROWS,
               link_from=(-TRAV_HEAD[0], 2), **ORDER)
    grid(mx, MEM_Y, MEM_COLS, MEM_ROWS, MEM_CH, lambda r, c: MEM_COLS * r + c)
    for k in range(lmul):
        fig.rect(mx, MEM_Y + k * TFOLD * MEM_CH, MLEN * CW, TFOLD * MEM_CH, sw=THICK)
    fig.text(mx + MEM_COLS * CW - 3, p["memory_y"], "memory", size=MEMORY_SIZE,
             anchor="end")

    # MLEN (tile width) and leading dimension LD
    fig.dim_h(mx + 2, mx + MLEN * CW - 2, MLEN_DIM_Y, "MLEN", label_y=MLEN_LABEL_Y, **DIM)
    fig.dim_h(mx + 1, mx + MEM_COLS * CW - 1, LD_DIM_Y, "leading dimension LD",
              label_y=LD_LABEL_Y, **DIM)

    # Register tile: one TFOLD × MLEN block (VR) per register, stacked. The
    # element order runs down the columns and continues from the end of one
    # register into the next.
    exit_ = None
    for k in range(lmul):
        ty = REG_Y + k * TFOLD * REG_CH
        r0 = k * TFOLD
        fig.fill_cells(mx, ty, MLEN, TFOLD, CW, REG_CH, REG_YELLOW)
        _, exit_ = fig.zigzag(ty + 14, ty + TFOLD * REG_CH - 10, mx + 0.5 * CW, CW, MLEN,
                              vertical=True, link_from=(2, -TRAV_HEAD[0]), link_in=exit_,
                              **ORDER)
        grid(mx, ty, MLEN, TFOLD, REG_CH, lambda r, c: MEM_COLS * (r0 + r) + c)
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
