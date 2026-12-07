SHURJO STUDIO — 18-STYLE PERSONAL-USE BUILD (VERSION 1.000)
===========================================================
Build Date: 2026-11-16
Family Name: Shurjo Studio (PostScript prefix: ShurjoStudio)
Masters Used: ShurjoWeb_400_v5_1.woff2 (Regular 400) & ShurjoWeb_700_v5_1.woff2 (Bold 700)
Cross-Checked: ShurjoWeb_400_v5_1.woff (verified 100% identical outlines, cmap, GSUB, GPOS, GDEF)

1. LICENSE & PROVENANCE NOTICE
------------------------------
- Original Copyright: Copyright (c) 2017, 2023 by Jacob Thomas. All rights reserved.
- Original Trademark: Shurjo is a trademark of Jacob Thomas (Bangla Type Foundry).
- Rights Holder: Copyright (c) 2017, 2024 Prothom Alo (http://www.prothomalo.com).
- Build Scope: Personal design work only. Source copyright notices, license fields, and
  OS/2.fsType (0x0000) are preserved untouched. Name ID 10 records provenance:
  "Derived by interpolation and shear from ShurjoWeb 400 and 700; personal-use build".
  THIS PACKAGE IS STRICTLY FOR PERSONAL USE AND NOT FOR REDISTRIBUTION.

2. INCLUDED FILES
-----------------
- ttf/   : 18 static TrueType (.ttf) desktop font files (Thin 100 to Black 900, Upright & Oblique)
- woff2/ : 18 Brotli-compressed Web Open Font Format 2 (.woff2) files
- shurjo-studio.css : Ready-to-use @font-face stylesheet for all 18 styles
- compat.json       : Per-glyph Stage 2 compatibility level, glyph class, headline coverage, and
                      Stage 3 adaptive limit log across all 554 glyphs
- README.txt        : This documentation file

3. TECHNICAL SUMMARY
--------------------
- Units Per Em (UPM): 2048
- Glyph Count: 554 glyphs (169 mapped Unicode codepoints covering the full Bengali block,
  U+09F3 Taka sign, U+09CE khanda ta, U+0964/U+0965 dandas, U+200C/U+200D ZWNJ/ZWJ,
  U+25CC dotted circle, and Latin/typographic punctuation; note that Latin letters A-Z/a-z
  and ASCII digits 0-9 are omitted in the source web masters).
- Vertical Metrics (identical across all 18 styles):
  hheaAscender = 1878, hheaDescender = -840, hheaLineGap = 0
  sTypoAscender = 1878, sTypoDescender = -840, sTypoLineGap = 0 (USE_TYPO_METRICS enabled)
  usWinAscent = 2020, usWinDescent = 960 (covers all stacked Bangla marks without clipping)
- Oblique Transform: 10.0 deg clockwise affine shear (tau = tan 10 deg = 0.17633) about
  y0 = 607 (half of the Regular headline top height 1214 at 2048 UPM), applied identically
  to all glyph outlines and GPOS MarkBasePos anchors.
