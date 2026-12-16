#!/usr/bin/env python3
# SPDX-License-Identifier: CC-BY-4.0
"""Generate figures of the Integrated Matrix Extension.

Tile-geometry figures: the permissible KLEN values, MLEN, EMUL_C and the
microkernel tilings are computed from EMUL_C = (VLEN/SEW) / KLEN^2 in
{1, 2, 4, 8, 16} and from the 16 accumulator registers of the portable
microkernels.

Element-order figures: every element number is computed from the rules of
the specification: tile_reg_idx() and mat_*_idx() of the SAIL model for the
placement of tile elements in a register group, and the vmtl.v/vmts.v and
vmttl.v/vmtts.v address formulas for the memory offsets.

Microscaling figures: the tile shapes, the row stride R, the number of
scale blocks and the v0 layout are computed from the microscaling rules
(MLEN = VLEN / (SEW x KLEN), K_eff = KLEN x W x LMUL, R = KLEN x SEW / pw,
S_blocks = ceil(K_eff / block_size), scale pair p = m x R + s), and each
example configuration is checked against the legality rules.

A figure changes only when those rules or the example parameters change.

The output is plain SVG 1.1 (rect, line, path, polygon, text, tspan) without
CSS, markers or filters, so that both the HTML backend and asciidoctor-pdf
(prawn-svg) render it.

Usage: ime_figures.py [--outdir DIR]
"""

import argparse
import os
from xml.sax.saxutils import escape

# Example configuration shared by all figures: VLEN/SEW = 32 and KLEN = 4.
L = 32                  # SEW-bit elements per vector register
KLEN = 4
MLEN = L // KLEN        # tile edge, 8
EMUL_C = MLEN // KLEN   # registers in the C group, 2
MEM_ROWS, LD_ROW = 10, 24   # row-major matrix in memory
MEM_COLS, LD_COL = 10, 18   # column-major matrix in memory

# Cell geometry and type.
CW, CH = 28, 22
NUM = 10.5
LABEL = 13
CAPTION = 14
FONT = "Helvetica, Arial, sans-serif"

# Palette.
A_FILL = "#F6C7AD"
B_FILL = "#A9CCEB"
C_FILL = "#B6E3A2"
SLOT = "#E3A486"
ORDER = "#2E75B6"
MEM_ORDER = "#9DC3E6"
DIM = "#1F5C85"
LINK = "#C95BBE"
REG_FILLS = ["#D9D9D9", "#CDEFC0", "#FFF2B3", "#CFE3F5"]
SCALE_A_FILL = "#EFCDEA"
SCALE_B_FILL = "#FFF04D"
LANE_LINE = "#E0242B"
ROW_PICK = "#D46BCB"            # example row of A
COL_PICK = "#E2C400"            # example column of B^T

# Terms shown in the figures. Rename a term here to rename it everywhere.
T_KLEN = "KLEN"                   # elements per tile row in one register
T_MLEN = "MLEN"                   # tile edge
T_SEW = "SEW"
T_LMUL = "LMUL"
T_VL = "VL"
T_W = "W"                         # widening factor
T_LD = "leading dimension LD"
T_MEMORY = "memory"
T_MATRIX_IN_MEMORY = "matrix in memory"
T_VREG = "vector register"
T_VD = "vd"                       # base of a load/store register group
T_A, T_B, T_C = "A", "B", "C"     # tile names
T_TRANSPOSE = "T"                 # superscript on the B tile
T_ROW_MAJOR = "row-major order"
T_COL_MAJOR = "column-major order"
T_SCALE_A = "scale_A"
T_SCALE_B = "scale_B"
T_V0 = "v0"
T_V0_TILE = "in matrix-tile representation"
T_LANE = "lane"
T_ROW = "row"
T_ROW_STRIDE = "row stride R"
T_SCALE_SPACE = "scale space"
T_PAIR = "pair"
T_BLOCK = "s"                     # scale-block index
T_BLOCK_SIZE = "block_size"
T_BITS = "-bit"
T_EMUL_C = "EMUL_C"
TIMES = " × "

# Register numbers shown in ime-geometry.
REG_A, REG_B, REG_C = 16, 17, 2


def times(n, term):
    """'n × term', or the bare term when n is 1."""
    return term if n == 1 else f"{n}{TIMES}{term}"


def sew_div(w):
    """Element width SEW/w, or SEW when w is 1."""
    return T_SEW if w == 1 else f"{T_SEW}/{w}"


def eq(term, value):
    return f"{term} = {value}"


def vreg(base, k):
    """Register k of a group: base, base+1, ..."""
    return base if k == 0 else f"{base}+{k}"


# --- Rules of the specification -------------------------------------------

def tile_reg_idx(i, group_regs, row_elems_per_reg, elems_per_reg):
    """SAIL tile_reg_idx: tile element index -> flat register-group index."""
    linesize = row_elems_per_reg * group_regs
    line = i // linesize
    elem_in_line = i % linesize
    regoff = elem_in_line // row_elems_per_reg
    elementoff = line * row_elems_per_reg + elem_in_line % row_elems_per_reg
    return regoff * elems_per_reg + elementoff


