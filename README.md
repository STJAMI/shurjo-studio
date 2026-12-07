# Shurjo Studio — 18-Style Bangla Typeface Family

> **Personal-Use Only — Not for Redistribution**
> Derived from `ShurjoWeb_400_v5_1` (Regular) and `ShurjoWeb_700_v5_1` (Bold).
> Original typeface design by Jacob Thomas (Bangla Type Foundry); Rights Holder: Prothom Alo (`http://www.prothomalo.com`).
> Source copyright notices, trademark records, and `OS/2.fsType` are preserved untouched. This repository is kept **private** strictly for personal design work.

## Overview

**Shurjo Studio** expands the two ShurjoWeb masters (400 Regular and 700 Bold) into a complete **18-style** static desktop and web typeface family:
- **9 Weights:** Thin (100), ExtraLight (200), Light (300), Regular (400), Medium (500), SemiBold (600), Bold (700), ExtraBold (800), Black (900)
- **2 Slants:** Upright (`0°`) and Oblique (`10°` shear about `y₀ = 607`)
- **Metrics:** `2048 UPM`, 554 glyphs, 170 mapped Unicode codepoints (including `U+00A0`), locked vertical metrics (`1878 / -840 / 0`, `Win 2020 / 960`), tabular Bengali digits (`tnum = 1205u`), spec-compliant static `STAT` tables, and OpenType Bengali (`bng2` / `beng`) shaping.

## Repository Structure

```text
shurjo-studio/
├── fonts/
│   ├── shurjo-studio.css   # Ready-to-use @font-face stylesheet for all 18 styles
│   ├── ttf/                # 18 static TrueType desktop fonts (v1.100)
│   └── woff2/              # 18 Brotli-compressed WOFF2 web fonts (v1.100)
├── reports/
│   ├── compat.json         # Per-glyph master compatibility & v1.1 refinement log
│   └── qa_report.json      # Automated QA summary & per-style metrics
├── docs/
│   ├── README.txt          # Release pack documentation
│   ├── Shurjo_Studio_Specimen_Sheet.pdf
│   └── Shurjo_Studio_Bangla_Combination_Verification.pdf
├── release/
│   ├── Shurjo_Studio_v1.0_Font_Pack.zip
│   └── Shurjo_Studio_v1.1_Font_Pack.zip
└── scripts/
    ├── build_v1_1.py       # Reproducible v1.0 -> v1.1 font build & packaging pipeline
    ├── generate_pdfs.py    # Headless Chrome (HarfBuzz bng2) PDF proof generator
    ├── verify_pack.py      # Exhaustive automated SFNT/geometry/matra/HarfBuzz QA suite
    └── templates/
        ├── specimen.html
        └── combination_verification.html
```

## Build & Verification

Requires Python 3.12 (`uv`) and Google Chrome/Edge (for PDF rendering):

```powershell
uv venv --python 3.12 .venv
uv pip install --python .\.venv\Scripts\python.exe "fonttools[woff]" pyclipper uharfbuzz

# Rebuild v1.1.0 fonts, reports, and release ZIP from the v1.0.0 baseline
.\.venv\Scripts\python.exe scripts\build_v1_1.py

# Run exhaustive automated verification (SFNT, outlines, monotonicity, matra, STAT, HarfBuzz)
.\.venv\Scripts\python.exe scripts\verify_pack.py

# Regenerate HarfBuzz-shaped specimen & combination verification PDFs
.\.venv\Scripts\python.exe scripts\generate_pdfs.py
```

## Changelog

### v1.1.0 (2026-12-07)
- **Fixed broken nested outlines (`©` and `®`):** Replaced flat offsetting with depth-aware `pyclipper` `PolyTree` anisotropic offsetting so `copyright` (3 contours) and `registered` (4 contours) preserve crisp inner `C` and `R` letters across all 18 styles.
- **Cleaned degenerate micro-contours:** Stripped 7 (Regular), 721 (Bold), and 2–7 (derived weights) zero-area/micro-contours (`< 50 u²`), dropping Bold `maxContours` from `69` to `8` with zero visual change.
- **Unfroze Taka (`৳`, `U+09F3`) & 13 Bangla conjuncts/marks:** Eliminating master pinholes removed false topology-guard freezes; `৳` Thin/Regular ink ratio improved from `0.972` (stuck at Regular) to `0.620`, matching Bengali numeral weights across 100–900.
- **Eliminated all 32+ `Medium (500) > SemiBold (600)` weight inversions:** Re-derived 18 unbolded-in-700 glyphs (`divide` `÷`, `registered`, `degree` `°`, `bn.raphala`, etc.) monotonically across 100–900 (`÷` bar grows `9u → 45u` instead of collapsing to `5u` in SemiBold) and calibrated per-glyph deltas for 15 low-contrast punctuation/symbol glyphs (`" # $ % & ' * + \ { } £ ™ ©`) plus residual punctuation (`parenright`, `comma`, `quotesinglbase`).
- **Fixed Thin 100 matra headline joins & heavy `ী` alignment:** Extended right matra bevels on `uni09C8` (`ৈ`) and `uni09A8/AE/B8` (`ন/ম/স`) plus left matra bevel on `uni09C0` (`ী`), raising minimum mid-matra overlap across all pairs at Thin 100 from `-17.5u` (gap) to `+8.9u`, and fixed `uni09C0` `xMax` recession at ExtraBold/Black (`489 → 493 → 497`).
- **Spec-compliant static `STAT` tables:** Replaced 11-entry variable-style `STAT` tables with 2 instance-specific AxisValues (`wght`, `slnt`) per file and a dedicated `"Regular"` `elidedFallbackNameID`.
- **Metadata & web compatibility polish:** Mapped `U+00A0` (non-breaking space) to `space`, set `OS/2.panose.bLetterForm = 9` on all 9 Oblique styles, scaled `post.underlineThickness` & `OS/2.yStrikeoutSize` per weight (`48u → 230u`), updated `README.txt`, and regenerated both verification PDFs with new v1.1 proof strips.

### v1.0.0 (2026-11-16)
- Initial 18-style personal-use baseline import from `Shurjo_Studio_v1.0_Font_Pack.zip`.
