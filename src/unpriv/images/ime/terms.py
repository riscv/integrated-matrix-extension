# SPDX-License-Identifier: CC-BY-4.0
"""Terms shown in the IME figures.

Rename a term here to rename it in every figure.
"""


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


def bits(n):
    return f"{n}{T_BITS}"


def tag(n):
    return f"({'abcdefgh'[n]})"
