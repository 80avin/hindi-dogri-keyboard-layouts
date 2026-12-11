# hin-wx-ext: the 32 added characters

These are exactly the non-ASCII codepoints present in `hin-kagapa` but
absent from `hin-wx` (computed from `/usr/share/X11/xkb/symbols/in`;
ASCII digits are excluded because `hin-wx` deliberately uses
Devanagari digits there). Every other key of
`hin-wx-ext` is identical to `hin-wx`. In `linux/hin-wx-ext.xkb` each
added character is flagged with an `EXT` comment on the lines above its key.
Levels: 1 = base, 2 = Shift, 3 = AltGr, 4 = AltGr+Shift.

| Codepoint | Char | Name | hin-wx-ext key | hin-kagapa key |
|---|---|---|---|---|
| U+090D | ऍ | DEVANAGARI LETTER CANDRA E | AB08 level 4 | AB08 level 4 |
| U+090E | ऎ | DEVANAGARI LETTER SHORT E | AD06 level 4 | AD03 level 3 |
| U+0911 | ऑ | DEVANAGARI LETTER CANDRA O | AB09 level 4 | AB09 level 4 |
| U+0912 | ऒ | DEVANAGARI LETTER SHORT O | AB04 level 3 | AD09 level 3 |
| U+0929 | ऩ | DEVANAGARI LETTER NNNA | AB06 level 3 | AB06 level 3 |
| U+0931 | ऱ | DEVANAGARI LETTER RRA | AD04 level 3 | AD04 level 4 |
| U+0934 | ऴ | DEVANAGARI LETTER LLLA | AB02 level 3 | AB02 level 3 |
| U+0945 | ॅ | DEVANAGARI VOWEL SIGN CANDRA E | AB08 level 3 | AB08 level 3 |
| U+0946 | ॆ | DEVANAGARI VOWEL SIGN SHORT E | AD06 level 3 | AD03 level 1 |
| U+0949 | ॉ | DEVANAGARI VOWEL SIGN CANDRA O | AB09 level 3 | AB09 level 3 |
| U+094A | ॊ | DEVANAGARI VOWEL SIGN SHORT O | AB04 level 2 | AD09 level 1 |
| U+0951 | ॑ | DEVANAGARI STRESS SIGN UDATTA | AE12 level 3 | AC11 level 3 |
| U+0952 | ॒ | DEVANAGARI STRESS SIGN ANUDATTA | AE11 level 3 | AE11 level 3 |
| U+0958 | क़ | DEVANAGARI LETTER QA | AC08 level 3 | AC08 level 3 |
| U+0959 | ख़ | DEVANAGARI LETTER KHHA | AC08 level 4 | AC08 level 4 |
| U+095A | ग़ | DEVANAGARI LETTER GHHA | AC05 level 3 | AC05 level 3 |
| U+095B | ज़ | DEVANAGARI LETTER ZA | AC07 level 3 | AC07 level 3 |
| U+095C | ड़ | DEVANAGARI LETTER DDDHA | AC03 level 3 | AD02 level 3 |
| U+095D | ढ़ | DEVANAGARI LETTER RHA | AC03 level 4 | AD02 level 4 |
| U+095E | फ़ | DEVANAGARI LETTER FA | AD10 level 3 | AD10 level 3 |
| U+095F | य़ | DEVANAGARI LETTER YYA | AD06 level 2 | AD06 level 4 |
| U+0970 | ॰ | DEVANAGARI ABBREVIATION SIGN | AE10 level 3 | AE10 level 4 |
| U+0972 | ॲ | DEVANAGARI LETTER CANDRA A | AB04 level 4 | AC01 level 4 |
| U+1CF2 | ᳲ | VEDIC SIGN ARDHAVISARGA | AC10 level 3 | AC10 level 3 |
| U+1CF3 | ᳳ | VEDIC SIGN ROTATED ARDHAVISARGA | AC10 level 4 | AC10 level 4 |
| U+1CF5 | ᳵ | VEDIC SIGN JIHVAMULIYA | AC06 level 3 | AC06 level 3 |
| U+1CF6 | ᳶ | VEDIC SIGN UPADHMANIYA | AC06 level 4 | AC06 level 4 |
| U+200C | ‌ | ZERO WIDTH NON-JOINER | AE06 level 3 | AE06 level 4 |
| U+200D | ‍ | ZERO WIDTH JOINER | AE07 level 3 | AE07 level 4 |
| U+201C | “ | LEFT DOUBLE QUOTATION MARK | AC11 level 3 | TLDE level 3 |
| U+201D | ” | RIGHT DOUBLE QUOTATION MARK | AC11 level 4 | AC11 level 4 |
| U+20A8 | ₨ | RUPEE SIGN | AE02 level 3 | AE02 level 4 |

Placement rule: the hin-kagapa key if a level is free there in hin-wx,
otherwise the nearest free level on the phonetically matching key
(nukta letters on their base-letter key; short-e on Y and short-o on V
because the E and O keys are full in hin-wx -- WX-plus for Windows also
uses V for its extra candra vowels; stress signs paired on `-`/`=`; both quote
marks together on the apostrophe key because TLDE is full in hin-wx).
Deviations from the hin-kagapa key are noted in comments in the source file.

## Joiner controls: ZWJ and ZWNJ

U+200D ZERO WIDTH JOINER (ZWJ, AltGr+7) and U+200C ZERO WIDTH NON-JOINER
(ZWNJ, AltGr+6) are invisible formatting controls, not letters. They
insert no visible character of their own; they change how the
surrounding characters join. Type them immediately after a virama:

- ZWJ forces joining (conjunct half-form):
  क + ् + U+200D + ष (ka + virama + ZWJ + ssa)
- ZWNJ prevents joining (visible halant):
  क + ् + U+200C + ष (ka + virama + ZWNJ + ssa)

There is no standard printable glyph for either codepoint (Unicode
charts use a dashed box), so generated previews and the HeliBoard
JSON layout label the keys with the text `ZWJ` / `ZWNJ`; the simple
HeliBoard text format uses the readable tokens `ZWJ|<char>` and
`ZWNJ|<char>`. In KDE/GNOME previews the keys look blank at the AltGr
level -- that is expected, not a missing key.

Already in hin-wx, therefore not re-added: U+093D AVAGRAHA (ऽ) on
AltGr+Z, U+0901 candrabindu, U+093C nukta, U+0950 OM, U+20B9 rupee sign.
