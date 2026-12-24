"""Make hidden and look-alike characters visible.

Text engines erase invisible characters even when the font has a glyph for them, unless a
substitution has replaced that glyph. So every hidden character exists twice: a cell frame that
plain renderers can draw over the previous letter, and a full-width badge used after shaping.
"""

import unicodedata

from letters import LOOKALIKES, letters
from pathops import PathOp
from stroke import ADV, Stroke, box, merge, polygon

ZERO_WIDTH = [
    0x00AD,
    0x034F,
    0x115F,
    0x1160,
    0x180E,
    0x200B,
    0x200C,
    0x200D,
    *range(0x2060, 0x2066),
    *range(0x206A, 0x2070),
    0x3164,
    0xFEFF,
    0xFFA0,
    *range(0xFE00, 0xFE0E),
    *range(0xE0100, 0xE01F0),
]
BIDI = [0x061C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)]
TAGS = [0xE0001, *range(0xE0020, 0xE0080)]  # invisible copies of ASCII, used to smuggle text

_name = lambda code: f"uni{code:04X}" if code < 0x10000 else f"u{code:X}"
_fake = lambda ch: f"fake{ord(ch):04X}"
_tag = lambda code: f"tag{code:X}"


def reveal(sv, sh, bold):
    """Return (glyphs by code point, extra glyphs by name)."""
    plate = box(40, -300, ADV - 40, 1300)
    frame = merge([plate, box(130, -210, ADV - 130, 1210)], PathOp.DIFFERENCE)
    cell = merge([box(0, -400, ADV, 1400), box(70, -330, ADV - 70, 1330)], PathOp.DIFFERENCE)
    arrow = merge([box(300, 450, 760, 550), polygon((480, 800), (220, 500), (480, 200))])
    extra = {"zerowidth": merge([frame, box(430, 150, 570, 850)]), "bidi": merge([frame, arrow])}
    drawn = letters(sv, sh, bold)
    for code in TAGS:
        ch = chr(code - 0xE0000)
        small = [p.outline() if isinstance(p, Stroke) else p for p in drawn.get(ch, [])]
        small = [p.transform(0.72, 0, 0, 0.72, 140, 120) for p in small]
        extra[_tag(code)] = merge([plate, *small], PathOp.DIFFERENCE)
    for ch in LOOKALIKES:
        extra[_fake(ch)] = merge([*drawn[ch], box(60, -330, ADV - 60, -190)])
    hidden = {code: cell for code in [*ZERO_WIDTH, *BIDI, *TAGS]}
    hidden[0x200D] = merge([])  # joins emoji; a frame here would cover them in renderers without shaping
    return hidden, extra


_class = lambda names: "[" + " ".join(names) + "]"
_script = lambda word: [ch for ch in letters(148, 110) if ch.isalpha() and unicodedata.name(ch).startswith(word)]

# ccmp stays on even when an editor turns ligatures (calt, liga) off.
#
# Look-alikes: many engines shape Latin and Cyrillic separately, so a rule cannot always see the
# Latin neighbours. Every look-alike therefore starts as suspect and is cleared when it stands in
# Cyrillic text. The last two rules catch engines that do shape the whole line at once.
FEATURES = f"""
languagesystem DFLT dflt; languagesystem latn dflt; languagesystem cyrl dflt;
@latin = {_class([_name(ord(c)) for c in _script("LATIN")])};
@real = {_class([_name(ord(c)) for c in LOOKALIKES])};
@fake = {_class([_fake(c) for c in LOOKALIKES])};
@cyrillic = {_class([_name(ord(c)) for c in _script("CYRILLIC") if c not in LOOKALIKES])};
@before = {_class([_name(ord(c)) for c in " ([{.,:;!?'-/«„“" + '"'])};
lookup hidden {{
  sub {_class([_name(c) for c in ZERO_WIDTH])} by zerowidth;
  sub {_class([_name(c) for c in BIDI])} by bidi;
  {" ".join(f"sub {_name(c)} by {_tag(c)};" for c in TAGS)}
}} hidden;
lookup suspect {{ sub @real by @fake; }} suspect;
lookup clear {{ sub @fake by @real; }} clear;
lookup clear_forward {{ sub [@cyrillic @real @before] @fake' lookup clear; }} clear_forward;
lookup clear_backward {{ rsub @fake' [@cyrillic @real] by @real; }} clear_backward;
lookup clear_across_space {{ rsub @fake' uni0020 [@cyrillic @real] by @real; }} clear_across_space;
lookup clear_backward_again {{ rsub @fake' [@cyrillic @real] by @real; }} clear_backward_again;
lookup after_latin {{ sub [@latin @fake] @real' lookup suspect; }} after_latin;
lookup before_latin {{ rsub @real' [@latin @fake] by @fake; }} before_latin;
feature ccmp {{
  lookup hidden; lookup suspect; lookup clear_forward; lookup clear_backward; lookup clear_across_space;
  lookup clear_backward_again; lookup after_latin; lookup before_latin;
}} ccmp;
"""
