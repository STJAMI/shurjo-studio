# Shurjo Studio — 18-Style Dual-Script (Bangla + Latin) Typeface Family

> **Personal-Use Only — Not for Redistribution**
> Bengali masters derived from `ShurjoWeb_400_v5_1` (Regular) and `ShurjoWeb_700_v5_1` (Bold) — original design by Jacob Thomas (Bangla Type Foundry), Rights Holder: Prothom Alo (`http://www.prothomalo.com`).
> Embedded Basic Latin (`0–9`, `A–Z`, `a–z`) & Latin kerning pairs sourced from Google's **Noto Sans Variable Font** under the **SIL Open Font License 1.1** ([OFL-NotoSans.txt](docs/OFL-NotoSans.txt)).
> Source copyright notices, trademark records, and `OS/2.fsType` are preserved untouched. This repository is kept **private** strictly for personal design work.

## Overview

**Shurjo Studio v1.2.0** (`Version 1.200`) is a complete **18-style dual-script Bangla + Latin** desktop and web typeface family:
- **9 Weights:** Thin (100), ExtraLight (200), Light (300), Regular (400), Medium (500), SemiBold (600), Bold (700), ExtraBold (800), Black (900)
- **2 Slants:** Upright (`0°`) and Oblique (`10°` clockwise shear about `y₀ = 607`)
- **Coverage & Metrics:** `2048 UPM`, **619 glyphs**, **240 mapped Unicode codepoints** (full Bengali block + `U+09FD` `৽` + complete printable ASCII `0x20–0x7E` + `U+00A0`/`U+00AD`/`U+00B7`/`U+200B`/`U+2010`/`U+2011`/`U+202F`), locked vertical metrics (`1878 / -840 / 0`, `Win 2020 / 960`), tabular Bengali (`1205u`) & tabular ASCII digits, static `STAT` tables, OpenType `meta` (`dlng=Beng`, `slng=Beng, Latn`), and `bng2` / `beng` / `latn` shaping + kerning.

## Repository Structure

```text
shurjo-studio/
├── .github/workflows/
│   └── verify.yml          # Automated CI running verify_pack.py on every push/PR
├── masters/
│   ├── ShurjoStudio-Regular-master.ttf
│   └── ShurjoStudio-Bold-master.ttf
├── third_party/notosans/
│   ├── NotoSans[wdth,wght].ttf
│   └── OFL.txt
├── fonts/
│   ├── shurjo-studio.css   # Ready-to-use @font-face stylesheet + utility classes
│   ├── ttf/                # 18 static TrueType desktop fonts (v1.200)
│   └── woff2/              # 18 Brotli-compressed WOFF2 web fonts (v1.200)
├── reports/
│   ├── compat.json         # Compatibility, curve optimization, & refinement log
│   └── qa_report.json      # Automated QA checks & per-style metrics
├── docs/
│   ├── README.txt          # Release pack documentation
│   ├── OFL-NotoSans.txt    # SIL OFL 1.1 license for embedded Noto Sans Latin
│   ├── playground.html     # Interactive browser specimen & type workbench
│   ├── Shurjo_Studio_Specimen_Sheet.pdf
│   └── Shurjo_Studio_Bangla_Combination_Verification.pdf
├── release/
│   ├── Shurjo_Studio_v1.0_Font_Pack.zip
│   ├── Shurjo_Studio_v1.1_Font_Pack.zip
│   └── Shurjo_Studio_v1.2_Font_Pack.zip
└── scripts/
    ├── build_v1_1.py       # Historical v1.0 -> v1.1 pipeline
    ├── build_v1_2.py       # Reproducible v1.2 dual-script + curve optimizer builder
    ├── generate_pdfs.py    # Headless Chrome (HarfBuzz bng2) PDF proof generator
    ├── verify_pack.py      # Cross-platform automated SFNT/geometry/matra/HarfBuzz QA suite
    ├── install_windows.ps1 # Per-user Windows installer/uninstaller (no admin required)
    └── templates/
        ├── specimen.html
        └── combination_verification.html
```

## Quick Start

### Install All 18 Styles on Windows (Per-User, No Admin)
```powershell
.\scripts\install_windows.ps1
# To remove later:
.\scripts\install_windows.ps1 -Uninstall
```

### Open the Interactive Playground
```powershell
python -m http.server 8000
# Open http://localhost:8000/docs/playground.html
```

### Rebuild & Verify from Source
```powershell
uv venv --python 3.12 .venv
uv pip install --python .\.venv\Scripts\python.exe "fonttools[woff]" pyclipper uharfbuzz

.\.venv\Scripts\python.exe scripts\build_v1_2.py
.\.venv\Scripts\python.exe scripts\verify_pack.py
.\.venv\Scripts\python.exe scripts\generate_pdfs.py
```

## Changelog

### v1.2.0 (2026-12-07)
- **Embedded SIL OFL 1.1 Humanist Latin (`0–9`, `A–Z`, `a–z`):** Instanced Google's `NotoSans[wdth,wght].ttf` along stem-calibrated weights (`115..695`), scaled `1.94×` into 2048 UPM (`CapHeight = 1385u`, `xHeight = 1040u`) to harmonize with Shurjo's Bangla body and punctuation, sheared `10°` about `y₀ = 607` on all Obliques, merged `306` Latin `GPOS` kerning pairs per weight, and kept ASCII `0–9` tabular.
- **Hausdorff-verified quadratic spline optimization:** Cut derived-weight point counts by **37.1%–39.3%** (`112,100 → 69,560` pts on Thin, `103,106 → 62,630` on Black) within `<= 1.45u` (`0.07%` em) Hausdorff deviation, shrinking the full release ZIP from `5.69 MB` (`v1.0`) to **`4.67 MB`** even with 65 new glyphs and Latin kerning added.
- **Expanded Unicode & OpenType `meta` coverage:** Mapped `U+005E` (`^`), added `U+09FD` (Bengali Abbreviation Sign `৽`), added `U+00B7` (middle dot `·`), mapped `U+00AD` (SHY), `U+200B` (ZWSP), `U+2010`/`U+2011` (hyphens), added `U+202F` (narrow NBSP), and added OpenType `meta` (`dlng=Beng`, `slng=Beng, Latn`).
- **Thin (100) optical weight evening & oblique punctuation clearance:** Reduced 44-letter core Bangla `Thin/Regular` ink-area spread from `0.219` down to **`0.089`**, calibrated `parenleft`/`ellipsis` 500/600 monotonicity (`0` inversions across all 619 glyphs), and added oblique punctuation clearance kerning.
- **Interactive playground, Windows installer, standalone `masters/`, & CI:** Added `docs/playground.html`, `scripts/install_windows.ps1`, standalone `masters/`, and `.github/workflows/verify.yml`.

### v1.1.0 (2026-12-07)
- Fixed nested island contours on `©` and `®`, stripped 7 (Regular) + 721 (Bold) micro-contours, unfroze `৳` Taka and 13 conjuncts, eliminated all 32+ Medium>SemiBold weight inversions (`÷`, `bn.raphala`, `°`, etc.), closed Thin 100 `ৈ`/`নী/মী/সী` matra gaps, fixed static `STAT` tables, mapped `U+00A0`, set `PANOSE` oblique bit, and scaled underline/strikeout thickness per weight.

### v1.0.0 (2026-11-16)
- Initial 18-style personal-use baseline import from `Shurjo_Studio_v1.0_Font_Pack.zip`.