def vmtl_offset(i, linesize, ld):
    """vmtl.v/vmts.v: memory offset (in SEW elements) of tile element i."""
    return (i // linesize) * ld + (i % linesize)


def vmttl_offset(i, linesize, ld):
    """vmttl.v/vmtts.v: memory offset (in SEW elements) of tile element i."""
    return (i % linesize) * ld + (i // linesize)


# --- SVG primitives --------------------------------------------------------

def _f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Svg:
    """Collects elements in layers and writes a tightly cropped SVG."""

    LAYERS = ("fill", "slot", "grid", "order", "text")

    def __init__(self):
        self.layers = {k: [] for k in self.LAYERS}
        self.bbox = [float("inf"), float("inf"), float("-inf"), float("-inf")]

    def _extend(self, x0, y0, x1, y1):
        b = self.bbox
        b[0], b[1] = min(b[0], x0, x1), min(b[1], y0, y1)
        b[2], b[3] = max(b[2], x0, x1), max(b[3], y0, y1)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0,
             layer="fill"):
        self._extend(x, y, x + w, y + h)
        rxa = f' rx="{_f(rx)}"' if rx else ""
        self.layers[layer].append(
            f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}"'
            f'{rxa} fill="{fill}" stroke="{stroke}" stroke-width="{_f(sw)}"/>')

    def line(self, x1, y1, x2, y2, stroke, sw, layer="grid", dash=None):
        self._extend(x1, y1, x2, y2)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.layers[layer].append(
            f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" '
            f'stroke="{stroke}" stroke-width="{_f(sw)}" '
            f'stroke-linecap="butt"{da}/>')

    def path(self, d, pts, stroke, sw, layer="grid"):
        """Unfilled path d; pts bound it for cropping."""
        for x, y in pts:
            self._extend(x, y, x, y)
        self.layers[layer].append(
            f'<path d="{d}" fill="none" stroke="{stroke}" '
            f'stroke-width="{_f(sw)}"/>')

    def polygon(self, pts, fill, layer="order"):
        for x, y in pts:
            self._extend(x, y, x, y)
        p = " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)
        self.layers[layer].append(f'<polygon points="{p}" fill="{fill}"/>')

    def text(self, x, y, s, size=LABEL, anchor="middle", bold=False,
             fill="#000", rotate=False, sup=None):
        """Text vertically centred on y (or on x when rotated)."""
        w = 0.58 * size * (len(s) + (len(sup) * 0.7 if sup else 0))
        if rotate:
            self._extend(x - size, y - w / 2, x + size, y + w / 2)
        else:
            x0 = {"start": x, "middle": x - w / 2, "end": x - w}[anchor]
            self._extend(x0, y - size, x0 + w, y + size)
        base = 0.36 * size
        tf = f' transform="rotate(-90 {_f(x)} {_f(y)})"' if rotate else ""
        weight = ' font-weight="bold"' if bold else ""
        body = escape(s)
        if sup:
            body += (f'<tspan dy="{_f(-0.4 * size)}" '
                     f'font-size="{_f(0.7 * size)}">{escape(sup)}</tspan>')
        self.layers["text"].append(
            f'<text x="{_f(x)}" y="{_f(y + base)}" font-family="{FONT}" '
            f'font-size="{_f(size)}" text-anchor="{anchor}" fill="{fill}"'
            f'{weight}{tf}>{body}</text>')

    def arrow(self, x1, y1, x2, y2, color, sw, head=7.0, start=False,
              layer="order"):
        """Straight arrow from (x1, y1) to (x2, y2) with polygon heads."""
        dx, dy = x2 - x1, y2 - y1
        n = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / n, dy / n
        hw = head * 0.45
        sx, sy = (x1 + ux * head * 0.8, y1 + uy * head * 0.8) if start \
            else (x1, y1)
        self.line(sx, sy, x2 - ux * head * 0.8, y2 - uy * head * 0.8,
                  color, sw, layer)

        def tip(tx, ty, vx, vy):
            bx, by = tx - vx * head, ty - vy * head
            self.polygon([(tx, ty), (bx - vy * hw, by + vx * hw),
                          (bx + vy * hw, by - vx * hw)], color, layer)
        tip(x2, y2, ux, uy)
        if start:
            tip(x1, y1, -ux, -uy)

    def save(self, path, pad=12):
        x0, y0, x1, y1 = self.bbox
        x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        w, h = x1 - x0, y1 - y0
        out = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<!-- Generated by ime_figures.py; do not edit. -->',
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
            f'width="{_f(w)}" height="{_f(h)}" '
            f'viewBox="{_f(x0)} {_f(y0)} {_f(w)} {_f(h)}">',
            f'<rect x="{_f(x0)}" y="{_f(y0)}" width="{_f(w)}" '
            f'height="{_f(h)}" fill="#FFFFFF"/>',
        ]
        for k in self.LAYERS:
            out.extend(self.layers[k])
        out.append("</svg>")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out) + "\n")


