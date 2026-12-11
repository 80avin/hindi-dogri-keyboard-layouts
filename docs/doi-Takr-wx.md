# doi-Takr-wx: Dogri in Takri script, phonetic layout

A WX-style phonetic layout for Dogri (ISO 639-3 `doi`) written in the
Takri script (ISO 15924 `Takr`, Unicode block U+11680-U+116CF).
Physical keys mirror `hin-wx`/`hin-wx-ext` exactly: the same key makes
the same sound, in Takri codepoints. Levels: 1 = base, 2 = Shift,
3 = AltGr, 4 = AltGr+Shift. This is a starting point to review with
Dogri readers; the existing Keyman `takri_inscript` layout is
positional (Inscript-like), not phonetic, so this fills a different niche.

Takri is a traditional script of Dogri (and Chambeali and other Western
Himalayan languages). It is *not* the Dogra script (U+11800, `Dogr`),
a close relative with its own block; `Takr` here means Takri proper.
A Takri font (e.g. Noto Sans Takri) is needed to see the glyphs.

## Key map

| Key | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| TLDE | grave U+0060 | ~ U+007E | 2 U+0032 | 3 U+0033 |
| AE01 | 𑛁 U+116C1 | ! U+0021 | <void> | <void> |
| AE02 | 𑛂 U+116C2 | @ U+0040 | <void> | <void> |
| AE03 | 𑛃 U+116C3 | # U+0023 | <void> | <void> |
| AE04 | 𑛄 U+116C4 | $ U+0024 | ₹ U+20B9 | <void> |
| AE05 | 𑛅 U+116C5 | % U+0025 | <void> | <void> |
| AE06 | 𑛆 U+116C6 | ^ U+005E | <void> | <void> |
| AE07 | 𑛇 U+116C7 | & U+0026 | <void> | <void> |
| AE08 | 𑛈 U+116C8 | * U+002A | <void> | <void> |
| AE09 | 𑛉 U+116C9 | ( U+0028 | <void> | <void> |
| AE10 | 𑛀 U+116C0 | ) U+0029 | <void> | <void> |
| AE11 | - U+002D | _ U+005F | <void> | <void> |
| AE12 | = U+003D | + U+002B | <void> | <void> |
| AD01 | <void> | <void> | <void> | <void> |
| AD02 | 𑚙 U+11699 | 𑚚 U+1169A | <void> | <void> |
| AD03 | 𑚲 U+116B2 | 𑚳 U+116B3 | 𑚆 U+11686 | 𑚇 U+11687 |
| AD04 | 𑚤 U+116A4 | 𑚪 U+116AA | <void> | <void> |
| AD05 | 𑚔 U+11694 | 𑚕 U+11695 | <void> | <void> |
| AD06 | 𑚣 U+116A3 | <void> | <void> | <void> |
| AD07 | 𑚰 U+116B0 | 𑚱 U+116B1 | 𑚄 U+11684 | 𑚅 U+11685 |
| AD08 | 𑚮 U+116AE | 𑚯 U+116AF | 𑚂 U+11682 | 𑚃 U+11683 |
| AD09 | 𑚴 U+116B4 | 𑚵 U+116B5 | 𑚈 U+11688 | 𑚉 U+11689 |
| AD10 | 𑚞 U+1169E | 𑚟 U+1169F | <void> | <void> |
| AD11 | [ U+005B | { U+007B | <void> | <void> |
| AD12 | ] U+005D | } U+007D | <void> | <void> |
| BKSL | \ U+005C | \| U+007C | । U+0964 | ॥ U+0965 |
| AC01 | 𑚶 U+116B6 | 𑚭 U+116AD | 𑚀 U+11680 | 𑚁 U+11681 |
| AC02 | 𑚨 U+116A8 | 𑚧 U+116A7 | <void> | <void> |
| AC03 | 𑚖 U+11696 | 𑚗 U+11697 | <void> | <void> |
| AC04 | 𑚎 U+1168E | 𑚓 U+11693 | <void> | <void> |
| AC05 | 𑚌 U+1168C | 𑚍 U+1168D | <void> | <void> |
| AC06 | 𑚩 U+116A9 | 𑚬 U+116AC | <void> | <void> |
| AC07 | 𑚑 U+11691 | 𑚒 U+11692 | <void> | <void> |
| AC08 | 𑚊 U+1168A | 𑚋 U+1168B | 𑚸 U+116B8 | <void> |
| AC09 | 𑚥 U+116A5 | <void> | <void> | <void> |
| AC10 | ; U+003B | : U+003A | <void> | <void> |
| AC11 | ' U+0027 | " U+0022 | <void> | <void> |
| AB01 | 𑚫 U+116AB | 𑚷 U+116B7 | 𑚹 U+116B9 | <void> |
| AB02 | 𑚛 U+1169B | 𑚜 U+1169C | <void> | <void> |
| AB03 | 𑚏 U+1168F | 𑚐 U+11690 | <void> | <void> |
| AB04 | 𑚦 U+116A6 | <void> | <void> | <void> |
| AB05 | 𑚠 U+116A0 | 𑚡 U+116A1 | <void> | <void> |
| AB06 | 𑚝 U+1169D | 𑚘 U+11698 | <void> | <void> |
| AB07 | 𑚢 U+116A2 | <void> | <void> | <void> |
| AB08 | , U+002C | < U+003C | <void> | <void> |
| AB09 | . U+002E | > U+003E | <void> | <void> |
| AB10 | / U+002F | ? U+003F | <void> | <void> |

Checks (`tools/generate.py --check`): all 68 assigned Takri codepoints
(U+11680-U+116B9 and U+116C0-U+116C9) are present exactly once.
Extras kept from hin-wx for practicality: U+20B9 on AE04 level 3 and
Devanagari dandas U+0964/U+0965 on BKSL (Takri has no danda codepoint).

## Where Takri has no equivalent

These hin-wx keys/characters have no Takri codepoint; the layout leaves
the level void (documented in the source file) instead of inventing one:

- Vocalic R/L letters and matras (hin-wx Q row, AC09 levels 2-4): Takri
  writes vocalic r as RA + vowel sign U (U+116B0) where needed.
- SSA as a separate letter: per Unicode, regular KHA (U+1168B,
  Shift+K here) is also used to denote ssa. The archaic KHA (U+116B8,
  AltGr+K) is a different character, kept for completeness.
- Candrabindu distinct from anusvara, avagraha, OM: Takri has a single
  nasal sign (U+116AB, on Z as in hin-wx minus the candrabindu level).
- Separate LLA letter: write LA + nukta (LA on L, nukta on Shift+Z).
- Nukta letters (qa, za, fa, ...) are typed as base letter + nukta
  (Shift+Z), since the precomposed Devanagari nukta letters have no
  Takri counterparts; U+116AA RRA is the one precomposed exception.

## To review with Dogri readers

- Tone: Dogri is tonal and traditional spelling carries tone in the
  choice of consonant (notably the voiced aspirates); there is no
  separate Takri tone sign in Unicode. Please confirm nothing extra
  is wanted here.
- The Q-row void and the RRA placement (Shift+R next to RA).
- Vocalic-r spelling as RA + vowel sign U (see above) — confirm this
  is the convention Dogri readers expect for Sanskrit loanwords.
- Whether the archaic KHA belongs on AltGr+K or should be dropped.
- Conjunct behaviour is font shaping (virama + consonant), as in
  Devanagari; no dead keys are used.
