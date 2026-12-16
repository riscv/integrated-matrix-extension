#!/usr/bin/env python3
# SPDX-License-Identifier: CC-BY-4.0
"""Generate the figures of the Integrated Matrix Extension.

The figures are computed from the rules of the specification, so a figure
changes only when those rules or its example parameters change:

  fig_tile_geometry.py   tile geometry, EMUL_C examples, microkernels
  fig_element_order.py   element order in registers and memory
  fig_microscaling.py    block scales and their v0 layout

Shared code: figlib.py (SVG primitives), terms.py (the terms shown in the
figures) and spec_rules.py (the rules of the specification).

Usage: ime_figures.py [--outdir DIR]
"""

import argparse
import os
import sys

# Import the sibling modules also under "python3 -I", and keep the source
# tree free of __pycache__ directories.
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fig_element_order  # noqa: E402
import fig_microscaling  # noqa: E402
import fig_tile_geometry  # noqa: E402

FIGURES = (fig_tile_geometry.FIGURES + fig_element_order.FIGURES
           + fig_microscaling.FIGURES)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--outdir", default=os.path.dirname(
        os.path.abspath(__file__)))
    args = ap.parse_args()
    for fig in FIGURES:
        fig(args.outdir)


if __name__ == "__main__":
    main()
