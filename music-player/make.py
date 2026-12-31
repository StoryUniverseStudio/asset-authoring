"""Builds the Music player node group: a pocket music player of about 2005, with a small colour screen."""
import math
from shapes import along, boxer, common, end, group, join, lathe, new, plate, ready, rubbed

NAME = 'Music player'
MATERIALS = {'Front': ((0.75, 0.74, 0.71), 0, 0.5), 'Back': ((0.6, 0.6, 0.6), 1, 0.3), 'Buttons': ((0.55, 0.56, 0.58), 0, 0.35), 'Screen': ((0.02, 0.02, 0.02), 0, 0.6), 'Trim': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Music player'); d = 'DISTANCE'
    S(None, 'Width', 'Float', .061, .045, .080, d); S(None, 'Length', 'Float', .104, .085, .130, d); S(None, 'Thickness', 'Float', .0155, .009, .025, d); S(None, 'Corner radius', 'Float', .008, .006, .012, d, 'Seen from above')
    menu = common(I, S, ('Front', 'Back', 'Buttons', 'Screen', 'Trim'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, L_, T, cr = gi['Width'], gi['Length'], gi['Thickness'], gi['Corner radius']; hw, hl, sx, sy = mul(W, .5), mul(L_, .5), div(W, .061), div(L_, .104); sides = fine(96., 40., 16.); s_ = q.mn(sx, sy); f = mul(hl, -1.); P = lambda *a: plate(q, *a, sides); join_ = mul(T, .52)
    at = lambda x, y, w, h: ((sub(mul(sx, x), mul(s_, w / 2)), add(mul(sx, x), mul(s_, w / 2))), (sub(mul(sy, y), mul(s_, h / 2)), add(mul(sy, y), mul(s_, h / 2)))); body = [P((mul(hw, -1.), hw), (f, hl), (0., sub(join_, .0002)), cr, .0036, .0003, 'Back'), P((mul(hw, -1.), hw), (f, hl), (join_, T), cr, .0003, .0022, 'Front'), P((add(mul(hw, -1.), .0004), sub(hw, .0004)), (add(f, .0004), sub(hl, .0004)), (sub(join_, .001), add(join_, .001)), sub(cr, .0004), .0001, .0001, 'Trim')]
    top = lambda x, y, w, h, r, high, mat: P(*at(x, y, w, h), (sub(T, .001), add(T, high)), mul(s_, r), .0002, .0002 if high < .0004 else .0004, mat); face = [top(0., .0215, .0480, .0390, .0030, .0002, 'Trim'), box(*at(0., .0215, .0368, .0278), (sub(T, .001), add(T, .0003)), .0001, 'Screen'), top(0., -.0265, .0270, .0270, .0080, .00015, 'Trim'), top(0., -.0265, .0256, .0256, .0074, .0008, 'Buttons'), top(0., -.0265, .0110, .0110, .0046, .0009, 'Trim'), top(0., -.0265, .0100, .0100, .0042, .0013, 'Buttons')]
    face += [top(s * .0215, y, .0082, .0052, .0022, .0007, 'Buttons') for s in (-1, 1) for y in (-.0190, -.0340)]; tick = lambda x, y, w, h: box(*at(x, -.0265 + y, w, h), (sub(T, .0005), add(T, .0009)), .0001, 'Trim'); face += [tick(0., .0092, .0030, .0008), tick(0., -.0092, .0030, .0008), tick(.0092, 0., .0008, .0030), tick(-.0092, 0., .0008, .0030)]
    zc = mul(join_, .62); hole = [q.paint(along(q, lathe(q, [(0., -.0002), (.60, -.0002), (.64, .0004), (.92, .0004), (1., .0001), (1., -.003), (0., -.003)], .0031, fine(40., 20., 8.)), 'y', mul(sx, -.016), hl, zc), 'Trim')]; hold = [box((mul(sx, .008), add(mul(sx, .008), .0110)), (sub(hl, .002), add(hl, .0002)), (sub(zc, .0014), add(zc, .0014)), .0003, 'Trim'), box((mul(sx, .0085), add(mul(sx, .0085), .0050)), (sub(hl, .002), add(hl, .0009)), (sub(zc, .0010), add(zc, .0010)), .0004, 'Buttons')]
    port = box((-.0085, .0085), (sub(f, .0002), add(f, .003)), (sub(zc, .0012), add(zc, .0012)), .0003, 'Trim'); rocker = box((sub(hw, .002), add(hw, .0008)), (mul(sy, .010), mul(sy, .030)), (sub(zc, .0012), add(zc, .0012)), .0005, 'Buttons'); geo = rubbed(q, join(q, *body, *face, *hole, *hold, port, rocker), gi['Edge wear'])
    end(q, geo); return g
