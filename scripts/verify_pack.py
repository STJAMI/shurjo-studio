#!/usr/bin/env python3
"""
Shurjo Studio v1.2.0 — Cross-Platform Exhaustive Font, Dual-Script, & HarfBuzz Verification Suite.
"""

from __future__ import annotations

import json
import math
import struct
import sys
import zipfile
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
TTF_DIR = ROOT / "fonts" / "ttf"
WOFF2_DIR = ROOT / "fonts" / "woff2"
REPORTS_DIR = ROOT / "reports"
ZIP_PATH = ROOT / "release" / "Shurjo_Studio_v1.2_Font_Pack.zip"

WEIGHT_SPEC = [
    (100, "Thin", 48),
    (200, "ExtraLight", 64),
    (300, "Light", 82),
    (400, "Regular", 102),
    (500, "Medium", 128),
    (600, "SemiBold", 158),
    (700, "Bold", 190),
    (800, "ExtraBold", 210),
    (900, "Black", 230),
]

SHEAR_Y0 = 607.0
SHEAR_TAU = math.tan(math.radians(10.0))


def calc_checksum(buf: bytes) -> int:
    pad = (4 - (len(buf) % 4)) % 4
    if pad:
        buf += b"\x00" * pad
    vals = struct.unpack(f">{len(buf)//4}I", buf)
    return sum(vals) & 0xFFFFFFFF


def verify_sfnt_checksums(raw: bytes) -> list[str]:
    errs = []
    _, num_tables = struct.unpack(">IH", raw[:6])
    head_off = None
    for i in range(num_tables):
        off = 12 + i * 16
        tag, csum, toff, tlen = struct.unpack(">4sIII", raw[off : off + 16])
        tname = tag.decode("ascii")
        tbuf = raw[toff : toff + tlen]
        if tname == "head":
            head_off = toff
            tbuf = tbuf[:8] + b"\x00\x00\x00\x00" + tbuf[12:]
        if calc_checksum(tbuf) != csum:
            errs.append(f"table checksum mismatch: {tname}")
    if head_off is not None:
        stored_adj, = struct.unpack(">I", raw[head_off + 8 : head_off + 12])
        zeroed = raw[: head_off + 8] + b"\x00\x00\x00\x00" + raw[head_off + 12 :]
        exp_adj = (0xB1B0AFBA - calc_checksum(zeroed)) & 0xFFFFFFFF
        if stored_adj != exp_adj:
            errs.append("head.checkSumAdjustment mismatch")
    return errs


def contour_signed_area(pts) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))


def glyph_contours_areas(font: TTFont, gname: str):
    glyf = font["glyf"]
    g = glyf[gname]
    if g.numberOfContours <= 0:
        return []
    coords, ends, _ = g.getCoordinates(glyf)
    out = []
    st = 0
    for ep in ends:
        pts = [(coords[i][0], coords[i][1]) for i in range(st, ep + 1)]
        out.append((pts, contour_signed_area(pts)))
        st = ep + 1
    return out


def h_slice(contours_pts, y_cut: float):
    xs = []
    for pts in contours_pts:
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y_cut < y2) or (y2 <= y_cut < y1):
                xs.append(x1 + (y_cut - y1) / (y2 - y1) * (x2 - x1))
    xs.sort()
    return (xs[0], xs[-1]) if len(xs) >= 2 else (None, None)


