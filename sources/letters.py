"""Letters, digits and punctuation. Outer stroke edges sit on whole pixels."""

import unicodedata

from stroke import ADV, CAP, DESC, XH, Stroke, box, disc

# Crowded glyphs get thinner strokes so they do not look darker than their neighbours.
CROWDED = {
    "m": 0.88,
    "w": 0.82,
    "W": 0.82,
    "M": 0.9,
    "%": 0.8,
    "#": 0.85,
    "@": 0.82,
    "*": 0.8,
    "$": 0.9,
    "&": 0.94,
    "æ": 0.82,
    "Æ": 0.85,
    "œ": 0.82,
    "Œ": 0.85,
    "‰": 0.7,
    "€": 0.92,
    "™": 0.5,
    "©": 0.6,
    "®": 0.6,
}

CROWDED.update({ch: 0.84 for ch in "жшщыюфЖШЩЫЮФ"})

# Cyrillic letters that are drawn exactly like a Latin one.
LOOKALIKES = dict(zip("аеорсухіјѕАВЕКМНОРСТХІЈЅ", "aeopcyxijsABEKMHOPCTXIJS", strict=True))

# Glyphs that only clog up in Bold.
CROWDED_BOLD = {
    '"': 0.8,
    "4": 0.88,
    "¶": 0.6,
    "§": 0.75,
    "«": 0.75,
    "»": 0.75,
    "≈": 0.8,
    "≠": 0.85,
    "≡": 0.85,
    "∞": 0.8,
    "ß": 0.9,
    "¥": 0.85,
    "ø": 0.85,
    "Ø": 0.85,
}


