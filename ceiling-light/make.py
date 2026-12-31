"""Builds the Ceiling light node group: a long fluorescent light with a wrap-round cover."""
import math
from shapes import boxer, common, end, group, join, new, ready

NAME = 'Ceiling light'
MATERIALS = {'Body': ((0.75, 0.74, 0.71), 0, 0.5), 'Cover': ((0.9, 0.87, 0.8), 0, 0.4), 'Ends': ((0.75, 0.74, 0.71), 0, 0.5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Ceiling light'); d = 'DISTANCE'
    S(None, 'Length', 'Float', 1.22, .3, 3., d, 'Along X'); S(None, 'Width', 'Float', .27, .08, .8, d); S(None, 'Depth', 'Float', .085, .03, .3, d, 'How far it hangs down'); S(None, 'Ribs', 'Float', .6, 0., 1., 'FACTOR', 'Fine lines moulded in the cover')
    menu = common(I, S, ('Body', 'Cover', 'Ends'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, W, D = gi['Length'], gi['Width'], gi['Depth']; hl, hw = mul(L_, .5), mul(W, .5); body = box((mul(hl, -1.), hl), (mul(hw, -.62), mul(hw, .62)), (mul(D, -.34), 0.), .002, 'Body')
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); c.inputs['Vertices X'].default_value = 2; q.L(fine(260., 60., 12.), c.inputs['Vertices Y']); X, Y, Z = q.sep(q.here()); n = q.sep(q.normal()); low = q.lt(Z, 0.); ay = q.pw(q.ab(Y), 3.2); rib = mul(gi['Ribs'], .0007, q.m('SINE', mul(Y, hw, 2 * pi / .0065)), q.gt(q.sub(1.5, q.lvl), 1.)); geo, K = q.keep(c.outputs[0], dict(x=X, y=Y, z=Z, side=q.on_face(q.ab(n[0])))); edge = mul(D, -.30)
    cover = q.move(geo, q.xyz(mul(K['x'], sub(hl, .0085)), mul(K['y'], hw), sw(q.lt(K['z'], 0.), edge, sub(sub(edge, .003), mul(add(mul(D, .66), rib), sub(1., ay)))))); cover = q.paint(q.store(cover, 'UVMap', q.xyz(mul(K['x'], hl), mul(K['y'], hw), 0.), 'FLOAT2', 'CORNER'), 'Cover')
    caps = join(q, *[box((sub(mul(hl, s), .009 if s > 0 else 0.), add(mul(hl, s), 0. if s > 0 else .009)), (mul(hw, -1.015), mul(hw, 1.015)), (mul(D, -.62), mul(D, -.02)), .003, 'Ends') for s in (-1., 1.)]); geo = join(q, body, cover, caps)
    end(q, geo); return g