def hdim(svg, x0, x1, y, label, size=LABEL):
    """Horizontal dimension arrow with its label above."""
    svg.arrow(x0, y, x1, y, DIM, 2, head=9, start=True, layer="grid")
    svg.text((x0 + x1) / 2, y - 0.9 * size, label, size)


def vdim(svg, x, y0, y1, label, size=LABEL, rotate=False):
    """Vertical dimension arrow with its label to the left."""
    svg.arrow(x, y0, x, y1, DIM, 2, head=9, start=True, layer="grid")
    if rotate:
        svg.text(x - 0.9 * size, (y0 + y1) / 2, label, size, rotate=True)
    else:
        svg.text(x - 6, (y0 + y1) / 2, label, size, anchor="end")


def brace(svg, x0, x1, y, h=10, label=None, size=11):
    """Curly brace below the span x0..x1 at y, opening upwards."""
    xm, q, ym = (x0 + x1) / 2, min(h, (x1 - x0) / 4), y + h / 2
    d = (f"M {_f(x0)} {_f(y)} Q {_f(x0)} {_f(ym)} {_f(x0 + q)} {_f(ym)} "
         f"L {_f(xm - q)} {_f(ym)} Q {_f(xm)} {_f(ym)} {_f(xm)} {_f(y + h)} "
         f"Q {_f(xm)} {_f(ym)} {_f(xm + q)} {_f(ym)} "
         f"L {_f(x1 - q)} {_f(ym)} Q {_f(x1)} {_f(ym)} {_f(x1)} {_f(y)}")
    svg.path(d, [(x0, y), (x1, y + h)], DIM, 1.3)
    if label:
        for n, part in enumerate(label.split("\n")):
            svg.text(xm, y + h + 10 + n * (size + 3), part, size)


def bits(n):
    return f"{n}{T_BITS}"


class Grid:
    """A rows x cols block of cells at (x, y)."""

    def __init__(self, svg, x, y, rows, cols, cw=CW, ch=CH):
        self.svg, self.x, self.y = svg, x, y
        self.rows, self.cols = rows, cols
        self.cw, self.ch = cw, ch
        self.w, self.h = cols * cw, rows * ch

    def cx(self, c):
        return self.x + (c + 0.5) * self.cw

    def cy(self, r):
        return self.y + (r + 0.5) * self.ch

    def fill(self, cells, color):
        for r, c in cells:
            self.svg.rect(self.x + c * self.cw, self.y + r * self.ch, self.cw, self.ch, color)

    def label(self, cells, size=NUM):
        for (r, c), s in cells.items():
            self.svg.text(self.cx(c), self.cy(r), str(s), size)

    def lines(self, vthick=(), hthick=(), outer=2.2, thick=1.8, thin=0.6):
        s, x, y = self.svg, self.x, self.y
        for c in range(1, self.cols):
            s.line(x + c * self.cw, y, x + c * self.cw, y + self.h, "#000",
                   thick if c in vthick else thin)
        for r in range(1, self.rows):
            s.line(x, y + r * self.ch, x + self.w, y + r * self.ch, "#000",
                   thick if r in hthick else thin)
        self.box(0, 0, self.rows, self.cols, outer)

    def box(self, r0, c0, r1, c1, sw=2.2):
        """Outline rows r0..r1-1 and columns c0..c1-1."""
        x0, y0 = self.x + c0 * self.cw, self.y + r0 * self.ch
        self.svg.rect(x0, y0, (c1 - c0) * self.cw, (r1 - r0) * self.ch,
                      stroke="#000", sw=sw, layer="grid")

    def slots(self, groups):
        """Outline SEW-bit storage elements; each group is a list of cells."""
        for g in groups:
            r0 = min(r for r, _ in g)
            r1 = max(r for r, _ in g)
            c0 = min(c for _, c in g)
            c1 = max(c for _, c in g)
            self.svg.rect(self.x + c0 * self.cw + 2.5, self.y + r0 * self.ch + 2.5,
                          (c1 - c0 + 1) * self.cw - 5, (r1 - r0 + 1) * self.ch - 5,
                          stroke=SLOT, sw=1.3, rx=4, layer="slot")

    def order(self, seq, color=ORDER, sw=1.6):
        """Draw the access order through the cells in seq.

        Straight runs of adjacent cells become arrows from the centre of the
        first cell to the centre of the last; thin connectors join the centre
        of the last cell of one run to the centre of the first of the next.
        """
        runs, k = [], 0
        while k < len(seq):
            j = k
            if k + 1 < len(seq):
                step = (seq[k + 1][0] - seq[k][0], seq[k + 1][1] - seq[k][1])
                if step in ((0, 1), (1, 0)):
                    while (j + 1 < len(seq) and
                           (seq[j + 1][0] - seq[j][0],
                            seq[j + 1][1] - seq[j][1]) == step):
                        j += 1
            runs.append(seq[k:j + 1])
            k = j + 1
        ends = []
        for run in runs:
            a = (self.cx(run[0][1]), self.cy(run[0][0]))
            b = (self.cx(run[-1][1]), self.cy(run[-1][0]))
            if a != b:
                self.svg.arrow(*a, *b, color, sw, head=6.5)
            ends.append((a, b))
        for (_, b), (a, _) in zip(ends, ends[1:]):
            self.svg.line(*b, *a, color, sw * 0.6, layer="order")