def letters(sv, sh, bold=False):
    hv, hh = sv / 2, sh / 2
    L, R, C = 100 + hv, 900 - hv, 500
    B, XT, CT, DB = hh, XH - hh, CAP - hh, DESC + hh
    d = 200 if not bold else 240  # full stop size
    S = lambda: Stroke(sv, sh)
    line = lambda first, *rest: S().m(*first).l(*rest)
    h = lambda x0, x1, y: line((x0, y), (x1, y))
    v = lambda x, y0, y1: line((x, y0), (x, y1))
    dot = lambda x, y, s=d: box(x - s / 2, y, x + s / 2, y + s)
    tittle = lambda x, y=1080: dot(x, y, 170 if not bold else 210)

    def ring(x0, y0, x1, y1, ry=None):
        cx, ry = (x0 + x1) / 2, ry or (y1 - y0) * 0.42
        return (
            S()
            .m(cx, y1)
            .q(x1, y1, x1, y1 - ry)
            .l((x1, y0 + ry))
            .q(x1, y0, cx, y0)
            .q(x0, y0, x0, y0 + ry)
            .l((x0, y1 - ry))
            .q(x0, y1, cx, y1)
            .z()
        )

    arch = lambda: S().m(L, 520).q(L, XT, 520, XT).q(R, XT, R, 540).l((R, 0))
    bowl = lambda: S().m(L, 560).q(L, XT, 520, XT).q(R, XT, R, 540).l((R, 360)).q(R, B, 520, B).q(L, B, L, 340)

    def ess(top, y_hi, l=L, r=R):
        mid = top / 2 + hh / 2
        up, lo = (top + mid) / 2 + 10, 2 * mid - (top + mid) / 2 - 10
        bend = (up - mid) * 0.8
        return (
            S()
            .m(r, y_hi)
            .q(r, top, C, top)
            .q(l, top, l, up)
            .c(l, up - bend, 330, mid + 28, C, mid)
            .c(670, mid - 28, r, lo + bend, r, lo)
            .q(r, B, C, B)
            .q(l, B, l, top + B - y_hi)
        )

    g = {" ": [], "\u00a0": []}
    # lowercase
    g["a"] = [
        S().m(L + 30, 690).q(L + 30, XT, 490, XT).q(R, XT, R, 570).l((R, 0)),
        S().m(R, 500).l((430, 500)).q(L, 500, L, 275).q(L, B, 420, B).q(R, B, R, 330),
    ]
    g["b"] = [v(L, 0, CAP), bowl()]
    g["c"] = [S().m(R, 620).q(R, XT, 510, XT).q(L, XT, L, 540).l((L, 360)).q(L, B, 510, B).q(R, B, R, 280)]
    g["d"] = [v(R, 0, CAP), bowl().mirror()]
    g["e"] = [
        S()
        .m(L, 450)
        .l((R, 450), (R, 560))
        .q(R, XT, 500, XT)
        .q(L, XT, L, 540)
        .l((L, 360))
        .q(L, B, 510, B)
        .q(R - 10, B, R - 10, 240)
    ]
    fx = 400 + hv
    g["f"] = [S().m(900, CT).l((700, CT)).q(fx, CT, fx, 930).l((fx, 0)), h(100, 870, XT)]
    g["g"] = [S().m(R, XH).l((R, 0)).q(R, DB, 480, DB).l((180, DB)), bowl().mirror()]
    g["h"] = [v(L, 0, CAP), arch()]
    ix = 600 - hv
    g["ı"] = [S().m(180, XT).l((ix, XT), (ix, B)), h(130, 900, B)]
    g["i"] = g["ı"] + [tittle(ix - 20)]
    jx = 700 - hv
    g["ȷ"] = [S().m(230, XT).l((jx, XT), (jx, 0)).q(jx, DB, 380, DB).l((130, DB))]
    g["j"] = g["ȷ"] + [tittle(jx - 20)]
    g["k"] = [v(L, 0, CAP), line((L, 270), (960, 1010)).clip(0, XH), line((390, 540), (890, -60)).clip(0, XH)]
    lx = 500 - hv
    g["l"] = [S().m(130, CT).l((lx, CT), (lx, 300)).q(lx, B, 720, B).l((900, B))]
    g["m"] = [
        v(L, 0, XH),
        S().m(L, 620).q(L, XT, 330, XT).q(C, XT, C, 640).l((C, 0)),
        S().m(C, 620).q(C, XT, 700, XT).q(R, XT, R, 640).l((R, 0)),
    ]
    g["n"] = [v(L, 0, XH), arch()]
    g["o"] = [ring(L, B, R, XT)]
    g["p"] = [v(L, DESC, XH), bowl()]
    g["q"] = [v(R, DESC, XH), bowl().mirror()]
    rx = 200 + hv
    g["r"] = [v(rx, 0, XH), S().m(rx, 480).q(rx, XT, 620, XT).q(R, XT, R, 610)]
    g["s"] = [ess(XT, 660, L + 10, R - 10)]
    tx = 300 + hv
    g["t"] = [S().m(tx, 1130).l((tx, 300)).q(tx, B, 620, B).l((880, B)), h(100, 870, XT)]
    g["u"] = [v(R, 0, XH), arch().turn(450)]
    g["v"] = [line((130, 1000), (C, 60), (870, 1000)).clip(0, XH)]
    g["w"] = [line((95, 1000), (285, 60), (C, 700), (715, 60), (905, 1000)).clip(0, XH)]
    g["x"] = [line((90, 990), (910, -90)).clip(0, XH), line((910, 990), (90, -90)).clip(0, XH)]
    g["y"] = [
        line((130, 1000), (520, 40)).clip(0, XH),
        S().m(910, 1000).l((490, -60)).c(410, -250, 330, DB, 160, DB).clip(DESC, XH),
    ]
    g["z"] = [line((130, XT), (820 - hv / 3, XT), (170 + hv / 3, B), (880, B))]
    # uppercase
    g["A"] = [line((80, -80), (C, 1150), (920, -80)).clip(0, CAP), h(270, 730, 350)]
    g["B"] = [
        S().m(450, 650).l((L, 650), (L, CT), (480, CT)).q(R - 40, CT, R - 40, 920).q(R - 40, 650, 480, 650),
        S().m(L, 650).l((L, B), (490, B)).q(R, B, R, 345).q(R, 650, 490, 650).l((L, 650)),
    ]
    g["C"] = [S().m(R, 860).q(R, CT, 510, CT).q(L, CT, L, 760).l((L, 440)).q(L, B, 510, B).q(R, B, R, 340)]
    g["D"] = [S().m(L, B).l((L, CT), (420, CT)).q(R, CT, R, 760).l((R, 440)).q(R, B, 420, B).z()]
    g["E"] = [line((880, CT), (L, CT), (L, B), (880, B)), h(L, 800, 650)]
    g["F"] = [line((890, CT), (L, CT), (L, 0)), h(L, 820, 650)]
    g["G"] = [
        S()
        .m(R, 880)
        .q(R, CT, 510, CT)
        .q(L, CT, L, 760)
        .l((L, 440))
        .q(L, B, 500, B)
        .q(R, B, R, 400)
        .l((R, 550), (520, 550))
    ]
    g["H"] = [v(L, 0, CAP), v(R, 0, CAP), h(L, R, 650)]
    g["I"] = [v(ix, 0, CAP), h(170, 900, CT), h(170, 900, B)]
    Jx = 800 - hv
    g["J"] = [S().m(320, CT).l((Jx, CT), (Jx, 360)).q(Jx, B, 440, B).q(L, B, L, 330)]
    g["K"] = [v(L, 0, CAP), line((L, 400), (930, 1310)).clip(0, CAP), line((400, 730), (930, -90)).clip(0, CAP)]
    g["L"] = [line((L + 40, CAP), (L + 40, B), (890, B))]
    g["M"] = [v(L, 0, CAP), v(R, 0, CAP), line((130, 1290), (C, 560), (870, 1290)).clip(0, CAP)]
    g["N"] = [v(L, 0, CAP), v(R, 0, CAP), line((120, 1290), (880, -90)).clip(0, CAP)]
    g["O"] = [ring(L, B, R, CT)]
    g["P"] = [S().m(L, 0).l((L, CT), (500, CT)).q(R, CT, R, 860).q(R, 550, 500, 550).l((L, 550))]
    g["Q"] = g["O"] + [line((520, 330), (930, -170))]
    g["R"] = g["P"] + [line((480, 560), (890, -80)).clip(0, CAP)]
    g["S"] = [ess(CT, 890)]
    Tx = 400 + hv
    g["T"] = [v(Tx, 0, CAP), h(2 * Tx - 865, 865, CT)]
    g["U"] = [S().m(L, CAP).l((L, 400)).q(L, B, C, B).q(R, B, R, 400).l((R, CAP))]
    g["V"] = [line((90, 1300), (C, 60), (910, 1300)).clip(0, CAP)]
    g["W"] = [line((85, 1300), (275, 60), (C, 880), (725, 60), (915, 1300)).clip(0, CAP)]
    g["X"] = [line((80, 1290), (920, -90)).clip(0, CAP), line((920, 1290), (80, -90)).clip(0, CAP)]
    g["Y"] = [line((Tx - 415, 1300), (Tx, 560), (Tx + 415, 1300)).clip(0, CAP), v(Tx, 0, 590)]
    g["Z"] = [line((130, CT), (825 - hv / 3, CT), (165 + hv / 3, B), (890, B))]
    # digits
    g["0"] = [ring(L, B, R, CT), _weight(line((385, 410), (615, 790)), 0.72 if bold else 1)]
    g["1"] = [line((160, 880), (540, 1172)).clip(0, CAP), v(ix, 0, CAP), h(150, 900, B)]
    g["2"] = [S().m(L, 880).q(L, CT, 500, CT).q(R, CT, R, 870).c(R, 600, 250, 430, L + 20, B).l((900, B))]
    g["3"] = [
        S().m(L, 930).q(L, CT, 490, CT).q(R - 30, CT, R - 30, 900).q(R - 30, 650, 480, 650).l((330, 650)),
        S().m(480, 650).q(R, 650, R, 350).q(R, B, 490, B).q(L, B, L, 280),
    ]
    x4 = 700 - hv
    g["4"] = [v(x4, 0, CAP), line((x4 + 30, 1290), (L, 350), (920, 350)).clip(0, CAP)]
    g["5"] = [
        S().m(860, CT).l((L + 20, CT), (L + 20, 750), (490, 750)).q(R, 750, R, 400).q(R, B, 490, B).q(L, B, L, 270)
    ]
    six = lambda: (
        S()
        .m(R - 20, 950)
        .q(R - 20, CT, 520, CT)
        .q(L, CT, L, 760)
        .l((L, 390))
        .q(L, B, C, B)
        .q(R, B, R, 390)
        .q(R, 750, C, 750)
        .q(L, 750, L, 420)
    )
    g["6"] = [six()]
    g["7"] = [line((100, CT), (R, CT), (R, 1030), (360, -120)).clip(0, CAP)]
    g["8"] = [ring(L + 30, 650, R - 30, CT), ring(L, B, R, 650)]
    g["9"] = [six().turn(600)]
    # punctuation
    comma = lambda x, y: line((x + 60, y + 230), (x - 100, y - 230))
    g["."] = [dot(490, 0)]
    g[","] = [comma(500, 0)]
    g[":"] = [dot(490, 0), dot(490, 650)]
    g[";"] = [comma(500, 0), dot(490, 650)]
    ex = 400 + hv
    g["!"] = [v(ex, 380, CAP), dot(ex, 0)]
    g["?"] = [
        S()
        .m(L + 20, 930)
        .q(L + 20, CT, 480, CT)
        .q(R - 20, CT, R - 20, 900)
        .q(R - 20, 640, 600, 610)
        .q(ex, 580, ex, 380),
        dot(ex, 0),
    ]
    g["¡"] = [v(ex, -300, 520), dot(ex, 700)]
    g["¿"] = [
        S()
        .m(L + 20, 930)
        .q(L + 20, CT, 480, CT)
        .q(R - 20, CT, R - 20, 900)
        .q(R - 20, 640, 600, 610)
        .q(ex, 580, ex, 380)
        .turn(450),
        dot(ADV - ex, 900 - d),
    ]
    g["'"] = [v(ex, 800, 1250)]
    g['"'] = [v(350, 800, 1250), v(650, 800, 1250)]
    g["`"] = [line((320, 1250), (560, 1000))]
    g["´"] = [line((680, 1250), (440, 1000))]
    g["-"] = g["\u00ad"] = g["‐"] = g["‑"] = [h(150, 850, 550)]
    g["–"] = [h(50, 950, 550)]
    g["—"] = [h(0, 1000, 550)]
    g["_"] = [h(0, 1000, -150)]
    g["¯"] = [h(150, 850, 1250)]
    g["…"] = [dot(x, 0, d * 0.85) for x in (170, 500, 830)]
    g["·"] = [dot(490, 450)]
    g["•"] = [disc(490, 550, 210)]
    g["‘"] = [line((560, 850), (440, 1250))]
    g["’"] = [line((560, 1250), (440, 850))]
    g["‚"] = [comma(500, 0)]
    g["“"] = [line((380, 850), (260, 1250)), line((740, 850), (620, 1250))]
    g["”"] = [line((380, 1250), (260, 850)), line((740, 1250), (620, 850))]
    g["„"] = [comma(330, 0), comma(690, 0)]
    g["("] = [S().m(730, 1350).c(490, 1170, 365, 880, 365, 550).c(365, 220, 490, -70, 730, -250)]
    g[")"] = [S().m(270, 1350).c(510, 1170, 635, 880, 635, 550).c(635, 220, 510, -70, 270, -250)]
    bracket = lambda: line((750, 1350), (365, 1350), (365, -250), (750, -250))
    g["["], g["]"] = [bracket()], [bracket().mirror()]
    brace = lambda: (
        S()
        .m(830, 1350)
        .l((720, 1350))
        .q(465, 1350, 465, 1130)
        .l((465, 780))
        .q(465, 550, 250, 550)
        .l((150, 550))
        .m(250, 550)
        .q(465, 550, 465, 320)
        .l((465, -30))
        .q(465, -250, 720, -250)
        .l((830, -250))
    )
    g["{"], g["}"] = [brace()], [brace().mirror()]
    g["/"] = [line((130, -200), (870, 1300))]
    g["\\"] = [line((130, 1300), (870, -200))]
    g["|"] = [v(ex, -300, 1400)]
    g["¦"] = [v(ex, -300, 450), v(ex, 650, 1400)]
    g["#"] = [line((250, 0), (400, CAP)), line((600, 0), (750, CAP)), h(110, 930, 850), h(70, 890, 350)]
    g["$"] = [ess(CT, 890), v(C, -170, 80), v(C, 1120, 1370)]
    g["%"] = [ring(105, 740, 405, CT, 190), ring(595, B, 895, 460, 190), line((170, 0), (830, CAP))]
    g["&"] = [
        S()
        .m(960, -80)
        .l((300, 790))
        .c(230, 885, 220, 940, 220, 980)
        .q(220, CT, 445, CT)
        .q(670, CT, 670, 970)
        .c(670, 780, 500, 720, 340, 620)
        .c(220, 545, L, 450, L, 320)
        .q(L, B, 430, B)
        .c(690, B, 860, 270, 870, 600)
        .clip(0, CAP)
    ]
    g["@"] = [
        S()
        .m(800, -150)
        .l((560, -150))
        .q(L - 30, -150, L - 30, 300)
        .l((L - 30, 750))
        .q(L - 30, CT, C, CT)
        .q(R + 30, CT, R + 30, 800)
        .l((R + 30, 250)),
        S().m(R + 30, 760).l((640, 760)).q(400, 760, 400, 560).l((400, 450)).q(400, 250, 640, 250).l((R + 30, 250)),
    ]
    star = lambda cy: [
        v(500, cy - 310, cy + 310),
        line((230, cy - 155), (770, cy + 155)),
        line((230, cy + 155), (770, cy - 155)),
    ]
    g["*"] = star(890)
    g["^"] = [line((190, 660), (C, 1140), (810, 660))]
    # operators, all centered on y = 550
    plus = [h(110, 890, 550), v(500, 160, 940)]
    g["+"] = plus
    g["="] = [h(120, 880, 750), h(120, 880, 350)]
    g["±"] = [h(110, 890, 650), v(500, 320, 980), h(110, 890, B)]
    g["×"] = [line((210, 260), (790, 840)), line((210, 840), (790, 260))]
    g["÷"] = [h(110, 890, 550), dot(500, 790, d * 0.85), dot(500, 310 - d * 0.85, d * 0.85)]
    wave = lambda y: (
        S().m(140, y - 120).c(180, y + 140, 330, y + 140, 500, y).c(670, y - 140, 820, y - 140, 860, y + 120)
    )
    g["~"] = [wave(550)]
    g["≈"] = [wave(750), wave(350)]
    less = lambda dy=0: line((860, 950 + dy), (180, 550 + dy), (860, 150 + dy))
    g["<"], g[">"] = [less()], [less().mirror()]
    g["≤"], g["≥"] = [less(150), h(140, 860, B)], [less(150).mirror(), h(140, 860, B)]
    g["≠"] = g["="] + [line((300, 130), (700, 970))]
    g["≡"] = [h(120, 880, y) for y in (250, 550, 850)]
    g["¬"] = [line((120, 650), (880 - hv, 650), (880 - hv, 330))]
    guil = lambda x: line((x + 330, 900), (x, 550), (x + 330, 200))
    g["‹"], g["›"] = [guil(330)], [guil(330).mirror()]
    g["«"], g["»"] = [guil(150), guil(510)], [guil(150).mirror(), guil(510).mirror()]
    g["°"] = [ring(300, 840, 700, 1200, 180)]
    g["∞"] = [
        S()
        .m(500, 550)
        .c(620, 760, 700, 800, 760, 800)
        .q(900, 800, 900, 550)
        .q(900, 300, 760, 300)
        .c(700, 300, 620, 340, 500, 550)
        .c(380, 760, 300, 800, 240, 800)
        .q(100, 800, 100, 550)
        .q(100, 300, 240, 300)
        .c(300, 300, 380, 340, 500, 550)
    ]
    # currency, marks, a few Greek letters used in code
    g["€"] = [
        S().m(890, 960).q(840, CT, 640, CT).q(270, CT, 270, 760).l((270, 440)).q(270, B, 640, B).q(840, B, 890, 240),
        h(80, 690, 710),
        h(80, 650, 490),
    ]
    g["£"] = [
        S().m(840, 930).q(840, CT, 610, CT).q(360, CT, 360, 900).l((360, 300)).c(360, 160, 270, B, 130, B).l((890, B)),
        h(130, 700, 600),
    ]
    g["¥"] = g["Y"] + [h(190, 710, 480), h(190, 710, 250)]
    g["¢"] = g["c"] + [v(510, -170, 80), v(510, 820, 1070)]
    g["§"] = [
        S()
        .m(780, 1060)
        .q(780, CT, 500, CT)
        .q(220, CT, 220, 1000)
        .c(220, 800, 800, 760, 800, 550)
        .q(800, 380, 600, 380),
        S()
        .m(780, 1060)
        .q(780, CT, 500, CT)
        .q(220, CT, 220, 1000)
        .c(220, 800, 800, 760, 800, 550)
        .q(800, 380, 600, 380)
        .turn(500),
    ]
    g["¶"] = [
        line((860, -200), (860, CT), (420, CT)).l((420, CT)),
        S().m(620, CT).l((430, CT)).q(130, CT, 130, 900).q(130, 600, 430, 600).l((620, 600)),
        v(620, -200, CAP),
    ]
    small = lambda ch, k, dx, dy: [_copy(p).map(lambda x, y: (500 + (x - 500) * k + dx, y * k + dy)) for p in g[ch]]
    for ch, src in {"²": "2", "³": "3", "¹": "1", "ª": "a", "º": "o"}.items():
        g[ch] = [_weight(p, 0.8) for p in small(src, 0.55, 0, 560)]
    for ch, (top, bottom) in {"½": "12", "¼": "14", "¾": "34"}.items():
        g[ch] = [_weight(p, 0.65) for p in small(top, 0.45, -260, 690) + small(bottom, 0.45, 260, 0)] + [
            _weight(line((170, 330), (830, 870)), 0.65)
        ]
    g["©"] = [ring(60, 180, 940, 1060)] + small("C", 0.4, 0, 380)
    g["®"] = [ring(60, 180, 940, 1060)] + small("R", 0.4, 20, 380)
    g["™"] = small("T", 0.46, -230, 650) + small("M", 0.46, 250, 650)
    g["µ"] = g["μ"] = [v(L, DESC, XH)] + g["u"]
    g["λ"] = [line((180, CT), (300, CT), (890, -80)).clip(0, CAP), line((520, 640), (110, -80)).clip(0, CAP)]
    g["π"] = [h(70, 930, XT), v(290, 0, XH), S().m(700, XH).l((700, 250)).q(700, B, 900, B)]
    # letters that have no Unicode decomposition
    slash = lambda top: line((90, -70), (910, top + 70))
    g["ø"], g["Ø"] = g["o"] + [slash(XH)], g["O"] + [slash(CAP)]
    g["ł"] = g["l"] + [line((180, 540), (720, 800))]
    g["Ł"] = g["L"] + [line((30, 520), (560, 800))]
    g["đ"] = g["d"] + [h(480, 990, 1020)]
    g["Đ"] = g["Ð"] = g["D"] + [h(10, 500, 650)]
    g["ð"] = [
        ring(L, B, R, 760),
        S().m(330, 1180).c(620, 1100, R, 900, R, 480),
        line((330, 900), (740, 1120)),
    ]
    g["¨"] = [tittle(300), tittle(700)]
    g["¤"] = [
        ring(280, 330, 720, 770, 190),
        *(line((500 + 330 * x, 550 + 330 * y), (500 + 190 * x, 550 + 190 * y)) for x in (-1, 1) for y in (-1, 1)),
    ]
    g["þ"] = [v(L, DESC, CAP), bowl()]
    g["Þ"] = [v(L, 0, CAP), S().m(L, 950).l((500, 950)).q(R, 950, R, 620).q(R, 290, 500, 290).l((L, 290))]
    g["ß"] = [
        S().m(L, 0).l((L, 920)).q(L, CT, 460, CT).q(790, CT, 790, 930).q(790, 700, 540, 700).l((430, 700)),
        S().m(540, 700).q(R, 700, R, 370).q(R, B, 560, B).l((400, B)),
    ]
    g["ẞ"] = [
        S().m(L, 0).l((L, 860)).q(L, CT, 450, CT).l((840, CT), (520, 720)).q(R, 720, R, 370).q(R, B, 560, B).l((400, B))
    ]
    half_e = lambda x: (
        S()
        .m(x, 450)
        .l((910, 450), (910, 620))
        .q(910, XT, 710, XT)
        .q(x, XT, x, 600)
        .l((x, 300))
        .q(x, B, 710, B)
        .q(900, B, 900, 240)
    )
    g["æ"] = [
        half_e(500),
        S().m(130, 720).q(130, XT, 310, XT).q(500, XT, 500, 620),
        S().m(500, 500).l((300, 500)).q(90, 500, 90, 270).q(90, B, 280, B).q(500, B, 500, 300),
    ]
    g["œ"] = [
        half_e(500),
        S().m(500, 600).q(500, XT, 295, XT).q(90, XT, 90, 600).l((90, 300)).q(90, B, 295, B).q(500, B, 500, 300),
    ]
    g["Æ"] = [
        line((950, CT), (500, CT), (500, B), (950, B)),
        h(500, 880, 650),
        line((500, 1290), (60, -80)).clip(0, CAP),
        h(200, 500, 350),
    ]
    g["Œ"] = [
        line((950, CT), (500, CT), (500, B), (950, B)),
        h(500, 880, 650),
        S().m(520, CT).l((430, CT)).q(90, CT, 90, 800).l((90, 400)).q(90, B, 430, B).l((520, B)),
    ]

    # Cyrillic (Russian, Ukrainian, Belarusian): one set of shapes, drawn at capital and lowercase height
    def cyrillic(top, mid):
        t = top - hh
        low_bowl = lambda x, end: (
            S().m(x, mid).l((end - 260, mid)).q(end, mid, end, (mid + B) / 2).q(end, B, end - 260, B).l((x, B))
        )
        tail = lambda x: v(x, -210, 2 * hh)
        diag = lambda *p: line(*p).clip(0, top)
        return {
            "г": [line((860, t), (L, t), (L, 0))],
            "ґ": [line((830, top + 190), (830, t), (L, t), (L, 0))],
            "д": [
                S().m(210, B).c(290, 300, 320, top * 0.6, 330, t).l((770, t), (770, B)),
                h(40, 960, B),
                tail(40 + hv),
                tail(960 - hv),
            ],
            "ж": [
                v(C, 0, top),
                diag((40, top + 90), (420, mid), (40, -90)),
                diag((960, top + 90), (580, mid), (960, -90)),
                h(400, 600, mid),
            ],
            "з": [
                S()
                .m(L, top - 270)
                .q(L, t, 490, t)
                .q(R - 30, t, R - 30, (t + mid) / 2)
                .q(R - 30, mid, 480, mid)
                .l((330, mid)),
                S().m(480, mid).q(R, mid, R, (mid + B) / 2).q(R, B, 490, B).q(L, B, L, 260),
            ],
            "и": [v(L, 0, top), v(R, 0, top), diag((880, top + 90), (120, -90))],
            "л": [S().m(70, B).q(280, B, 300, top * 0.45).l((320, t), (R, t), (R, 0))],
            "п": [line((L, 0), (L, t), (R, t), (R, 0))],
            "ц": [line((L, top), (L, B), (960, B)), v(790, 0, top), tail(960 - hv)],
            "ч": [S().m(L, top).l((L, mid + 130)).q(L, mid - 120, 450, mid - 120).l((R, mid - 120)), v(R, 0, top)],
            "ш": [v(L, 0, top), v(C, 0, top), v(R, 0, top), h(L, R, B)],
            "щ": [v(L - 20, 0, top), v(460, 0, top), v(800, 0, top), h(L - 20, 970, B), tail(970 - hv)],
            "ъ": [h(30, 330, t), v(330, 0, top), low_bowl(330, R)],
            "ы": [v(L - 20, 0, top), low_bowl(L - 20, 600), v(R + 20, 0, top)],
            "ь": [v(L + 20, 0, top), low_bowl(L + 20, R)],
            "э": [
                S()
                .m(R, top - 280)
                .q(R, t, 510, t)
                .q(L, t, L, top * 0.62)
                .l((L, top * 0.38))
                .q(L, B, 510, B)
                .q(R, B, R, 280)
                .mirror(),
                h(400, R, mid),
            ],
            "ю": [v(L - 20, 0, top), h(L, 400, mid), ring(400, B, R + 20, t)],
            "я": [
                S()
                .m(R, 0)
                .l((R, t), (480, t))
                .q(L, t, L, (t + mid) / 2 - 20)
                .q(L, mid - 90, 480, mid - 90)
                .l((R, mid - 90)),
                diag((520, mid - 80), (110, -90)),
            ],
        }

    for ch, parts in cyrillic(CAP, 650).items():
        g[ch.upper()] = parts
    g.update(cyrillic(XH, 450))
    g["Є"], g["є"] = [g["Э"][0], h(400, R, 650)], [g["э"][0], h(400, R, 450)]
    for ch in "Єє":
        g[ch] = [_copy(p).mirror() for p in g[ch]]
    g["Б"] = [line((850, CT), (L, CT), (L, B)), g["Ь"][1].map(lambda x, y: (x if x > 200 else L, y))]
    g["Ь"] = [
        v(L + 20, 0, CAP),
        S().m(L + 20, 650).l((R - 260, 650)).q(R, 650, R, (650 + B) / 2).q(R, B, R - 260, B).l((L + 20, B)),
    ]
    g["б"] = [ring(L, B, R, 760), S().m(850, 1130).c(420, 1080, L, 960, L, 480)]
    g["в"] = [
        S().m(450, 470).l((L, 470), (L, XT), (470, XT)).q(R - 40, XT, R - 40, 660).q(R - 40, 470, 470, 470),
        S().m(L, 470).l((L, B), (490, B)).q(R, B, R, 260).q(R, 470, 490, 470),
    ]
    g["к"] = [v(L, 0, XH), line((L, 330), (920, 1000)).clip(0, XH), line((400, 560), (910, -80)).clip(0, XH)]
    g["м"] = [v(L, 0, XH), v(R, 0, XH), line((130, 980), (C, 330), (870, 980)).clip(0, XH)]
    g["н"] = [v(L, 0, XH), v(R, 0, XH), h(L, R, 450)]
    g["т"] = [v(Tx, 0, XH), h(2 * Tx - 845, 845, XT)]
    g["У"] = [
        line((110, 1300), (540, 420)).clip(0, CAP),
        S().m(900, 1300).l((560, 380)).c(450, 100, 380, B, 190, B).clip(0, CAP),
    ]
    g["Ф"] = [v(C, 0, CAP), ring(L - 20, 230, R + 20, 970)]
    g["ф"] = [v(C, DESC, CAP), ring(L - 20, B, R + 20, XT)]
    for ch, latin in LOOKALIKES.items():
        g[ch] = g[latin]

    if bold:
        for ch, weight in CROWDED_BOLD.items():
            for part in g[ch]:
                if isinstance(part, Stroke):
                    _weight(part, part.weight * weight)
    for ch, weight in CROWDED.items():
        for part in g.get(ch, []):
            if isinstance(part, Stroke):
                _weight(part, weight if not bold else weight**1.5)
    _add_accents(g, S, line, h, tittle, ring)
    return g


