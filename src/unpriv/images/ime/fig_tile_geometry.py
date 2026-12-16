# SPDX-License-Identifier: CC-BY-4.0
"""Tile-geometry figures of the Integrated Matrix Extension.

The permissible KLEN values, MLEN, EMUL_C and the microkernel tilings
are computed from EMUL_C = (VLEN/SEW) / KLEN^2 in {1, 2, 4, 8, 16} and
from the 16 accumulator registers of the portable microkernels.
"""

import os

from figlib import A_FILL, B_FILL, C_FILL, Grid, Svg
from terms import T_A, T_B, T_C, T_EMUL_C, T_KLEN, T_MLEN, T_TRANSPOSE, eq, tag
from spec_rules import permissible_klens

C_REGS = 16             # accumulator registers of the portable microkernels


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
        s.text(G.x + G.w / 2, bottom + 22, tag(n), 17)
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
        caption = (f"{tag(n)} {eq(T_KLEN, k)}, {eq(T_MLEN, m)}, "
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


def isqrt(n):
    r = int(round(n ** 0.5))
    assert r * r == n, f"{n} is not a perfect square"
    return r


def microkernel_variants(l_sq):
    """(EMUL_C, L, KLEN) of the five portable microkernels.

    Square L for EMUL_C in {16, 4, 1}; L' = 2 x L for EMUL_C in {8, 2},
    with KLEN as given in the figure caption.
    """
    l_ns = 2 * l_sq
    v = [(16, l_sq, isqrt(l_sq) // 4),
         (8, l_ns, isqrt(l_ns // 2) // 2),
         (4, l_sq, isqrt(l_sq) // 2),
         (2, l_ns, isqrt(l_ns // 2)),
         (1, l_sq, isqrt(l_sq))]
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
        s.text((x + right) / 2, cap_y, f"{tag(n)} {eq(T_EMUL_C, emul_c)}",
               15)
        x = right + 70
    s.save(os.path.join(outdir, "ime-portable-microkernel.svg"))


FIGURES = [fig_single_vec_reg_geometry,
           fig_vec_reg_geometry_l32,
           fig_emulc_examples,
           fig_emulc_examples_l32,
           fig_portable_microkernel]
