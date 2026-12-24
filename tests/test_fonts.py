from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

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

    @pytest.mark.parametrize("hidden", "\u00ad\u200b\u200d\u2060\ufeff")
    def test_shows_zero_width_characters(self, path, hidden):
        assert shape(path, f"is{hidden}Admin")[2] == "zerowidth"

    def test_shows_direction_overrides(self, path):
        assert "bidi" in shape(path, "a \u202e b")

    def test_spells_out_smuggled_text(self, path):
        assert shape(path, "\U000e0068\U000e0069") == ["tagE0068", "tagE0069"]

    def test_marks_look_alikes_inside_latin_words(self, path):
        assert shape(path, "p\u0430ypal")[1] == "fake0430"

    def test_marks_look_alikes_shaped_on_their_own(self, path):
        assert shape(path, "\u0430") == ["fake0430"]

    def test_leaves_cyrillic_text_alone(self, path):
        assert not [name for name in shape(path, "Привет, а сор и оса") if name.startswith("fake")]
