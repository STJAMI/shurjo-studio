SHURJO STUDIO — 18-STYLE DUAL-SCRIPT PERSONAL-USE BUILD (VERSION 1.200)
=======================================================================
Build Date: 2026-12-07
Family Name: Shurjo Studio (PostScript prefix: ShurjoStudio)
Bengali Masters: ShurjoWeb_400_v5_1 (Regular 400) & ShurjoWeb_700_v5_1 (Bold 700)
Latin Companion: Noto Sans Variable Font (SIL Open Font License 1.1) — 0-9, A-Z, a-z

1. LICENSE & PROVENANCE NOTICE
------------------------------
- Bengali Original Copyright: Copyright (c) 2017, 2023 by Jacob Thomas. All rights reserved.
- Original Trademark: Shurjo is a trademark of Jacob Thomas (Bangla Type Foundry).
- Bengali Rights Holder: Copyright (c) 2017, 2024 Prothom Alo (http://www.prothomalo.com).
- Latin Companion License: Noto Sans glyphs (U+0030..0039, U+0041..005A, U+0061..007A) and
  Latin kerning pairs are licensed under the SIL Open Font License 1.1 (see OFL-NotoSans.txt).
- Build Scope: Personal design work only. Source copyright notices, license fields, and
  OS/2.fsType (0x0000) are preserved untouched.
  THIS PACKAGE IS STRICTLY FOR PERSONAL USE AND NOT FOR REDISTRIBUTION.

2. INCLUDED FILES
-----------------
- ttf/              : 18 static TrueType (.ttf) desktop font files (Thin 100 to Black 900, Upright & Oblique)
- woff2/            : 18 Brotli-compressed Web Open Font Format 2 (.woff2) files
- shurjo-studio.css : Ready-to-use @font-face stylesheet + editorial utility classes
- compat.json       : Per-glyph compatibility, curve optimization stats, and v1.2 refinement log
- qa_report.json    : Automated QA checks and per-style binary metrics across all 18 styles
- OFL-NotoSans.txt  : SIL Open Font License 1.1 for the embedded Noto Sans Latin companion
- README.txt        : This documentation file

3. WHAT'S NEW IN v1.200
-----------------------
- Embedded full Basic Latin (0-9, A-Z, a-z) from SIL OFL 1.1 Noto Sans Variable Font,
  stem-calibrated (wght 115..695) and scaled 1.94x (Cap Height 1385u, x-Height 1040u) to match
  Shurjo's Bangla optical gray and punctuation height, sheared 10deg on all Obliques, with native
  Latin GPOS kerning pairs merged into Lookup 0 and tabular ASCII digits.
- Mapped U+005E (^) to existing asciicircum, added U+09FD (Bengali Abbreviation Sign ৽), mapped
  U+00AD (soft hyphen), U+200B (ZWSP), U+2010/U+2011 (hyphens), and added U+202F (narrow NBSP).
- Added OpenType 'meta' table (dlng=Beng; slng=Beng, Latn) across all 18 fonts.
- Ran Hausdorff-verified (<= 0.85u) quadratic spline optimization on all 14 derived weights,
  cutting redundant points and trimming WOFF2 web sizes even with 64 newly added glyphs.
- Evened Thin (100) optical weight outliers across core Bangla letters and added oblique
  punctuation clearance kerning.

4. TECHNICAL SUMMARY
--------------------
- Units Per Em (UPM): 2048
- Glyph Count: 619 glyphs (240 mapped Unicode codepoints: full Bengali block + U+09FD +
  complete printable ASCII 0x20..0x7E + U+00B7 middle dot + typographic punctuation & whitespace).
- Vertical Metrics (identical across all 18 styles):
  hheaAscender = 1878, hheaDescender = -840, hheaLineGap = 0
  sTypoAscender = 1878, sTypoDescender = -840, sTypoLineGap = 0 (USE_TYPO_METRICS enabled)
  usWinAscent = 2020, usWinDescent = 960
- Oblique Transform: 10.0 deg clockwise affine shear (tau = tan 10 deg = 0.17633) about y0 = 607.
