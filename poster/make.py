"""Builds the Poster node group: a large paper print, held on a wall with tape."""
import math
from shapes import boxer, common, end, group, join, new, ready, swap

NAME = 'Poster'
MATERIALS = {'Picture': ((0.03, 0.03, 0.035), 0, 0.4), 'Back': ((0.75, 0.74, 0.71), 0, 0.5), 'Tape strip': ((0.75, 0.74, 0.71), 0, 0.5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Poster'); d = 'DISTANCE'
    S(None, 'Width', 'Float', .61, .1, 2., d); S(None, 'Height', 'Float', .914, .1, 2.5, d); S(None, 'Curl', 'Float', .3, 0., 1., 'FACTOR', 'Corners that lift off the wall'); S(None, 'Waves', 'Float', .4, 0., 1., 'FACTOR', 'Damp makes paper ripple'); S(None, 'Fold lines', 'Float', 0., 0., 1., 'FACTOR', 'From being sold folded up'); S(None, 'Tape', 'Bool', True); S(None, 'Tape length', 'Float', .05, .01, .2, d)
    menu = common(I, S, ('Picture', 'Back', 'Tape strip'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H = gi['Width'], gi['Height']; hw, hh = mul(W, .5), mul(H, .5); c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); q.L(fine(90., 40., 2.), c.inputs['Vertices X']); q.L(fine(130., 56., 2.), c.inputs['Vertices Z']); X, Y, Z = q.sep(q.here()); n = q.sep(q.normal()); geo, K = q.keep(c.outputs[0], dict(u=X, y=Y, v=Z, f=q.on_face(q.lt(n[1], -.5))))
    u, v = K['u'], K['v']; r = q.noise((mul(q.m('SIGN', u), 3.), mul(q.m('SIGN', v), 7.), gi['Seed']), 1.7, 1.); corner = q.pw(q.cl(mul(add(q.ab(u), q.ab(v), -1.62), 2.63)), 2.); lift = add(.0012, mul(corner, gi['Curl'], .045, q.add(.3, mul(r, 1.2)), mid), mul(gi['Waves'], .0045, q.noise((mul(u, hw), 0., mul(v, hh)), 5.5, 2.), mid)); fold = mul(gi['Fold lines'], .0018, add(q.gauss(div(mul(u, hw), .004)), q.gauss(div(mul(v, hh), .004)), q.gauss(div(sub(q.ab(mul(v, hh)), mul(hh, .5)), .004))), mid); y = mul(add(lift, fold, mul(sub(.5, mul(K['y'], .5)), .0002)), -1.); geo = q.move(geo, q.xyz(mul(u, hw), y, mul(v, hh))); geo = q.paint(q.paint(q.store(q.store(geo, 'UVMap', q.xyz(add(mul(u, .5), .5), add(mul(v, .5), .5), 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(mul(add(mul(fold, 420.), mul(q.gt(q.mx(q.ab(u), q.ab(v)), .995), mid)), add(.2, gi['Edge wear'])))), 'Back'), 'Picture', K['f']); parts = [geo]
    for sx in (-1., 1.): x = mul(sx, sub(hw, .055)); parts.append(swap(q, gi['Tape'], None, box((sub(x, .009), add(x, .009)), (-.0072, -.0002), (sub(hh, mul(gi['Tape length'], .55)), add(hh, mul(gi['Tape length'], .45))), .0002, 'Tape strip')))
    geo = join(q, *parts)
    end(q, geo); return g
