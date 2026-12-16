# SPDX-License-Identifier: CC-BY-4.0
"""Microscaling figures of the Integrated Matrix Extension.

The tile shapes, the row stride R, the number of scale blocks and the
v0 layout are computed from the microscaling rules (MLEN = VLEN /
(SEW x KLEN), K_eff = KLEN x W x LMUL, R = KLEN x SEW / pw, S_blocks =
ceil(K_eff / block_size), scale pair p = m x R + s), and each example
configuration is checked against the legality rules.
"""

import os

from figlib import (
    A_FILL, B_FILL, COL_PICK, C_FILL, DIM, Grid, LANE_LINE, ROW_PICK,
    SCALE_A_FILL, SCALE_B_FILL, Svg, brace, hdim,
)
from terms import (
    T_A, T_B, T_BLOCK, T_BLOCK_SIZE, T_C, T_LANE, T_LMUL, T_PAIR, T_ROW,
    T_ROW_STRIDE, T_SCALE_A, T_SCALE_B, T_SCALE_SPACE, T_SEW, T_TRANSPOSE,
    T_V0, T_V0_TILE, T_W, bits, eq,
)
from spec_rules import Mx, PW, SW

# Example configurations: VLEN = 1024, SEW = 16, KLEN = 4, W = 4.
MX_SCALING = Mx(1024, 16, 4, 4, 1, 16)
MX_LANES = Mx(1024, 16, 4, 4, 2, 16, lanes=4)


def _v0_fill(kind):
    return {"A": SCALE_A_FILL, "B": SCALE_B_FILL}[kind]


def _config_text(s, x, y, mx):
    config = [eq(T_W, mx.w), eq(T_SEW, mx.sew), eq(T_LMUL, mx.lmul)]
    for n, line in enumerate(config):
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


FIGURES = [fig_block_scaling,
           fig_mx_v0_format,
           fig_mx_v0_lanes]
