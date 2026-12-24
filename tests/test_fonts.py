from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

# Unicode's Default_Ignorable_Code_Point: characters that engines draw as nothing.
IGNORABLE = [
    *(0xAD, 0x34F, 0x61C, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x3164, 0xFEFF, 0xFFA0),
    *range(0x180B, 0x1810),
    *range(0x200B, 0x2010),
    *range(0x202A, 0x202F),
    *range(0x2060, 0x2070),
    *range(0xFE00, 0xFE10),
    *range(0xFFF0, 0xFFF9),
    *range(0x1BCA0, 0x1BCA4),
    *range(0x1D173, 0x1D17B),
    *range(0xE0000, 0xE1000),
]
DIST = Path(__file__).parent.parent / "dist"
FONTS = sorted(DIST.glob("*.ttf"))


def shape(path, text):
    font = hb.Font(hb.Face(path.read_bytes()))
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer)
    return [font.glyph_to_string(info.codepoint) for info in buffer.glyph_infos]


def test_every_style_is_built():
    assert len(FONTS) == 8


@pytest.mark.parametrize("path", FONTS, ids=lambda path: path.stem)
class TestFont:
    def test_every_glyph_has_the_same_width(self, path):
        assert {advance for advance, _ in TTFont(path)["hmtx"].metrics.values()} == {1000}

    def test_covers_code_and_terminal_graphics(self, path):
        wanted = [*range(0x20, 0x7F), *range(0xA0, 0x100), *range(0x2500, 0x25A0), *range(0x2800, 0x2900)]
        cmap = TTFont(path).getBestCmap()
        assert [f"U+{code:04X}" for code in wanted if code not in cmap] == []

    def test_is_free_to_embed(self, path):
        assert TTFont(path)["OS/2"].fsType == 0

    def test_shows_every_ignorable_character(self, path):
        glyphs = shape(path, "".join(f"a{chr(code)}" for code in IGNORABLE))[1::2]
        shown = [name in ("zerowidth", "bidi") or name.startswith("tag") for name in glyphs]
        assert [f"U+{code:04X}" for code, ok in zip(IGNORABLE, shown, strict=True) if not ok] == []

    def test_leaves_emoji_selectors_alone(self, path):
        assert "zerowidth" not in shape(path, "\u2764\ufe0f")

    def test_shows_direction_overrides(self, path):
        assert "bidi" in shape(path, "a \u202e b")

    def test_spells_out_smuggled_text(self, path):
        assert shape(path, "\U000e0068\U000e0069") == ["tagE0068", "tagE0069"]

    @pytest.mark.parametrize(
        ("text", "marked"),
        [
            ("p\u0430ypal", 1),
            ("na\u0457ve no\u0451l", 2),
            ("\u0430", 1),
            ("if (\u0441\u043e\u0440\u0443 == \u0445)", 5),
            ("x = \u0441\u043e\u0440\u0443", 4),
            ("Привет, p\u0430ypal", 1),
        ],
    )
    def test_marks_look_alikes(self, path, text, marked):
        assert sum(name.startswith("fake") for name in shape(path, text)) == marked

    @pytest.mark.parametrize("text", ["Привет, а сор и оса", "А вот — её «оса» (с миром)", "Її їжа, ось"])
    def test_leaves_cyrillic_text_alone(self, path, text):
        assert not [name for name in shape(path, text) if name.startswith("fake")]
