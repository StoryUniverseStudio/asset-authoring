"""Builds the Flip phone node group: a folding mobile phone of about 2005."""
import math
from shapes import along, boxer, common, end, group, join, lathe, new, plate, ready, rubbed, shift, spin

NAME = 'Flip phone'
MATERIALS = {'Case': ((0.55, 0.56, 0.58), 0, 0.35), 'Inside': ((0.03, 0.03, 0.035), 0, 0.4), 'Keys': ((0.75, 0.74, 0.71), 0, 0.5), 'Screen': ((0.02, 0.02, 0.02), 0, 0.6), 'Outer screen': ((0.05, 0.12, 0.3), 0, 0.2), 'Trim': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Flip phone'); d = 'DISTANCE'
    S(None, 'Open', 'Float', 0., 0., 2.8, 'ANGLE', '0 is shut'); S(None, 'Width', 'Float', .048, .040, .060, d); S(None, 'Length', 'Float', .092, .080, .115, d, 'When it is shut'); S(None, 'Thickness', 'Float', .0225, .018, .030, d, 'When it is shut'); S(None, 'Corner radius', 'Float', .0125, .008, .018, d, 'Seen from above')
    menu = common(I, S, ('Case', 'Inside', 'Keys', 'Screen', 'Outer screen', 'Trim'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, L_, T, cr = gi['Width'], gi['Length'], gi['Thickness'], gi['Corner radius']; hw, hl, sx, sy = mul(W, .5), mul(L_, .5), div(W, .048), div(L_, .092); sides = fine(96., 40., 16.); zl = mul(T, .53); up = add(zl, .0011); rh = mul(T, .275); hy, hz = sub(hl, rh), add(zl, .0005); back = sub(hl, mul(rh, 1.45)); f = mul(hl, -1.); P = lambda *a: plate(q, *a, sides)
    around = lambda x, y, w, h: ((sub(mul(sx, x), mul(sx, w / 2)), add(mul(sx, x), mul(sx, w / 2))), (sub(mul(sy, y), mul(sy, h / 2)), add(mul(sy, y), mul(sy, h / 2))))
    low = join(q, P((mul(hw, -1.), hw), (f, back), (0., sub(zl, .0016)), cr, .0058, .0004, 'Case'), P((add(mul(hw, -1.), .0004), sub(hw, .0004)), (add(f, .0004), sub(back, .0004)), (sub(zl, .0020), zl), sub(cr, .0004), .0002, .0008, 'Inside'))
    def key(x, y, w, h, r=.0014, mat='Keys', high=.0006): return P(*around(x, y, w, h), (sub(zl, .001), add(zl, high)), r, .0002, .0004, mat)
    keys = [key(-.0136 + .0136 * i, -.0365 + .0086 * j, .0122, .0068, .0020) for i in range(3) for j in range(4)] + [key(s * .0155, y, .0085, .0052, .0018) for s in (-1, 1) for y in (.0055, .0185)]; nav = [key(0., .0120, .0190, .0190, .0070), key(0., .0120, .0088, .0088, .0036, 'Trim', .0009)]
    slot = [box((mul(s, .0012, 1.), add(mul(s, .0012, 1.), .0005)), (add(f, .0030), add(f, .0038)), (sub(zl, .001), add(zl, .00015)), .0001, 'Trim') for s in (-2., 0., 2.)]
    port = box((-.0052, .0052), (sub(f, .0002), add(f, .003)), (mul(T, .29), mul(T, .40)), .0004, 'Trim'); volume = [box((sub(mul(hw, -1.), .0007), sub(.003, hw)), (mul(sy, y), mul(sy, y + .009)), (mul(T, .29), mul(T, .40)), .0005, 'Trim') for y in (.004, .0142)]
    turned = lambda a, b, r, mat: q.paint(along(q, lathe(q, [(0., b), (.90, b), (.97, sub(b, .0002)), (1., sub(b, .0007)), (1., add(a, .0007)), (.97, add(a, .0002)), (.90, a), (0., a)], r, fine(56., 24., 10.)), 'x', 0., hy, hz), mat); middle = turned(mul(hw, -.52), mul(hw, .52), rh, 'Case'); ends = [turned(mul(hw, .54), mul(hw, .97), rh, 'Case'), turned(mul(hw, -.97), mul(hw, -.54), rh, 'Case')]
    lid = [P((mul(hw, -1.), hw), (f, back), (add(up, .0014), T), cr, .0004, .0054, 'Case'), P((add(mul(hw, -1.), .0004), sub(hw, .0004)), (add(f, .0004), sub(back, .0004)), (up, add(up, .0018)), sub(cr, .0004), .0008, .0002, 'Inside'), P(*around(0., -.0080, .0390, .0520), (sub(up, .0002), add(up, .0012)), .0035, .0002, .0002, 'Trim'), box(*around(0., -.0060, .0310, .0385), (sub(up, .0003), add(up, .0012)), .0001, 'Screen'), *[box((s * .0021 - .0008, s * .0021 + .0008), (add(f, .0062), add(f, .0070)), (sub(up, .0004), add(up, .0012)), .0002, 'Case') for s in (-1, 0, 1)]]
    lid += [P(*around(0., -.0120, .0320, .0230), (sub(T, .002), add(T, .0003)), .0050, .0002, .0003, 'Trim'), box(*around(0., -.0120, .0240, .0140), (sub(T, .001), add(T, .0004)), .0001, 'Outer screen')]; eye = lambda shape, r, mat: q.paint(shift(q, lathe(q, shape, r, fine(48., 24., 10.)), 0., mul(sy, .0125), T), mat); lid += [eye([(0., -.0002), (.62, -.0002), (.68, .0007), (.86, .0009), (1., .0005), (1., -.002), (0., -.002)], .0055, 'Trim'), eye([(0., .0005), (.30, .0004), (.55, 0.), (.60, -.0004), (.60, -.0010), (0., -.0010)], .0055, 'Outer screen')]
    lid = spin(q, join(q, *lid, *ends), (1., 0., 0.), mul(gi['Open'], -1.), pivot=(0., hy, hz)); geo = rubbed(q, join(q, low, *keys, *nav, *slot, port, *volume, middle, lid), gi['Edge wear'])
    end(q, geo); return g
