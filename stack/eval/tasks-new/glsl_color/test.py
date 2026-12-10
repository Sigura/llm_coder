import colorsys

from glslkit import Shader, near, run, test

sh = Shader("shader.frag")


def to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def to_srgb(c):
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb_to_hsv(r, g, b):
    v = max(r, g, b)
    delta = v - min(r, g, b)
    s = 0 if v == 0 else delta / v
    if delta == 0:
        return 0.0, s, v
    h = (g - b) / delta if v == r else 2 + (b - r) / delta if v == g else 4 + (r - g) / delta
    h /= 6
    return (h + 1 if h < 0 else h), s, v


def byte(v):
    return round(max(0.0, min(1.0, v)) * 255)


def rgba(c):
    return tuple(byte(v) for v in c) + (255,)


def xy(px, py):
    return px / 63, py / 63


def check(mode, pixels, expect, **uniforms):
    img = sh.render(uMode=mode, **uniforms)
    for px, py in pixels:
        near(img[px, py], rgba(expect(*xy(px, py))), what=f"mode {mode}, pixel ({px}, {py}): ")


DARK = [(0, 0), (1, 2), (2, 1), (3, 0)]  # the linear part of the curves
MID = [(10, 50), (32, 32), (40, 8), (63, 63), (63, 0), (20, 20)]


@test("s1 sRGB to linear")
def _():
    check(1, MID, lambda x, y: (to_lin(x), to_lin(y), to_lin(0.5)))


@test("s1 sRGB to linear, dark values")
def _():
    check(1, DARK, lambda x, y: (to_lin(x), to_lin(y), to_lin(0.5)))


@test("s1 linear to sRGB")
def _():
    check(2, MID, lambda x, y: (to_srgb(x), to_srgb(y), to_srgb(0.5)))


@test("s1 linear to sRGB, dark values")
def _():
    check(2, DARK + [(0, 3)], lambda x, y: (to_srgb(x), to_srgb(y), to_srgb(0.5)))


@test("s1 other modes draw black")
def _():
    for mode in (0, 7, 99):
        near(sh.render(uMode=mode)[40, 40], (0, 0, 0, 255), what=f"mode {mode}: ")


@test("s2 RGB to HSV, red is largest")
def _():
    check(3, [(50, 30), (40, 10), (63, 63 // 2)], lambda x, y: rgb_to_hsv(x, y, 0.25))


@test("s2 RGB to HSV, green and blue largest")
def _():
    check(3, [(10, 50), (30, 60), (5, 8), (12, 3)], lambda x, y: rgb_to_hsv(x, y, 0.25))


@test("s2 RGB to HSV, negative hue wraps")
def _():
    check(3, [(40, 5), (60, 2), (30, 13)], lambda x, y: rgb_to_hsv(x, y, 0.25))


@test("s2 RGB to HSV, a tie takes the first case")
def _():
    # on the diagonal r == g > b: the `v == r` case applies, not `v == g`
    check(3, [(16, 16), (40, 40), (63, 63)], lambda x, y: rgb_to_hsv(x, y, 0.25))


@test("s2 HSV to RGB")
def _():
    check(4, [(0, 63), (21, 63), (42, 63), (10, 40), (55, 30), (33, 20)],
          lambda x, y: colorsys.hsv_to_rgb(x % 1.0, y, 0.8))


@test("s2 HSV to RGB, zero saturation is gray")
def _():
    check(4, [(5, 0), (40, 0), (63, 0)], lambda x, y: (0.8, 0.8, 0.8))


def lin_mix(a, b, t):
    return tuple(to_srgb(to_lin(p) + (to_lin(q) - to_lin(p)) * t) for p, q in zip(a, b))


@test("s3 gradient ends")
def _():
    a, b = (0.9, 0.1, 0.2), (0.1, 0.3, 0.95)
    check(5, [(0, 10), (63, 40)], lambda x, y: lin_mix(a, b, x), uColorA=a, uColorB=b)


@test("s3 gradient blends in linear space")
def _():
    a, b = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
    check(5, [(16, 0), (31, 30), (32, 30), (48, 60)], lambda x, y: lin_mix(a, b, x), uColorA=a, uColorB=b)


@test("s3 gradient, dark colors")
def _():
    a, b = (0.02, 0.0, 0.03), (0.2, 0.01, 0.0)
    check(5, [(5, 5), (30, 30), (58, 9)], lambda x, y: lin_mix(a, b, x), uColorA=a, uColorB=b)


@test("s3 hue over background, full coverage")
def _():
    bg = (0.2, 0.2, 0.2)
    check(6, [(0, 63), (21, 63), (42, 63), (55, 63)],
          lambda x, y: lin_mix(bg, colorsys.hsv_to_rgb(x % 1.0, 1, 1), y), uBg=bg)


@test("s3 hue over background, partial coverage")
def _():
    bg = (0.05, 0.1, 0.4)
    check(6, [(0, 0), (10, 20), (30, 32), (50, 45), (63, 10)],
          lambda x, y: lin_mix(bg, colorsys.hsv_to_rgb(x % 1.0, 1, 1), y), uBg=bg)


run(sh)
