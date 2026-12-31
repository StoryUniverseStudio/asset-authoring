"""Builds the Hardback book node group: a modern printed book with stiff covers, such as a textbook."""
import math
from shapes import boxer, common, end, group, join, new, ready, shift

NAME = 'Hardback book'
MATERIALS = {'Cover': ((0.03, 0.03, 0.035), 0, 0.4), 'Pages': ((0.75, 0.74, 0.71), 0, 0.5), 'Spine label': ((0.75, 0.74, 0.71), 0, 0.5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Hardback book'); d = 'DISTANCE'
    S(None, 'Height', 'Float', .254, .08, .5, d); S(None, 'Width', 'Float', .203, .05, .4, d); S(None, 'Thickness', 'Float', .036, .008, .12, d); S(None, 'Board', 'Float', .003, .0018, .006, d, 'The stiff cover'); S(None, 'Overhang', 'Float', .0035, 0., .01, d, 'How far the cover sticks out past the pages'); S(None, 'Round back', 'Float', .5, 0., 1., 'FACTOR')
    menu = common(I, S, ('Cover', 'Pages', 'Spine label'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    H, W, T, b, o = gi['Height'], gi['Width'], gi['Thickness'], gi['Board'], gi['Overhang']; hh = mul(H, .5)
    covers = [box((.009, W), (mul(hh, -1.), hh), (z0, z1), .0010, 'Cover') for z0, z1 in ((0., b), (sub(T, b), T))]; page = box((.004, sub(W, o)), (sub(o, hh), sub(hh, o)), (sub(b, .0002), add(sub(T, b), .0002)), .0004, 'Pages'); X, Y, Z = q.sep(q.here()); m = mul(T, .5); bulge = mul(sub(1., mul(div(sub(Z, m), m), div(sub(Z, m), m))), gi['Round back'], T, -.12); ripple = mul(q.noise((mul(Y, .1), 0., Z), (3., 1., 1400.), 2.), .00016, mid); page = q.move(page, q.xyz(sub(X, mul(bulge, q.gt(X, mul(W, .5)), -.6)), add(Y, mul(ripple, q.gt(q.ab(Y), sub(sub(hh, o), .001)))), Z))
    back = box((-.0005, .0025), (mul(hh, -1.), hh), (0., T), .0010, 'Cover'); X, Y, Z = q.sep(q.here()); back = q.move(back, q.xyz(add(X, mul(sub(1., mul(div(sub(Z, m), m), div(sub(Z, m), m))), gi['Round back'], T, -.12)), Y, Z)); joint = [box((.0015, .0100), (mul(hh, -1.), hh), (z0, z1), .0006, 'Cover') for z0, z1 in ((.0006, sub(b, .0008)), (sub(T, sub(b, .0008)), sub(T, .0006)))]
    label = box((-.0009, .0010), (mul(hh, .15), mul(hh, .78)), (mul(T, .16), mul(T, .84)), .0002, 'Spine label'); X, Y, Z = q.sep(q.here()); label = q.move(label, q.xyz(add(X, mul(sub(1., mul(div(sub(Z, m), m), div(sub(Z, m), m))), gi['Round back'], T, -.12)), Y, Z)); geo = shift(q, join(q, *covers, page, back, *joint, label), mul(W, -.5), 0., 0.)
    end(q, geo); return g
