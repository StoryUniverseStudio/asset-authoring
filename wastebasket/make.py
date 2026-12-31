"""Builds the Wastebasket node group: a tapered plastic bin with a rolled rim."""
import math
from shapes import boxer, common, end, group, lathe, new, ready, rubbed

NAME = 'Wastebasket'
MATERIALS = {'Plastic': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Wastebasket'); d = 'DISTANCE'
    S(None, 'Height', 'Float', .31, .1, .9, d); S(None, 'Width', 'Float', .27, .1, .8, d, 'Across the top'); S(None, 'Taper', 'Float', .78, .4, 1., 'FACTOR', 'The size of the bottom, compared with the top'); S(None, 'Squareness', 'Float', .5, 0., 1., 'FACTOR', '0 is round'); S(None, 'Depth', 'Float', .19, .08, .8, d, 'Front to back')
    menu = common(I, S, ('Plastic',))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    H, W, tp = gi['Height'], mul(gi['Width'], .5), gi['Taper']; sides = fine(160., 64., 20.); t = .0022; k = .012
    prof = [(0., .006), (.93, .006), (.965, .012), (.972, .03)] + [(.975, v) for v in (.25, .5, .75)] + [(.975, .985), (.99, .997), (1.03, 1.), (1.055, .995), (1.06, .982), (1.05, .972), (1.025, .972), (1.0, .960)] + [(1., v) for v in (.75, .5, .25)] + [(1., .03), (.985, .006), (.95, 0.), (0., 0.)]; bin_ = lathe(q, prof, 1., sides); X, Y, Z = q.sep(q.here()); r = q.m('SQRT', add(mul(X, X), mul(Y, Y), 1e-12)); cx, cy = div(X, r), div(Y, r); p = add(2., mul(gi['Squareness'], 5.)); sq = q.pw(q.mx(add(q.pw(q.ab(cx), p), q.pw(q.ab(cy), p)), 1e-6), div(-1., p)); grow = mul(r, sq, add(tp, mul(sub(1., tp), Z))); geo = q.paint(q.move(bin_, q.xyz(mul(cx, grow, W), mul(cy, grow, mul(gi['Depth'], .5)), mul(Z, H))), 'Plastic'); X, Y, Z = q.sep(q.here()); geo = q.store(rubbed(q, geo, gi['Edge wear']), 'UVMap', q.xyz(add(X, Y), Z, 0.), 'FLOAT2', 'CORNER')
    end(q, geo); return g
