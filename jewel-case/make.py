"""Builds the Jewel case node group: the base, tray and lid of a clear hinged case for one disc. The parts share their sizes, so they fit together."""
import math
from shapes import boxer, common, group, end, join, new, points, prism, ready, rubbed, swap, turned

NAME = 'Jewel case'
MATERIALS = {'Plastic': ((.75, .78, .78), 0, .1)}   # socket: (base colour, metallic, roughness), plain placeholders only
STRIP = .0118   # the bar beside the hinge, which the lid leaves clear


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; part = S(None, 'Part', 'Menu', tip='Which piece to make'); S(None, 'Width', 'Float', .142, .13, .2, d, 'From the hinge to the opening edge'); S(None, 'Height', 'Float', .1245, .124, .2, d, 'Along the hinge'); S(None, 'Depth', 'Float', .0103, .0095, .03, d); S(None, 'Wall', 'Float', .0012, .0008, .002, d)
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); pick = q.choose('Part', ('Base', 'Tray', 'Lid')); part.default_value = 'Base'; box = boxer(q); real = q.gt(1.5, q.lvl); neg = lambda v: mul(v, -1.); w, h, D, t = mul(gi['Width'], .5), mul(gi['Height'], .5), gi['Depth'], gi['Wall']; r = .00022; gap = .0002
    # the base has a wall at each end, and fits between the walls of the lid
    y = sub(h, add(t, gap)); hi = sub(D, add(t, gap)); left = sub(D, .0003); base = prism(q, [(neg(w), 0.), (w, 0.), (w, hi), (sub(w, t), hi), (sub(w, t), t), (add(neg(w), t), t), (add(neg(w), t), left), (neg(w), left)], ['+a', '+b', '-a', '-b', '-a', '+b', '-a', '-b'], neg(y), y, r, lambda a, b, l: (a, l, b))
    # the lid, with half-round tabs for the booklet, and an arm at each corner that turns on a pin
    x0 = add(neg(w), STRIP + .0004); z0 = .0016; lid = prism(q, [(neg(h), z0), (add(neg(h), t), z0), (add(neg(h), t), sub(D, t)), (sub(h, t), sub(D, t)), (sub(h, t), z0), (h, z0), (h, D), (neg(h), D)], ['+a', '+b', '+a', '-b', '+a', '+b', '-a', '-b'], x0, w, r, lambda a, b, l: (l, a, b), flip=True); bits = []
    for s in (-1., 1.):
        ya, yb = sorted_(s, h, sub(h, t), neg); bits.append(box((add(neg(w), .0004), add(x0, -.00005)), (ya, yb), (z0, sub(D, .0016)), .0003)); m, _ = turned(q, [(0., .0005), (.8, .0005), (1., .0003), (1., -.0005), (0., -.0005)], fine(32., 16., 6.), lambda a, i: (mul(a, .001), mul(i, .0005))); X, Y, Z = q.sep(q.here()); py = sub(h, add(t, .0001)); bits.append(q.flip(q.move(m, q.xyz(add(neg(w), .0038, mul(X, .0011)), mul(s, add(py, mul(Z, .5))), add(.0040, mul(Y, .0011 * s))))))
        for x in (-.030, .042): m, _ = turned(q, [(0., .0009), (1., .0009), (1., 0.), (0., 0.)], fine(40., 20., 8.), lambda a, i: (mul(a, .005), mul(i, .001))); X, Y, Z = q.sep(q.here()); bits.append(q.move(m, q.xyz(add(x, mul(X, .0055)), mul(s, sub(sub(h, add(t, .00005)), mul(.0042, q.cl(sub(0., mul(Y, s)))))), add(sub(D, add(t, .0022)), Z))))
    for y_ in (-.026, .026): m, _ = turned(q, [(0., .0009), (1., .0009), (1., 0.), (0., 0.)], fine(40., 20., 8.), lambda a, i: (mul(a, .005), mul(i, .001))); X, Y, Z = q.sep(q.here()); bits.append(q.move(m, q.xyz(sub(sub(w, .0022), mul(.0036, q.cl(neg(X)))), add(y_, mul(Y, .0055)), add(sub(D, add(t, .0022)), Z))))
    lid = join(q, lid, *bits)
    # the tray: a plate with a round hollow, notches for fingers and a hub with springy teeth
    n = fine(288., 144., 48.); xc = STRIP * .5; hx0, hx1, hy = sub(xc, add(neg(w), STRIP)), sub(sub(w, add(t, .0003)), xc), sub(h, add(t, .0004)); zb = add(t, .0005); rr = q.mn(.0607, sub(hy, .0003)); plat, floor, seat = .0066, .0036, .0046
    shape = [(0., .0052), (.0038, .0052), (.0043, .0056), (.0046, .0075), (.0052, .0079), (.0063, .0079), (.0071, .0075), (.00735, .0070), (.0071, .0062), (.0071, seat), (.0168, seat), (.0173, .0044), (.0176, floor), (.0560, floor), (sub(rr, .0006), floor), (sub(rr, .0002), add(floor, .0004)), (rr, add(floor, .0008)), (rr, plat - .0004), (add(rr, .0001), plat - .0001), (add(rr, .0002), plat), (1., plat), (1., add(plat, 0.)), (1., zb), (0., zb)]
    kind = lambda i: q.gt(i, 19.5); m, K = turned(q, shape, n, lambda a, i: (mul(a, .06), mul(i, .003)), dict(i=lambda a, i: i)); X, Y, Z = q.sep(q.here()); i, a = K['i'], q.m('ARCTAN2', X, neg(Y)); s_, c_ = q.m('SINE', a), neg(q.m('COSINE', a))
    side = sw(q.gt(s_, 0.), hx0, hx1); far = q.mn(div(side, q.mx(q.ab(s_), 1e-5)), div(hy, q.mx(q.ab(c_), 1e-5))); bx, by = mul(s_, far), mul(c_, far); corner = q.lt(q.ab(sub(q.m('ARCTAN2', q.ab(s_), q.ab(c_)), q.m('ARCTAN2', side, hy))), div(math.pi, n)); sg = lambda v: q.m('SIGN', v); bx, by = sw(corner, bx, mul(sg(s_), side)), sw(corner, by, mul(sg(c_), hy)); bx, by = q.cl(bx, neg(hx0), hx1), q.cl(by, neg(hy), hy)
    notch = q.ease(q.ab(sub(q.m('ARCTAN2', q.ab(s_), q.ab(c_)), .7854)), .19, .11); wide = mul(notch, .0045, q.gt(i, 13.5), q.lt(i, 19.5)); grow = add(1., div(wide, rr)); tooth = q.lt(q.m('MODULO', q.m('ROUND', mul(div(add(a, math.pi), 2 * math.pi), n)), div(n, 12.)), fine(2.5, 1.5, .5)); zz = sw(mul(tooth, q.gt(i, 1.5), q.lt(i, 8.5)), Z, q.mn(Z, .0053)); lies = q.gt(i, 19.5); last = q.gt(i, 22.5)
    e = sw(q.gt(i, 20.5), .0003, 0.); px = sw(lies, mul(X, grow), mul(sub(bx, mul(sg(bx), e)), sub(1., last))); py = sw(lies, mul(Y, grow), mul(sub(by, mul(sg(by), e)), sub(1., last))); px = sw(q.gt(i, 20.5), px, mul(bx, sub(1., last))); py = sw(q.gt(i, 20.5), py, mul(by, sub(1., last))); zz = sw(mul(q.gt(i, 20.5), q.lt(i, 21.5)), zz, sub(plat, .0003)); tray = q.move(m, q.xyz(add(px, xc), py, zz)); X, Y, Z = q.sep(q.here()); tray = q.store(tray, 'UVMap', q.xyz(add(X, Z), Y, 0.), 'FLOAT2', 'CORNER')
    xl, xr = add(neg(w), add(t, .0003)), add(neg(w), STRIP - .00005); top = sub(D, .0010); bar = [box((xl, xr), (neg(hy), hy), (zb, top), .0004)] + [box((add(xl, .0010 + .00125 * k), add(xl, .0017 + .00125 * k)), (add(neg(hy), .004), sub(hy, .004)), (sub(top, .0003), add(top, .0005)), .0002) for k in range(7)]
    tray = join(q, tray, bar[0], swap(q, real, None, join(q, *bar[1:]))); geo = q.paint(swap(q, q.gt(pick, 1.5), swap(q, q.gt(pick, .5), base, tray), lid), 'Plastic'); end(q, rubbed(q, geo, gi['Edge wear']), .5); return g


def sorted_(s, a, b, neg): return (b, a) if s > 0 else (neg(a), neg(b))
