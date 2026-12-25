#!/usr/bin/env python3
"""Generate Windows (.klc) and HeliBoard layouts from the Linux XKB layout.

Single source of truth: linux/hin-wx-ext.xkb + linux/doi-Dogr-wx.xkb
Edit that file, re-run this script, commit all outputs together.

    python3 tools/generate.py            # regenerate windows/ + heliboard/
    python3 tools/generate.py --check    # verify coverage, fail on drift

Level mapping
    Linux L1 (base)        -> KLC col 0  (ShiftState 0)   / HeliBoard unshifted
    Linux L2 (Shift)       -> KLC col 1  (ShiftState 1)   / HeliBoard shifted
    Linux L3 (AltGr)       -> KLC col 6  (Ctrl+Alt)       / HeliBoard popup
    Linux L4 (AltGr+Shift) -> KLC col 7  (Shift+Ctrl+Alt)/ HeliBoard popup
Windows has no Right-Alt level in a .klc LAYOUT table; Ctrl+Alt is the
physical equivalent used by WX-plus and other AltGr layouts.

Supplementary-plane characters (Dogra, U+11800+) do not fit in a single
KLC LAYOUT cell (one UTF-16 code unit). They are written as the full
codepoint (e.g. 11819) and, for the AltGr columns, also as surrogate-pair
LIGATURE entries -- see README.md "Windows" for the MSKLC caveat.
"""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_FILES = [ROOT / "linux" / "hin-wx-ext.xkb",
                ROOT / "linux" / "doi-Dogr-wx.xkb"]


def load_layouts():
    """Parse all per-layout Linux source files (single source of truth)."""
    return parse_xkb("\n".join(f.read_text(encoding="utf-8") for f in SOURCE_FILES))

# --- keysym name -> codepoint, for the ASCII keysyms used in the source ---
KEYSYM_CP = {
    "space": 0x20, "exclam": 0x21, "quotedbl": 0x22, "numbersign": 0x23,
    "dollar": 0x24, "percent": 0x25, "ampersand": 0x26, "apostrophe": 0x27,
    "parenleft": 0x28, "parenright": 0x29, "asterisk": 0x2A, "plus": 0x2B,
    "comma": 0x2C, "minus": 0x2D, "period": 0x2E, "slash": 0x2F,
    "semicolon": 0x3B, "less": 0x3C, "equal": 0x3D, "greater": 0x3E,
    "question": 0x3F, "at": 0x40, "bracketleft": 0x5B, "backslash": 0x5C,
    "bracketright": 0x5D, "asciicircum": 0x5E, "underscore": 0x5F,
    "grave": 0x60, "braceleft": 0x7B, "bar": 0x7C, "braceright": 0x7D,
    "asciitilde": 0x7E, "colon": 0x3A,
    "RupeeSign": 0x20A8, "rupees": 0x20B9,
}

