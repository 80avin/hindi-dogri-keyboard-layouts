#!/usr/bin/env python3
"""Render keyboard-shaped layout previews (SVG + PNG) from the Linux source.

KDE's own layout preview cannot display user-installed layouts (see
"Known issues" in README.md; related KDE bug 503891), and manual screenshots
go stale whenever a key changes. This renderer therefore draws the layouts
from linux/*.xkb sources in a shape approximating a standard
pc105 keyboard -- the same kind of diagram KDE shows -- and is run by
tools/generate.py so previews are regenerated with everything else:

    python3 tools/preview.py            # docs/preview-<layout>.svg (+.png)
    python3 tools/preview.py --check    # fail if docs/preview-*.svg drifted

Keys not present in a layout (Esc row, modifiers, space) are drawn blank
as fillers. PNGs are produced when rsvg-convert is available; SVG output
is deterministic and is what --check compares. Level positions follow KDE's preview convention (verified against a
KDE screenshot): bottom-left = base (L1), top-left = Shift (L2),
bottom-right = AltGr (L3), top-right = AltGr+Shift (L4).
"""
import argparse
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import META, KEYMAP, heliboard_label, load_layouts, ROOT

U = 56        # px per 1u key width/height
GAP = 5
PAD = 12
FH = 34       # function-row height

# (key-name or None, width in units, filler label) per row, ~15u wide.
def build_rows():
    # 1 (Esc) + 1 (gap) + 4 + 0.5 (gap) + 4 + 0.5 (gap) + 4 = 15u exactly,
    # so F12 ends flush with the rows below.
    fn = [("ESC", 1, "Esc"), (None, 1, "")]
    for gi, group in enumerate((("F1", "F2", "F3", "F4"), ("F5", "F6", "F7", "F8"),
                                ("F9", "F10", "F11", "F12"))):
        fn += [(None, 1, f) for f in group]
        if gi < 2:
            fn += [(None, 0.5, "")]
    rows = [
        fn,
        [("TLDE", 1, "")] + [(f"AE{i:02d}", 1, "") for i in range(1, 13)]
        + [(None, 2, "Backspace")],
        [(None, 1.5, "Tab")]
        + [(f"AD{i:02d}", 1, "") for i in range(1, 13)]
        + [("BKSL", 1.5, "")],
        [(None, 1.75, "Caps")]
        + [(f"AC{i:02d}", 1, "") for i in range(1, 12)]
        + [(None, 2.25, "Enter")],
        [(None, 2.25, "Shift")]
        + [(f"AB{i:02d}", 1, "") for i in range(1, 11)]
        + [(None, 2.75, "Shift")],
        [(None, 1.25, "Ctrl"), (None, 1.25, "Win"), (None, 1.25, "Alt"),
         (None, 6, "Space"),
         (None, 1.25, "AltGr"), (None, 1.25, "Win"), (None, 1.25, "Menu"),
         (None, 1.5, "Ctrl")],  # 3x1.25 + 6 + 3x1.25 + 1.5 = 15u exactly
    ]
    return rows


ROWS = build_rows()


def display_char(cp):
    if cp is None:
        return ""
    return heliboard_label(cp)[0]


