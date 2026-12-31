"""Builds the Compact disc node group."""
from shapes import common, group, new, ready, rubbed, turned

NAME = 'Compact disc'
MATERIALS = {'Data side': ((.75, .75, .77), 1, .15), 'Label': ((.7, .7, .7), .5, .4), 'Clear': ((.9, .92, .92), 0, .05)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'
    S(None, 'Diameter', 'Float', .120, .06, .30, d); S(None, 'Hole', 'Float', .015, .005, .04, d); S(None, 'Thickness', 'Float', .0012, .0008, .004, d); S(None, 'Label from', 'Float', .0230, .009, .10, d, 'From the middle. Inside this the disc is clear'); S(None, 'Data from', 'Float', .0220, .009, .10, d, 'From the middle')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); R, h, T = mul(gi['Diameter'], .5), mul(gi['Hole'], .5), gi['Thickness']; e, rim = .00018, sub(R, .0008); A, B = gi['Label from'], gi['Data from']
    ring = [(.0168, 0.), (.0172, -.00016), (.0176, -.00016), (.0180, 0.)]   # the raised ring that keeps stacked discs apart
    s = div(gi['Diameter'], .120); shape = [(add(h, e), T), (A, T), (add(A, .0001), T), (rim, T), (sub(R, e), T), (sub(R, mul(e, .3)), sub(T, mul(e, .3))), (R, sub(T, e)), (R, e), (sub(R, mul(e, .3)), mul(e, .3)), (sub(R, e), 0.), (rim, 0.), (add(B, .0001), 0.), (B, 0.)] + [(mul(r, s), z) for r, z in ring[::-1]] + [(add(h, e), 0.), (h, e), (h, sub(T, e)), (add(h, e), T)]
    geo, K = turned(q, shape, fine(256., 96., 32.), lambda w, i: (0., 0.)); X, Y, Z = q.sep(q.here()); D = gi['Diameter']; geo = q.store(geo, 'UVMap', q.xyz(add(div(X, D), .5), add(div(Y, D), .5), 0.), 'FLOAT2', 'CORNER'); n = q.vm('NORMALIZE', q.xyz(X, Y, 0.)); r = q.m('SQRT', add(mul(X, X), mul(Y, Y))); geo = q.store(q.store(geo, 'radial', n, 'FLOAT_VECTOR'), 'across', div(r, R)); mid_r = q.on_face(r)
    nz = q.sep(q.normal())[2]; geo = q.paint(geo, 'Clear'); geo = q.paint(geo, 'Label', mul(q.gt(nz, .99), q.gt(mid_r, A), q.lt(mid_r, sub(R, .0004)))); geo = q.paint(geo, 'Data side', mul(q.lt(nz, -.99), q.gt(mid_r, B), q.lt(mid_r, sub(R, .0004))))
    q.finish(rubbed(q, geo, gi['Edge wear']), 1., .5); return g
