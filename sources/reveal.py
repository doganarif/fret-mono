"""Make hidden and look-alike characters visible.

Text engines erase invisible characters even when the font has a glyph for them, unless a
substitution has replaced that glyph. So every hidden character exists twice: a cell frame that
plain renderers can draw over the previous letter, and a full-width badge used after shaping.
"""

import unicodedata

from letters import LOOKALIKES, letters
from pathops import PathOp
from stroke import ADV, Stroke, box, merge, polygon

BIDI = [0x061C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)]
TAGS = [0xE0001, *range(0xE0020, 0xE0080)]  # invisible copies of ASCII, used to smuggle text
SELECTORS = [0xFE0E, 0xFE0F]  # pick text or emoji style, so they are normal after an emoji
JOINER = 0x200D
# Everything else in Unicode's Default_Ignorable_Code_Point, including the unassigned ranges.
ZERO_WIDTH = [
    0x00AD,
    0x034F,
    *range(0x115F, 0x1161),
    *range(0x17B4, 0x17B6),
    *range(0x180B, 0x1810),
    *range(0x200B, 0x200D),
    *range(0x2060, 0x2066),
    *range(0x206A, 0x2070),
    0x3164,
    *range(0xFE00, 0xFE0E),
    0xFEFF,
    0xFFA0,
    *range(0xFFF0, 0xFFF9),
    *range(0x1BCA0, 0x1BCA4),
    *range(0x1D173, 0x1D17B),
    *(code for code in range(0xE0000, 0xE1000) if code not in TAGS),
]

_name = lambda code: f"uni{code:04X}" if code < 0x10000 else f"u{code:X}"
_fake = lambda ch: f"fake{ord(ch):04X}"
_tag = lambda code: f"tag{code:X}"
_class = lambda names: "[" + " ".join(names) + "]"
_glyphs = lambda text: _class([_name(ord(ch)) for ch in text])


def _is_fake(ch):
    """Tell whether a Cyrillic letter, with or without an accent, is drawn like a Latin one."""
    base, *marks = unicodedata.normalize("NFD", ch)
    return base in LOOKALIKES and unicodedata.normalize("NFC", LOOKALIKES[base] + "".join(marks)) in LATIN


_letters = [ch for ch in letters(148, 110) if ch.isalpha()]
LATIN = [ch for ch in _letters if unicodedata.name(ch).startswith("LATIN")]
CYRILLIC = [ch for ch in _letters if unicodedata.name(ch).startswith("CYRILLIC")]
FAKES = [ch for ch in CYRILLIC if _is_fake(ch)]


def reveal(sv, sh, bold):
    """Return (glyph names by code point, outlines by glyph name)."""
    plate = box(40, -300, ADV - 40, 1300)
    frame = merge([plate, box(130, -210, ADV - 130, 1210)], PathOp.DIFFERENCE)
    cell = merge([box(0, -400, ADV, 1400), box(70, -330, ADV - 70, 1330)], PathOp.DIFFERENCE)
    arrow = merge([box(300, 450, 760, 550), polygon((480, 800), (220, 500), (480, 200))])
    glyphs = {
        "hidden": cell,
        "hiddenbidi": cell,
        # Both sit inside emoji, where a frame would cover the picture in renderers without shaping.
        "joiner": merge([]),
        "selector": merge([]),
        "zerowidth": merge([frame, box(430, 150, 570, 850)]),
        "bidi": merge([frame, arrow]),
    }
    drawn = letters(sv, sh, bold)
    for code in TAGS:
        ch = chr(code - 0xE0000)
        small = [p.outline() if isinstance(p, Stroke) else p for p in drawn.get(ch, [])]
        small = [p.transform(0.72, 0, 0, 0.72, 140, 120) for p in small]
        glyphs[_name(code)] = cell
        glyphs[_tag(code)] = merge([plate, *small], PathOp.DIFFERENCE)
    for ch in FAKES:
        glyphs[_fake(ch)] = merge([*drawn[ch], box(60, -330, ADV - 60, -190)])
    names = dict.fromkeys(ZERO_WIDTH, "hidden") | dict.fromkeys(BIDI, "hiddenbidi")
    names |= dict.fromkeys(SELECTORS, "selector") | {JOINER: "joiner"} | {code: _name(code) for code in TAGS}
    return names, glyphs


# ccmp stays on even when an editor turns ligatures (calt, liga) off.
#
# Look-alikes: many engines shape Latin and Cyrillic separately, so a rule cannot always see the
# Latin neighbours. Every look-alike therefore starts as suspect and is cleared only when it can be
# traced to a letter that exists in Cyrillic alone, in the same word or a few separators away. The
# last two rules catch engines that do shape the whole line at once.
_between = ["@between " * count for count in range(4)]
FEATURES = f"""
languagesystem DFLT dflt; languagesystem latn dflt; languagesystem cyrl dflt;
@latin = {_glyphs(LATIN)};
@real = {_glyphs(FAKES)};
@fake = {_class([_fake(ch) for ch in FAKES])};
@cyrillic = {_glyphs([ch for ch in CYRILLIC if ch not in FAKES])};
@between = {_glyphs(" ()[]{}.,:;!?'-–—/«»„“”" + '"')};
@text = [{_glyphs(map(chr, range(0x20, 0x7F)))[1:-1]} @latin @cyrillic @real selector zerowidth bidi];
lookup hidden {{
  sub [hidden joiner] by zerowidth;
  sub hiddenbidi by bidi;
  {" ".join(f"sub {_name(code)} by {_tag(code)};" for code in TAGS)}
}} hidden;
lookup misplaced_selector {{ sub @text selector' by zerowidth; }} misplaced_selector;
lookup suspect {{ sub @real by @fake; }} suspect;
lookup clear {{ sub @fake by @real; }} clear;
lookup clear_forward {{
  {" ".join(f"sub [@cyrillic @real] {gap}@fake' lookup clear;" for gap in _between)}
}} clear_forward;
lookup clear_backward {{
  {" ".join(f"rsub @fake' {gap}[@cyrillic @real] by @real;" for gap in _between)}
}} clear_backward;
lookup after_latin {{ sub [@latin @fake] @real' lookup suspect; }} after_latin;
lookup before_latin {{ rsub @real' [@latin @fake] by @fake; }} before_latin;
feature ccmp {{
  lookup hidden; lookup misplaced_selector; lookup suspect; lookup clear_forward; lookup clear_backward;
  lookup after_latin; lookup before_latin;
}} ccmp;
"""
