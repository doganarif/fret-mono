"""Build Fret Mono and Fret Mono NF (with Nerd Fonts icons) into dist/."""

import tomllib
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from letters import letters
from reveal import FEATURES, reveal
from stroke import ADV, BOTTOM, CAP, TOP, XH, box, merge
from symbols import symbols

ROOT = Path(__file__).parent.parent
ICONS = ROOT / "sources/icons/SymbolsNerdFontMono-Regular.ttf"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
HOME = "https://github.com/doganarif/fret-mono"
UPM = 1600
SLANT = 1 / 6  # one pixel sideways for every six up, about 9.5 degrees
FAMILIES = ("Fret Mono", "Fret Mono NF")
STYLES = {
    "Regular": (148, 110, False),
    "Bold": (215, 150, False),
    "Italic": (148, 110, True),
    "Bold Italic": (215, 150, True),
}


def to_glyph(path):
    path.simplify(fix_winding=True, clockwise=True)
    pen = TTGlyphPen(None)
    path.draw(Cu2QuPen(pen, max_err=0.5))
    return pen.glyph()


def slant(path):
    return path.transform(1, 0, SLANT, 1, -SLANT * XH / 2, 0)


def nerd_icons(taken):
    """Scale every icon to one cell and center it vertically."""
    source = TTFont(ICONS)
    outlines, hhea = source.getGlyphSet(), source["hhea"]
    for code, name in source.getBestCmap().items():
        if code in taken:
            continue
        scale = ADV / outlines[name].width
        lift = (TOP + BOTTOM) / 2 - scale * (hhea.ascent + hhea.descent) / 2
        pen = TTGlyphPen(None)
        outlines[name].draw(TransformPen(pen, (scale, 0, 0, scale, 0, lift)))
        yield code, pen.glyph()


def build(family, style):
    sv, sh, italic = STYLES[style]
    bold = "Bold" in style
    lean = slant if italic else lambda path: path

    drawn = {ord(ch): to_glyph(lean(merge(parts))) for ch, parts in letters(sv, sh, bold).items()}
    drawn |= {code: to_glyph(path) for code, path in symbols().items() if code not in drawn}
    hidden, badges = reveal(sv, sh, bold)
    drawn |= {code: to_glyph(path) for code, path in hidden.items()}
    if family.endswith("NF"):
        drawn |= dict(nerd_icons(set(drawn)))

    names = {code: f"uni{code:04X}" if code < 0x10000 else f"u{code:X}" for code in sorted(drawn)}
    notdef = merge([box(100, 0, 900, CAP), box(200, 100, 800, CAP - 100)], pathops.PathOp.DIFFERENCE)
    glyphs = {".notdef": to_glyph(notdef)}
    glyphs |= {name: drawn[code] for code, name in names.items()}
    glyphs |= {name: to_glyph(lean(path) if name.startswith("fake") else path) for name, path in badges.items()}

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(names)
    fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({name: (ADV, getattr(glyf[name], "xMin", 0)) for name in glyphs})
    fb.setupHorizontalHeader(ascent=TOP, descent=BOTTOM, caretSlopeRise=6 if italic else 1, caretSlopeRun=int(italic))

    file_name = f"{family}-{style}".replace(" ", "")
    icon_note = " Icons keep their own licenses, see the licenses folder." if family.endswith("NF") else ""
    fb.setupNameTable(
        {
            "copyright": f"Copyright 2026 The Fret Mono Project Authors ({HOME})",
            "familyName": family,
            "styleName": style,
            "uniqueFontIdentifier": f"{VERSION};{file_name}",
            "fullName": f"{family} {style}",
            "version": f"Version {VERSION}",
            "psName": file_name,
            "designer": "Arif Dogan",
            "vendorURL": HOME,
            "licenseDescription": f"Licensed under the SIL Open Font License, Version 1.1.{icon_note}",
            "licenseInfoURL": "https://openfontlicense.org",
        }
    )
    fb.setupOS2(
        version=4,
        fsType=0,  # free to embed
        usWeightClass=700 if bold else 400,
        fsSelection=1 << 7 | italic | bold << 5 | (style == "Regular") << 6,
        sTypoAscender=TOP,
        sTypoDescender=BOTTOM,
        sTypoLineGap=0,
        usWinAscent=TOP,
        usWinDescent=-BOTTOM,
        sxHeight=XH,
        sCapHeight=CAP,
        xAvgCharWidth=ADV,
    )
    panose = fb.font["OS/2"].panose
    panose.bFamilyType, panose.bProportion = 2, 9  # monospaced text
    fb.setupPost(isFixedPitch=1, italicAngle=-9.46 if italic else 0, underlinePosition=-200, underlineThickness=100)
    fb.font["head"].macStyle = bold | italic << 1
    fb.addOpenTypeFeatures(FEATURES)

    out = ROOT / "dist" / f"{file_name}.ttf"
    fb.save(out)
    return f"{out.name}: {len(names)} characters"


if __name__ == "__main__":
    (ROOT / "dist").mkdir(exist_ok=True)
    with ProcessPoolExecutor() as pool:
        print(*pool.map(build, *zip(*product(FAMILIES, STYLES), strict=True)), sep="\n")
