"""Terminal graphics: box drawing, blocks, braille, Powerline, arrows. The same in every style."""

import math
import unicodedata

from pathops import PathOp
from stroke import ADV, BOTTOM, TOP, Stroke, box, disc, merge, polygon

# Light line: x 400-500, y 500-600. Double: two light lines with one empty pixel between them.
X, Y = (400, 500), (500, 600)
DIRECTIONS = {"UP": "u", "DOWN": "d", "LEFT": "l", "RIGHT": "r", "VERTICAL": "ud", "HORIZONTAL": "lr"}
WEIGHTS = {"LIGHT": 1, "SINGLE": 1, "HEAVY": 2, "DOUBLE": 3}


def _arms(name):
    parts = [p.split() for p in name.split(" AND ")]
    weights = [w for p in parts for w in p if w in WEIGHTS]
    arms = {}
    for part in parts:
        weight = WEIGHTS[next((w for w in part if w in WEIGHTS), weights[0])]
        for word in part:
            for side in DIRECTIONS.get(word, ""):
                arms[side] = weight
    return arms


def _junction(arms):
    vertical, horizontal = [arms[s] for s in "ud" if s in arms], [arms[s] for s in "lr" if s in arms]
    v2, h2 = 3 in vertical, 3 in horizontal
    lines, channels = [], []
    for side, weight in arms.items():
        across = side in "lr"
        same, other, other_double = (horizontal, vertical, v2) if across else (vertical, horizontal, h2)
        lo, hi = Y if across else X  # thickness of this arm
        near, far = X if across else Y  # the light line it meets
        forward = side in "ru"
        end = (ADV if forward else 0) if across else (TOP if forward else BOTTOM)
        place = (
            (lambda a, b, s, e: box(min(s, e), a, max(s, e), b))
            if across
            else (lambda a, b, s, e: box(a, min(s, e), b, max(s, e)))
        )
        if weight == 3:
            start = (near - 100 if forward else far + 100) if other_double else (near if forward else far)
            lines.append(place(lo - 100, hi + 100, start, end))
            channels.append(place(lo, hi, near if forward else far, end))
            continue
        if other_double and len(same) == 1 and len(other) == 2:  # stops at the closer of the two lines
            start = far if forward else near
        elif other_double:
            start = near - 100 if forward else far + 100
        else:
            heavy = 2 in other
            start = near if forward else far + (100 if heavy else 0)
        lines.append(place(lo, hi + (100 if weight == 2 else 0), start, end))
    shape = merge(lines)
    if channels:
        doubles = merge([l for l, w in zip(lines, arms.values(), strict=True) if w == 3])
        singles = [l for l, w in zip(lines, arms.values(), strict=True) if w != 3]
        shape = merge([merge([doubles, *channels], PathOp.DIFFERENCE), *singles])
    return shape


def _box_drawing(code):
    name = unicodedata.name(chr(code)).removeprefix("BOX DRAWINGS ")
    pen = lambda: Stroke(100, 100)
    if "DIAGONAL" in name:
        rising, falling = pen().m(-40, -580).l((1040, 1580)), pen().m(-40, 1580).l((1040, -580))
        parts = {"UPPER RIGHT TO LOWER LEFT": [rising], "UPPER LEFT TO LOWER RIGHT": [falling]}
        return merge(next((p for key, p in parts.items() if key in name), [rising, falling]))
    if "ARC" in name:
        x, y = 450, 550
        ex, ey = (ADV if "RIGHT" in name else 0), (TOP if "UP" in name else BOTTOM)
        sx, sy = (1 if ex else -1), (1 if ey == TOP else -1)
        return merge(
            [pen().m(x, ey).l((x, y + sy * 400)).c(x, y + sy * 180, x + sx * 180, y, x + sx * 400, y).l((ex, y))]
        )
    if "DASH" in name:
        count = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[name.split()[1]]
        thick = 200 if "HEAVY" in name else 100
        if "HORIZONTAL" in name:
            step = ADV / count
            return merge(
                [box(i * step + step * 0.15, Y[0], (i + 1) * step - step * 0.15, Y[0] + thick) for i in range(count)]
            )
        step = (TOP - BOTTOM) / count
        return merge(
            [
                box(X[0], BOTTOM + i * step + step * 0.15, X[0] + thick, BOTTOM + (i + 1) * step - step * 0.15)
                for i in range(count)
            ]
        )
    return _junction(_arms(name))


def _blocks():
    g, H = {}, TOP - BOTTOM
    lower = lambda n: box(0, BOTTOM, ADV, BOTTOM + H * n / 8)
    left = lambda n: box(0, BOTTOM, ADV * n / 8, TOP)
    g[0x2580] = box(0, BOTTOM + H / 2, ADV, TOP)
    for n in range(1, 9):
        g[0x2580 + n] = lower(n)
    for n in range(1, 8):
        g[0x2590 - n] = left(n)
    g[0x2590] = box(ADV / 2, BOTTOM, ADV, TOP)
    g[0x2594], g[0x2595] = box(0, TOP - H / 8, ADV, TOP), box(ADV * 7 / 8, BOTTOM, ADV, TOP)
    shades = {
        0x2591: lambda x, y: x % 2 == 0 and y % 2 == 0,
        0x2592: lambda x, y: (x + y) % 2 == 0,
        0x2593: lambda x, y: not (x % 2 and y % 2),
    }
    for code, lit in shades.items():
        g[code] = merge(
            [
                box(x * 100, BOTTOM + y * 100, x * 100 + 100, BOTTOM + y * 100 + 100)
                for x in range(10)
                for y in range(20)
                if lit(x, y)
            ]
        )
    mx, my = ADV / 2, BOTTOM + H / 2
    quarter = {
        "a": box(0, my, mx, TOP),
        "b": box(mx, my, ADV, TOP),
        "c": box(0, BOTTOM, mx, my),
        "d": box(mx, BOTTOM, ADV, my),
    }
    for code, keys in zip(
        range(0x2596, 0x25A0), ["c", "d", "a", "acd", "ad", "abc", "abd", "b", "bc", "bcd"], strict=True
    ):
        g[code] = merge([quarter[k] for k in keys])
    return g