# Physical key -> (scan code, VK name) for .klc LAYOUT rows.
KEYMAP = {
    "TLDE": ("29", "OEM_3"), "AE01": ("02", "1"), "AE02": ("03", "2"),
    "AE03": ("04", "3"), "AE04": ("05", "4"), "AE05": ("06", "5"),
    "AE06": ("07", "6"), "AE07": ("08", "7"), "AE08": ("09", "8"),
    "AE09": ("0a", "9"), "AE10": ("0b", "0"), "AE11": ("0c", "OEM_MINUS"),
    "AE12": ("0d", "OEM_PLUS"),
    "AD01": ("10", "Q"), "AD02": ("11", "W"), "AD03": ("12", "E"),
    "AD04": ("13", "R"), "AD05": ("14", "T"), "AD06": ("15", "Y"),
    "AD07": ("16", "U"), "AD08": ("17", "I"), "AD09": ("18", "O"),
    "AD10": ("19", "P"), "AD11": ("1a", "OEM_4"), "AD12": ("1b", "OEM_6"),
    "BKSL": ("2b", "OEM_5"),
    "AC01": ("1e", "A"), "AC02": ("1f", "S"), "AC03": ("20", "D"),
    "AC04": ("21", "F"), "AC05": ("22", "G"), "AC06": ("23", "H"),
    "AC07": ("24", "J"), "AC08": ("25", "K"), "AC09": ("26", "L"),
    "AC10": ("27", "OEM_1"), "AC11": ("28", "OEM_7"),
    "AB01": ("2c", "Z"), "AB02": ("2d", "X"), "AB03": ("2e", "C"),
    "AB04": ("2f", "V"), "AB05": ("30", "B"), "AB06": ("31", "N"),
    "AB07": ("32", "M"), "AB08": ("33", "OEM_COMMA"),
    "AB09": ("34", "OEM_PERIOD"), "AB10": ("35", "OEM_2"),
}
# .klc row order (follows the WX-plus reference layout).
KLC_ORDER = [
    "AE01", "AE02", "AE03", "AE04", "AE05", "AE06", "AE07", "AE08", "AE09",
    "AE10", "AE11", "AE12",
    "AD01", "AD02", "AD03", "AD04", "AD05", "AD06", "AD07", "AD08", "AD09",
    "AD10", "AD11", "AD12",
    "AC01", "AC02", "AC03", "AC04", "AC05", "AC06", "AC07", "AC08", "AC09",
    "AC10", "AC11", "TLDE", "BKSL",
    "AB01", "AB02", "AB03", "AB04", "AB05", "AB06", "AB07", "AB08", "AB09",
    "AB10",
]
# HeliBoard rows: number row, then the three letter rows as on a phone.
HELI_ROWS = [
    ["AE01", "AE02", "AE03", "AE04", "AE05", "AE06", "AE07", "AE08", "AE09",
     "AE10", "AE11", "AE12"],
    ["AD01", "AD02", "AD03", "AD04", "AD05", "AD06", "AD07", "AD08", "AD09",
     "AD10", "AD11", "AD12", "BKSL"],
    ["AC01", "AC02", "AC03", "AC04", "AC05", "AC06", "AC07", "AC08", "AC09",
     "AC10", "AC11"],
    ["AB01", "AB02", "AB03", "AB04", "AB05", "AB06", "AB07", "AB08", "AB09",
     "AB10"],
]

META = {
    "hin-wx-ext": {
        "kbd": "HI_WXEXT", "title": "Hindi Wx-ext",
        "localename": "hi-IN", "localeid": "00000439",
        "description": "Hindi (Wx, extended)", "langname": "Hindi (India)",
    },
    "doi-Dogr-wx": {
        "kbd": "DOI_DOGRWX", "title": "Dogri Dogra Wx",
        "localename": "hi-IN", "localeid": "00000439",
        "description": "Dogri (Dogra, phonetic)", "langname": "Dogri (India)",
    },
}