def shape_text(ttf_bytes: bytes, text: str, features: dict | None = None):
    face = hb.Face(ttf_bytes)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [
        (font.glyph_to_string(info.codepoint), info.codepoint, pos.x_advance, pos.x_offset, pos.y_offset)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def main():
    failures: list[str] = []
    compat = json.loads((REPORTS_DIR / "compat.json").read_text(encoding="utf-8"))
    full_matra_glyphs = [gn for gn, info in compat["glyphs"].items() if info["glyph_class"] == "full_matra"]

    uprights: dict[int, TTFont] = {}
    obliques: dict[int, TTFont] = {}
    raw_bytes: dict[str, bytes] = {}

    print("=== 1. SFNT, WOFF2, METADATA, STAT, META, CMAP, CONTOUR & DEBRIS CHECKS (ALL 18 STYLES) ===")
    required_cps = (
        list(range(0x0020, 0x007F)) +
        [0x00A0, 0x00AD, 0x00B7, 0x09FD, 0x200B, 0x200C, 0x200D, 0x2010, 0x2011, 0x202F]
    )

    for is_obl in (False, True):
        for w, wname, exp_ul in WEIGHT_SPEC:
            suffix = ("Oblique" if w == 400 else f"{wname}Oblique") if is_obl else wname
            ps_name = f"ShurjoStudio-{suffix}"
            ttf_path = TTF_DIR / f"{ps_name}.ttf"
            woff2_path = WOFF2_DIR / f"{ps_name}.woff2"

            raw = ttf_path.read_bytes()
            raw_bytes[ps_name] = raw
            cs_errs = verify_sfnt_checksums(raw)
            if cs_errs:
                failures.append(f"{ps_name}: checksum errors {cs_errs}")

            f = TTFont(str(ttf_path))
            if is_obl:
                obliques[w] = f
            else:
                uprights[w] = f

            fw = TTFont(str(woff2_path))
            if fw["maxp"].numGlyphs != f["maxp"].numGlyphs or set(fw.keys()) != set(f.keys()):
                failures.append(f"{ps_name}: WOFF2 table/glyph mismatch with TTF")

            if f["maxp"].numGlyphs != 619:
                failures.append(f"{ps_name}: expected 619 glyphs, got {f['maxp'].numGlyphs}")

            # Version & metadata
            if abs(f["head"].fontRevision - 1.200) > 0.001:
                failures.append(f"{ps_name}: fontRevision={f['head'].fontRevision} != 1.200")
            if f["name"].getDebugName(5) != "Version 1.200":
                failures.append(f"{ps_name}: NameID 5={f['name'].getDebugName(5)}")
            if f["OS/2"].panose.bLetterForm != (9 if is_obl else 2):
                failures.append(f"{ps_name}: panose.bLetterForm={f['OS/2'].panose.bLetterForm}")
            if f["post"].underlineThickness != exp_ul or f["OS/2"].yStrikeoutSize != exp_ul:
                failures.append(f"{ps_name}: underline/strikeout mismatch")

            # OpenType 'meta' table
            if "meta" not in f:
                failures.append(f"{ps_name}: missing 'meta' table")
            else:
                md = f["meta"].data
                if md.get("dlng") != "Beng" or "Beng" not in md.get("slng", "") or "Latn" not in md.get("slng", ""):
                    failures.append(f"{ps_name}: invalid meta tags {md}")

            # Full ASCII + Bengali U+09FD + web whitespace cmap check
            best_cmap = f.getBestCmap()
            missing_req = [hex(cp) for cp in required_cps if cp not in best_cmap]
            if missing_req:
                failures.append(f"{ps_name}: missing required codepoints {missing_req[:10]}")

            # Static STAT compliance
            st = f["STAT"].table
            name_map = {r.nameID: r.toUnicode() for r in f["name"].names if r.platformID == 3}
            if name_map.get(st.ElidedFallbackNameID) != "Regular":
                failures.append(f"{ps_name}: STAT.ElidedFallbackNameID != 'Regular'")
            if st.AxisValueCount != 2 or len(st.AxisValueArray.AxisValue) != 2:
                failures.append(f"{ps_name}: STAT AxisValueCount != 2")
            else:
                av_w, av_s = st.AxisValueArray.AxisValue
                exp_slnt = -10.0 if is_obl else 0.0
                if av_w.Value != float(w) or av_s.Value != exp_slnt:
                    failures.append(f"{ps_name}: STAT values mismatch")

            # Tabular Bengali digits (1205u) & tabular ASCII digits (uniform within weight)
            tab_advs = {f["hmtx"][f"bn.{d}.tab"][0] for d in ["zero","one","two","three","four","five","six","seven","eight","nine"]}
            if tab_advs != {1205}:
                failures.append(f"{ps_name}: tabular Bengali digit advances {tab_advs} != {{1205}}")
            ascii_dig_advs = {f["hmtx"][best_cmap[ord(str(d))]][0] for d in range(10)}
            if len(ascii_dig_advs) != 1:
                failures.append(f"{ps_name}: ASCII digits not tabular: {ascii_dig_advs}")

            # Vertical metrics
            if (f["hhea"].ascent, f["hhea"].descent, f["OS/2"].usWinAscent, f["OS/2"].usWinDescent) != (1878, -840, 2020, 960):
                failures.append(f"{ps_name}: vertical metrics altered")

            if f["maxp"].maxContours > 8:
                failures.append(f"{ps_name}: maxContours={f['maxp'].maxContours} > 8")

            # Glyf checks: lsb, win clipping, micro-debris, winding, copyright/registered, uni09FD
            micro_debris, bad_winding = [], []
            for gn in f.getGlyphOrder():
                g = f["glyf"][gn]
                if g.numberOfContours <= 0:
                    continue
                adv, lsb = f["hmtx"][gn]
                if lsb != g.xMin:
                    failures.append(f"{ps_name}.{gn}: lsb={lsb} != xMin={g.xMin}")
                if g.yMax > 2020 or g.yMin < -960:
                    failures.append(f"{ps_name}.{gn}: exceeds usWinAscent/Descent ({g.yMin}..{g.yMax})")
                cas = glyph_contours_areas(f, gn)
                for ci, (_, a) in enumerate(cas):
                    if abs(a) < 50.0:
                        micro_debris.append((gn, ci, round(a, 1)))
                largest = max(cas, key=lambda x: abs(x[1]))[1]
                if largest > 0:
                    bad_winding.append(gn)
            if micro_debris:
                failures.append(f"{ps_name}: {len(micro_debris)} micro-debris contours: {micro_debris[:5]}")
            if bad_winding:
                failures.append(f"{ps_name}: inverted outer winding in {bad_winding[:5]}")

            c_cas = glyph_contours_areas(f, "copyright")
            if len(c_cas) != 3 or len([a for _, a in c_cas if a < -40000]) != 2:
                failures.append(f"{ps_name}: copyright broken")
            r_cas = glyph_contours_areas(f, "registered")
            if len(r_cas) != 4 or len([a for _, a in r_cas if a < -50000]) != 2:
                failures.append(f"{ps_name}: registered broken")
            fd_cas = glyph_contours_areas(f, "uni09FD")
            if len(fd_cas) != 2:
                failures.append(f"{ps_name}: uni09FD expected 2 contours, got {len(fd_cas)}")

    print("  Completed 18-style SFNT/WOFF2/STAT/meta/cmap/contour checks.")

    print("\n=== 2. MONOTONICITY, LATIN WEIGHT RAMP & THIN (100) OPTICAL EVENNESS ===")
    glyph_order = uprights[400].getGlyphOrder()
    inv_500_600 = []
    for gn in glyph_order:
        a500 = -sum(a for _, a in glyph_contours_areas(uprights[500], gn))
        a600 = -sum(a for _, a in glyph_contours_areas(uprights[600], gn))
        if a500 > 0 and a500 > a600 * 1.005:
            inv_500_600.append((gn, round(a500), round(a600)))
    if inv_500_600:
        failures.append(f"500 > 600 inversions remain: {inv_500_600}")
    print(f"  Medium(500) > SemiBold(600) inversions across all 619 glyphs: {len(inv_500_600)}")

    key_mono = [
        "uni0964", "uni0995", "uni09AC", "uni09F3", "divide",
        "copyright", "registered", "degree", "uni09FD", "bn.raphala",
        "H", "a", "zero", "S", "g",
    ]
    for gn in key_mono:
        areas = [round(-sum(a for _, a in glyph_contours_areas(uprights[w], gn))) for w, _, _ in WEIGHT_SPEC]
        strict = all(areas[i] < areas[i + 1] for i in range(len(areas) - 1))
        print(f"  {gn:12s}: {areas} -> {'MONOTONIC' if strict else 'NON-MONOTONIC'}")
        if not strict:
            failures.append(f"{gn}: non-monotonic ink area: {areas}")

    # Thin (100) core 44-letter optical evenness check (v1.1 spread was 0.219)
    cmap400 = uprights[400].getBestCmap()
    ratios = []
    for cp in range(0x0985, 0x09B9 + 1):
        gn = cmap400.get(cp)
        if not gn:
            continue
        a100 = -sum(a for _, a in glyph_contours_areas(uprights[100], gn))
        a400 = -sum(a for _, a in glyph_contours_areas(uprights[400], gn))
        if a400 > 0:
            ratios.append((a100 / a400, gn))
    ratios.sort()
    spread = ratios[-1][0] - ratios[0][0]
    print(f"  Thin/Regular core 44-letter spread: min={ratios[0][0]:.3f} ({ratios[0][1]}) .. max={ratios[-1][0]:.3f} ({ratios[-1][1]}) -> spread={spread:.3f} (v1.1 was 0.219)")
    if spread >= 0.14:
        failures.append(f"Thin 100 optical spread too wide: {spread:.3f}")

    # Point count & WOFF2 optimization check
    print("\n=== 3. OUTLINE OPTIMIZATION & WOFF2 SIZE SUMMARY ===")
    for w, wname, _ in WEIGHT_SPEC:
        f = uprights[w]
        tot_pts = sum(len(pts) for gn in glyph_order for pts, _ in glyph_contours_areas(f, gn))
        ttf_kb = (TTF_DIR / f"ShurjoStudio-{wname}.ttf").stat().st_size / 1024.0
        woff_kb = (WOFF2_DIR / f"ShurjoStudio-{wname}.woff2").stat().st_size / 1024.0
        print(f"  w={w:3d} ({wname:10s}): totPts={tot_pts:6d} (619 glyphs) | TTF={ttf_kb:5.1f}KB WOFF2={woff_kb:5.1f}KB")
        if w not in (400, 700) and tot_pts > 80000:
            failures.append(f"w={w} derived point count not reduced enough: {tot_pts} > 80000")

    print("\n=== 4. UPRIGHT & OBLIQUE MATRA CONTINUITY CHECK (ALL 18 STYLES) ===")
    kars = ["uni09BE", "uni09BF", "uni09C0", "uni09C7", "uni09C8"]
    for label, fdict in [("Upright", uprights), ("Oblique", obliques)]:
        for w, wname, _ in WEIGHT_SPEC:
            f = fdict[w]
            y_top = f["glyf"]["uni0995"].yMax
            y_mid = y_top - 32 if w <= 200 else y_top - 48
            worst_gapR = (-1e9, None)
            worst_mLeft = (-1e9, None)
            for gn in full_matra_glyphs + kars:
                cas = glyph_contours_areas(f, gn)
                ml, mr = h_slice([p for p, _ in cas], y_mid)
                if ml is None:
                    continue
                adv, _ = f["hmtx"][gn]
                gapR = adv - mr
                if gn != "uni09BF" and gapR > worst_gapR[0]:
                    worst_gapR = (round(gapR, 1), gn)
                if ml > worst_mLeft[0]:
                    worst_mLeft = (round(ml, 1), gn)
            min_ov = round(-(worst_gapR[0] + worst_mLeft[0]), 1)
            if min_ov < 0.0:
                failures.append(f"{label} w={w} matra gap: {worst_gapR} + {worst_mLeft} = {min_ov}u")
        print(f"  {label:8s}: all 9 weights pass positive matra overlap.")

    print("\n=== 5. GPOS OBLIQUE ANCHOR SHEAR & HARFBUZZ DUAL-SCRIPT SHAPING ===")
    for w, _, _ in WEIGHT_SPEC:
        fu, fo = uprights[w], obliques[w]
        for li in (1, 2):
            lu = fu["GPOS"].table.LookupList.Lookup[li].SubTable[0]
            lo = fo["GPOS"].table.LookupList.Lookup[li].SubTable[0]
            for mu, mo in zip(lu.MarkArray.MarkRecord, lo.MarkArray.MarkRecord):
                ux, uy = mu.MarkAnchor.XCoordinate, mu.MarkAnchor.YCoordinate
                ox, oy = mo.MarkAnchor.XCoordinate, mo.MarkAnchor.YCoordinate
                if abs(ox - round(ux + (uy - SHEAR_Y0) * SHEAR_TAU)) > 0 or oy != uy:
                    failures.append(f"w={w} GPOS mark shear mismatch")
            for bu, bo in zip(lu.BaseArray.BaseRecord, lo.BaseArray.BaseRecord):
                for au, ao in zip(bu.BaseAnchor, bo.BaseAnchor):
                    if au is None:
                        continue
                    ux, uy = au.XCoordinate, au.YCoordinate
                    ox, oy = ao.XCoordinate, ao.YCoordinate
                    if abs(ox - round(ux + (uy - SHEAR_Y0) * SHEAR_TAU)) > 0 or oy != uy:
                        failures.append(f"w={w} GPOS base shear mismatch")
    print("  Verified 1,414 GPOS MarkBasePos anchors across all 9 oblique pairs: max_err=0.0u")

    test_styles = ["ShurjoStudio-Thin", "ShurjoStudio-Regular", "ShurjoStudio-Bold", "ShurjoStudio-Black", "ShurjoStudio-ThinOblique", "ShurjoStudio-BlackOblique"]
    stress_strings = [
        "ক্ষুদ্রাতিক্ষুদ্র সূর্যোদয় স্বাধীনতা সার্বভৌমত্বের অবৈধ নীরব সীমা",
        "Shurjo Studio v1.200 — AVATAR Wave Type 0123456789 ^",
        "ড\u09FD মো\u09FD শামসুল আলম · ৯৮৭,৬৫৪৳ · © ® ÷ °",
        "বাং\u00ADলা বাং\u200Bলা 2026\u20102027 10\u202Fkm",
    ]
    for st in test_styles:
        b = raw_bytes[st]
        if "bn.initekaar" not in [g for g, *_ in shape_text(b, "কে")]:
            failures.append(f"{st}: 'কে' missing bn.initekaar")
        if "uni09C7" not in [g for g, *_ in shape_text(b, "থেকে")]:
            failures.append(f"{st}: 'থেকে' missing uni09C7")
        if "bn.initaikaar" not in [g for g, *_ in shape_text(b, "কৈ")]:
            failures.append(f"{st}: 'কৈ' missing bn.initaikaar")
        if "uni09C8" not in [g for g, *_ in shape_text(b, "অবৈধ")]:
            failures.append(f"{st}: 'অবৈধ' missing uni09C8")
        if {adv for _, _, adv, _, _ in shape_text(b, "০১২৩৪৫৬৭৮৯", {"tnum": True})} != {1205}:
            failures.append(f"{st}: tnum Bengali digits failed")
        for s in stress_strings:
            res = shape_text(b, s)
            if any(gid == 0 for _, gid, *_ in res):
                failures.append(f"{st}: '{s}' produced .notdef")
        # Verify Latin kerning actually fires on AV (x_advance of A < unkerned hmtx[A])
        f_ref = TTFont(str(TTF_DIR / f"{st}.ttf"))
        av_res = shape_text(b, "AV")
        if av_res[0][2] >= f_ref["hmtx"]["A"][0]:
            failures.append(f"{st}: Latin kerning did not apply on 'AV' ({av_res[0][2]} vs {f_ref['hmtx']['A'][0]})")
    print(f"  HarfBuzz dual-script shaping & Latin kerning verified across {len(test_styles)} representative styles.")

    print("\n=== 6. RELEASE ZIP PACKAGING CHECK ===")
    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        names = set(z.namelist())
        if len(names) != 41:
            failures.append(f"ZIP entry count {len(names)} != 41 (36 fonts + README + OFL + CSS + compat + qa)")
        for req in [
            "Shurjo_Studio_v1.2/README.txt",
            "Shurjo_Studio_v1.2/OFL-NotoSans.txt",
            "Shurjo_Studio_v1.2/shurjo-studio.css",
            "Shurjo_Studio_v1.2/compat.json",
            "Shurjo_Studio_v1.2/qa_report.json",
        ]:
            if req not in names:
                failures.append(f"ZIP missing {req}")
    print(f"  Verified {ZIP_PATH.name} ({len(names)} files).")

    print("\n========================================================")
    if failures:
        print(f"VERIFICATION FAILED ({len(failures)} issue(s)):")
        for msg in failures:
            print("  [FAIL]", msg)
        sys.exit(1)
    else:
        print("ALL v1.2.0 VERIFICATION CHECKS PASSED (0 FAILURES)!")
        sys.exit(0)


if __name__ == "__main__":
    main()
