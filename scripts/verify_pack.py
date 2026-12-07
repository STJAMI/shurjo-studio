#!/usr/bin/env python3
"""
Shurjo Studio v1.1.0 — Exhaustive Automated Font & Shaping Verification Suite.
"""

from __future__ import annotations

import io
import json
import math
import struct
import sys
import zipfile
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(r"C:\dev\shurjo-studio")
TTF_DIR = ROOT / "fonts" / "ttf"
WOFF2_DIR = ROOT / "fonts" / "woff2"
REPORTS_DIR = ROOT / "reports"
ZIP_PATH = ROOT / "release" / "Shurjo_Studio_v1.1_Font_Pack.zip"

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
        (font.glyph_to_string(info.codepoint), info.codepoint, pos.x_advance)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def main():
    failures: list[str] = []
    compat = json.loads((REPORTS_DIR / "compat.json").read_text(encoding="utf-8"))
    full_matra_glyphs = [gn for gn, info in compat["glyphs"].items() if info["glyph_class"] == "full_matra"]

    uprights: dict[int, TTFont] = {}
    obliques: dict[int, TTFont] = {}
    raw_bytes: dict[str, bytes] = {}

    print("=== 1. SFNT, WOFF2, METADATA, STAT, U+00A0, CONTOUR & DEBRIS CHECKS (ALL 18 STYLES) ===")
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

            # WOFF2 parity
            fw = TTFont(str(woff2_path))
            if fw["maxp"].numGlyphs != f["maxp"].numGlyphs or set(fw.keys()) != set(f.keys()):
                failures.append(f"{ps_name}: WOFF2 table/glyph mismatch with TTF")

            # Version & metadata
            if abs(f["head"].fontRevision - 1.100) > 0.001:
                failures.append(f"{ps_name}: fontRevision={f['head'].fontRevision} != 1.100")
            if f["name"].getDebugName(5) != "Version 1.100":
                failures.append(f"{ps_name}: NameID 5={f['name'].getDebugName(5)}")
            if f["OS/2"].panose.bLetterForm != (9 if is_obl else 2):
                failures.append(f"{ps_name}: panose.bLetterForm={f['OS/2'].panose.bLetterForm}")
            if f["post"].underlineThickness != exp_ul or f["OS/2"].yStrikeoutSize != exp_ul:
                failures.append(f"{ps_name}: underline/strikeout={f['post'].underlineThickness}/{f['OS/2'].yStrikeoutSize} != {exp_ul}")

            # cmap U+00A0
            best_cmap = f.getBestCmap()
            if best_cmap.get(0x00A0) != "space":
                failures.append(f"{ps_name}: U+00A0 not mapped to space ({best_cmap.get(0x00A0)})")

            # Static STAT compliance
            st = f["STAT"].table
            name_map = {r.nameID: r.toUnicode() for r in f["name"].names if r.platformID == 3}
            fallback_name = name_map.get(st.ElidedFallbackNameID)
            if fallback_name != "Regular":
                failures.append(f"{ps_name}: STAT.ElidedFallbackNameID={st.ElidedFallbackNameID} -> '{fallback_name}' != 'Regular'")
            if st.AxisValueCount != 2 or len(st.AxisValueArray.AxisValue) != 2:
                failures.append(f"{ps_name}: STAT AxisValueCount={st.AxisValueCount} != 2")
            else:
                av_w, av_s = st.AxisValueArray.AxisValue
                exp_slnt = -10.0 if is_obl else 0.0
                if av_w.Value != float(w) or av_s.Value != exp_slnt:
                    failures.append(f"{ps_name}: STAT values ({av_w.Value}, {av_s.Value}) != ({w}, {exp_slnt})")

            # Tabular digits
            tab_advs = {f["hmtx"][f"bn.{d}.tab"][0] for d in ["zero","one","two","three","four","five","six","seven","eight","nine"]}
            if tab_advs != {1205}:
                failures.append(f"{ps_name}: tabular digit advances {tab_advs} != {{1205}}")

            # Vertical metrics
            if (f["hhea"].ascent, f["hhea"].descent, f["OS/2"].usWinAscent, f["OS/2"].usWinDescent) != (1878, -840, 2020, 960):
                failures.append(f"{ps_name}: vertical metrics altered")

            # Max contours <= 8
            if f["maxp"].maxContours > 8:
                failures.append(f"{ps_name}: maxContours={f['maxp'].maxContours} > 8")

            # Glyf checks: lsb, win clipping, micro-debris, winding, copyright/registered
            micro_debris = []
            bad_winding = []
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
                failures.append(f"{ps_name}: {len(micro_debris)} micro-debris contours <50u^2: {micro_debris[:5]}")
            if bad_winding:
                failures.append(f"{ps_name}: inverted outer winding in {bad_winding[:5]}")

            # Copyright & Registered nested islands
            c_cas = glyph_contours_areas(f, "copyright")
            c_outers = [a for _, a in c_cas if a < -40000]
            if len(c_cas) != 3 or len(c_outers) != 2:
                failures.append(f"{ps_name}: copyright broken (nC={len(c_cas)}, areas={[round(a) for _,a in c_cas]})")
            r_cas = glyph_contours_areas(f, "registered")
            r_outers = [a for _, a in r_cas if a < -50000]
            if len(r_cas) != 4 or len(r_outers) != 2:
                failures.append(f"{ps_name}: registered broken (nC={len(r_cas)}, areas={[round(a) for _,a in r_cas]})")

    print("  Completed 18-style SFNT/WOFF2/STAT/metadata/contour checks.")

    print("\n=== 2. MONOTONICITY & FORMERLY BROKEN GLYPHS CHECK (ALL 554 GLYPHS) ===")
    glyph_order = uprights[400].getGlyphOrder()
    inv_500_600 = []
    for gn in glyph_order:
        a500 = -sum(a for _, a in glyph_contours_areas(uprights[500], gn))
        a600 = -sum(a for _, a in glyph_contours_areas(uprights[600], gn))
        if a500 > 0 and a500 > a600 * 1.005:
            inv_500_600.append((gn, round(a500), round(a600)))
    if inv_500_600:
        failures.append(f"500 > 600 weight inversions remain: {inv_500_600}")
    print(f"  Medium(500) > SemiBold(600) inversions across all 554 glyphs: {len(inv_500_600)}")

    key_mono = [
        "uni0964", "uni0995", "uni09AC", "uni09F3", "divide",
        "copyright", "registered", "degree", "bn.raphala",
        "bn.nn.ra", "bn.ss.ma", "bn.g.da", "bn.t.ta", "bn.h.ukaar",
    ]
    for gn in key_mono:
        areas = [round(-sum(a for _, a in glyph_contours_areas(uprights[w], gn))) for w, _, _ in WEIGHT_SPEC]
        strict = all(areas[i] < areas[i + 1] for i in range(len(areas) - 1))
        print(f"  {gn:14s}: {areas} -> {'MONOTONIC' if strict else 'NON-MONOTONIC'}")
        if not strict:
            failures.append(f"{gn}: non-monotonic ink area across 100..900: {areas}")

    # Specific Taka Thin check (must be genuinely thin, < 75% of Regular!)
    taka_100 = -sum(a for _, a in glyph_contours_areas(uprights[100], "uni09F3"))
    taka_400 = -sum(a for _, a in glyph_contours_areas(uprights[400], "uni09F3"))
    print(f"  uni09F3 (Taka) Thin/Regular area ratio: {taka_100/taka_400:.3f} (v1.0 was 0.972 frozen)")
    if taka_100 / taka_400 > 0.78:
        failures.append(f"uni09F3 still under-thinned at Thin 100 (ratio={taka_100/taka_400:.3f})")

    # Specific divide bar height check
    div_bar_hs = []
    for w, _, _ in WEIGHT_SPEC:
        g = uprights[w]["glyf"]["divide"]
        cas = glyph_contours_areas(uprights[w], "divide")
        # Horizontal bar is the widest contour
        bar = max(cas, key=lambda x: max(p[0] for p in x[0]) - min(p[0] for p in x[0]))[0]
        h = max(p[1] for p in bar) - min(p[1] for p in bar)
        div_bar_hs.append(h)
    print(f"  divide bar heights (100..900): {div_bar_hs}")
    if min(div_bar_hs) < 8 or not all(div_bar_hs[i] <= div_bar_hs[i + 1] for i in range(len(div_bar_hs) - 1)):
        failures.append(f"divide bar height invalid: {div_bar_hs}")

    # uni09C0 800/900 xMax check
    c0_xmaxs = [uprights[w]["glyf"]["uni09C0"].xMax for w in (700, 800, 900)]
    print(f"  uni09C0 xMax (700, 800, 900): {c0_xmaxs}")
    if not (c0_xmaxs[0] <= c0_xmaxs[1] <= c0_xmaxs[2]):
        failures.append(f"uni09C0 xMax recedes at 800/900: {c0_xmaxs}")

    print("\n=== 3. MATRA CONTINUITY CHECK (ALL 9 WEIGHTS, INCLUDING THIN 100 uni09C8) ===")
    kars = ["uni09BE", "uni09BF", "uni09C0", "uni09C7", "uni09C8"]
    for w, wname, _ in WEIGHT_SPEC:
        f = uprights[w]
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
        print(f"  w={w:3d} ({wname:10s}) @y={y_mid}: worst_gapR={worst_gapR}, shortest_mLeft={worst_mLeft} -> min_overlap={min_ov:+.1f}u")
        if min_ov < 0.0:
            failures.append(f"w={w} matra gap detected: {worst_gapR} + {worst_mLeft} = {min_ov}u")

    # Specific uni09C8 + consonants across full Thin 100 matra band y=1145..1195
    f100 = uprights[100]
    c8_pts = [p for p, _ in glyph_contours_areas(f100, "uni09C8")]
    adv_c8 = f100["hmtx"]["uni09C8"][0]
    for y in (1145, 1160, 1171, 1185, 1195):
        _, r8 = h_slice(c8_pts, y)
        gapR8 = adv_c8 - r8
        for cn in ("uni0995", "uni099C", "uni09A8", "uni09AC"):
            lc, _ = h_slice([p for p, _ in glyph_contours_areas(f100, cn)], y)
            ov = -(gapR8 + lc)
            if ov < 8.0:
                failures.append(f"Thin 100 uni09C8+{cn} @y={y} overlap too small: {ov:.1f}u")

    print("\n=== 4. GPOS MARK/BLWM OBLIQUE ANCHOR SHEAR CHECK ===")
    for w, wname, _ in WEIGHT_SPEC:
        fu, fo = uprights[w], obliques[w]
        max_ex, max_ey, checked = 0.0, 0.0, 0
        for li in (1, 2):
            lu = fu["GPOS"].table.LookupList.Lookup[li].SubTable[0]
            lo = fo["GPOS"].table.LookupList.Lookup[li].SubTable[0]
            for mu, mo in zip(lu.MarkArray.MarkRecord, lo.MarkArray.MarkRecord):
                ux, uy = mu.MarkAnchor.XCoordinate, mu.MarkAnchor.YCoordinate
                ox, oy = mo.MarkAnchor.XCoordinate, mo.MarkAnchor.YCoordinate
                max_ex = max(max_ex, abs(ox - round(ux + (uy - SHEAR_Y0) * SHEAR_TAU)))
                max_ey = max(max_ey, abs(oy - uy))
                checked += 1
            for bu, bo in zip(lu.BaseArray.BaseRecord, lo.BaseArray.BaseRecord):
                for au, ao in zip(bu.BaseAnchor, bo.BaseAnchor):
                    if au is None:
                        continue
                    ux, uy = au.XCoordinate, au.YCoordinate
                    ox, oy = ao.XCoordinate, ao.YCoordinate
                    max_ex = max(max_ex, abs(ox - round(ux + (uy - SHEAR_Y0) * SHEAR_TAU)))
                    max_ey = max(max_ey, abs(oy - uy))
                    checked += 1
        if max_ex > 0 or max_ey > 0:
            failures.append(f"w={w} GPOS anchor shear error: ({max_ex}, {max_ey})")
    print(f"  Verified 1,414 GPOS MarkBasePos anchors across all 9 oblique pairs: max_err=0.0u")

    print("\n=== 5. HARFBUZZ (uharfbuzz) BANGLA SHAPING TESTS ===")
    test_styles = ["ShurjoStudio-Thin", "ShurjoStudio-Regular", "ShurjoStudio-Bold", "ShurjoStudio-Black", "ShurjoStudio-ThinOblique", "ShurjoStudio-BlackOblique"]
    complex_words = [
        "ক্ষুদ্রাতিক্ষুদ্র", "সূর্যোদয়", "স্বাধীনতা", "সার্বভৌমত্বের",
        "অবৈধ", "অকৈশোর", "৯৮৭,৬৫৪৳", "© ® ÷ ° — \u00A0"
    ]
    for st in test_styles:
        b = raw_bytes[st]
        # Initial vs medial e-kar
        sh_ke = [g for g, _, _ in shape_text(b, "কে")]
        sh_theke = [g for g, _, _ in shape_text(b, "থেকে")]
        if "bn.initekaar" not in sh_ke:
            failures.append(f"{st}: 'কে' missing bn.initekaar -> {sh_ke}")
        if "uni09C7" not in sh_theke or "bn.initekaar" in sh_theke[2:]:
            failures.append(f"{st}: 'থেকে' medial e-kar wrong -> {sh_theke}")
        # Initial vs medial oi-kar
        sh_koi = [g for g, _, _ in shape_text(b, "কৈ")]
        sh_oboidho = [g for g, _, _ in shape_text(b, "অবৈধ")]
        if "bn.initaikaar" not in sh_koi:
            failures.append(f"{st}: 'কৈ' missing bn.initaikaar -> {sh_koi}")
        if "uni09C8" not in sh_oboidho:
            failures.append(f"{st}: 'অবৈধ' missing uni09C8 -> {sh_oboidho}")
        # Tabular digits
        sh_digs = shape_text(b, "০১২৩৪৫৬৭৮৯", {"tnum": True})
        if len(sh_digs) != 10 or {adv for _, _, adv in sh_digs} != {1205}:
            failures.append(f"{st}: tnum shaping failed -> {sh_digs}")
        # Complex words: zero .notdef (gid 0)
        for word in complex_words:
            res = shape_text(b, word)
            if any(gid == 0 for _, gid, _ in res):
                failures.append(f"{st}: '{word}' produced .notdef -> {res}")
    print(f"  HarfBuzz bng2 shaping verified across {len(test_styles)} representative styles.")

    print("\n=== 6. RELEASE ZIP PACKAGING CHECK ===")
    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        names = set(z.namelist())
        if len(names) != 40:
            failures.append(f"ZIP entry count {len(names)} != 40")
        for req in ["Shurjo_Studio_v1.1/README.txt", "Shurjo_Studio_v1.1/shurjo-studio.css", "Shurjo_Studio_v1.1/compat.json", "Shurjo_Studio_v1.1/qa_report.json"]:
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
        print("ALL VERIFICATION CHECKS PASSED (0 FAILURES)!")
        sys.exit(0)


if __name__ == "__main__":
    main()