def _copy(stroke):
    twin = Stroke(stroke.sv, stroke.sh)
    twin.ops, twin.band, twin.weight = list(stroke.ops), None, stroke.weight
    if stroke.band:  # clipped diagonals would overshoot when scaled, so trim them at the band instead
        twin.ops = _trim(stroke.ops, *stroke.band)
    return twin


def _trim(ops, y0, y1):
    points = [o[1] for o in ops]
    if len(points) < 2 or any(o[0] == "c" for o in ops):
        return list(ops)

    def cut(a, b):
        y = min(max(a[1], y0), y1)
        return (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y) if b[1] != a[1] else a

    points[0], points[-1] = cut(points[0], points[1]), cut(points[-1], points[-2])
    return [("m" if i == 0 else "l", p) for i, p in enumerate(points)]


def _weight(stroke, weight):
    stroke.weight = weight
    return stroke


def _add_accents(g, S, line, h, tittle, ring):
    """Compose every Latin-1 / Latin Extended-A letter whose base and mark we can draw."""
    low, high = 1060, 1300
    above = {
        "\u0300": lambda y, x: [line((x - 170, y + 210), (x + 110, y))],
        "\u0301": lambda y, x: [line((x + 170, y + 210), (x - 110, y))],
        "\u0302": lambda y, x: [line((x - 220, y), (x, y + 170), (x + 220, y))],
        "\u030c": lambda y, x: [line((x - 220, y + 190), (x, y + 20), (x + 220, y + 190))],
        "\u0303": lambda y, x: [
            S()
            .m(x - 260, y + 30)
            .c(x - 200, y + 210, x - 110, y + 190, x, y + 100)
            .c(x + 110, y + 10, x + 200, y - 10, x + 260, y + 170)
        ],
        "\u0304": lambda y, x: [h(x - 250, x + 250, y + 90)],
        "\u0306": lambda y, x: [
            S().m(x - 210, y + 200).q(x - 210, y + 30, x, y + 30).q(x + 210, y + 30, x + 210, y + 200)
        ],
        "\u0307": lambda y, x: [tittle(x, y + 20)],
        "\u0308": lambda y, x: [tittle(x - 200, y + 20), tittle(x + 200, y + 20)],
        "\u030a": lambda y, x: [_weight(ring(x - 130, y, x + 130, y + 190, 90), 0.75)],
        "\u030b": lambda y, x: [line((x - 20, y + 210), (x - 190, y)), line((x + 260, y + 210), (x + 90, y))],
    }
    cedilla = lambda: (
        S().m(500, 40).l((500, -110), (570, -110)).q(690, -110, 690, -210).q(690, -330, 560, -330).l((370, -330))
    )
    ogonek = lambda x: S().m(x, 40).c(x - 140, -100, x - 170, -310, x + 60, -300)
    g["¸"] = [cedilla()]
    for code in [*range(0xC0, 0x180), *range(0x218, 0x21C), *range(0x400, 0x460)]:
        ch = chr(code)
        parts = unicodedata.normalize("NFD", ch)
        if ch in g or len(parts) != 2 or parts[0] not in g:
            continue
        base, mark = parts
        y = low if base.islower() and base not in "bdhkltб" else high
        x = {"i": 505, "j": 605, "I": 535, "J": 560, "і": 505, "І": 535}.get(base, 500)
        body = g[{"i": "ı", "j": "ȷ", "і": "ı"}.get(base, base)]
        if mark in above:
            g[ch] = body + above[mark](y, x)
        elif mark == "\u0327" and base in "cCsS":
            g[ch] = body + [cedilla()]
        elif mark in "\u0326\u0327":
            g[ch] = body + [line((560, -150), (440, -420))]
        elif mark == "\u0328":
            g[ch] = body + [ogonek(500 if base in "iIuUeE" else 820)]
