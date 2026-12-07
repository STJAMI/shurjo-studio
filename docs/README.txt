SHURJO STUDIO — 18-STYLE PERSONAL-USE BUILD (VERSION 1.100)
===========================================================
Build Date: 2026-12-07
Family Name: Shurjo Studio (PostScript prefix: ShurjoStudio)
Masters Used: ShurjoWeb_400_v5_1.woff2 (Regular 400) & ShurjoWeb_700_v5_1.woff2 (Bold 700)

1. LICENSE & PROVENANCE NOTICE
------------------------------
- Original Copyright: Copyright (c) 2017, 2023 by Jacob Thomas. All rights reserved.
- Original Trademark: Shurjo is a trademark of Jacob Thomas (Bangla Type Foundry).
- Rights Holder: Copyright (c) 2017, 2024 Prothom Alo (http://www.prothomalo.com).
- Build Scope: Personal design work only. Source copyright notices, license fields, and
  OS/2.fsType (0x0000) are preserved untouched. Name ID 10 records provenance:
  "Derived by interpolation, depth-aware anisotropic offsetting, and 10deg shear from
  ShurjoWeb 400 and 700; personal-use build v1.100".
  THIS PACKAGE IS STRICTLY FOR PERSONAL USE AND NOT FOR REDISTRIBUTION.

2. INCLUDED FILES
-----------------
- ttf/              : 18 static TrueType (.ttf) desktop font files (Thin 100 to Black 900, Upright & Oblique)
- woff2/            : 18 Brotli-compressed Web Open Font Format 2 (.woff2) files
- shurjo-studio.css : Ready-to-use @font-face stylesheet for all 18 styles
- compat.json       : Per-glyph compatibility, glyph classes, and v1.1 refinement log across all 554 glyphs
- qa_report.json    : Automated QA checks and per-style binary metrics across all 18 styles
- README.txt        : This documentation file

3. WHAT'S NEW IN v1.100
-----------------------
- Fixed nested island contours on copyright (©) and registered (®) across all 14 derived weights
  (previously reduced to empty rings without inner C/R letters).
- Stripped 7 (Regular) + 721 (Bold) degenerate zero-area/micro-contours (< 50 u^2) and output
  debris across all 18 styles (Bold maxContours reduced from 69 to 8).
- Unfroze Taka sign (৳, U+09F3) and 13 Bangla conjuncts/marks that were falsely clamped near
  Regular/Bold in v1.0 due to master pinholes.
- Eliminated all 32 Medium (500) > SemiBold (600) weight inversions, including divide (÷, U+00F7),
  bn.raphala, degree (°), and 15 punctuation/currency glyphs.
- Closed the Thin (100) matra headline gap on medial Oi-Kar (ৈ, U+09C8) and prevented II-Kar (ী,
  U+09C0) horizontal recession at ExtraBold (800) and Black (900).
- Replaced 11-entry variable-style STAT tables with spec-compliant per-instance static STAT tables
  (2 AxisValues matching each file's wght/slnt + dedicated "Regular" elidedFallbackNameID).
- Mapped U+00A0 (non-breaking space) to space in cmap (170 mapped codepoints total).
- Set OS/2.panose.bLetterForm = 9 (Oblique/Contact) on all 9 Oblique styles and scaled
  post.underlineThickness & OS/2.yStrikeoutSize proportionally per weight (48u at Thin to 230u at Black).

4. TECHNICAL SUMMARY
--------------------
- Units Per Em (UPM): 2048
- Glyph Count: 554 glyphs (170 mapped Unicode codepoints including U+00A0, full Bengali block,
  U+09F3 Taka sign, U+09CE khanda ta, U+0964/U+0965 dandas, U+200C/U+200D ZWNJ/ZWJ,
  U+25CC dotted circle, and Latin/typographic punctuation).
- Vertical Metrics (identical across all 18 styles):
  hheaAscender = 1878, hheaDescender = -840, hheaLineGap = 0
  sTypoAscender = 1878, sTypoDescender = -840, sTypoLineGap = 0 (USE_TYPO_METRICS enabled)
  usWinAscent = 2020, usWinDescent = 960
- Oblique Transform: 10.0 deg clockwise affine shear (tau = tan 10 deg = 0.17633) about
  y0 = 607, applied identically to all glyph outlines and GPOS MarkBasePos anchors.
