# SPDX-License-Identifier: CC-BY-4.0
"""Rules of the specification that the IME figures are computed from.

The element numbers, element orders and tile shapes drawn by the ime-*.py
scripts are computed with these functions rather than written down by hand,
so that the figures follow the rules of the Integrated Matrix Extension
chapter (src/unpriv/integrated-matrix.adoc):

* tile_reg_idx(), mat_A_idx(), mat_B_idx() and mat_C_idx() transcribe the
  Sail functions of the same names (placement of tile elements in a vector
  register group);
* vmtl_offset() and vmttl_offset() are the memory offsets of the tile
  load/store instructions vmtl.v/vmts.v and vmttl.v/vmtts.v;
* mlen(), emul_c(), EMUL_C_SET and permissible_tfolds() are the tile
  geometry rules for TFOLD;
* Mx is a microscaling configuration with its derived quantities and the
  layout of the paired E8M0 scales in v0.

Names follow the specification: L = VLEN/SEW, TFOLD (Sail ``tfold``),
MLEN, EMUL_C, LMUL, W, K_eff, LD, linesize, epr (elements per register).

Python standard library only; pure functions, no drawing code. Running
this file (``python3 spec_rules.py``) checks a few properties of the rules.

Adapted from spec_rules.py by Philipp Tomsich (branch
ptomsich/ime-svg-figures).
"""

# ---------------------------------------------------------------------------
# Tile geometry
# ---------------------------------------------------------------------------

# Permitted multiplicities of the register group holding the C tile.
EMUL_C_SET = (1, 2, 4, 8, 16)


def mlen(l, tfold):
    """MLEN = VLEN / (SEW × TFOLD) = L / TFOLD: rows of the A and C tiles
    (and columns of B^T and C), for L = VLEN/SEW."""
    assert l % tfold == 0
    return l // tfold


def emul_c(l, tfold):
    """EMUL_C = VLEN / (SEW × TFOLD²) = MLEN / TFOLD: registers in the C
    group (each holds TFOLD columns of the MLEN × MLEN C tile)."""
    assert mlen(l, tfold) % tfold == 0
    return mlen(l, tfold) // tfold


def permissible_tfolds(l):
    """Architecturally permissible TFOLD values for L = VLEN/SEW, ascending.

    TFOLD is a power of two >= 1 with MLEN >= TFOLD (TFOLD² <= L), and
    EMUL_C = L / TFOLD² must be in EMUL_C_SET.
    """
    out = []
    t = 1
    while t * t <= l:
        if l % (t * t) == 0 and emul_c(l, t) in EMUL_C_SET:
            out.append(t)
        t *= 2
    return out


# ---------------------------------------------------------------------------
# Placement of tile elements in a register group (Sail)
# ---------------------------------------------------------------------------

def tile_reg_idx(i, group_regs, row_elems_per_reg, elems_per_reg):
    """Sail ``tile_reg_idx``: tile element index i -> flat register-group
    element index (register = result // elems_per_reg, element in the
    register = result % elems_per_reg).

    A line-by-line transcription of the Sail function tile_reg_idx in
    integrated-matrix.adoc (Sail division of non-negative ints = //). It is
    used by mat_A_idx/mat_B_idx/mat_C_idx and by vmtl.v, vmts.v, vmttl.v
    and vmtts.v as ``tile_reg_idx(i, LMUL, tfold, elems_per_reg)``.
    """
    linesize = row_elems_per_reg * group_regs
    line = i // linesize
    elem_in_line = i % linesize
    regoff = elem_in_line // row_elems_per_reg
    elementoff = line * row_elems_per_reg + elem_in_line % row_elems_per_reg
    return regoff * elems_per_reg + elementoff


def mat_A_idx(i, k, K_eff, LMUL, tfold, W, epr):
    """Sail ``mat_A_idx``: flat index of A[i, k] in vs1 (row-major; each
    register holds tfold × W consecutive logical K elements of each row)."""
    return tile_reg_idx(i * K_eff + k, LMUL, tfold * W, epr)


