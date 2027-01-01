# SPDX-License-Identifier: CC-BY-4.0
"""Minimal SVG drawing helpers for the Integrated Matrix Extension figures.

Each ime-*.py script in this directory draws one figure with these helpers
and writes it as SVG (``python3 ime-NAME.py OUT.svg``); the build (see the
Makefile) runs the scripts and the chapter includes the generated files
from ../svg/.

Only the Python standard library is used, and the output is deterministic.
The SVG deliberately sticks to the subset that both web browsers and
prawn-svg (used by asciidoctor-pdf) render reliably:

* plain presentation attributes, no CSS classes or <style> elements;
* no <marker>; arrowheads are drawn as explicit polygons;
* no dominant-baseline; vertical text alignment is computed here;
* text arrows such as "->" are drawn as graphics, not as Unicode glyphs.

Coordinates are user units in a viewBox. Figures that replace a raster
image keep the raster's pixel coordinate system, and the nominal physical
size is derived from the raster's resolution (dpi), so that the SVG has
the same intrinsic size as the image it replaces.
"""

import math
import sys
from collections import namedtuple
from xml.sax.saxutils import escape

# In the PDF, "Noto Sans" is resolved through asciidoctor-pdf's default
# theme font catalog (riscv-pdf.yml extends that catalog with merge: true);
# browsers use a locally installed Noto Sans or fall back to
# Arial/Helvetica/sans-serif.
FONT = "Noto Sans, Arial, Helvetica, sans-serif"

# Cap height of Noto Sans relative to the font size. Used to centre text
# vertically without relying on dominant-baseline.
CAP_HEIGHT = 0.714

# Shared palette, sampled from the original raster figures. Colours used by
# a single script only are defined in that script.
BLACK = "#000000"
WHITE = "#ffffff"
ARROW_BLUE = "#156082"      # dimension arrows, braces and other annotations
TILE_LINE = "#042433"       # grid lines of the TFOLD / EMUL_C tile figures
A_PEACH = "#f6c6ad"         # A tiles and single-register tiles
B_BLUE = "#a6caec"          # B / B^T tiles of the TFOLD / EMUL_C figures
C_GREEN = "#b4e5a2"         # C tiles of the TFOLD / EMUL_C figures
MX_B_BLUE = "#94dcf8"       # B / B^T tiles of the microscaling figures
MX_C_GREEN = "#83e28e"      # C tiles of the microscaling figures
A_SCALE_PINK = "#f2c4f0"    # A scales (microscaling)
B_SCALE_YELLOW = "#ffff00"  # B scales (microscaling)
LANE_RED = "#ff0000"        # lane boundaries (microscaling)
PEACH_OUTLINE = "#ebc8b7"   # rounded outlines of element slots
TRAVERSE_BLUE = "#0070c0"   # element-order arrows (dark)
TRAVERSE_MID = "#4d9bd3"    # element-order arrows (medium)
TRAVERSE_LIGHT = "#89cdec"  # element-order arrows (light), tile loads/stores
MAGENTA = "#d86ecc"         # memory -> register mapping arrows; A-row highlight
REG_GREY = "#d9d9d9"        # register tile shading, tile loads/stores
REG_YELLOW = "#ffffcc"      # register tile shading, tile loads/stores

# Extra entities for escaping attribute values (always double-quoted).
_QUOTE = {'"': "&quot;"}


def _num(v):
    """Format a coordinate compactly and deterministically."""
    v = round(float(v), 2)
    if v == int(v):
        return str(int(v))
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _attrs(**kw):
    """Format keyword arguments as SVG attributes.

    ``None`` values are skipped, numbers go through :func:`_num`, trailing
    underscores are dropped and other underscores become hyphens
    (``stroke_width`` -> ``stroke-width``). Values are XML-escaped,
    including double quotes.
    """
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        name = k.rstrip("_").replace("_", "-")
        v = _num(v) if isinstance(v, (int, float)) else escape(str(v), _QUOTE)
        out.append(f'{name}="{v}"')
    return " ".join(out)


