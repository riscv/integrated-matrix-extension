# SPDX-License-Identifier: CC-BY-4.0
"""Rules of the specification that the IME figures are computed from."""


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


EMUL_C_SET = (1, 2, 4, 8, 16)


def permissible_klens(l):
    """Permissible KLEN for L = VLEN/SEW: EMUL_C = L / KLEN^2 in the set."""
    return [k for k in (1, 2, 4, 8, 16, 32, 64)
            if l % (k * k) == 0 and l // (k * k) in EMUL_C_SET]


SW, PW = 8, 16          # E8M0 scale width and paired-scale element width


class Mx:
    """A microscaling configuration and its derived quantities."""

    def __init__(self, vlen, sew, klen, w, lmul, block_size, lanes=4):
        self.vlen, self.sew, self.klen = vlen, sew, klen
        self.w, self.lmul = w, lmul
        self.block_size, self.lanes = block_size, lanes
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

    def lane_of(self, m):
        return m // (self.mlen // self.lanes)

    def v0_byte(self, b):
        """Content of byte b of a v0 row: ('A' | 'B', s) or None."""
        s, hi = divmod(b, 2)
        if s >= self.s_blocks:
            return None
        return ("B" if hi else "A", s)
