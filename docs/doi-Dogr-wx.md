# doi-Dogr-wx: Dogri in Dogra script, phonetic layout

A WX-style phonetic layout for Dogri (ISO 639-3 `doi`) written in the
Dogra script (ISO 15924 `Dogr`, Unicode block U+11800-U+1184F; the
assigned codepoints are U+11800-U+1183B).
Physical keys mirror `hin-wx`/`hin-wx-ext` exactly: the same key makes
the same sound, in Dogra codepoints. Levels: 1 = base, 2 = Shift,
3 = AltGr, 4 = AltGr+Shift. This is a starting point to review with
Dogri readers; the existing Keyman `dogra_inscript` layout is
positional (Inscript-like), not phonetic, so this fills a different niche.

Dogra is the script traditionally used to write Dogri. Takri is a
close relative with its own block (U+11680-U+116CF); this layout uses
Dogra proper, `Dogr`.
A Dogra font (e.g. Noto Serif Dogra) is needed to see the glyphs.

## Key map

| Key | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| TLDE | ` U+0060 | ~ U+007E | 2 U+0032 | 3 U+0033 |
| AE01 | १ U+0967 | ! U+0021 | <void> | <void> |
| AE02 | २ U+0968 | @ U+0040 | <void> | <void> |
| AE03 | ३ U+0969 | # U+0023 | <void> | <void> |
| AE04 | ४ U+096A | $ U+0024 | ₹ U+20B9 | <void> |
| AE05 | ५ U+096B | % U+0025 | <void> | <void> |
| AE06 | ६ U+096C | ^ U+005E | ZWNJ U+200C | <void> |
| AE07 | ७ U+096D | & U+0026 | ZWJ U+200D | <void> |
| AE08 | ८ U+096E | * U+002A | <void> | <void> |
| AE09 | ९ U+096F | ( U+0028 | <void> | <void> |
| AE10 | ० U+0966 | ) U+0029 | <void> | <void> |
| AE11 | - U+002D | _ U+005F | <void> | <void> |
| AE12 | = U+003D | + U+002B | <void> | <void> |
| AD01 | 𑠱 U+11831 | 𑠲 U+11832 | <void> | <void> |
| AD02 | 𑠙 U+11819 | 𑠚 U+1181A | <void> | <void> |
| AD03 | 𑠳 U+11833 | 𑠴 U+11834 | 𑠆 U+11806 | 𑠇 U+11807 |
| AD04 | 𑠤 U+11824 | 𑠨 U+11828 | 𑠫 U+1182B | <void> |
| AD05 | 𑠔 U+11814 | 𑠕 U+11815 | <void> | <void> |
| AD06 | 𑠣 U+11823 | <void> | <void> | <void> |
| AD07 | 𑠯 U+1182F | 𑠰 U+11830 | 𑠄 U+11804 | 𑠅 U+11805 |
| AD08 | 𑠭 U+1182D | 𑠮 U+1182E | 𑠂 U+11802 | 𑠃 U+11803 |
| AD09 | 𑠵 U+11835 | 𑠶 U+11836 | 𑠈 U+11808 | 𑠉 U+11809 |
| AD10 | 𑠞 U+1181E | 𑠟 U+1181F | <void> | <void> |
| AD11 | [ U+005B | { U+007B | <void> | <void> |
| AD12 | ] U+005D | } U+007D | <void> | <void> |
| BKSL | \ U+005C | \| U+007C | । U+0964 | ॥ U+0965 |
| AC01 | 𑠹 U+11839 | 𑠬 U+1182C | 𑠀 U+11800 | 𑠁 U+11801 |
| AC02 | 𑠩 U+11829 | 𑠧 U+11827 | <void> | <void> |
| AC03 | 𑠖 U+11816 | 𑠗 U+11817 | <void> | <void> |
| AC04 | 𑠎 U+1180E | 𑠓 U+11813 | <void> | <void> |
| AC05 | 𑠌 U+1180C | 𑠍 U+1180D | <void> | <void> |
| AC06 | 𑠪 U+1182A | 𑠸 U+11838 | <void> | <void> |
| AC07 | 𑠑 U+11811 | 𑠒 U+11812 | <void> | <void> |
| AC08 | 𑠊 U+1180A | 𑠋 U+1180B | <void> | <void> |
| AC09 | 𑠥 U+11825 | <void> | <void> | <void> |
| AC10 | ; U+003B | : U+003A | <void> | <void> |
| AC11 | ' U+0027 | " U+0022 | <void> | <void> |
| AB01 | 𑠺 U+1183A | 𑠻 U+1183B | <void> | <void> |
| AB02 | 𑠛 U+1181B | 𑠜 U+1181C | <void> | <void> |
| AB03 | 𑠏 U+1180F | 𑠐 U+11810 | <void> | <void> |
| AB04 | 𑠦 U+11826 | <void> | <void> | <void> |
| AB05 | 𑠠 U+11820 | 𑠡 U+11821 | <void> | <void> |
| AB06 | 𑠝 U+1181D | 𑠘 U+11818 | <void> | <void> |
| AB07 | 𑠢 U+11822 | 𑠷 U+11837 | <void> | <void> |
| AB08 | , U+002C | < U+003C | <void> | <void> |
| AB09 | . U+002E | > U+003E | <void> | <void> |
| AB10 | / U+002F | ? U+003F | <void> | <void> |

Checks (`tools/generate.py --check`): all 60 assigned Dogra codepoints
(U+11800-U+1183B) are present exactly once.
Extras kept from hin-wx for practicality: Devanagari digits U+0966-U+096F
on the number row (Dogra has no digit codepoints), U+20B9 on AE04 level 3,
Devanagari dandas U+0964/U+0965 on BKSL (Dogra has no danda codepoint),
and ZWNJ/ZWJ (U+200C/U+200D) on AE06/AE07 level 3 as in hin-wx-ext --
script-independent invisible controls, not Dogra characters (type after
virama to keep the halant visible or force the conjunct).

## Key positions that differ from hin-wx

- **Anusvara (Shift+M)**: in hin-wx, Z level 1 is the candrabindu and
  the anusvara sits on Shift+M. Dogra has no candrabindu codepoint, so
  its only nasal sign (U+11837 ANUSVARA) is on Shift+M, next to MA.
- **Nukta (Z)**: hin-wx has the nukta on Shift+Z, under the candrabindu.
  Here the nukta -- the most used sign -- takes the base level of Z,
  and the abbreviation sign is on Shift+Z (hin-wx-ext puts that one on
  AltGr+0). Z levels 3-4 are void.

## Where Dogra has no equivalent

These hin-wx keys/characters have no Dogra codepoint; the layout leaves
the level void (documented in the source file) instead of inventing one:

- Candrabindu distinct from anusvara, avagraha, OM: Dogra has a single
  nasal sign (U+11837 ANUSVARA, on Shift+M as in hin-wx); AB01 levels 3
  and 4 are void.
- Independent vocalic R/RR letters (hin-wx Q levels 3-4): Dogra has only
  the vowel signs (U+11831/U+11832 on Q levels 1-2).
- Vocalic L letters/matras and a separate LLA letter (hin-wx L key):
  write LA + nukta for lla (nukta on Z).
- Archaic KHA (Takri had U+116B8): Dogra has none, AltGr+K is void.
- Nukta letters (qa, za, fa, ...) are typed as base letter + nukta
  (Z), since Dogra has no precomposed nukta letters;
  U+1182B RRA is the one precomposed exception.
- Digits: no Dogra digits exist in Unicode; the number row keeps the
  Devanagari digits of hin-wx.

## To review with Dogri readers

- Tone: Dogri is tonal and traditional spelling carries tone in the
  choice of consonant (notably the voiced aspirates); there is no
  separate Dogra tone sign in Unicode. Please confirm nothing extra
  is wanted here.
- RRA placement (AltGr+R next to RA) and SSA on Shift+R, as in hin-wx.
- Vocalic-R signs on Q levels 1-2 (Dogra has no independent letters).
- Whether the Devanagari digits on the number row are what Dogri
  readers expect (Dogra itself has no digits in Unicode).
- Conjunct behaviour is font shaping (virama + consonant), as in
  Devanagari; no dead keys are used.
