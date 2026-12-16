# SPDX-License-Identifier: CC-BY-4.0
"""Element-order figures of the Integrated Matrix Extension.

Every element number is computed from tile_reg_idx() and mat_*_idx()
of the SAIL model for the placement of tile elements in a register
group, and from the vmtl.v/vmts.v and vmttl.v/vmtts.v address formulas
for the memory offsets.
"""

import os

from figlib import (
    A_FILL, B_FILL, CAPTION, CH, CW, C_FILL, Grid, MEM_ORDER, REG_FILLS, Svg,
    hdim, link, vdim,
)
from terms import (
    T_A, T_B, T_C, T_COL_MAJOR, T_KLEN, T_LD, T_LMUL, T_MATRIX_IN_MEMORY,
    T_MEMORY, T_MLEN, T_ROW_MAJOR, T_SEW, T_TRANSPOSE, T_VD, T_VL, T_VREG, T_W,
    eq, sew_div, times, vreg,
)
from spec_rules import tile_reg_idx, vmtl_offset, vmttl_offset

# Example configuration shared by all figures: VLEN/SEW = 32 and KLEN = 4.
L = 32                  # SEW-bit elements per vector register
KLEN = 4
MLEN = L // KLEN        # tile edge, 8
EMUL_C = MLEN // KLEN   # registers in the C group, 2
MEM_ROWS, LD_ROW = 10, 24   # row-major matrix in memory
MEM_COLS, LD_COL = 10, 18   # column-major matrix in memory
# Register numbers shown in ime-geometry.
REG_A, REG_B, REG_C = 16, 17, 2


