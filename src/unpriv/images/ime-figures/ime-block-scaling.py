# SPDX-License-Identifier: CC-BY-4.0
"""Block scaling of a matrix multiply-accumulate, W=4, SEW=16, LMUL=1.

A (4-bit, 16 rows) times B (16 columns) accumulates into C (16-bit). Each row
of A has one 8-bit scale in the scale_A strip, each column of B one scale in
the scale_B strip (small arrows with indices 1..16). The magenta arrow (row 3
of A) and the yellow arrow (column 4 of B) meet at the C element that uses
both scales. Heavier lines in C separate its EMUL_C vector registers of
TFOLD=4 columns each.

The configuration is VLEN = 1024, SEW = 16, TFOLD = 4, W = 4, LMUL = 1 and
block size 16; the tile sizes (MLEN, K_eff), the register columns of C, the
number of scale blocks (one) and the element widths are computed from it
with the microscaling rules (spec_rules.Mx).
"""
from imefig import (Figure, A_PEACH, A_SCALE_PINK, B_SCALE_YELLOW, MAGENTA, MX_B_BLUE,
                    MX_C_GREEN)
from spec_rules import SW, Mx

MX = Mx(vlen=1024, sew=16, tfold=4, w=4, lmul=1, block_size=16)
N = MX.mlen             # 16: rows of A and C, columns of B and C, scale indices
K = MX.keff             # 16: columns of A, rows of B
assert MX.s_blocks == 1  # one scale per row of A and per column of B
CW = 22                 # cell width of A, B, C and scale_B
X_A = 135               # left edge of A
X_B = 509               # left edge of B and C
Y_C, Y_C_END = 457, 778  # top/bottom of A and C
RH = (Y_C_END - Y_C) / N  # row height of A, C and scale_A
Y_B, Y_B_END = 125, 436  # top/bottom of B
Y_B_ROW1 = 150          # B's first row is taller than the others
SCALE_A_X, SCALE_A_W = 25, 44
SCALE_B_Y, SCALE_B_H = 28, 39
OUTLINE = 3             # outer border of A, B, C
SMALL = 12.6            # index numbers
LABEL = 17              # A, B, C, scale_A, scale_B
NOTE = 14               # 4bit, 8bit, 16bit
PARAM = 22              # W=4, SEW=16, LMUL=1

# Index arrows from the scale strips to A's rows and B's columns
IDX_HEAD = (7, 6)
IDX_A_X0, IDX_A_X1 = 74, 95    # scale_A -> A, x extent
IDX_A_NUM_X = 125.5            # centre of the row numbers
IDX_B_Y0, IDX_B_Y1 = 74, 98    # scale_B -> B, y extent
IDX_B_NUM_Y = 119              # baseline of the column numbers
# Bottom labels: tile name and element width
NAME_Y, BITS_Y = 796.5, 816.5
# Parameter list W, SEW, LMUL
PARAM_X, PARAM_Y, PARAM_DY = 252, 295.5, 29

fig = Figure(903, 842, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def col_x(c):
    """Centre x of column c (0-based) of B / C / scale_B."""
    return X_B + (c + 0.5) * CW


def row_y(r):
    """Centre y of row r (0-based) of A / C / scale_A."""
    return Y_C + (r + 0.5) * RH


# --- A and C (heavier lines between the TFOLD-wide registers of C) ----------
fig.grid(X_A, Y_C, K, N, CW, RH, fill=A_PEACH, outline=OUTLINE)
fig.grid(X_B, Y_C, N, N, CW, RH, fill=MX_C_GREEN, outline=OUTLINE, col_groups=MX.tfold)

# --- B (first row taller than the rest) -------------------------------------
B_W = N * CW
fig.rect(X_B, Y_B, B_W, Y_B_END - Y_B, fill=MX_B_BLUE, stroke=None)
rh_b = (Y_B_END - Y_B_ROW1) / (K - 1)
for r in range(K - 1):
    y = Y_B_ROW1 + r * rh_b
    fig.line(X_B, y, X_B + B_W, y)
for c in range(1, N):
    fig.line(X_B + c * CW, Y_B, X_B + c * CW, Y_B_END)
fig.rect(X_B, Y_B, B_W, Y_B_END - Y_B, sw=OUTLINE)

# --- scale strips ----------------------------------------------------------
fig.grid(SCALE_A_X, Y_C, 1, N, SCALE_A_W, RH, fill=A_SCALE_PINK, outline=2)
fig.grid(X_B, SCALE_B_Y, N, 1, CW, SCALE_B_H, fill=B_SCALE_YELLOW, outline=2)

# Small index arrows: scale_A -> rows of A, scale_B -> columns of B.
for i in range(N):
    y = row_y(i) + 1.5
    fig.arrow(IDX_A_X0, y, IDX_A_X1, y, sw=2, head=IDX_HEAD)
    fig.text(IDX_A_NUM_X, row_y(i) + 0.5, str(i + 1), size=SMALL, anchor="middle",
             valign="middle")
    x = col_x(i)
    fig.arrow(x, IDX_B_Y0, x, IDX_B_Y1, sw=2, head=IDX_HEAD)
    fig.text(x, IDX_B_NUM_Y, str(i + 1), size=SMALL, anchor="middle")

# --- highlight arrows: row 3 of A and column 4 of B meet in C ---------------
ROW, COL = 2, 3
fig.arrow(X_A - 1, row_y(ROW) + 0.5, col_x(COL) - 5, row_y(ROW) + 0.5,
          color=MAGENTA, sw=5.5, head=(17, 17))
fig.arrow(col_x(COL), Y_B + 1, col_x(COL), row_y(ROW) - 5,
          color=B_SCALE_YELLOW, sw=5, head=(15, 16))

# --- labels ----------------------------------------------------------------
fig.text(514, 23, "scale_B", size=LABEL, weight="bold")
fig.text(866, 144, "B", size=LABEL, weight="bold")
for x, name, bits in [(30, "scale_A", SW), (139.5, "A", MX.eew), (513.5, "C", MX.sew)]:
    fig.text(x, NAME_Y, name, size=LABEL, weight="bold")
    fig.text(x - 1, BITS_Y, f"{bits}bit", size=NOTE)
for i, s in enumerate([f"W={MX.w}", f"SEW={MX.sew}", f"LMUL={MX.lmul}"]):
    fig.text(PARAM_X, PARAM_Y + PARAM_DY * i, s, size=PARAM)

fig.save()