def mat_B_idx(k, j, K_eff, LMUL, tfold, W, epr):
    """Sail ``mat_B_idx``: flat index of B_tile^T[k, j] in vs2 (B^T is
    K_eff × NLEN, stored column-major, i.e. B_tile[j, k] row-major)."""
    return tile_reg_idx(j * K_eff + k, LMUL, tfold * W, epr)


def mat_C_idx(i, j, NLEN_MAX, EMUL_C, tfold, epr):
    """Sail ``mat_C_idx``: flat index of C[i, j] in vd (fixed physical
    row-major tile with row stride NLEN_MAX = MLEN, EMUL_C registers)."""
    return tile_reg_idx(i * NLEN_MAX + j, EMUL_C, tfold, epr)


# ---------------------------------------------------------------------------
# Memory offsets of the tile loads and stores
# ---------------------------------------------------------------------------

def vmtl_offset(i, linesize, LD):
    """vmtl.v / vmts.v: memory offset, in SEW-bit elements from rs1, of
    tile element i, with linesize = TFOLD × LMUL and leading dimension LD.

    ``VD[i] = M[rs1 + (SEW ÷ 8) × ((i / linesize) × LD + (i % linesize))]``
    (sections vmtl.v and vmts.v; Sail ``mem_off`` of vmtl.v/vmts.v).
    """
    return (i // linesize) * LD + (i % linesize)


def vmttl_offset(i, linesize, LD):
    """vmttl.v / vmtts.v: memory offset, in SEW-bit elements from rs1, of
    tile element i, with linesize = TFOLD × LMUL and leading dimension LD.

    ``VD[i] = M[rs1 + (SEW ÷ 8) × ((i % linesize) × LD + (i / linesize))]``
    (sections vmttl.v and vmtts.v; Sail ``mem_off`` of vmttl.v/vmtts.v).
    """
    return (i % linesize) * LD + (i // linesize)


# ---------------------------------------------------------------------------
# Microscaling
# ---------------------------------------------------------------------------

SW, PW = 8, 16  # E8M0 scale width sw and paired-scale element width pw


class Mx:
    """A microscaling configuration and its derived quantities.

    ``sew`` is the accumulator element width (EEW_C); the A/B input elements
    are ``sew // w`` bits wide. Derived: mlen, keff (K_eff), emul_c, eew
    (input width), r (row stride R of v0 in pw-bit elements) and s_blocks
    (S_blocks, active scale pairs per row stride). The constructor asserts
    the legality and capacity rules of the specification.
    """

    def __init__(self, vlen, sew, tfold, w, lmul, block_size):
        self.vlen, self.sew, self.tfold = vlen, sew, tfold
        self.w, self.lmul, self.block_size = w, lmul, block_size
        self.mlen = mlen(vlen // sew, tfold)        # = NLEN_MAX
        self.emul_c = emul_c(vlen // sew, tfold)
        self.keff = tfold * w * lmul                 # K_eff = TFOLD × W × LMUL
        self.eew = sew // w
        self.r = tfold * sew // PW                   # R = TFOLD × SEW ÷ pw
        self.s_blocks = -(-self.keff // block_size)  # ⌈K_eff / block_size⌉
        assert self.emul_c in EMUL_C_SET, "TFOLD not permissible"
        assert block_size in (16, 32)
        # Encodings with W × LMUL > 2 × SEW are reserved; bs=16 requires
        # W × LMUL <= SEW.
        limit = self.sew if block_size == 16 else 2 * self.sew
        assert w * lmul <= limit, "W × LMUL reserved for this block size"
        assert self.r >= self.s_blocks, "R < S_blocks"
        assert self.mlen * self.r * PW == vlen, "v0 layout is not one register"

    def v0_byte(self, b):
        """Content of byte b (0 <= b < 2R) of a v0 row stride.

        Pair s = b // 2 (index m × R + s) holds scale_A in its lower sw bits
        and scale_B in its upper sw bits (Sail ``read_block_scales``).
        Returns ("A" | "B", s), or None for padding (s >= S_blocks).
        """
        s, upper = divmod(b, 2)
        if s >= self.s_blocks:
            return None
        return ("B" if upper else "A", s)


# ---------------------------------------------------------------------------
# Self-check
# ---------------------------------------------------------------------------

def _self_check():
    # Permissible TFOLD values (chapter: L = 1, 2, 4, 8 -> {1}, {1}, {1, 2},
    # {1, 2}; L = 16 -> 1, 2, 4; L = 32 -> 2, 4).
    assert permissible_tfolds(1) == [1]
    assert permissible_tfolds(2) == [1]
    assert permissible_tfolds(4) == [1, 2]
    assert permissible_tfolds(8) == [1, 2]
    assert permissible_tfolds(16) == [1, 2, 4]
    assert permissible_tfolds(32) == [2, 4]
    assert [emul_c(16, t) for t in permissible_tfolds(16)] == [16, 4, 1]
    assert [emul_c(32, t) for t in permissible_tfolds(32)] == [8, 2]

    for l in (16, 32, 64, 128):
        for tfold in permissible_tfolds(l):
            m, e = mlen(l, tfold), emul_c(l, tfold)
            # tile_reg_idx is a bijection onto the register group.
            for lmul in (1, 2, 4, 8):
                flat = [tile_reg_idx(i, lmul, tfold, l) for i in range(lmul * l)]
                assert sorted(flat) == list(range(lmul * l))
            # A and B^T fill their groups (W = 1, 2, 4; epr = L × W).
            for w in (1, 2, 4):
                for lmul in (1, 2):
                    keff, epr = tfold * w * lmul, l * w
                    a = {mat_A_idx(i, k, keff, lmul, tfold, w, epr)
                         for i in range(m) for k in range(keff)}
                    b = {mat_B_idx(k, j, keff, lmul, tfold, w, epr)
                         for k in range(keff) for j in range(m)}
                    assert a == b == set(range(lmul * epr))
            # C: register mat_C_idx // epr holds the TFOLD-wide column
            # block j // TFOLD; within it, row i of the block is contiguous.
            for i in range(m):
                for j in range(m):
                    c = mat_C_idx(i, j, m, e, tfold, l)
                    assert divmod(c, l) == (j // tfold, i * tfold + j % tfold)

    # Memory offsets: vmtl.v keeps lines contiguous, vmttl.v transposes.
    assert [vmtl_offset(i, 4, 24) for i in (0, 3, 4, 31)] == [0, 3, 24, 171]
    assert [vmttl_offset(i, 4, 24) for i in (0, 3, 4, 31)] == [0, 72, 1, 79]

    # Microscaling: the E8M0 layout table of the chapter (block_size = 32,
    # VLEN = 256): (SEW, TFOLD, W, LMUL) -> (MLEN, S_blocks, R).
    table = {(8, 2, 1, 1): (16, 1, 1), (8, 2, 1, 8): (16, 1, 1),
             (8, 2, 2, 1): (16, 1, 1), (8, 2, 2, 8): (16, 1, 1),
             (16, 1, 1, 1): (16, 1, 1), (16, 1, 1, 2): (16, 1, 1),
             (16, 1, 2, 1): (16, 1, 1), (16, 1, 4, 1): (16, 1, 1),
             (16, 1, 4, 8): (16, 1, 1), (16, 2, 4, 1): (8, 1, 2),
             (16, 2, 4, 8): (8, 2, 2), (32, 1, 1, 1): (8, 1, 2),
             (32, 1, 2, 1): (8, 1, 2), (32, 2, 1, 1): (4, 1, 4),
             (64, 1, 1, 1): (4, 1, 4)}
    for (sew, tfold, w, lmul), want in table.items():
        mx = Mx(256, sew, tfold, w, lmul, 32)
        assert (mx.mlen, mx.s_blocks, mx.r) == want, (sew, tfold, w, lmul)
    mx = Mx(1024, 16, 4, 4, 2, 16)
    assert (mx.mlen, mx.keff, mx.r, mx.s_blocks) == (16, 32, 4, 2)
    assert [mx.v0_byte(b) for b in range(2 * mx.r)] == [
        ("A", 0), ("B", 0), ("A", 1), ("B", 1), None, None, None, None]


if __name__ == "__main__":
    _self_check()
    print("spec_rules: self-check passed")