# Expected EXT set for hin-wx-ext: hin-kagapa minus hin-wx, computed from
# /usr/share/X11/xkb/symbols/in (see docs/hin-wx-ext-chars.md).
EXPECTED_EXT = {
    0x090D, 0x090E, 0x0911, 0x0912, 0x0929, 0x0931, 0x0934, 0x0945, 0x0946,
    0x0949, 0x094A, 0x0951, 0x0952, 0x0958, 0x0959, 0x095A, 0x095B, 0x095C,
    0x095D, 0x095E, 0x095F, 0x0970, 0x0972, 0x1CF2, 0x1CF3, 0x1CF5, 0x1CF6,
    0x200C, 0x200D, 0x201C, 0x201D, 0x20A8,
}
# Pinned hin-wx codepoint set (from system symbols/in at authoring time).
# The coverage check uses this in-repo reference, never a live system file,
# so generation does not depend on the build machine's xkb-data version.
EXPECTED_WX = frozenset({
    0x0021, 0x0022, 0x0023, 0x0024, 0x0025, 0x0026, 0x0027, 0x0028, 0x0029, 0x002A, 0x002B, 0x002C,
    0x002D, 0x002E, 0x002F, 0x0032, 0x0033, 0x003A, 0x003B, 0x003C, 0x003D, 0x003E, 0x003F, 0x0040,
    0x005B, 0x005C, 0x005D, 0x005E, 0x005F, 0x0060, 0x007B, 0x007C, 0x007D, 0x007E, 0x0901, 0x0902,
    0x0903, 0x0905, 0x0906, 0x0907, 0x0908, 0x0909, 0x090A, 0x090B, 0x090C, 0x090F, 0x0910, 0x0913,
    0x0914, 0x0915, 0x0916, 0x0917, 0x0918, 0x0919, 0x091A, 0x091B, 0x091C, 0x091D, 0x091E, 0x091F,
    0x0920, 0x0921, 0x0922, 0x0923, 0x0924, 0x0925, 0x0926, 0x0927, 0x0928, 0x092A, 0x092B, 0x092C,
    0x092D, 0x092E, 0x092F, 0x0930, 0x0932, 0x0933, 0x0935, 0x0936, 0x0937, 0x0938, 0x0939, 0x093C,
    0x093D, 0x093E, 0x093F, 0x0940, 0x0941, 0x0942, 0x0943, 0x0944, 0x0947, 0x0948, 0x094B, 0x094C,
    0x094D, 0x0950, 0x0960, 0x0962, 0x0964, 0x0965, 0x0966, 0x0967, 0x0968, 0x0969, 0x096A, 0x096B,
    0x096C, 0x096D, 0x096E, 0x096F, 0x20B9,
})
# Every assigned Dogra codepoint (U+11800..U+1183B; the block runs to U+1184F).
EXPECTED_DOGRA = set(range(0x11800, 0x1183C))
# Devanagari digits (Dogra has no digit codepoints), dandas, rupee,
# and the script-independent ZWJ/ZWNJ.
DOGRA_ALLOWED_EXTRA = set(range(0x0966, 0x0970)) | {
    0x20B9, 0x0964, 0x0965, 0x200C, 0x200D}


def keysym_to_cp(token, strict=True):
    token = token.strip()
    if token in ("VoidSymbol", "NoSymbol"):
        return None
    m = re.fullmatch(r"U\+?([0-9A-Fa-f]{4,6})", token)
    if m:
        v = int(m.group(1), 16)
        if v > 0x10FFFF or 0xD800 <= v <= 0xDFFF:
            if strict:
                raise ValueError(f"invalid Unicode codepoint in keysym {token!r}")
            return None
        return v
    if re.fullmatch(r"0x[0-9A-Fa-f]+", token):
        v = int(token, 16)
        return v - 0x1000000 if v >= 0x1000000 else v
    if len(token) == 1:
        return ord(token)
    if token in KEYSYM_CP:
        return KEYSYM_CP[token]
    if strict:
        raise ValueError(f"unknown keysym {token!r}")
    return None


def _strip_comments(text):
    """Remove // and /* */ comments occurring outside "..." strings."""
    out, i, n = [], 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if c == '"':
                in_str = False
            i += 1; continue
        if c == '"':
            in_str = True; out.append(c); i += 1; continue
        if c == "/" and text[i:i + 2] == "//":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if c == "/" and text[i:i + 2] == "/*":
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c); i += 1
    return "".join(out)


def parse_xkb(text, strict=True):
    """Return {layout_name: {keyname: [cp|None, ...up to 4]}}."""
    text = _strip_comments(text)
    layouts = {}
    for m in re.finditer(r'xkb_symbols\s+"([^"]+)"\s*\{', text):
        name = m.group(1)
        if strict and name in layouts:
            raise ValueError(f"duplicate layout {name!r}")
        depth, i, in_str = 1, m.end(), False
        while depth and i < len(text):
            c = text[i]
            if in_str:
                if c == "\\":
                    i += 1
                elif c == '"':
                    in_str = False
            elif c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            i += 1
        body = text[m.end():i - 1]
        keys = {}
        for km in re.finditer(r"key\s*<([A-Za-z0-9]+)>\s*\{\s*\[([^\]]*)\]", body):
            kname = km.group(1)
            if strict and kname in keys:
                raise ValueError(f"duplicate key {kname} in layout {name!r}")
            toks = km.group(2).split(",")
            cps = [keysym_to_cp(tok, strict) if tok.strip() else None
                   for tok in toks]
            if strict and len(cps) > 4:
                raise ValueError(f"key {kname} has {len(cps)} levels (>4)")
            keys[kname] = (cps + [None] * 4)[:4]
        layouts[name] = keys
    return layouts


