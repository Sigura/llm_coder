import math

from glslkit import Shader, near, run, test

sh = Shader("shader.frag")


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def circle(p, c, r):
    return math.hypot(p[0] - c[0], p[1] - c[1]) - r


def round_box(p, c, half, r):
    qx, qy = abs(p[0] - c[0]) - (half[0] - r), abs(p[1] - c[1]) - (half[1] - r)
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r


def da(p):
    return circle(p, (24, 32), 14)


def db(p):
    return round_box(p, (40, 32), (12, 8), 2)


def smooth(a, b, k=8.0):
    h = clamp(0.5 + 0.5 * (b - a) / k)
    return b + (a - b) * h - k * h * (1 - h)


def byte(v):
    return round(clamp(v) * 255)


def gray(d):
    g = byte(0.5 + d / 64)
    return (g, g, g, 255)


def scene(p, shift, outline):
    q = (p[0] - shift[0], p[1] - shift[1])
    d = smooth(da(q), db(q))
    c = clamp(0.5 - d)
    col = [bg + (fg - bg) * c for bg, fg in zip((0.1, 0.1, 0.15), (0.95, 0.6, 0.2))]
    if outline:
        o = clamp(2 - abs(d))
        col = [x + (1 - x) * o for x in col]
    return tuple(byte(x) for x in col) + (255,)


def check(mode, pixels, expect, **uniforms):
    img = sh.render(uMode=mode, **uniforms)
    for x, y in pixels:
        near(img[x, y], expect((x + 0.5, y + 0.5)), what=f"mode {mode}, pixel ({x}, {y}): ")


@test("s1 circle inside and center")
def _():
    check(1, [(31, 31), (32, 32), (40, 30), (25, 38)], lambda p: gray(circle(p, (32, 32), 20)))


@test("s1 circle outside")
def _():
    check(1, [(55, 32), (32, 5), (50, 50), (10, 12)], lambda p: gray(circle(p, (32, 32), 20)))


@test("s1 circle near the outline")
def _():
    check(1, [(51, 32), (52, 31), (32, 12), (46, 46)], lambda p: gray(circle(p, (32, 32), 20)))


@test("s1 rounded box straight edges and inside")
def _():
    check(2, [(32, 32), (12, 32), (11, 30), (52, 33), (30, 44), (30, 19), (20, 25)],
          lambda p: gray(round_box(p, (32, 32), (20, 12), 4)))


@test("s1 rounded box corners")
def _():
    check(2, [(13, 21), (12, 20), (10, 18), (51, 42), (54, 46), (14, 43)],
          lambda p: gray(round_box(p, (32, 32), (20, 12), 4)))


@test("s1 other modes draw black")
def _():
    for mode in (0, 8, -1):
        img = sh.render(uMode=mode)
        near(img[32, 32], (0, 0, 0, 255), what=f"mode {mode}: ")


@test("s2 union")
def _():
    check(3, [(24, 32), (40, 32), (32, 32), (50, 37), (24, 47), (45, 45), (60, 32)],
          lambda p: gray(min(da(p), db(p))))


@test("s2 union where the box is nearer")
def _():
    check(3, [(51, 30), (46, 40), (38, 24)], lambda p: gray(min(da(p), db(p))))


@test("s2 cut")
def _():
    check(4, [(45, 32), (36, 32), (30, 32), (40, 39), (24, 32), (50, 26)], lambda p: gray(max(db(p), -da(p))))


@test("s2 smooth union blends")
def _():
    check(5, [(32, 40), (32, 24), (34, 42), (30, 45)], lambda p: gray(smooth(da(p), db(p))))


@test("s2 smooth union far from the joint")
def _():
    check(5, [(12, 32), (24, 32), (52, 32), (45, 20)], lambda p: gray(smooth(da(p), db(p))))


@test("s3 fill and background")
def _():
    check(6, [(24, 32), (44, 32), (2, 2), (60, 60)], lambda p: scene(p, (0, 0), False), uShift=(0.0, 0.0))


@test("s3 soft edge one pixel wide")
def _():
    check(6, [(9, 32), (10, 32), (11, 32), (52, 31), (31, 41), (32, 41)], lambda p: scene(p, (0, 0), False),
          uShift=(0.0, 0.0))


@test("s3 shift moves the scene")
def _():
    check(6, [(30, 32), (40, 32), (60, 32), (17, 32), (18, 32)], lambda p: scene(p, (7.3, 0.0), False),
          uShift=(7.3, 0.0))
    check(6, [(24, 17), (24, 18), (24, 50)], lambda p: scene(p, (0.0, -0.6), False), uShift=(0.0, -0.6))


@test("s3 outline")
def _():
    check(7, [(10, 32), (9, 32), (11, 32), (12, 32), (8, 32), (24, 32), (2, 2)], lambda p: scene(p, (0, 0), True),
          uShift=(0.0, 0.0))


@test("s3 outline follows the shift")
def _():
    check(7, [(14, 32), (15, 32), (16, 32), (13, 32), (56, 30)], lambda p: scene(p, (4.4, 0.0), True),
          uShift=(4.4, 0.0))


run(sh)