# Advance widths (1/1000 em) of Noto Sans regular and bold, as bundled with
# asciidoctor-pdf, for the characters " " .. "~" followed by "×" and "–".
# Used to lay out text with super-/subscripts: each segment is placed at an
# explicit x, because prawn-svg does not advance the pen across <tspan>s of
# a centred or right-aligned <text> correctly.
_ADV_CHARS = "".join(chr(c) for c in range(32, 127)) + "×–"
_ADV = {
    False: [260, 269, 408, 646, 572, 831, 732, 225, 300, 300, 551, 572, 268, 322, 268, 372,
            572, 572, 572, 572, 572, 572, 572, 572, 572, 572, 268, 268, 572, 572, 572, 434,
            899, 639, 650, 632, 730, 556, 519, 728, 741, 339, 273, 619, 524, 907, 760, 781,
            605, 781, 622, 549, 556, 731, 600, 930, 586, 566, 572, 329, 372, 329, 572, 444,
            580, 561, 615, 480, 615, 564, 344, 615, 618, 258, 258, 534, 258, 935, 618, 605,
            615, 615, 413, 479, 361, 618, 508, 786, 529, 510, 470, 380, 551, 380, 572, 572,
            500],
    True: [260, 286, 472, 646, 572, 901, 750, 266, 339, 339, 545, 572, 285, 322, 285, 413,
           572, 572, 572, 572, 572, 572, 572, 572, 572, 572, 285, 285, 572, 572, 572, 477,
           897, 690, 672, 637, 740, 560, 549, 724, 765, 389, 331, 664, 565, 943, 813, 796,
           628, 796, 660, 551, 579, 756, 650, 967, 667, 624, 579, 331, 413, 331, 572, 411,
           607, 604, 633, 514, 633, 591, 387, 633, 657, 305, 305, 620, 305, 982, 657, 619,
           633, 633, 454, 497, 434, 657, 569, 856, 578, 569, 488, 394, 551, 394, 572, 572,
           500],
}
_ADV_INDEX = {ch: i for i, ch in enumerate(_ADV_CHARS)}

# Super-/subscripts: relative size and baseline shift (in units of the
# base font size; negative is up).
SCRIPT_SIZE = 0.7
SUP_SHIFT = -0.38
SUB_SHIFT = 0.22


def text_width(s, size, bold=False):
    """Advance width of plain text ``s`` in Noto Sans at ``size``."""
    adv = _ADV[bool(bold)]
    return sum(adv[_ADV_INDEX.get(ch, _ADV_INDEX["n"])] for ch in s) * size / 1000


def _segments(s):
    """Split simple markup into (text, kind) segments, kind "", "^" or "_".

    ``X^{sup}`` raises ``sup`` and ``X_{sub}`` lowers ``sub``. Markup does
    not nest: the first ``}`` closes it. Other text is plain.
    """
    def is_markup(i):
        return s[i] in "^_" and s.startswith("{", i + 1)

    segs = []
    i = 0
    while i < len(s):
        if is_markup(i):
            j = s.find("}", i + 2)
            if j < 0:
                raise ValueError(f"unclosed markup in {s!r}")
            segs.append((s[i + 2:j], s[i]))
            i = j + 1
        else:
            j = i + 1
            while j < len(s) and not is_markup(j):
                j += 1
            segs.append((s[i:j], ""))
            i = j
    return segs


# -- element orders -------------------------------------------------------------
#
# Grid cells are (row, column) pairs. A figure computes the number of each
# cell, e.g. as {cell: number}; the helpers below turn such numbers into the
# element order and into the straight runs that Figure.zigzag draws.

def in_order(numbers):
    """The cells of ``numbers`` (a dict {cell: number}) in number order."""
    return sorted(numbers, key=numbers.get)


def cell_box(cells):
    """Bounding box (row0, col0, rows, cols) of a set of cells, which must
    fill it completely (a rectangular block)."""
    cells = set(cells)
    r0, c0 = min(r for r, _ in cells), min(c for _, c in cells)
    rows = max(r for r, _ in cells) - r0 + 1
    cols = max(c for _, c in cells) - c0 + 1
    if len(cells) != rows * cols:
        raise ValueError("cells do not form a rectangular block")
    return r0, c0, rows, cols


# ``count`` parallel runs, along rows (or down columns if ``vertical``):
# run n is row (column) ``line + n`` from column (row) ``start`` to ``end``.
Zigzag = namedtuple("Zigzag", "vertical line count start end")