def codepoints(keys):
    return {cp for levels in keys.values() for cp in levels if cp is not None}


def dup_check(keys):
    seen, dups = {}, []
    for key, levels in keys.items():
        for cp in levels:
            if cp is None or cp in (0x32, 0x33):
                continue  # TLDE legitimately repeats '2'/'3' positions
            if cp in seen:
                dups.append((cp, seen[cp], key))
            seen[cp] = key
    return dups


def cap_flag(cp):
    if cp is None:
        return 0
    cat = unicodedata.category(chr(cp))
    if cat.startswith("L"):
        return 1
    if cat in ("Mn", "Mc", "Me") or cp in (0x200C, 0x200D):
        return 5
    return 0


def klc_cell(cp):
    if cp is None:
        return "-1"
    return f"{cp:04x}" if cp <= 0xFFFF else f"{cp:05x}"


def surrogate_pair(cp):
    v = cp - 0x10000
    return 0xD800 + (v >> 10), 0xDC00 + (v & 0x3FF)


def klc_comment(cps):
    parts = []
    for cp in cps:
        if cp is None:
            parts.append("<none>")
        else:
            try:
                parts.append(unicodedata.name(chr(cp)))
            except ValueError:
                parts.append(f"U+{cp:04X}")
    return ", ".join(parts)


KEYNAME = """01\tEsc
0e\tBackspace
0f\tTab
1c\tEnter
1d\tCtrl
2a\tShift
36\t"Right Shift"
37\t"Num *"
38\tAlt
39\tSpace
3a\t"Caps Lock"
3b\tF1
3c\tF2
3d\tF3
3e\tF4
3f\tF5
40\tF6
41\tF7
42\tF8
43\tF9
44\tF10
45\tPause
46\t"Scroll Lock"
47\t"Num 7"
48\t"Num 8"
49\t"Num 9"
4a\t"Num -"
4b\t"Num 4"
4c\t"Num 5"
4d\t"Num 6"
4e\t"Num +"
4f\t"Num 1"
50\t"Num 2"
51\t"Num 3"
52\t"Num 0"
53\t"Num Del"
54\t"Sys Req"
57\tF11
58\tF12
7c\tF13
7d\tF14
7e\tF15
7f\tF16
80\tF17
81\tF18
82\tF19
83\tF20
84\tF21
85\tF22
86\tF23
87\tF24"""

KEYNAME_EXT = """1c\t"Num Enter"
1d\t"Right Ctrl"
35\t"Num /"
37\t"Prnt Scrn"
38\t"Right Alt"
45\t"Num Lock"
46\tBreak
47\tHome
48\tUp
49\t"Page Up"
4b\tLeft
4d\tRight
4f\tEnd
50\tDown
51\t"Page Down"
52\tInsert
53\tDelete
54\t<00>
56\tHelp
5b\t"Left Windows"
5c\t"Right Windows"
5d\tApplication"""