def link(svg, x1, y1, x2, y2, both=False):
    svg.arrow(x1, y1, x2, y2, LINK, 3, head=11, start=both, layer="text")


# --- Figures ---------------------------------------------------------------

def fig_geometry(outdir):
    """ime-geometry: tile geometry and element order, W = 1 and W = 2."""
    s = Svg()
    top = 70 + 2 * KLEN * CH + 50       # A and C top edge, both panels
    x = 0
    for tag, W in (("a", 1), ("b", 2)):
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

        s.text((A.x + C.x + C.w) / 2, yb + 52, f"({tag}) {eq(T_W, W)}", CAPTION)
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


# --- Tile-geometry figures -----------------------------------------------

EMUL_C_SET = (1, 2, 4, 8, 16)
C_REGS = 16             # accumulator registers of the portable microkernels


def permissible_klens(l):
    """Permissible KLEN for L = VLEN/SEW: EMUL_C = L / KLEN^2 in the set."""
    return [k for k in (1, 2, 4, 8, 16, 32, 64)
            if l % (k * k) == 0 and l // (k * k) in EMUL_C_SET]


def _tag(n):
    return f"({'abcdefgh'[n]})"


def _single_reg_geometry(outdir, name, l):
    """One register as an MLEN x KLEN tile, for every permissible KLEN."""
    s = Svg()
    u = 22
    klens = permissible_klens(l)
    bottom = 50 + (l // klens[0]) * u
    x = 110
    for n, k in enumerate(klens):
        m = l // k
        G = Grid(s, x, bottom - m * u, m, k, u, u)
        G.fill([(r, c) for r in range(m) for c in range(k)], A_FILL)
        G.lines()
        s.text(G.x + G.w / 2, G.y - 16, eq(T_KLEN, k), 17)
        s.text(G.x - 10, G.y + G.h / 2, eq(T_MLEN, m), 17, anchor="end")
        s.text(G.x + G.w / 2, bottom + 22, _tag(n), 17)
        x += G.w + 190
    s.save(os.path.join(outdir, name))


def _emulc_examples(outdir, name, l):
    """A, B^T and C of C <- A x B^T + C for every permissible KLEN."""
    s = Svg()
    u, g = 16, 14
    klens = permissible_klens(l)
    m0 = l // klens[0]
    bottom = 40 + klens[0] * u + g + m0 * u
    x = 30
    for n, k in enumerate(klens):
        m, emul_c = l // k, l // (k * k)
        caption = (f"{_tag(n)} {eq(T_KLEN, k)}, {eq(T_MLEN, m)}, "
                   f"{eq(T_EMUL_C, emul_c)}")
        draw_w = (k + m) * u + g
        slot = max(draw_w, 0.58 * 15 * len(caption))
        A = Grid(s, x + (slot - draw_w) / 2, bottom - m * u, m, k, u, u)
        C = Grid(s, A.x + A.w + g, bottom - m * u, m, m, u, u)
        B = Grid(s, C.x, C.y - g - k * u, k, m, u, u)
        for G, fill, name_, sup in ((A, A_FILL, T_A, None),
                                    (B, B_FILL, T_B, T_TRANSPOSE),
                                    (C, C_FILL, T_C, None)):
            G.fill([(r, c) for r in range(G.rows) for c in range(G.cols)],
                   fill)
            G.lines(vthick=range(k, m, k) if G is C else ())
            s.text(G.x + G.w / 2, G.y + G.h / 2, name_, 16, sup=sup)
        s.text(x + slot / 2, bottom + 24, caption, 15)
        x += slot + 50
    s.save(os.path.join(outdir, name))


def fig_single_vec_reg_geometry(outdir):
    _single_reg_geometry(outdir, "ime-single-vec-reg-geometry.svg", 16)


def fig_vec_reg_geometry_l32(outdir):
    _single_reg_geometry(outdir, "ime-vec-reg-geometry-L32.svg", 32)


def fig_emulc_examples(outdir):
    _emulc_examples(outdir, "ime-emulc-examples.svg", 16)


def fig_emulc_examples_l32(outdir):
    _emulc_examples(outdir, "ime-emulc-examples-L32.svg", 32)


def _isqrt(n):
    r = int(round(n ** 0.5))
    assert r * r == n, f"{n} is not a perfect square"
    return r


def microkernel_variants(l_sq):
    """(EMUL_C, L, KLEN) of the five portable microkernels.

    Square L for EMUL_C in {16, 4, 1}; L' = 2 x L for EMUL_C in {8, 2},
    with KLEN as given in the figure caption.
    """
    l_ns = 2 * l_sq
    v = [(16, l_sq, _isqrt(l_sq) // 4),
         (8, l_ns, _isqrt(l_ns // 2) // 2),
         (4, l_sq, _isqrt(l_sq) // 2),
         (2, l_ns, _isqrt(l_ns // 2)),
         (1, l_sq, _isqrt(l_sq))]
    for emul_c, l, k in v:
        assert k in permissible_klens(l) and l // (k * k) == emul_c
    return v


def fig_portable_microkernel(outdir):
    """ime-portable-microkernel: 16 accumulator registers as C tiles."""
    s = Svg()
    u, g, gi = 9, 6, 10     # cell, gap between tiles, gap to A/B
    variants = microkernel_variants(16)
    shapes = []
    for emul_c, l, k in variants:
        m = l // k
        tiles = C_REGS // emul_c
        cols = 1 << ((tiles.bit_length() - 1) // 2)
        rows = tiles // cols
        assert rows * cols * emul_c == C_REGS
        h = k * u + gi + rows * m * u + (rows - 1) * g
        shapes.append((emul_c, k, m, rows, cols, h))
    mid = 30 + max(sh[-1] for sh in shapes) / 2
    cap_y = mid + max(sh[-1] for sh in shapes) / 2 + 34
    x = 20
    for n, (emul_c, k, m, rows, cols, h) in enumerate(shapes):
        y0 = mid - h / 2
        xc, yc = x + k * u + gi, y0 + k * u + gi
        t = m * u
        for r in range(rows):
            s.rect(x, yc + r * (t + g), k * u, t, A_FILL, "#000", 2.2)
        for c in range(cols):
            s.rect(xc + c * (t + g), y0, t, k * u, B_FILL, "#000", 2.2)
        for r in range(rows):
            for c in range(cols):
                tx, ty = xc + c * (t + g), yc + r * (t + g)
                s.rect(tx, ty, t, t, C_FILL, "#000", 2.2)
                for reg in range(1, emul_c):
                    s.line(tx + reg * k * u, ty, tx + reg * k * u, ty + t,
                           "#000", 1.5)
        right = xc + cols * t + (cols - 1) * g
        s.text((x + right) / 2, cap_y, f"{_tag(n)} {eq(T_EMUL_C, emul_c)}",
               15)
        x = right + 70
    s.save(os.path.join(outdir, "ime-portable-microkernel.svg"))


# --- Microscaling figures -------------------------------------------------

SW, PW = 8, 16          # E8M0 scale width and paired-scale element width


class Mx:
    """A microscaling configuration and its derived quantities."""

    def __init__(self, vlen, sew, klen, w, lmul, block_size, lanes=4):
        self.vlen, self.sew, self.klen = vlen, sew, klen
        self.w, self.lmul, self.block_size, self.lanes = w, lmul, block_size, lanes
        self.mlen = vlen // (sew * klen)
        self.keff = klen * w * lmul
        self.emul_c = self.mlen // klen
        self.eew = sew // w
        self.r = klen * sew // PW
        self.s_blocks = -(-self.keff // block_size)
        # Legality and capacity rules of the specification.
        assert self.emul_c in (1, 2, 4, 8, 16), "KLEN not permissible"
        limit = sew if block_size == 16 else 2 * sew
        assert w * lmul <= limit, "W x LMUL reserved for this block size"
        assert self.r >= self.s_blocks, "R < S_blocks"
        assert self.mlen * self.r * PW == vlen, "v0 layout != one register"
        assert self.mlen % lanes == 0

    def config(self):
        return [eq(T_W, self.w), eq(T_SEW, self.sew), eq(T_LMUL, self.lmul)]

    def lane_of(self, m):
        return m // (self.mlen // self.lanes)

    def v0_byte(self, b):
        """Content of byte b of a v0 row: ('A' | 'B', s) or None."""
        s, hi = divmod(b, 2)
        if s >= self.s_blocks:
            return None
        return ("B" if hi else "A", s)


# Example configurations: VLEN = 1024, SEW = 16, KLEN = 4, W = 4.
MX_SCALING = Mx(1024, 16, 4, 4, 1, 16)
MX_LANES = Mx(1024, 16, 4, 4, 2, 16, lanes=4)


def _v0_fill(kind):
    return {"A": SCALE_A_FILL, "B": SCALE_B_FILL}[kind]


def _config_text(s, x, y, mx):
    for n, line in enumerate(mx.config()):
        s.text(x, y + n * 24, line, 17, anchor="start")


def fig_block_scaling(outdir):
    """ime-block-scaling: per-row and per-column block scales."""
    mx = MX_SCALING
    s = Svg()
    u = 18
    xs = 40                         # scale_A column
    sa_w = 34
    xA = xs + sa_w + 56
    yA = 120 + mx.keff * u + 22 + 60
    A = Grid(s, xA, yA, mx.mlen, mx.keff, u, u)
    xC = xA + A.w + 22
    C = Grid(s, xC, yA, mx.mlen, mx.mlen, u, u)
    B = Grid(s, xC, yA - 22 - mx.keff * u, mx.keff, mx.mlen, u, u)
    blocks = range(mx.block_size, mx.keff, mx.block_size)
    for g, fill, vt, ht in ((A, A_FILL, blocks, ()), (B, B_FILL, (), blocks),
                            (C, C_FILL, range(mx.klen, mx.mlen, mx.klen),
                             ())):
        g.fill([(r, c) for r in range(g.rows) for c in range(g.cols)], fill)
        g.lines(vthick=vt, hthick=ht, thin=0.5)

    # scale_A: one scale per row and block; scale_B: per column and block.
    for m in range(mx.mlen):
        for blk in range(mx.s_blocks):
            s.rect(xs - blk * (sa_w + 6), yA + m * u, sa_w, u, SCALE_A_FILL,
                   "#000", 0.6)
        y = yA + (m + 0.5) * u
        s.arrow(xs + sa_w + 6, y, xs + sa_w + 26, y, DIM, 1.3, head=6)
        s.text(xA - 6, y, str(m), 9, anchor="end")
    hb = u + 8
    ysb = B.y - 40 - hb
    for m in range(mx.mlen):
        x = xC + (m + 0.5) * u
        for blk in range(mx.s_blocks):
            s.rect(xC + m * u, ysb - blk * (hb + 6), u, hb, SCALE_B_FILL,
                   "#000", 0.6)
        s.arrow(x, ysb + hb + 4, x, ysb + hb + 22, DIM, 1.3, head=6)
        s.text(x, B.y - 8, str(m), 9)

    # Example element C[i, j].
    i, j = 2, 3
    cx, cy = xC + (j + 0.5) * u, yA + (i + 0.5) * u
    s.arrow(xA + 2, cy, cx, cy, ROW_PICK, 3.5, head=11, layer="text")
    s.arrow(cx, B.y + 2, cx, cy, COL_PICK, 3.5, head=11, layer="text")

    # Names.
    yb = yA + A.h + 14
    s.text(xs, yb, T_SCALE_A, 13, anchor="start", bold=True)
    s.text(xs, yb + 17, bits(SW), 11, anchor="start", fill="#7A4A00")
    for g, name, width in ((A, T_A, mx.eew), (C, T_C, mx.sew)):
        s.text(g.x, yb, name, 13, anchor="start", bold=True)
        s.text(g.x, yb + 17, bits(width), 11, anchor="start",
               fill="#7A4A00")
    s.text(xC, ysb - 12, T_SCALE_B, 13, anchor="start", bold=True)
    s.text(xC + mx.mlen * u + 8, ysb + hb / 2, bits(SW), 11,
           anchor="start", fill="#7A4A00")
    s.text(B.x + B.w + 8, B.y + 10, T_B, 13, anchor="start", bold=True,
           sup=T_TRANSPOSE)
    s.text(B.x + B.w + 8, B.y + 30, bits(mx.eew), 11, anchor="start",
           fill="#7A4A00")
    _config_text(s, xA + 40, B.y + B.h / 2 - 24, mx)
    s.save(os.path.join(outdir, "ime-block-scaling.svg"))


def _v0_tile(s, mx, x, y, bw, bh, lane_labels=False, row_labels=0):
    """v0 in matrix-tile representation: MLEN rows of R pairs."""
    cols = 2 * mx.r
    for m in range(mx.mlen):
        for b in range(cols):
            v = mx.v0_byte(b)
            s.rect(x + b * bw, y + m * bh, bw, bh,
                   _v0_fill(v[0]) if v else "#FFFFFF", "#000", 0.6)
    s.rect(x, y, cols * bw, mx.mlen * bh, stroke="#000", sw=2, layer="grid")
    per = mx.mlen // mx.lanes
    for k in range(1, mx.lanes):
        yy = y + k * per * bh
        s.line(x - 12, yy, x + cols * bw + 12, yy, LANE_LINE, 2, "text")
    if lane_labels:
        for k in range(mx.lanes):
            s.text(x - 12, y + (k + 0.5) * per * bh, f"{T_LANE} {k}", 11,
                   rotate=True)
    for m in range(row_labels):
        s.text(x - 8, y + (m + 0.5) * bh, f"{T_ROW} {m}", 12, anchor="end")
    return cols * bw, mx.mlen * bh


def fig_mx_v0_format(outdir):
    """ime-mx-v0-format: R-strided paired scales in v0."""
    mx = MX_LANES
    s = Svg()
    bw, bh = 22, 22
    rows = 4                        # rows shown in the linear view
    cols = 2 * mx.r
    x0, y0 = 60, 100
    for m in range(rows):
        for b in range(cols):
            v = mx.v0_byte(b)
            s.rect(x0 + (m * cols + b) * bw, y0, bw, bh,
                   _v0_fill(v[0]) if v else "#FFFFFF", "#000", 0.6)
        xr = x0 + m * cols * bw
        s.line(xr, y0 - 28, xr, y0 + bh + 14, DIM, 2)
        s.text(xr + 4, y0 - 12, f"{T_ROW} {m}", 13, anchor="start")
    xend = x0 + rows * cols * bw
    s.line(xend, y0 - 28, xend, y0 + bh + 14, DIM, 2)
    s.line(x0, y0, xend, y0, "#000", 1)
    s.line(x0, y0 + bh, xend, y0 + bh, "#000", 1)
    s.text(xend + 8, y0 + bh / 2, "……", 13, anchor="start")
    s.text(x0 - 8, y0 + bh / 2, T_V0, 15, anchor="end")
    hdim(s, x0, x0 + cols * bw, y0 - 40,
         f"{T_ROW_STRIDE} = {mx.r} × {bits(PW)} {T_PAIR}s", 12)
    for blk in range(mx.s_blocks):
        brace(s, x0 + 2 * blk * bw + 1, x0 + 2 * (blk + 1) * bw - 1,
              y0 + bh + 4, 8, f"{T_PAIR}\n{eq(T_BLOCK, blk)}")
    for m in (0, rows - 1):
        brace(s, x0 + m * cols * bw + 2, x0 + (m + 1) * cols * bw - 2,
              y0 + bh + 54, 12, f"{T_ROW} {m} {T_SCALE_SPACE}", 13)
    lx = x0 + rows * cols * bw / 2 - 120
    for n, (name, fill) in enumerate(((T_SCALE_A, SCALE_A_FILL),
                                      (T_SCALE_B, SCALE_B_FILL))):
        s.rect(lx + n * 150, y0 + bh + 40, 26, 20, fill, "#000", 0.6)
        s.text(lx + n * 150 + 32, y0 + bh + 50, name, 13, anchor="start")

    # Block arrow down to the tile view.
    ax, ay = x0 + rows * cols * bw / 2, y0 + bh + 110
    s.polygon([(ax - 10, ay), (ax + 10, ay), (ax + 10, ay + 30),
               (ax + 22, ay + 30), (ax, ay + 52), (ax - 22, ay + 30),
               (ax - 10, ay + 30)], DIM, "grid")
    tx, ty = ax - cols * bw / 2, ay + 74
    tw, th = _v0_tile(s, mx, tx, ty, bw, 18, row_labels=rows)
    s.text(tx + tw + 24, ty + 10, T_V0, 14, anchor="start", bold=True)
    s.text(tx + tw + 24, ty + 30, T_V0_TILE, 13, anchor="start")
    s.save(os.path.join(outdir, "ime-mx-v0-format.svg"))


def fig_mx_v0_lanes(outdir):
    """ime-mx-v0-lanes: lane-wise distribution of the paired scales."""
    mx = MX_LANES
    s = Svg()
    u = 20                          # one row of A, one column of B^T
    ku = 10                         # one element along K
    per = mx.mlen // mx.lanes
    bw, bh = 20, 14                 # one v0 byte in the tile view
    # The scale_A columns sit directly below the v0 columns that hold
    # them (byte 2s of each pair), so their links are straight lines.
    sa_w, gap = 22, 2 * bw - 22
    xs = 80                         # first scale_A column
    xA = xs + mx.s_blocks * (sa_w + gap) + 56
    KA = mx.keff * ku
    yA = 640
    xC = xA + KA + 24
    yB = yA - 24 - KA
    MW = mx.mlen * u

    # A, B^T and C.
    s.rect(xA, yA, KA, MW, A_FILL, "#000", 2.2)
    s.rect(xC, yB, MW, KA, B_FILL, "#000", 2.2)
    s.rect(xC, yA, MW, MW, C_FILL, "#000", 2.2)
    for c in range(1, mx.emul_c):
        x = xC + c * mx.klen * u
        s.line(x, yA, x, yA + MW, "#000", 2)
    for blk in range(1, mx.s_blocks):
        k = blk * mx.block_size * ku
        s.line(xA + k, yA, xA + k, yA + MW, "#000", 1, dash="4 3")
        s.line(xC, yB + k, xC + MW, yB + k, "#000", 1, dash="4 3")
    for blk in range(mx.s_blocks):
        k0 = blk * mx.block_size * ku
        k1 = min((blk + 1) * mx.block_size, mx.keff) * ku
        hdim(s, xA + k0 + 2, xA + k1 - 2, yA - 14,
             f"{eq(T_BLOCK_SIZE, mx.block_size)}", 11)

    # scale_A columns (one per block) and scale_B strips (one per block).
    for blk in range(mx.s_blocks):
        x = xs + blk * (sa_w + gap)
        for m in range(mx.mlen):
            s.rect(x, yA + m * u, sa_w, u, SCALE_A_FILL, "#000", 0.6)
    for m in range(mx.mlen):
        y = yA + (m + 0.5) * u
        x = xs + mx.s_blocks * (sa_w + gap) - gap + 6
        s.arrow(x, y, x + 22, y, DIM, 1.3, head=6)
        s.text(xA - 6, y, str(m), 9, anchor="end")
    sb_h, sb_gap = u, 8
    yS = yB - 42 - mx.s_blocks * sb_h - (mx.s_blocks - 1) * sb_gap
    for blk in range(mx.s_blocks):
        y = yS + blk * (sb_h + sb_gap)
        for m in range(mx.mlen):
            s.rect(xC + m * u, y, u, sb_h, SCALE_B_FILL, "#000", 0.6)
    for m in range(mx.mlen):
        x = xC + (m + 0.5) * u
        y = yS + mx.s_blocks * sb_h + (mx.s_blocks - 1) * sb_gap
        s.arrow(x, y + 4, x, y + 22, DIM, 1.3, head=6)
        s.text(x, yB - 8, str(m), 9)

    # Lanes.
    for k in range(1, mx.lanes):
        y = yA + k * per * u
        s.line(xs - 10, y, xA + KA + 10, y, LANE_LINE, 2.2, "text")
        x = xC + k * per * u
        s.line(x, yS - 18, x, yB + KA + 6, LANE_LINE, 2.2, "text")
    for k in range(mx.lanes):
        s.text(xs - 14, yA + (k + 0.5) * per * u, f"{T_LANE} {k}", 11,
               rotate=True)
        s.text(xC + (k + 0.5) * per * u, yS - 10, f"{T_LANE} {k}", 11)

    # v0 and its links to the scale vectors. The tile starts below the
    # last scale_B strip, so each scale_B link rises vertically from its
    # v0 column and turns right into its strip.
    vx = xs + sa_w / 2 - bw / 2
    vy = yS + mx.s_blocks * (sb_h + sb_gap) + 30
    tw, th = _v0_tile(s, mx, vx, vy, bw, bh, lane_labels=True)
    s.text(vx + tw + 10, vy + 8, T_V0, 14, anchor="start", bold=True)
    for blk in range(mx.s_blocks):
        b_col = vx + (2 * blk + 1.5) * bw
        y_strip = yS + blk * (sb_h + sb_gap) + sb_h / 2
        s.line(b_col, vy - 2, b_col, y_strip, DIM, 1.4, layer="order")
        s.arrow(b_col, y_strip, xC - 6, y_strip, DIM, 1.4, head=8)
        a_col = vx + (2 * blk + 0.5) * bw
        assert abs(a_col - (xs + blk * (sa_w + gap) + sa_w / 2)) < 1e-9
        s.arrow(a_col, vy + th + 2, a_col, yA - 6, DIM, 1.4, head=8)

    # Names.
    yb = yA + MW + 14
    s.text(xs, yb, T_SCALE_A, 13, anchor="start", bold=True)
    s.text(xs, yb + 17, bits(SW), 11, anchor="start", fill="#7A4A00")
    s.text(xA, yb, T_A, 13, anchor="start", bold=True)
    s.text(xA, yb + 17, bits(mx.eew), 11, anchor="start", fill="#7A4A00")
    s.text(xC, yb, T_C, 13, anchor="start", bold=True)
    s.text(xC, yb + 17, bits(mx.sew), 11, anchor="start", fill="#7A4A00")
    s.text(xC, yS - 30, T_SCALE_B, 13, anchor="start", bold=True)
    s.text(xC + MW + 8, yB + 10, T_B, 13, anchor="start", bold=True,
           sup=T_TRANSPOSE)
    s.text(xC + MW + 8, yB + 30, bits(mx.eew), 11, anchor="start",
           fill="#7A4A00")
    _config_text(s, vx + tw + 60, vy + th / 2 + 40, mx)
    s.save(os.path.join(outdir, "ime-mx-v0-lanes.svg"))


FIGURES = [fig_single_vec_reg_geometry, fig_vec_reg_geometry_l32,
           fig_emulc_examples, fig_emulc_examples_l32,
           fig_portable_microkernel, fig_geometry, fig_tile_lmul, fig_tile_widening,
           fig_load_store_geometry, fig_load_store_vl, fig_vmtls_lmul,
           fig_vmttl_lmul, fig_block_scaling, fig_mx_v0_format,
           fig_mx_v0_lanes]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outdir", default=os.path.dirname(
        os.path.abspath(__file__)))
    args = ap.parse_args()
    for fig in FIGURES:
        fig(args.outdir)


if __name__ == "__main__":
    main()
