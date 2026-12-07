# Shurjo Studio — 18-Style Bangla Typeface Family

> **Personal-Use Only — Not for Redistribution**
> Derived from `ShurjoWeb_400_v5_1` (Regular) and `ShurjoWeb_700_v5_1` (Bold).
> Original typeface design by Jacob Thomas (Bangla Type Foundry); Rights Holder: Prothom Alo (`http://www.prothomalo.com`).
> Source copyright notices, trademark records, and `OS/2.fsType` are preserved untouched. This repository is kept **private** strictly for personal design work.

## Overview

**Shurjo Studio** expands the two ShurjoWeb masters (400 Regular and 700 Bold) into a complete **18-style** static desktop and web typeface family:
- **9 Weights:** Thin (100), ExtraLight (200), Light (300), Regular (400), Medium (500), SemiBold (600), Bold (700), ExtraBold (800), Black (900)
- **2 Slants:** Upright (`0°`) and Oblique (`10°` shear about `y₀ = 607`)
- **Metrics:** `2048 UPM`, 554 glyphs, 169 Unicode codepoints, locked vertical metrics (`1878 / -840 / 0`, `Win 2020 / 960`), tabular Bengali digits (`tnum = 1205u`), and OpenType Bengali (`bng2` / `beng`) shaping.

## Repository Structure

```text
shurjo-studio/
├── fonts/
│   ├── shurjo-studio.css   # Ready-to-use @font-face stylesheet for all 18 styles
│   ├── ttf/                # 18 static TrueType desktop fonts
│   └── woff2/              # 18 Brotli-compressed WOFF2 web fonts
├── reports/
│   ├── compat.json         # Per-glyph master compatibility & adaptive limit log
│   └── qa_report.json      # Automated QA summary & per-style metrics
├── docs/
│   ├── README.txt          # Release pack documentation
│   ├── Shurjo_Studio_Specimen_Sheet.pdf
│   └── Shurjo_Studio_Bangla_Combination_Verification.pdf
└── release/
    └── Shurjo_Studio_v1.0_Font_Pack.zip
```

## Releases

- **v1.0.0** — Initial 18-style personal-use baseline import from `Shurjo_Studio_v1.0_Font_Pack.zip`.