def zigzags(order):
    """Split an element order (a sequence of cells) into zigzags.

    The order is cut into maximal straight runs of adjacent cells, left to
    right along a row or top to bottom down a column; consecutive runs on
    successive rows (columns) with the same extent form one :class:`Zigzag`,
    i.e. one Figure.zigzag call. Raises ValueError for an order that is not
    made of such runs (or has single-cell runs, whose direction is
    ambiguous).
    """
    runs = []                       # (vertical, line, start, end)
    i = 0
    while i < len(order):
        r, c = order[i]
        j = i + 1
        vertical = None
        if j < len(order):
            vertical = order[j] == (r + 1, c)
            if not vertical and order[j] != (r, c + 1):
                vertical = None
        if vertical is None:
            raise ValueError(f"no straight run at cell {order[i]}")
        step = (1, 0) if vertical else (0, 1)
        while j < len(order) and order[j] == (order[j - 1][0] + step[0],
                                              order[j - 1][1] + step[1]):
            j += 1
        (r1, c1) = order[j - 1]
        runs.append((vertical, c, r, r1) if vertical else (vertical, r, c, c1))
        i = j
    out = []
    for vertical, line, start, end in runs:
        z = out[-1] if out else None
        if (z and z.vertical == vertical and z.start == start and z.end == end
                and z.line + z.count == line):
            out[-1] = z._replace(count=z.count + 1)
        else:
            out.append(Zigzag(vertical, line, 1, start, end))
    return out