def render(name, keys):
    title = META.get(name, {}).get("title", name)
    rows = ROWS
    width = int(PAD * 2 + 15 * (U + GAP) - GAP)
    rows_h = FH + len(rows[1:]) * (U + GAP) - GAP
    # Footer band: mini-key legend (bottom-left) + optional ZWJ note (right).
    height = int(PAD + 30 + rows_h + 88)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" '
        f'font-family="Noto Serif Dogra, Noto Sans Devanagari, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#ececec"/>',
        f'<text x="{PAD}" y="{PAD + 18}" font-size="17" font-weight="bold" '
        f'fill="#222">{escape(title)} ({escape(name)})</text>',
        "",
    ]
    # (level index, dx fraction from left, dy from top, font size, anchor)
    spots = [(0, 0.08, None, 26, "start"), (1, 0.08, 20, 15, "start"),
             (2, 0.92, None, 20, "end"), (3, 0.92, 20, 15, "end")]
    y = PAD + 30
    for ri, row in enumerate(rows):
        kh = FH if ri == 0 else U
        xu = 0.0  # position in units; px = PAD + xu*(U+GAP), width = wu*(U+GAP)-GAP
        for key, wu, filler in row:
            x = PAD + xu * (U + GAP)
            kw = wu * (U + GAP) - GAP
            if key is not None and key in keys and any(c is not None for c in keys[key]):
                levels = keys[key]
                out.append(f'<rect x="{x:.0f}" y="{y}" width="{kw:.0f}" height="{kh}" '
                           f'rx="5" fill="#ffffff" stroke="#8a8a8a"/>')
                if ri > 0:
                    for lvl, fx, dy, fs, anchor in spots:
                        txt = display_char(levels[lvl])
                        if txt.startswith("◌"):
                            fs = int(fs * 0.72)
                        if txt in ("ZWJ", "ZWNJ"):
                            fs = min(fs, 13)
                        if txt:
                            yy = y + dy if dy is not None else y + kh - 9
                            out.append(
                                f'<text x="{x + fx * kw:.0f}" y="{yy}" font-size="{fs}" '
                                f'text-anchor="{anchor}" fill="#222">{escape(txt)}</text>')
            elif key is not None:
                # Defined-but-void key (e.g. doi AD01) or missing key:
                # grey placeholder so the grid does not look broken.
                out.append(f'<rect x="{x:.0f}" y="{y}" width="{kw:.0f}" height="{kh}" '
                           f'rx="5" fill="#dcdcdc" stroke="#a8a8a8"/>')
                label = "\u2205" if key in keys else ""
                if label and kh > 40:
                    out.append(
                        f'<text x="{x + kw / 2:.0f}" y="{y + kh / 2 + 6:.0f}" '
                        f'font-size="16" text-anchor="middle" fill="#999999">{label}</text>')
            elif filler:
                out.append(f'<rect x="{x:.0f}" y="{y}" width="{kw:.0f}" height="{kh}" '
                           f'rx="5" fill="#dcdcdc" stroke="#a8a8a8"/>')
                fs = 11 if kh > 40 else 9
                out.append(
                    f'<text x="{x + kw / 2:.0f}" y="{y + kh / 2 + 4:.0f}" font-size="{fs}" '
                    f'text-anchor="middle" fill="#777">{escape(filler)}</text>')
            xu += wu
        y += kh + GAP
    # Footer: graphical mini-key legend (bottom-left), separated from the
    # real keyboard by a hairline so it does not read as part of the layout.
    # Hints sit left/right of the 1u mini key with horizontal arrows;
    # modifiers are <kbd>-style keycaps (AltGr+Shift = two keycaps joined
    # by '+'), while "base" is plain text (no key pressed).
    lab = 'font-weight="600" fill="#7a7a7a"'
    val = 'fill="#111111"'
    sep_y = PAD + 30 + rows_h + 6
    kx, kwd, khd = PAD + 86, 64, 46
    ky = PAD + 30 + rows_h + 18

    def kbd(x, y, w, label):
        return [
            f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="4" '
            f'fill="#ffffff" stroke="#8a8a8a"/>',
            f'<text x="{x + w / 2:.0f}" y="{y + 13}" font-size="11" {val} '
            f'font-weight="600" text-anchor="middle">{label}</text>',
        ]

    out += [
        f'<line x1="{PAD}" y1="{sep_y}" x2="{width - PAD}" y2="{sep_y}" '
        f'stroke="#cccccc" stroke-width="1"/>',
        '<defs><marker id="arr" viewBox="0 0 6 6" refX="5" refY="3" '
        'markerWidth="5" markerHeight="5" orient="auto">'
        '<path d="M0,0 L6,3 L0,6 z" fill="#888888"/></marker></defs>',
        f'<rect x="{kx}" y="{ky}" width="{kwd}" height="{khd}" rx="6" '
        f'fill="#ffffff" stroke="#8a8a8a"/>',
        # corner sample chars: TL=Shift(A) TR=AltGr+Shift(A-grave)
        # BL=base(a) BR=AltGr(a-grave); base drawn largest, as on real keys
        f'<text x="{kx + 7}" y="{ky + 16}" font-size="13" fill="#222222">A</text>',
        f'<text x="{kx + kwd - 7}" y="{ky + 16}" font-size="12" '
        f'text-anchor="end" fill="#222222">\u00c0</text>',
        f'<text x="{kx + 7}" y="{ky + khd - 7}" font-size="21" fill="#222222">a</text>',
        f'<text x="{kx + kwd - 7}" y="{ky + khd - 7}" font-size="16" '
        f'text-anchor="end" fill="#222222">\u00e0</text>',
        # left hints: Shift keycap (top), plain "base" (bottom)
        f'<line x1="{kx - 16}" y1="{ky + 12}" x2="{kx - 3}" y2="{ky + 12}" '
        f'stroke="#888888" stroke-width="1" marker-end="url(#arr)"/>',
        f'<line x1="{kx - 16}" y1="{ky + khd - 12}" x2="{kx - 3}" '
        f'y2="{ky + khd - 12}" stroke="#888888" stroke-width="1" marker-end="url(#arr)"/>',
        f'<text x="{kx - 20}" y="{ky + khd - 8}" font-size="11" {val} '
        f'font-weight="600" text-anchor="end">base</text>',
        # right hints: AltGr+Shift = two keycaps joined by '+', below AltGr
        f'<line x1="{kx + kwd + 14}" y1="{ky + 12}" x2="{kx + kwd + 3}" '
        f'y2="{ky + 12}" stroke="#888888" stroke-width="1" marker-end="url(#arr)"/>',
        f'<line x1="{kx + kwd + 14}" y1="{ky + khd - 12}" x2="{kx + kwd + 3}" '
        f'y2="{ky + khd - 12}" stroke="#888888" stroke-width="1" marker-end="url(#arr)"/>',
    ]
    W=36
    out += kbd(kx - W - 16, ky + 3, W, "Shift")
    out += kbd(kx + kwd + 16, ky + 3, W, "AltGr")
    out += kbd(kx + kwd + W + 30, ky + 3, W, "Shift")
    out += [f'<text x="{kx + kwd + W + 23}" y="{ky + 16}" font-size="11" '
            f'fill="#666666" text-anchor="middle">+</text>']
    out += kbd(kx + kwd + 16, ky + khd - 21, W, "AltGr")
    def joiner_note(cp):
        for kname, levels in keys.items():
            if cp in levels:
                lvl = levels.index(cp) + 1
                vk = KEYMAP.get(kname, (None, kname))[1]
                mod = {1: "", 2: "Shift+", 3: "AltGr+", 4: "AltGr+Shift+"}[lvl]
                return f"{mod}{vk}"
        return None

    zwj_at, zwnj_at = joiner_note(0x200D), joiner_note(0x200C)
    if zwj_at and zwnj_at:
        if any(cp is not None and 0x11800 <= cp <= 0x1184F
               for levels in keys.values() for cp in levels):
            # Dogra is supplementary-plane: \U (8 hex digits), not \u.
            # Noto Serif Dogra has no half forms, so virama+ZWJ+C renders
            # with a visible halant like ZWNJ; show the joined result instead.
            ex_zwj = "\U0001180A\U00011839\U00011828"   # ka+virama+ssa -> conjunct
            ex_zwnj = "\U0001180A\U00011839\u200C\U00011828"  # +ZWNJ -> halant visible
        else:
            ex_zwj = "\u0915\u094d\u200d\u0937"    # ka+virama+ZWJ+ssa -> joined
            ex_zwnj = "\u0915\u094d\u200c\u0937"   # ka+virama+ZWNJ+ssa -> halant visible
        out += [
            f'<text x="{width - PAD}" y="{ky + 14}" font-size="11" '
            f'text-anchor="end" xml:space="preserve"><tspan {lab}>ZWJ ({zwj_at}):</tspan>'
            f'<tspan {val}>\u00a0force join\u00a0\u2192\u00a0</tspan>'
            f'<tspan {val} font-size="14" font-weight="600">{escape(ex_zwj)}</tspan></text>',
            f'<text x="{width - PAD}" y="{ky + 32}" font-size="11" '
            f'text-anchor="end" xml:space="preserve"><tspan {lab}>ZWNJ ({zwnj_at}):</tspan>'
            f'<tspan {val}>\u00a0prevent join\u00a0\u2192\u00a0</tspan>'
            f'<tspan {val} font-size="14" font-weight="600">{escape(ex_zwnj)}</tspan></text>',
        ]
    out += ["</svg>", ""]
    return "\n".join(out)