def make_klc(name, keys, smp_ligatures="altgr"):
    meta = META[name]
    out = [
        f'KBD\t{meta["kbd"]}\t"{meta["title"]}"',
        "",
        'COPYRIGHT\t"Generated by tools/generate.py from linux/*-wx*.xkb - do not edit by hand"',
        "",
        'COMPANY\t""',
        "",
        f'LOCALENAME\t"{meta["localename"]}"',
        "",
        f'LOCALEID\t"{meta["localeid"]}"',
        "",
        "VERSION\t1.0",
        "",
        "SHIFTSTATE",
        "",
        "0\t//Column 4",
        "1\t//Column 5 : Shft",
        "2\t//Column 6 :       Ctrl",
        "6\t//Column 7 :       Ctrl Alt",
        "7\t//Column 8 : Shft  Ctrl Alt",
        "",
        "LAYOUT\t\t;an extra '@' at the end is a dead key",
        "",
        "//SC\tVK_\t\tCap\t0\t1\t2\t6\t7",
        "//--\t----\t\t----\t----\t----\t----\t----\t----",
        "",
    ]
    ligatures = []
    for key in KLC_ORDER:
        if key not in keys:
            continue
        sc, vk = KEYMAP[key]
        levels = keys[key]
        # KLC Ctrl column (2) is always -1: Linux levels live in 0/1/6/7.
        cells = [klc_cell(levels[0]), klc_cell(levels[1]), "-1",
                 klc_cell(levels[2]), klc_cell(levels[3])]
        out.append(f"{sc}\t{vk}\t\t{cap_flag(levels[0])}\t" + "\t".join(cells)
                   + f"\t\t// {klc_comment(levels)}")
        for col, cp in ((0, levels[0]), (1, levels[1]),
                        (6, levels[2]), (7, levels[3])):
            if cp is not None and cp > 0xFFFF:
                if smp_ligatures == "all" or (smp_ligatures == "altgr" and col >= 6):
                    hi, lo = surrogate_pair(cp)
                    ligatures.append(
                        f"{vk}\t\t{col}\t{hi:04x}\t{lo:04x}"
                        f"\t\t// U+{cp:04X} {unicodedata.name(chr(cp), '')}"
                        " (supplementary plane, surrogate pair)")
    bksl = keys.get("BKSL", [None] * 4)
    oem102 = (f"56\tOEM_102\t0\t{klc_cell(bksl[0])}\t{klc_cell(bksl[1])}\t001c"
              f"\t{klc_cell(bksl[2])}\t{klc_cell(bksl[3])}\t\t// extra-BKSL key, mirrors BKSL (WX-plus template row; Ctrl cell 001c is from that template)")
    extra = [
        "39\tSPACE\t\t0\t0020\t0020\t-1\t-1\t-1\t\t// SPACE, SPACE, <none>, <none>, <none>",
        oem102,
        "53\tDECIMAL\t0\t002e\t002e\t-1\t-1\t-1\t\t// FULL STOP, FULL STOP, , , ",
    ]
    out += extra + ["", "LIGATURE", "",
                    "//VK_\tMod#\tChar0\tChar1\tChar2\tChar3",
                    "//----\t\t----\t----\t----\t----", ""]
    if ligatures:
        out += ligatures + [""]
    else:
        out += ["// (no ligatures in this layout)", ""]
    out += ["KEYNAME", "", KEYNAME, "", "KEYNAME_EXT", "", KEYNAME_EXT, "",
            "DESCRIPTIONS", "", f"0409\t{meta['description']}", "",
            "LANGUAGENAMES", "", f"0409\t{meta['langname']}", "",
            "ENDKBD", ""]
    joined = "\r\n".join(out)
    return re.sub(r"(?<!\r)\n", "\r\n", joined)


def heliboard_label(cp):
    """(label, code-or-None) for one codepoint on a phone key."""
    ch = chr(cp)
    if cp == 0x200C:
        return "ZWNJ", cp
    if cp == 0x200D:
        return "ZWJ", cp
    if unicodedata.category(ch) in ("Mn", "Mc", "Me"):
        return "\u25cc" + ch, cp  # dotted circle so the mark is visible
    return ch, None


def make_heliboard_txt(keys):
    lines = []
    for row in HELI_ROWS:
        for i, key in enumerate(row):
            levels = keys.get(key)
            if not levels or levels[0] is None:
                continue
            label = chr(levels[0])
            if unicodedata.category(label) in ("Mn", "Mc", "Me"):
                label = "\u25cc" + label + "|" + label
            popups = []
            for cp in levels[1:]:
                if cp is None:
                    continue
                ch = chr(cp)
                # Invisible codes get a readable label|text token in the
                # simple format (HeliBoard shows the label, inserts ch).
                if cp == 0x200C:
                    ch = "ZWNJ|" + ch
                elif cp == 0x200D:
                    ch = "ZWJ|" + ch
                if ch != label and ch not in popups:
                    popups.append(ch)
            lines.append(label + (" " + " ".join(popups) if popups else ""))
        lines.append("")  # blank line = next row
    return "\n".join(lines)


