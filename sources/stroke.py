"""Centerline strokes on a pixel grid: 1600 units per em, so 100 units are one pixel at 16px."""

import pathops

ADV, XH, CAP, DESC = 1000, 900, 1200, -300
TOP, BOTTOM = 1500, -500  # cell edges: 20px tall at 16px


class Stroke:
    """A chain of drawing calls that becomes an outline. Stems are `sv` wide, bars are `sh` thick."""

    def __init__(self, sv, sh):
        self.sv, self.sh, self.ops, self.p, self.band, self.weight = sv, sh, [], None, None, 1

    def m(self, x, y):
        self.ops.append(("m", (x, y)))
        self.p = (x, y)
        return self

    def l(self, *points):
        for p in points:
            self.ops.append(("l", p))
            self.p = p
        return self

    def c(self, *v):
        self.ops.append(("c", v[0:2], v[2:4], v[4:6]))
        self.p = v[4:6]
        return self

    def q(self, cx, cy, x, y):
        """Quarter turn around the corner (cx, cy), slightly squarer than a circle."""
        toward = lambda a: (a[0] + (cx - a[0]) * 0.64, a[1] + (cy - a[1]) * 0.64)
        return self.c(*toward(self.p), *toward((x, y)), x, y)

    def z(self):
        self.ops.append(("z",))
        return self

    def clip(self, y0, y1):
        self.band = (y0, y1)
        return self

    def map(self, f):
        self.ops = [(o[0], *[f(*p) for p in o[1:]]) for o in self.ops]
        return self

    def turn(self, cy):
        return self.map(lambda x, y: (ADV - x, 2 * cy - y))

    def mirror(self):
        return self.map(lambda x, y: (ADV - x, y))

    def outline(self):
        k = self.sv / self.sh  # stroke in a stretched space so bars come out thinner than stems
        path = pathops.Path()
        pen, is_open = path.getPen(), False
        for name, *points in self.ops:
            points = [(x, y * k) for x, y in points]
            if name == "m":
                if is_open:
                    pen.endPath()
                pen.moveTo(*points)
                is_open = True
            elif name == "l":
                pen.lineTo(*points)
            elif name == "c":
                pen.curveTo(*points)
            else:
                pen.closePath()
                is_open = False
        if is_open:
            pen.endPath()
        path.stroke(self.sv * self.weight, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 6)
        path = path.transform(1, 0, 0, 1 / k, 0, 0)
        if self.band:
            path = pathops.op(path, box(-500, self.band[0], 1500, self.band[1]), pathops.PathOp.INTERSECTION)
        return path


def polygon(*points):
    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo(points[0])
    for p in points[1:]:
        pen.lineTo(p)
    pen.closePath()
    return path


def box(x0, y0, x1, y1):
    return polygon((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def disc(cx, cy, r):
    k, path = r * 0.5523, pathops.Path()
    pen = path.getPen()
    pen.moveTo((cx + r, cy))
    pen.curveTo((cx + r, cy + k), (cx + k, cy + r), (cx, cy + r))
    pen.curveTo((cx - k, cy + r), (cx - r, cy + k), (cx - r, cy))
    pen.curveTo((cx - r, cy - k), (cx - k, cy - r), (cx, cy - r))
    pen.curveTo((cx + k, cy - r), (cx + r, cy - k), (cx + r, cy))
    pen.closePath()
    return path


def merge(parts, op=pathops.PathOp.UNION):
    path = pathops.Path()
    for i, part in enumerate(parts):
        shape = part.outline() if isinstance(part, Stroke) else part
        path = pathops.op(path, shape, pathops.PathOp.UNION if i == 0 else op)
    return path
