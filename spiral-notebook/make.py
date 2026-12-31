"""Builds the Spiral notebook node group: a wire-bound notebook with a card cover."""
import math
from shapes import boxer, common, end, group, join, new, points, ready, shift, tube

NAME = 'Spiral notebook'
MATERIALS = {'Cover': ((0.03, 0.03, 0.035), 0, 0.4), 'Pages': ((0.75, 0.74, 0.71), 0, 0.5), 'Wire': ((0.6, 0.6, 0.6), 1, 0.3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Spiral notebook'); d = 'DISTANCE'
    S(None, 'Height', 'Float', .267, .06, .5, d); S(None, 'Width', 'Float', .203, .05, .4, d); S(None, 'Thickness', 'Float', .009, .003, .05, d); S(None, 'Wire width', 'Float', .0011, .0004, .003, d); S(None, 'Loop spacing', 'Float', .0085, .004, .03, d)
    menu = common(I, S, ('Cover', 'Pages', 'Wire'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    H, W, T, wr, sp = gi['Height'], gi['Width'], gi['Thickness'], mul(gi['Wire width'], .5), gi['Loop spacing']; hh = mul(H, .5); c = .0005
    lift = .0022; card = [box((0., W), (mul(hh, -1.), hh), (z0, z1), .0002, 'Cover') for z0, z1 in ((lift, add(lift, c)), (sub(add(T, lift), c), add(T, lift)))]; page = box((.0006, sub(W, .0012)), (sub(.0008, hh), sub(hh, .0008)), (add(lift, c, .0001), sub(add(T, lift), add(c, .0001))), .0002, 'Pages'); X, Y, Z = q.sep(q.here()); page = q.move(page, q.xyz(add(X, mul(q.noise((mul(Y, .1), 0., Z), (3., 1., 2200.), 2.), .00030, mid, q.gt(X, mul(W, .5)))), Y, Z))
    n = q.m('FLOOR', div(sub(H, .016), sp)); per = fine(28., 14., 6.); rad = add(mul(T, .5), .0022); a = lambda i: mul(div(i, per), 2 * pi); wire = tube(q, points(q, add(mul(n, per), 1.), 0, 0, 0, lambda i: (add(.0045, mul(q.m('COSINE', a(i)), rad)), add(mul(n, sp, -.5), mul(div(i, per), sp)), add(lift, mul(T, .5), mul(q.m('SINE', a(i)), rad)))), wr, fine(10., 6., 4.)); X, Y, Z = q.sep(q.here()); wire = q.paint(wire, 'Wire'); geo = shift(q, join(q, *card, page, wire), mul(W, -.5), 0., 0.)
    end(q, geo); return g