def fig_geometry(outdir):
    """ime-geometry: tile geometry and element order, W = 1 and W = 2."""
    s = Svg()
    top = 70 + 2 * KLEN * CH + 50       # A and C top edge, both panels
    x = 0
    for panel, W in (("a", 1), ("b", 2)):
        keff, epr = KLEN * W, L * W
        kname = times(W, T_KLEN)
        width = sew_div(W)

        ax = x + 80
        A = Grid(s, ax, top, MLEN, keff)
        cx0 = ax + A.w + 50
        C = Grid(s, cx0, top, MLEN, MLEN)
        B = Grid(s, cx0, top - 50 - keff * CH, keff, MLEN)

        # A: row-major, mat_A_idx.
        a = {(r, k): tile_reg_idx(r * keff + k, 1, keff, epr)
             for r in range(MLEN) for k in range(keff)}
        A.fill(a, A_FILL)
        A.slots([[(r, k + d) for d in range(W)]
                 for r in range(MLEN) for k in range(0, keff, W)])
        A.lines()
        A.order(sorted(a, key=a.get))
        A.label(a)

        # B shown as B^T (K x N): mat_B_idx.
        b = {(k, j): tile_reg_idx(j * keff + k, 1, keff, epr)
             for k in range(keff) for j in range(MLEN)}
        B.fill(b, B_FILL)
        B.slots([[(k + d, j) for d in range(W)]
                 for j in range(MLEN) for k in range(0, keff, W)])
        B.lines()
        B.order(sorted(b, key=b.get))
        B.label(b)

        # C: fixed physical tile, mat_C_idx, numbered per register.
        cflat = {(i, j): tile_reg_idx(i * MLEN + j, EMUL_C, KLEN, L)
                 for i in range(MLEN) for j in range(MLEN)}
        C.fill(cflat, C_FILL)
        C.slots([[c] for c in cflat])
        C.lines(vthick=range(KLEN, MLEN, KLEN))
        for reg in range(EMUL_C):
            cells = [c for c in cflat if cflat[c] // L == reg]
            C.order(sorted(cells, key=cflat.get))
        C.label({c: f % L for c, f in cflat.items()})

        # Dimensions.
        hdim(s, A.x, A.x + A.w, top - 22, kname)
        vdim(s, A.x - 22, top, top + A.h, T_MLEN)
        hdim(s, B.x, B.x + B.w, B.y - 22, T_MLEN)
        vdim(s, B.x - 22, B.y, B.y + B.h, kname)
        for reg in range(EMUL_C):
            hdim(s, C.x + reg * KLEN * CW, C.x + (reg + 1) * KLEN * CW,
                 top - 22, T_KLEN)

        # Names.
        yb = top + A.h + 16
        s.text(A.x, yb, T_A, 15, anchor="start", bold=True)
        s.text(A.x + A.w / 2 + 6, yb, f"v{REG_A}")
        s.text(A.x + A.w / 2 + 6, yb + 20, width)
        s.text(C.x, yb, T_C, 15, anchor="start", bold=True)
        for reg in range(EMUL_C):
            s.text(C.x + (reg + 0.5) * KLEN * CW + 6, yb, f"v{REG_C + reg}")
        s.text(C.x + C.w / 2, yb + 20, T_SEW)
        s.text(B.x + B.w + 8, B.y + 10, T_B, 15, anchor="start", bold=True,
               sup=T_TRANSPOSE)
        s.text(B.x + B.w + 8, B.y + B.h / 2, f"v{REG_B}", anchor="start")
        s.text(B.x + B.w + 8, B.y + B.h / 2 + 20, width, anchor="start")

        s.text((A.x + C.x + C.w) / 2, yb + 52, f"({panel}) {eq(T_W, W)}",
               CAPTION)
        x = C.x + C.w + 110
    s.save(os.path.join(outdir, "ime-geometry.svg"))


def fig_tile_lmul(outdir):
    """ime-tile-lmul_2_4: LMUL extends the A/B tile along K only."""
    s = Svg()
    x, top = 60, 70
    for LMUL in (2, 4):
        keff = KLEN * LMUL
        G = Grid(s, x, top, MLEN, keff)
        f = {(r, k): tile_reg_idx(r * keff + k, LMUL, KLEN, L)
             for r in range(MLEN) for k in range(keff)}
        G.lines(vthick=range(KLEN, keff, KLEN))
        G.order(sorted(f, key=f.get))
        G.label(f)
        hdim(s, G.x, G.x + G.w, top - 22, times(LMUL, T_KLEN))
        vdim(s, G.x - 22, top, top + G.h, T_MLEN)
        s.text(G.x + G.w / 2, top + G.h + 22, eq(T_LMUL, LMUL), CAPTION)
        x += G.w + 140
    s.save(os.path.join(outdir, "ime-tile-lmul_2_4.svg"))


def fig_tile_widening(outdir):
    """ime-tile-widening: W packed narrow elements per SEW-bit element."""
    s = Svg()
    x, top = 60, 70
    for W in (1, 2, 4):
        keff = KLEN * W
        G = Grid(s, x, top, MLEN, keff)
        f = {(r, k): tile_reg_idx(r * keff + k, 1, keff, L * W)
             for r in range(MLEN) for k in range(keff)}
        G.slots([[(r, k + d) for d in range(W)]
                 for r in range(MLEN) for k in range(0, keff, W)])
        G.lines()
        G.order(sorted(f, key=f.get))
        G.label(f)
        hdim(s, G.x, G.x + G.w, top - 22,
             times(W, T_KLEN))
        if W == 1:
            vdim(s, G.x - 22, top, top + G.h, T_MLEN)
        s.text(G.x + G.w / 2, top + G.h + 22,
               sew_div(W), CAPTION)
        x += G.w + 70
    s.save(os.path.join(outdir, "ime-tile-widening.svg"))


def _memory_row_major(s, x, y, rows, ld):
    M = Grid(s, x, y, rows, ld)
    cells = {(r, c): r * ld + c for r in range(rows) for c in range(ld)}
    return M, cells


def fig_load_store_geometry(outdir):
    """ime-load-store-geometry: vmtl.v from row- and column-major memory."""
    s = Svg()

    # (a) Row-major A: lines of KLEN, LD = row length.
    x, top = 70, 90
    M, mem = _memory_row_major(s, x, top, MEM_ROWS, LD_ROW)
    tile = {}
    for i in range(L):
        off = vmtl_offset(i, KLEN, LD_ROW)
        tile[divmod(off, LD_ROW)] = i
    M.fill(tile, REG_FILLS[0])
    M.lines()
    M.box(0, 0, MLEN, KLEN, 2.6)
    M.order(sorted(mem, key=mem.get), MEM_ORDER, 1.1)
    M.label(mem)
    hdim(s, M.x, M.x + KLEN * CW, top - 52, T_KLEN)
    hdim(s, M.x, M.x + M.w, top - 20, T_LD)
    vdim(s, M.x - 22, top, top + MLEN * CH, T_MLEN)
    s.text(M.x + M.w / 2 + 60, top + M.h + 18, T_MATRIX_IN_MEMORY)

    R = Grid(s, x, top + M.h + 70, MLEN, KLEN)
    reg = {}
    for i in range(L):
        flat = tile_reg_idx(i, 1, KLEN, L)
        reg[divmod(flat, KLEN)] = vmtl_offset(i, KLEN, LD_ROW)
    R.fill(reg, REG_FILLS[0])
    R.lines()
    R.order([divmod(f, KLEN) for f in range(L)])
    R.label(reg)
    vdim(s, R.x - 22, R.y, R.y + R.h, T_MLEN)
    s.text(R.x + R.w + 14, R.y + R.h / 2, T_VREG, anchor="start")
    link(s, M.x + 1.5 * CW, top + M.h + 4, R.x + 1.5 * CW, R.y - 4)
    s.text(M.x + M.w / 2, R.y + R.h + 40, f"(a) {T_ROW_MAJOR}", CAPTION)

    # (b) Column-major B: lines of KLEN, LD = column length.
    x2 = M.x + M.w + 150
    M2 = Grid(s, x2, top, LD_COL, MEM_COLS)
    mem2 = {(r, c): c * LD_COL + r
            for r in range(LD_COL) for c in range(MEM_COLS)}
    tile2 = {}
    for i in range(L):
        c, r = divmod(vmtl_offset(i, KLEN, LD_COL), LD_COL)
        tile2[(r, c)] = i
    M2.fill(tile2, REG_FILLS[0])
    M2.lines()
    M2.box(0, 0, KLEN, MLEN, 2.6)
    M2.order(sorted(mem2, key=mem2.get), MEM_ORDER, 1.1)
    M2.label(mem2)
    hdim(s, M2.x, M2.x + MLEN * CW, top - 20, T_MLEN)
    vdim(s, M2.x - 22, top, top + KLEN * CH, T_KLEN)
    vdim(s, M2.x - 70, top, top + M2.h, T_LD,
         rotate=True)
    s.text(M2.x + M2.w / 2, top + M2.h + 18, T_MATRIX_IN_MEMORY)

    R2 = Grid(s, M2.x + M2.w + 110, top, KLEN, MLEN)
    reg2 = {}
    for i in range(L):
        line, e = divmod(tile_reg_idx(i, 1, KLEN, L), KLEN)
        reg2[(e, line)] = vmtl_offset(i, KLEN, LD_COL)
    R2.fill(reg2, REG_FILLS[0])
    R2.lines()
    R2.order([(f % KLEN, f // KLEN) for f in range(L)])
    R2.label(reg2)
    hdim(s, R2.x, R2.x + R2.w, top - 20, T_MLEN)
    s.text(R2.x + R2.w / 2, R2.y + R2.h + 18, T_VREG)
    link(s, M2.x + M2.w + 4, top + 2 * CH, R2.x - 4, top + 2 * CH)
    s.text(M2.x + M2.w / 2 + 120, R.y + R.h + 40,
           f"(b) {T_COL_MAJOR}", CAPTION)
    s.save(os.path.join(outdir, "ime-load-store-geometry.svg"))


def fig_load_store_vl(outdir):
    """ime-load-store-vl: element distribution for full and reduced VL."""
    s = Svg()
    x, top = 60, 70
    for VL, LMUL in ((32, 1), (16, 1), (4, 1), (32, 2)):
        linesize = KLEN * LMUL
        G = Grid(s, x, top, linesize, MLEN)
        cells = {}
        for i in range(VL):
            line, e = divmod(i, linesize)
            cells[(e, line)] = i
        G.slots([[c] for c in cells])
        G.lines(hthick=range(KLEN, linesize, KLEN))
        G.order(sorted(cells, key=cells.get))
        G.label(cells)
        hdim(s, G.x, G.x + G.w, top - 22, T_MLEN)
        for reg in range(LMUL):
            vdim(s, G.x - 22, top + reg * KLEN * CH + 3,
                 top + (reg + 1) * KLEN * CH - 3, T_KLEN)
        s.text(G.x + G.w / 2, top + 2 * KLEN * CH + 26,
               f"{eq(T_VL, VL)}, {eq(T_LMUL, LMUL)}", CAPTION)
        x += G.w + 110
    s.save(os.path.join(outdir, "ime-load-store-vl.svg"))


def fig_vmtls_lmul(outdir):
    """ime-vmtls-lmul: order-preserving loads/stores with LMUL > 1."""
    s = Svg()

    # (a) LMUL = 2, row-major memory.
    LMUL, x, top = 2, 70, 60
    linesize = KLEN * LMUL
    M, mem = _memory_row_major(s, x, top, MEM_ROWS, LD_ROW)
    regs = [dict() for _ in range(LMUL)]
    memcol = {}
    for i in range(L * LMUL):
        flat = tile_reg_idx(i, LMUL, KLEN, L)
        r, e = divmod(flat, L)
        off = vmtl_offset(i, linesize, LD_ROW)
        regs[r][divmod(e, KLEN)] = off
        memcol[divmod(off, LD_ROW)] = r
    for r in range(LMUL):
        M.fill([c for c in memcol if memcol[c] == r], REG_FILLS[r])
    M.lines()
    for r in range(LMUL):
        M.box(0, r * KLEN, MLEN, (r + 1) * KLEN, 2.6)
    M.order(sorted(mem, key=mem.get), MEM_ORDER, 1.1)
    M.label(mem)
    hdim(s, M.x, M.x + M.w, top - 20, T_LD)
    vdim(s, M.x - 22, top, top + MLEN * CH, T_MLEN)
    ry = top + M.h + 80
    for r in range(LMUL):
        R = Grid(s, M.x + r * (KLEN * CW + 50), ry, MLEN, KLEN)
        R.fill(regs[r], REG_FILLS[r])
        R.lines()
        R.order([divmod(e, KLEN) for e in range(L)])
        R.label(regs[r])
        s.text(R.x + R.w / 2, ry + R.h + 16, vreg(T_VD, r))
        link(s, M.x + (r * KLEN + 2) * CW, top + M.h + 4,
             R.x + R.w / 2, ry - 4, both=True)
    s.text(M.x + M.w / 2 + 80, ry + MLEN * CH / 2,
           f"(a) {eq(T_LMUL, LMUL)}, {T_ROW_MAJOR}", CAPTION)

    # (b) LMUL = 4, column-major memory.
    LMUL = 4
    linesize = KLEN * LMUL
    x2 = M.x + M.w + 160
    M2 = Grid(s, x2, top, LD_COL, MEM_COLS)
    mem2 = {(r, c): c * LD_COL + r
            for r in range(LD_COL) for c in range(MEM_COLS)}
    regs = [dict() for _ in range(LMUL)]
    memreg = {}
    for i in range(L * LMUL):
        flat = tile_reg_idx(i, LMUL, KLEN, L)
        r, e = divmod(flat, L)
        off = vmtl_offset(i, linesize, LD_COL)
        line, k = divmod(e, KLEN)
        regs[r][(k, line)] = off
        c, rr = divmod(off, LD_COL)
        memreg[(rr, c)] = r
    for r in range(LMUL):
        M2.fill([c for c in memreg if memreg[c] == r], REG_FILLS[r])
    M2.lines()
    for r in range(LMUL):
        M2.box(r * KLEN, 0, (r + 1) * KLEN, MLEN, 2.6)
    M2.order(sorted(mem2, key=mem2.get), MEM_ORDER, 1.1)
    M2.label(mem2)
    hdim(s, M2.x, M2.x + MLEN * CW, top - 20, T_MLEN)
    vdim(s, M2.x - 22, top, top + KLEN * CH, T_KLEN)
    vdim(s, M2.x - 70, top, top + M2.h, T_LD, rotate=True)
    rx = M2.x + M2.w + 100
    for r in range(LMUL):
        ry = top + r * (KLEN * CH + 22)
        R = Grid(s, rx, ry, KLEN, MLEN)
        R.fill(regs[r], REG_FILLS[r])
        R.lines()
        R.order([(e % KLEN, e // KLEN) for e in range(L)])
        R.label(regs[r])
        s.text(R.x + R.w + 12, ry + R.h / 2, vreg(T_VD, r),
               anchor="start")
        link(s, M2.x + M2.w + 4, top + (r * KLEN + 2) * CH,
             rx - 4, ry + R.h / 2, both=True)
    s.text((M2.x + rx + MLEN * CW) / 2, top + M2.h + 40,
           f"(b) {eq(T_LMUL, LMUL)}, {T_COL_MAJOR}", CAPTION)
    s.save(os.path.join(outdir, "ime-vmtls-lmul.svg"))


def fig_vmttl_lmul(outdir):
    """ime-vmttl-lmul: transposing load from row-major memory, LMUL 1/2."""
    s = Svg()
    x, top = 80, 70
    for LMUL in (1, 2):
        linesize = KLEN * LMUL
        M, mem = _memory_row_major(s, x, top, MEM_ROWS, LD_ROW)
        regs = [dict() for _ in range(LMUL)]
        tile = []
        for i in range(L * LMUL):
            flat = tile_reg_idx(i, LMUL, KLEN, L)
            r, e = divmod(flat, L)
            off = vmttl_offset(i, linesize, LD_ROW)
            line, k = divmod(e, KLEN)
            regs[r][(k, line)] = off
            tile.append(divmod(off, LD_ROW))
        M.fill(tile, REG_FILLS[2])
        M.lines()
        M.box(0, 0, linesize, MLEN, 2.6)
        M.order(sorted(mem, key=mem.get), MEM_ORDER, 1.1)
        M.label(mem)
        hdim(s, M.x, M.x + MLEN * CW, top - 52, T_MLEN)
        hdim(s, M.x, M.x + M.w, top - 20, T_LD)
        s.text(M.x + M.w - 4, top + M.h + 16, T_MEMORY, anchor="end")
        ry = top + M.h + 70
        for r in range(LMUL):
            R = Grid(s, M.x, ry + r * KLEN * CH, KLEN, MLEN)
            R.fill(regs[r], REG_FILLS[2])
            R.lines()
            R.order([(e % KLEN, e // KLEN) for e in range(L)])
            R.label(regs[r])
            vdim(s, R.x - 22, R.y + 3, R.y + R.h - 3, T_KLEN)
            s.text(R.x + R.w + 12, R.y + R.h / 2,
                   vreg(T_VD, r), anchor="start")
        link(s, M.x + 4 * CW, top + M.h + 4, M.x + 4 * CW, ry - 4)
        s.text(M.x + M.w / 2 + 60, ry + KLEN * CH,
               eq(T_LMUL, LMUL), CAPTION)
        x += M.w + 120
    s.save(os.path.join(outdir, "ime-vmttl-lmul.svg"))


FIGURES = [fig_geometry,
           fig_tile_lmul,
           fig_tile_widening,
           fig_load_store_geometry,
           fig_load_store_vl,
           fig_vmtls_lmul,
           fig_vmttl_lmul]