def _braille(code):
    spots = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]
    return merge(
        [
            box(200 + 400 * x, 1100 - 400 * y, 400 + 400 * x, 1300 - 400 * y)
            for bit, (x, y) in enumerate(spots)
            if code >> bit & 1
        ]
    )


def _marks():
    pen = lambda *p, w=140: Stroke(w, w).m(*p[0]).l(*p[1:])
    star = lambda n, r, w: merge(
        [
            pen((500 - r * math.cos(a), 550 - r * math.sin(a)), (500 + r * math.cos(a), 550 + r * math.sin(a)), w=w)
            for a in [math.pi / 2 + math.pi * i / n for i in range(n)]
        ]
    )
    arrow = [pen((80, 550), (860, 550), w=120), pen((560, 880), (890, 550), (560, 220), w=120)]
    right = merge(arrow)
    spin = lambda path, a: path.transform(
        math.cos(a),
        math.sin(a),
        -math.sin(a),
        math.cos(a),
        500 - 500 * math.cos(a) + 550 * math.sin(a),
        550 - 500 * math.sin(a) - 550 * math.cos(a),
    )
    flip = lambda path: path.transform(-1, 0, 0, 1, ADV, 0)
    ringed = lambda r: merge([disc(500, 550, r), disc(500, 550, r - 100)], PathOp.DIFFERENCE)
    hollow = lambda outer, inner: merge([outer, inner], PathOp.DIFFERENCE)
    diamond = lambda r: polygon((500, 550 + r), (500 + r, 550), (500, 550 - r), (500 - r, 550))
    triangle = polygon((180, 1000), (900, 550), (180, 100))
    small_triangle = polygon((300, 850), (780, 550), (300, 250))
    check, cross = [(130, 520), (400, 230), (880, 960)], [((190, 240), (810, 860)), ((190, 860), (810, 240))]
    chevron = pen((330, 1000), (720, 550), (330, 100), w=170).outline()
    g = {
        "→": right,
        "←": flip(right),
        "↑": spin(right, math.pi / 2),
        "↓": spin(right, -math.pi / 2),
        "↗": spin(right, math.pi / 4),
        "↘": spin(right, -math.pi / 4),
        "↖": spin(right, 3 * math.pi / 4),
        "↙": spin(right, -3 * math.pi / 4),
        "↔": merge([right, flip(right)]),
        "⇒": merge(
            [
                pen((80, 680), (720, 680), w=110),
                pen((80, 420), (720, 420), w=110),
                pen((540, 900), (890, 550), (540, 200), w=110),
            ]
        ),
        "↵": merge([pen((860, 1000), (860, 450), (160, 450), w=120), pen((420, 720), (150, 450), (420, 180), w=120)]),
        "●": disc(500, 550, 370),
        "⏺": disc(500, 550, 370),
        "○": ringed(370),
        "◉": merge([ringed(400), disc(500, 550, 200)]),
        "◯": ringed(440),
        "■": box(150, 200, 850, 900),
        "□": hollow(box(150, 200, 850, 900), box(250, 300, 750, 800)),
        "▪": box(300, 350, 700, 750),
        "◆": diamond(430),
        "◇": hollow(diamond(430), diamond(290)),
        "▶": triangle,
        "◀": flip(triangle),
        "▲": spin(triangle, math.pi / 2),
        "▼": spin(triangle, -math.pi / 2),
        "▸": small_triangle,
        "◂": flip(small_triangle),
        "▴": spin(small_triangle, math.pi / 2),
        "▾": spin(small_triangle, -math.pi / 2),
        "✓": pen(*check).outline(),
        "✔": pen(*check, w=210).outline(),
        "✗": merge([pen(*c) for c in cross]),
        "✘": merge([pen(*c, w=210) for c in cross]),
        "❯": chevron,
        "❮": flip(chevron),
        "⎿": merge([box(400, 500, 500, TOP), box(400, 500, ADV, 600)]),
        "✢": star(2, 400, 130),
        "✳": star(4, 400, 90),
        "✶": star(3, 400, 130),
        "✻": star(3, 420, 100),
        "✽": star(3, 420, 170),
        "∗": star(3, 300, 110),
    }
    return {ord(ch): path for ch, path in g.items()}


def _powerline():
    mid = (TOP + BOTTOM) / 2
    solid = polygon((0, TOP), (ADV, mid), (0, BOTTOM))
    thin = merge([Stroke(90, 90).m(-40, TOP + 80).l((ADV - 60, mid), (-40, BOTTOM - 80))])
    flip = lambda path: path.transform(-1, 0, 0, 1, ADV, 0)
    return {0xE0B0: solid, 0xE0B1: thin, 0xE0B2: flip(solid), 0xE0B3: flip(thin)}


def symbols():
    g = {code: _box_drawing(code) for code in range(0x2500, 0x2580)}
    return {**g, **_blocks(), **{code: _braille(code) for code in range(0x2800, 0x2900)}, **_marks(), **_powerline()}
