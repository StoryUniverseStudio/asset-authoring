"""Builds the Mug node group: a straight coffee mug with a handle."""
import math
from shapes import boxer, common, end, group, join, lathe, new, ready, shift, smooth, swap, tube

NAME = 'Mug'
MATERIALS = {'Glaze': ((0.75, 0.74, 0.71), 0, 0.5), 'Foot': ((0.75, 0.74, 0.71), 0, 0.5), 'Drink': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Mug'); d = 'DISTANCE'
    S(None, 'Height', 'Float', .096, .04, .2, d); S(None, 'Width', 'Float', .082, .04, .2, d); S(None, 'Wall', 'Float', .004, .0015, .012, d); S(None, 'Handle size', 'Float', .030, 0., .08, d, 'How far the handle sticks out'); S(None, 'Filled', 'Float', 0., 0., .95, 'FACTOR', 'How full it is')
    menu = common(I, S, ('Glaze', 'Foot', 'Drink'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    H, R, w = gi['Height'], mul(gi['Width'], .5), gi['Wall']; sides = fine(128., 48., 16.); k = div(w, R); inn = sub(1., k); f = lambda v: mul(v, H)
    prof = [(0., .0065), (sub(inn, .20), .0065), (sub(inn, .08), .0082), (sub(inn, .015), .0135), (inn, .024), (inn, sub(H, .0022)), (add(inn, mul(k, .25)), sub(H, .0004)), (add(inn, mul(k, .65)), sub(H, .0004)), (1., sub(H, .0022)), (1., .010), (.985, .0045), (.93, .0014), (.89, .0008), (.87, 0.), (.80, 0.), (.78, .0014), (0., .0018)]; cup = lathe(q, prof, R, sides); X, Y, Z = q.sep(q.here()); cup = q.paint(cup, 'Glaze'); cup = q.paint(cup, 'Foot', q.on_face(q.lt(Z, .0004)))
    hs = gi['Handle size']; pts = [(sub(R, mul(w, .6)), 0., mul(H, .80)), (add(R, mul(hs, .55)), 0., mul(H, .83)), (add(R, hs), 0., mul(H, .64)), (add(R, mul(hs, .92)), 0., mul(H, .42)), (add(R, mul(hs, .45)), 0., mul(H, .25)), (sub(R, mul(w, .6)), 0., mul(H, .20))]; handle = tube(q, smooth(q, pts, fine(80., 32., 12.)), .0052, fine(24., 12., 6.)); X, Y, Z = q.sep(q.here()); handle = q.paint(q.move(handle, q.xyz(X, mul(Y, 1.45), Z)), 'Glaze'); handle = swap(q, q.gt(hs, .004), None, handle)
    lv = add(.026, mul(gi['Filled'], sub(H, .032))); drink = q.paint(shift(q, lathe(q, [(0., 0.), (add(inn, .004), 0.), (add(inn, .004), -.001), (0., -.001)], R, sides), 0., 0., lv), 'Drink'); drink = swap(q, q.gt(gi['Filled'], .001), None, drink); geo = join(q, cup, handle, drink)
    end(q, geo); return g