def write_png(svg_path):
    exe = shutil.which("rsvg-convert")
    if not exe:
        print("warning: rsvg-convert not found; PNG preview not regenerated",
              file=sys.stderr)
        return False
    png_path = svg_path.with_suffix(".png")
    r = subprocess.run([exe, "-w", "1600", "-o", str(png_path), str(svg_path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"warning: PNG conversion failed for {png_path.name}: "
              f"{r.stderr.strip()}", file=sys.stderr)
        return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="fail if preview SVGs drifted or PNGs are missing")
    args = ap.parse_args()
    layouts = load_layouts()
    drift = []
    for name, keys in layouts.items():
        svg = render(name, keys)
        dest = ROOT / "docs" / f"preview-{name}.svg"
        png = dest.with_suffix(".png")
        if args.check:
            if not dest.exists() or dest.read_text(encoding="utf-8") != svg:
                drift.append(str(dest.relative_to(ROOT)))
            if not png.exists() or png.stat().st_size == 0:
                drift.append(str(png.relative_to(ROOT)) + " (missing/empty)")
            continue
        dest.write_text(svg, encoding="utf-8")
        note = " (+png)" if write_png(dest) else ""
        print(f"wrote {dest.relative_to(ROOT)}{note}")
    if args.check:
        if drift:
            print("preview drift (re-run tools/preview.py):", file=sys.stderr)
            for d in drift:
                print(" -", d, file=sys.stderr)
            return 1
        print("previews up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