class Figure:
    """An SVG canvas.

    ``width``/``height`` are viewBox units. The nominal output size is
    ``width * 72 / dpi`` points (and likewise for the height).
    """

    def __init__(self, width, height, dpi=96.0):
        self.width = width
        self.height = height
        self.dpi = dpi
        self.items = []

    # -- basic shapes -----------------------------------------------------

    def rect(self, x, y, w, h, fill="none", stroke=BLACK, sw=1, rx=None):
        """Rectangle; ``stroke=None`` draws the fill only, ``rx`` rounds
        the corners."""
        self.items.append(
            f"<rect {_attrs(x=x, y=y, width=w, height=h, rx=rx, fill=fill, stroke=stroke or 'none', stroke_width=sw if stroke else None)}/>")

    def line(self, x1, y1, x2, y2, stroke=BLACK, sw=1, dash=None):
        """Straight line; ``dash`` is an SVG stroke-dasharray."""
        self.items.append(
            f"<line {_attrs(x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, stroke_width=sw, stroke_dasharray=dash)}/>")

    def polygon(self, pts, fill=BLACK, stroke=None, sw=1):
        """Filled polygon, optionally outlined."""
        p = " ".join(f"{_num(x)},{_num(y)}" for x, y in pts)
        self.items.append(
            f"<polygon {_attrs(points=p, fill=fill, stroke=stroke or 'none', stroke_width=sw if stroke else None)}/>")

    def path(self, d, stroke=BLACK, sw=1):
        """Unfilled path with SVG path data ``d``."""
        self.items.append(f"<path {_attrs(d=d, fill='none', stroke=stroke, stroke_width=sw)}/>")

    # -- text ---------------------------------------------------------------

    def text(self, x, y, s, size=16, anchor="start", valign="baseline", weight=None,
             rotate=0):
        """Draw black text at (x, y) in :data:`FONT`.

        ``anchor`` is start/middle/end along the (possibly rotated) baseline.
        ``valign`` says what y is: ``baseline``, ``middle`` (the centre of
        the capital letters) or ``top`` (the top of the capitals). ``rotate``
        is in degrees, clockwise as in SVG; -90 gives text reading
        bottom-to-top, with the glyphs to the left of x. ``s`` may contain
        ``^{...}`` and ``_{...}`` markup, see :func:`_segments`; such text is
        laid out here with Noto Sans metrics (:func:`text_width`).
        """
        shift = {"baseline": 0.0, "middle": CAP_HEIGHT * size / 2,
                 "top": CAP_HEIGHT * size}[valign]
        bold = weight == "bold"
        segs = _segments(s)
        if len(segs) == 1 and segs[0][1] == "":
            # Plain text: one element, aligned by the renderer.
            runs = [(0.0, 0.0, size, segs[0][0], anchor)]
        else:
            # Rich text: one element per segment at an explicit position
            # along the baseline, measured from the anchor point.
            sized = [(t, size * SCRIPT_SIZE if k else size,
                      {"": 0.0, "^": SUP_SHIFT, "_": SUB_SHIFT}[k] * size) for t, k in segs]
            total = sum(text_width(t, fs, bold) for t, fs, _ in sized)
            pos = {"start": 0.0, "middle": -total / 2, "end": -total}[anchor]
            runs = []
            for t, fs, dy in sized:
                runs.append((pos, dy, fs, t, "start"))
                pos += text_width(t, fs, bold)
        for dx, dy, fs, t, anc in runs:
            a = _attrs(font_family=FONT, font_size=fs, font_weight=weight, fill=BLACK,
                       text_anchor=anc if anc != "start" else None)
            if rotate:
                # Offsets are in the rotated frame (along / across the baseline).
                self.items.append(
                    f'<text transform="translate({_num(x)},{_num(y)}) rotate({_num(rotate)})" '
                    f'x="{_num(dx)}" y="{_num(shift + dy)}" {a}>{escape(t)}</text>')
            else:
                self.items.append(
                    f'<text x="{_num(x + dx)}" y="{_num(y + shift + dy)}" {a}>{escape(t)}</text>')

    def cell_text(self, x, y, cw, ch, r, c, s, size=16, dx=0, dy=0, weight=None):
        """Text centred in cell (r, c) of a grid of ``cw`` × ``ch`` cells
        whose top-left corner is at (x, y), nudged by (dx, dy). Use
        r = (rows - 1) / 2, c = (cols - 1) / 2 to centre it in the grid."""
        self.text(x + (c + 0.5) * cw + dx, y + (r + 0.5) * ch + dy, s, size=size,
                  anchor="middle", valign="middle", weight=weight)

    # -- arrows -------------------------------------------------------------

    def _arrowhead(self, x, y, angle, color, length, width):
        """Filled triangular arrowhead with its tip at (x, y) pointing along
        ``angle`` (radians, SVG coordinates)."""
        ca, sa = math.cos(angle), math.sin(angle)
        bx, by = x - length * ca, y - length * sa
        self.polygon([(x, y), (bx - width / 2 * sa, by + width / 2 * ca),
                      (bx + width / 2 * sa, by - width / 2 * ca)], fill=color)

    def arrow(self, x1, y1, x2, y2, color=ARROW_BLUE, sw=2, head=None, both=False):
        """Straight arrow from (x1, y1) to (x2, y2), with a second head at
        (x1, y1) if ``both``. ``head`` is the (length, width) of the
        arrowheads, by default scaled from ``sw``."""
        hl, hw = head or (4.5 * sw + 3, 3.5 * sw + 3)
        ang = math.atan2(y2 - y1, x2 - x1)
        ca, sa = math.cos(ang), math.sin(ang)
        # Shorten the shaft so that its end is hidden under the head(s), but
        # by at most half the arrow length so that short arrows don't reverse.
        cut = min(hl * 0.8, math.hypot(x2 - x1, y2 - y1) / 2)
        sx2, sy2 = x2 - cut * ca, y2 - cut * sa
        sx1, sy1 = (x1 + cut * ca, y1 + cut * sa) if both else (x1, y1)
        self.line(sx1, sy1, sx2, sy2, stroke=color, sw=sw)
        self._arrowhead(x2, y2, ang, color, hl, hw)
        if both:
            self._arrowhead(x1, y1, ang + math.pi, color, hl, hw)

    def dim_h(self, x1, x2, y, label=None, color=ARROW_BLUE, sw=2, head=None, size=16,
              gap=4, label_x=None, label_y=None):
        """Horizontal double-headed dimension arrow from x1 to x2 at height y.

        The label's baseline is centred above the arrow, ``gap`` above its
        shaft; ``label_x`` (centre) and ``label_y`` (baseline) override the
        computed position.
        """
        self.arrow(x1, y, x2, y, color=color, sw=sw, both=True, head=head)
        if label:
            self.text((x1 + x2) / 2 if label_x is None else label_x,
                      y - gap - sw if label_y is None else label_y,
                      label, size=size, anchor="middle")

    def dim_v(self, x, y1, y2, label=None, color=ARROW_BLUE, sw=2, head=None, size=16,
              gap=4, label_x=None, label_y=None):
        """Vertical double-headed dimension arrow from y1 to y2 at x.

        The label reads bottom-to-top to the left of the arrow, centred
        along it, with its baseline ``gap`` left of the shaft; ``label_x``
        (baseline) and ``label_y`` (centre) override the computed position.
        """
        self.arrow(x, y1, x, y2, color=color, sw=sw, both=True, head=head)
        if label:
            self.text(x - gap - sw if label_x is None else label_x,
                      (y1 + y2) / 2 if label_y is None else label_y,
                      label, size=size, anchor="middle", rotate=-90)

    def zigzag(self, a0, a1, c0, pitch, count, vertical=False, color=ARROW_BLUE, sw=2,
               head=None, link_sw=None, link_color=None, link_from=(0, 0),
               link_to=(0, 0), link_in=None):
        """Element-order traversal: ``count`` parallel arrows plus links.

        Arrow i runs from a0 to a1 along the main axis (x, or y if
        ``vertical``) at cross-axis coordinate ``c0 + i * pitch``. If
        ``link_sw`` is set, a line of that width (in ``link_color``, default
        ``color``) links each arrow to the next one: from its end shifted by
        ``link_from`` to the next arrow's start shifted by ``link_to`` (both
        (dx, dy)). ``link_in``, if given, is a point from which a link is
        drawn first into the first arrow, e.g. the exit point of a previous
        traversal.

        Returns (entry, exit): the first arrow's start shifted by ``link_to``
        and the last arrow's end shifted by ``link_from``.
        """
        def point(a, i):
            c = c0 + i * pitch
            return (c, a) if vertical else (a, c)

        def shifted(p, d):
            return (p[0] + d[0], p[1] + d[1])

        link = dict(stroke=link_color or color, sw=link_sw)
        entry = shifted(point(a0, 0), link_to)
        if link_in is not None:
            self.line(*link_in, *entry, **link)
        for i in range(count):
            self.arrow(*point(a0, i), *point(a1, i), color=color, sw=sw, head=head)
            if link_sw is not None and i + 1 < count:
                self.line(*shifted(point(a1, i), link_from),
                          *shifted(point(a0, i + 1), link_to), **link)
        return entry, shifted(point(a1, count - 1), link_from)

    def order_arrows(self, x, y, cw, ch, order, inset, across, link_in=None, **kw):
        """Element-order arrows along ``order``, a sequence of cells (r, c)
        of a grid of ``cw`` × ``ch`` cells whose top-left corner is at (x, y).

        The order is split into zigzags (:func:`zigzags`), each drawn with
        :meth:`zigzag` (``kw`` are its style arguments). Each arrow starts
        ``inset[0]`` after the leading edge of its first cell and ends
        ``inset[1]`` before the trailing edge of its last cell, and runs
        ``across`` from the top (left) edge of its row (column). If
        ``link_sw`` is given, successive zigzags are linked like the arrows
        within one, starting from ``link_in`` if given. Returns the exit
        point of the last zigzag.
        """
        exit_ = link_in
        for z in zigzags(order):
            if z.vertical:
                a0, a1 = y + z.start * ch + inset[0], y + (z.end + 1) * ch - inset[1]
                c0, pitch = x + z.line * cw + across, cw
            else:
                a0, a1 = x + z.start * cw + inset[0], x + (z.end + 1) * cw - inset[1]
                c0, pitch = y + z.line * ch + across, ch
            _, exit_ = self.zigzag(a0, a1, c0, pitch, z.count, vertical=z.vertical,
                                   link_in=exit_ if kw.get("link_sw") else None, **kw)
        return exit_

    # -- composite helpers ----------------------------------------------------

    def fill_cells(self, x, y, cols, rows, cw, ch, fill):
        """Fill (without outlines) a block of ``cols`` × ``rows`` cells of
        size ``cw`` × ``ch`` with its top-left corner at (x, y).

        ``fill`` is a colour (one rectangle for the block) or a function
        ``fill(r, c)`` returning each cell's colour (None: unfilled).
        Drawing the fills separately from :meth:`grid` lets arrows sit
        between the fills and the grid lines.
        """
        if callable(fill):
            for r in range(rows):
                for c in range(cols):
                    f = fill(r, c)
                    if f and f != "none":
                        self.rect(x + c * cw, y + r * ch, cw, ch, fill=f, stroke=None)
        elif fill and fill != "none":
            self.rect(x, y, cols * cw, rows * ch, fill=fill, stroke=None)

    def grid(self, x, y, cols, rows, cw, ch, fill="none", stroke=BLACK, sw=1, outline=None,
             labels=None, size=None, col_groups=None, row_groups=None):
        """Grid of ``cols`` × ``rows`` cells of size ``cw`` × ``ch`` with its
        top-left corner at (x, y).

        ``fill`` is as for :meth:`fill_cells`. ``outline`` is the stroke
        width of the outer border (default ``sw``). ``labels(r, c)`` returns
        the text centred in a cell (or None); ``labels`` may also be a dict
        {(r, c): text}. The font size is ``size`` (default
        half the smaller cell side). ``col_groups`` / ``row_groups`` draw
        heavier lines (of width ``outline``) every that many columns / rows,
        e.g. between the registers of a group.
        """
        outline = sw if outline is None else outline
        self.fill_cells(x, y, cols, rows, cw, ch, fill)
        for c in range(1, cols):
            self.line(x + c * cw, y, x + c * cw, y + rows * ch, stroke=stroke, sw=sw)
        for r in range(1, rows):
            self.line(x, y + r * ch, x + cols * cw, y + r * ch, stroke=stroke, sw=sw)
        self.rect(x, y, cols * cw, rows * ch, fill="none", stroke=stroke, sw=outline)
        if labels:
            fs = size or min(cw, ch) * 0.5
            for r in range(rows):
                for c in range(cols):
                    t = labels.get((r, c)) if isinstance(labels, dict) else labels(r, c)
                    if t is not None and t != "":
                        self.cell_text(x, y, cw, ch, r, c, str(t), size=fs)
        heavy = dict(stroke=stroke, sw=outline)
        if col_groups:
            for c in range(col_groups, cols, col_groups):
                self.line(x + c * cw, y, x + c * cw, y + rows * ch, **heavy)
        if row_groups:
            for r in range(row_groups, rows, row_groups):
                self.line(x, y + r * ch, x + cols * cw, y + r * ch, **heavy)

    def brace_h(self, x1, x2, y, depth=10, color=BLACK, sw=1.5):
        """Horizontal curly brace spanning x1..x2 at y, its tip ``depth``
        below y. The corner radius is limited to a quarter of the span so
        that short braces don't double back."""
        d = depth
        xm = (x1 + x2) / 2
        q = min(depth, abs(x2 - x1) / 4)
        self.path(f"M{_num(x1)},{_num(y)} q0,{_num(d / 2)} {_num(q)},{_num(d / 2)} "
                  f"L{_num(xm - q)},{_num(y + d / 2)} q{_num(q)},0 {_num(q)},{_num(d / 2)} "
                  f"q0,{_num(-d / 2)} {_num(q)},{_num(-d / 2)} "
                  f"L{_num(x2 - q)},{_num(y + d / 2)} q{_num(q)},0 {_num(q)},{_num(-d / 2)}",
                  stroke=color, sw=sw)

    # -- output -------------------------------------------------------------

    def svg(self):
        """The figure as an SVG document string."""
        wpt = self.width * 72.0 / self.dpi
        hpt = self.height * 72.0 / self.dpi
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
                f'width="{_num(wpt)}pt" height="{_num(hpt)}pt" '
                f'viewBox="0 0 {_num(self.width)} {_num(self.height)}">')
        return "\n".join([head, *self.items, "</svg>", ""])

    def save(self):
        """Write the SVG to the file named by the first command-line
        argument, or to standard output if there is none."""
        path = sys.argv[1] if len(sys.argv) > 1 else None
        if not path:
            sys.stdout.write(self.svg())
            return
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(self.svg())
