# SPDX-License-Identifier: CC-BY-SA-4.0
"""Microscaling scales in v0 for LMUL=2, W=4, SEW=16, split into lanes.

Top left: v0 in matrix tile representation (8 columns, 16 rows), its first
four columns holding alternating A scales (pink) and B scales (yellow); red
lines separate lanes 0..3. The B-scale columns feed the two scale_B vectors
(top right, one scale per column of B^T, indices 1..16); the A-scale columns
feed the two scale_A vectors (bottom left, one scale per row of A). A is a
4-bit tile made of two blocks of bs=16 elements, C the 16-bit accumulator.
"""
from imefig import (Figure, WHITE, A_PEACH, A_SCALE_PINK, B_SCALE_YELLOW, LANE_RED,
                    MX_B_BLUE, MX_C_GREEN)

N = 16          # rows of A / columns of B^T
LANES = 4
SMALL = 12.6    # index numbers
LANE = 15       # "lane k" labels
LABEL = 17.5    # bold names
NOTE = 15       # bit widths, bs labels
PARAM = 22.5    # W, SEW, LMUL
DASH = "2.5 1.5"            # dashed block boundaries in B^T and A
HEAD = (8, 7)               # v0 -> scale vector arrows
SMALL_HEAD = (7, 7)         # index and bs arrows

# v0 tile (top left)
V0_X, V0_Y, V0_CW = 71, 139, 23
V0_COLS = 8
V0_RH = (468 - V0_Y) / N
V0_SCALES = [A_SCALE_PINK, B_SCALE_YELLOW, A_SCALE_PINK, B_SCALE_YELLOW]
V0_LANE_X0, V0_LANE_X1 = 60, 267    # extent of the red lane lines
V0_LANE_LABEL_X = 58                # baseline of the rotated lane labels
# right-hand column: scale_B strips, B^T and C share x and column width
R_X, R_CW = 577, 23
R_W = N * R_CW
LANE_W = R_W / LANES
SB_Y = [55, 97]             # the two scale_B strips
SB_H = 21
SB_LANE_LABEL_Y = 48        # baseline of the lane labels above scale_B
IDX_B_Y0, IDX_B_Y1 = 125, 152       # scale_B index arrows, y extent
IDX_B_NUM_Y = 175                   # baseline of the column numbers
BT_Y, BT_Y_END = 181, 510
BT_MID_Y = 347.5            # boundary between the two halves of B^T
R_LANE_Y0, R_LANE_Y1 = 35, 519      # extent of the red lane lines
# bottom: scale_A strips, A and C share rows
BOT_Y, BOT_Y_END = 532, 869
BOT_RH = (BOT_Y_END - BOT_Y) / N
SA_X = [48, 94]             # the two scale_A strips
SA_W = 23
IDX_A_X0, IDX_A_X1 = 122, 146       # scale_A index arrows, x extent
IDX_A_NUM_X = 175.5                 # centre of the row numbers
A_X, A_X_END = 186, 554
BS_Y, BS_LABEL_Y = 510, 503         # bs dimension arrows and their labels
BOT_LANE_X0, BOT_LANE_X1 = 34, 567  # extent of the red lane lines
BOT_LANE_LABEL_X = 28               # baseline of the rotated lane labels
NAME_Y, BITS_Y = 889, 910           # bottom labels: name and element width

fig = Figure(1002, 933, dpi=96)  # nominal 96 dpi (the PNG has 3779 px/m = 95.9866 dpi)


def lane_label(x, y, k, rotate=0):
    """Label "lane k" centred at (x, y); rotate=-90 reads bottom-to-top."""
    fig.text(x, y, f"lane {k}", size=LANE, anchor="middle", rotate=rotate)


def lanes(y0, rh, x0, x1, label_x, sw):
    """Red lines from x0 to x1 between the lanes of N rows of height rh
    starting at y0, with rotated lane labels at baseline x label_x."""
    lane_h = N // LANES * rh
    for k in range(LANES):
        if k:
            y = y0 + k * lane_h
            fig.line(x0, y, x1, y, stroke=LANE_RED, sw=sw)
        lane_label(label_x, y0 + (k + 0.5) * lane_h, k, rotate=-90)


# --- v0 tile -----------------------------------------------------------------
fig.grid(V0_X, V0_Y, V0_COLS, N, V0_CW, V0_RH, outline=3,
         fill=lambda r, c: V0_SCALES[c] if c < len(V0_SCALES) else WHITE)