def heli_key_obj(cp, popups):
    label, code = heliboard_label(cp)
    obj = {"label": label}
    if code is not None:
        obj["code"] = code
    if popups:
        rel = []
        for cp in popups:
            lab, code = heliboard_label(cp)
            entry = {"label": lab}
            if code is not None:
                entry["code"] = code
            rel.append(entry)
        obj["popup"] = {"relevant": rel}
    obj["groupId"] = -1
    return obj


def make_heliboard_json(keys):
    rows = []
    for row in HELI_ROWS:
        out_row = []
        for key in row:
            levels = keys.get(key)
            if not levels or levels[0] is None:
                out_row.append({"type": "placeholder"})
                continue
            popups = [cp for cp in levels[2:] if cp is not None]
            if levels[1] is not None and levels[1] != levels[0]:
                out_row.append({
                    "$": "shift_state_selector",
                    "unshifted": heli_key_obj(levels[0], popups),
                    "shifted": heli_key_obj(levels[1], popups),
                })
            else:
                out_row.append(heli_key_obj(levels[0], popups))
        rows.append(out_row)
    return rows


FUTO_META = {
    "hin-wx-ext": ("hi", "Hindi Wx layout extended with the characters "
                   "hin-kagapa has but hin-wx lacks."),
    "doi-Dogr-wx": ("doi", "Phonetic (Wx-style) Dogri layout in the "
                    "Dogra script."),
}
FUTO_ROWS = [
    ("numbers", ["TLDE"] + [f"AE{i:02d}" for i in range(1, 13)]),
    ("letters", [f"AD{i:02d}" for i in range(1, 13)] + ["BKSL"]),
    ("letters", [f"AC{i:02d}" for i in range(1, 12)]),
    ("letters", [f"AB{i:02d}" for i in range(1, 11)]),
]


def _futo_spec(cp):
    """YAML token for one codepoint; joiners get a readable label|escape."""
    if cp == 0x200C:
        return '"ZWNJ|\\u200c"'
    if cp == 0x200D:
        return '"ZWJ|\\u200d"'
    return json.dumps(chr(cp), ensure_ascii=False)


def make_futo(name, keys):
    """FUTO Keyboard YAML: L1 = normal, L2 = shiftedManually (case key),
    L3/L4 = long-press moreKeys. Mirrors upstream hindi.yaml conventions
    (shiftable/autoShift off; no explicit bottom row, so FUTO adds its
    default number/bottom rows and $shift/$delete automatically)."""
    lang, desc = FUTO_META[name]
    out = [
        "# Generated by tools/generate.py from linux/*-wx*.xkb - do not edit by hand.",
        f"name: {json.dumps(META[name]['description'], ensure_ascii=False)}",
        f"languages: [{lang}]",
        f"description: {json.dumps(desc, ensure_ascii=False)}",
        "attributes: {shiftable: false}",
        "autoShift: false",
        "rows:",
    ]
    for row_kind, row_keys in FUTO_ROWS:
        out.append(f"  - {row_kind}:")
        for key in row_keys:
            levels = keys.get(key, [None] * 4)
            if all(c is None for c in levels):
                out.append("      - $gap")
                continue
            more = []
            for cp in levels[2:]:
                if cp is not None and cp not in more:
                    more.append(cp)
            normal = [_futo_spec(levels[0])] + [_futo_spec(c) for c in more]
            if levels[1] is not None and levels[1] != levels[0]:
                shifted = [_futo_spec(levels[1])] + [_futo_spec(c) for c in more]
                out.append("      - type: case")
                out.append(f"        normal: [{', '.join(normal)}]")
                out.append(f"        shiftedManually: [{', '.join(shifted)}]")
            elif more:
                out.append(f"      - [{', '.join(normal)}]")
            else:
                out.append(f"      - {_futo_spec(levels[0])}")
    return "\n".join(out) + "\n"


def check(layouts):
    problems = []
    if set(layouts) != set(META):
        problems.append(f"layouts {sorted(layouts)} != META {sorted(META)}")
    ext = layouts.get("hin-wx-ext")
    doi = layouts.get("doi-Dogr-wx")
    if ext is None or doi is None:
        problems.append("source file must define both hin-wx-ext and doi-Dogr-wx")
        return problems
    for name, keys in layouts.items():
        if set(keys) != set(KLC_ORDER):
            problems.append(f"{name}: key set differs from KLC_ORDER "
                            f"(extra {sorted(set(keys) - set(KLC_ORDER))}, "
                            f"missing {sorted(set(KLC_ORDER) - set(keys))})")
        for cp, k1, k2 in dup_check(keys):
            problems.append(f"{name}: U+{cp:04X} duplicated on {k1} and {k2}")
        letters = sorted({cp for cp in codepoints(keys) if 0x41 <= cp <= 0x5A or 0x61 <= cp <= 0x7A})
        if letters:
            problems.append(f"{name}: unexpected ASCII letters "
                            f"{[chr(c) for c in letters]}")
    heli_keys = [k for row in HELI_ROWS for k in row]
    if sorted(heli_keys) != sorted(set(KLC_ORDER) - {"TLDE"}):
        problems.append("HELI_ROWS must cover every key except TLDE (documented omission)")
    # hin-wx-ext = pinned hin-wx + exactly the EXT set (non-ASCII diff).
    ext_all = codepoints(ext)
    missing = EXPECTED_WX - ext_all
    if missing:
        problems.append(f"hin-wx-ext lost hin-wx codepoints: "
                        f"{sorted(hex(c) for c in missing)}")
    gained = {cp for cp in ext_all if cp >= 0x80} - EXPECTED_WX
    if gained != EXPECTED_EXT:
        problems.append(
            "hin-wx-ext EXT set drifted:\n  missing "
            f"{sorted(hex(c) for c in EXPECTED_EXT - gained)}\n  unexpected "
            f"{sorted(hex(c) for c in gained - EXPECTED_EXT)}")
    # System hin-wx, if present, is advisory only (distro versions vary).
    sys_in = Path("/usr/share/X11/xkb/symbols/in")
    if sys_in.exists():
        sys_layouts = parse_xkb(sys_in.read_text(encoding="utf-8", errors="replace"),
                                strict=False)
        sys_wx = codepoints(sys_layouts.get("hin-wx", {}))
        if sys_wx and sys_wx != EXPECTED_WX:
            print("note: system hin-wx differs from the pinned reference; "
                  "using the pinned set (see EXPECTED_WX)", file=sys.stderr)
    # doi-Dogr-wx: every assigned Dogra codepoint exactly covered.
    doi_cps = codepoints(doi)
    dogra_present = {cp for cp in doi_cps if 0x11800 <= cp <= 0x1184F}
    if dogra_present != EXPECTED_DOGRA:
        problems.append(
            "doi-Dogr-wx Dogra coverage drifted:\n  missing "
            f"{sorted(hex(c) for c in EXPECTED_DOGRA - dogra_present)}\n  unexpected "
            f"{sorted(hex(c) for c in dogra_present - EXPECTED_DOGRA)}")
    extra = {cp for cp in doi_cps if cp >= 0x80 and not (0x11800 <= cp <= 0x1184F)} - DOGRA_ALLOWED_EXTRA
    if extra:
        problems.append(f"doi-Dogr-wx unexpected non-Dogra codepoints: "
                        f"{sorted(hex(c) for c in extra)}")
    # Every supplementary-plane output must have a surrogate-pair ligature
    # row at the matching modifier (Windows cannot hold it in one cell).
    for name, keys in layouts.items():
        klc = make_klc(name, keys, smp_ligatures="all")
        ligs = set()
        for line in klc.splitlines():
            m = re.match(r"(\S+)\s+(\d+)\s+([0-9a-fA-F]{4})\s+([0-9a-fA-F]{4})\s", line + " ")
            if m:
                hi, lo = int(m.group(3), 16), int(m.group(4), 16)
                if 0xD800 <= hi <= 0xDBFF and 0xDC00 <= lo <= 0xDFFF:
                    cp = 0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00)
                    ligs.add((m.group(1), int(m.group(2)), cp))
        for key, levels in keys.items():
            if key not in KEYMAP:
                continue
            vk = KEYMAP[key][1]
            for col, cp in zip((0, 1, 6, 7), levels):
                if cp is not None and cp > 0xFFFF and (vk, col, cp) not in ligs:
                    problems.append(f"{name}: missing SMP ligature for U+{cp:04X} on {key} mod {col}")
    # FUTO YAML must contain every codepoint (joiners as \\uXXXX escapes).
    for name, keys in layouts.items():
        futo = make_futo(name, keys)
        for cp in codepoints(keys):
            if chr(cp) not in futo and f"\\u{cp:04x}" not in futo and f"\\u{cp:04X}" not in futo:
                problems.append(f"{name}: U+{cp:04X} missing from FUTO output")
    if set(FUTO_META) != set(META):
        problems.append("FUTO_META must cover exactly the META layouts")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="verify coverage and that generated files are up to date")
    ap.add_argument("--smp-ligatures", choices=("altgr", "all", "none"),
                    default="all",
                    help="which supplementary-plane LIGATURE rows to emit (default: all)")
    args = ap.parse_args()

    layouts = load_layouts()
    problems = check(layouts)
    if problems:
        print("CHECK FAILED:", file=sys.stderr)
        for p in problems:
            print(" -", p, file=sys.stderr)
        return 1
    print(f"coverage OK: hin-wx-ext = hin-wx + {len(EXPECTED_EXT)} EXT chars; "
          f"doi-Dogr-wx covers all {len(EXPECTED_DOGRA)} Dogra codepoints")

    outputs = {}
    for name, keys in layouts.items():
        outputs[ROOT / "windows" / f"{name}.klc"] = \
            make_klc(name, keys, args.smp_ligatures).encode("utf-16")
        outputs[ROOT / "heliboard" / f"{name}.txt"] = \
            make_heliboard_txt(keys).encode("utf-8")
        outputs[ROOT / "heliboard" / f"{name}.json"] = \
            (json.dumps(make_heliboard_json(keys), ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        outputs[ROOT / "futo" / f"{name}.yaml"] = \
            make_futo(name, keys).encode("utf-8")

    if args.check:
        drift = [str(p.relative_to(ROOT)) for p, data in outputs.items()
                 if not p.exists() or p.read_bytes() != data]
        if drift:
            print("DRIFT (re-run without --check):", file=sys.stderr)
            for d in drift:
                print(" -", d, file=sys.stderr)
            return 1
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "preview.py"),
                            "--check"])
        if r.returncode != 0:
            return r.returncode
        expected = {ROOT / "windows" / f"{n}.klc" for n in layouts} | \
            {ROOT / "heliboard" / f"{n}{e}" for n in layouts for e in (".txt", ".json")} | \
            {ROOT / "futo" / f"{n}.yaml" for n in layouts}
        # docs/preview-* are checked by preview.py itself; flag stray
        # outputs only in windows/, heliboard/ and futo/ here.
        orphans = sorted(str(p.relative_to(ROOT)) for p in
                         list((ROOT / "windows").glob("*.klc")) +
                         list((ROOT / "heliboard").glob("*")) +
                         list((ROOT / "futo").glob("*.yaml"))
                         if p not in expected)
        if orphans:
            print("ORPHANED outputs (remove or regenerate):", file=sys.stderr)
            for o in orphans:
                print(" -", o, file=sys.stderr)
            return 1
        print("generated files are up to date")
        return 0

    for path, data in outputs.items():
        path.write_bytes(data)
        print(f"wrote {path.relative_to(ROOT)} ({len(data)} bytes)")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "preview.py")])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