lanes(V0_Y, V0_RH, V0_LANE_X0, V0_LANE_X1, V0_LANE_LABEL_X, sw=2)
fig.text(267, 155, "v0", size=LABEL, weight="bold")

# B-scale columns (1, 3) -> scale_B strips; A-scale columns (0, 2) -> scale_A
fig.arrow(110, V0_Y, 570, SB_Y[0] + 10, sw=1.5, head=HEAD)
fig.arrow(155, V0_Y - 1, 571, SB_Y[1] + 9.5, sw=1.5, head=HEAD)
fig.arrow(78, 474, 61, 527, sw=1.5, head=HEAD)
fig.arrow(128, 473, 108, 525, sw=1.5, head=HEAD)

# --- scale_B strips, indices and B^T ---------------------------------------------
fig.text(582, 28, "scale_B", size=LABEL, weight="bold")
for k in range(LANES):
    lane_label(R_X + (k + 0.5) * LANE_W, SB_LANE_LABEL_Y, k)
for y in SB_Y:
    fig.grid(R_X, y, N, 1, R_CW, SB_H, fill=B_SCALE_YELLOW, outline=2)
for c in range(N):
    x = R_X + (c + 0.5) * R_CW
    fig.arrow(x, IDX_B_Y0, x, IDX_B_Y1, sw=2, head=SMALL_HEAD)
    fig.text(x, IDX_B_NUM_Y, str(c + 1), size=SMALL, anchor="middle")
fig.rect(R_X, BT_Y, R_W, BT_Y_END - BT_Y, fill=MX_B_BLUE, stroke=None)
fig.line(R_X, BT_MID_Y, R_X + R_W, BT_MID_Y, dash=DASH)   # two halves of B^T
fig.rect(R_X, BT_Y, R_W, BT_Y_END - BT_Y, sw=3)
fig.text(960, 199, "B^{T}", size=20, weight="bold")
for k in range(1, LANES):           # red lane boundaries through scale_B and B^T
    x = R_X + k * LANE_W
    fig.line(x, R_LANE_Y0, x, R_LANE_Y1, stroke=LANE_RED, sw=3)

# --- parameters -------------------------------------------------------------------
for i, s in enumerate(["W=4", "SEW=16", "LMUL=2"]):
    fig.text(414, 363 + 31 * i, s, size=PARAM)

# --- scale_A strips, A and C ---------------------------------------------------------
for x in SA_X:
    fig.grid(x, BOT_Y, 1, N, SA_W, BOT_RH, fill=A_SCALE_PINK, outline=2)
for r in range(N):
    y = BOT_Y + (r + 0.5) * BOT_RH
    fig.arrow(IDX_A_X0, y + 1, IDX_A_X1, y + 1, sw=2, head=SMALL_HEAD)
    fig.text(IDX_A_NUM_X, y, str(r + 1), size=SMALL, anchor="middle", valign="middle")

A_MID = (A_X + A_X_END) / 2
fig.rect(A_X, BOT_Y, A_X_END - A_X, BOT_Y_END - BOT_Y, fill=A_PEACH, sw=3)
fig.line(A_MID, BOT_Y, A_MID, BOT_Y_END, dash=DASH)  # two scale blocks
for x1, x2 in [(A_X + 1, A_MID - 1), (A_MID + 1, A_X_END - 1)]:
    fig.dim_h(x1, x2, BS_Y, "bs=16 elements", sw=1.5, head=SMALL_HEAD, size=NOTE,
              label_x=(x1 + x2) / 2 + 2, label_y=BS_LABEL_Y)

fig.grid(R_X, BOT_Y, LANES, 1, LANE_W, BOT_Y_END - BOT_Y, fill=MX_C_GREEN, sw=3)

lanes(BOT_Y, BOT_RH, BOT_LANE_X0, BOT_LANE_X1, BOT_LANE_LABEL_X, sw=3)

# (name x, name, bit-width x, bit width)
for x, name, xb, bits in [(53, "scale_A", 75, "8bit"), (190, "A", 189, "4bit"),
                          (582, "C", 581, "16bit")]:
    fig.text(x, NAME_Y, name, size=LABEL, weight="bold")
    fig.text(xb, BITS_Y, bits, size=NOTE)

fig.save()
