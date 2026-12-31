"""Builds the Cove base node group: a rubber strip that covers the joint between a wall and the floor."""
import math
from shapes import boxer, common, end, group, new, ready

NAME = 'Cove base'
MATERIALS = {'Rubber': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Cove base'); d = 'DISTANCE'
    S(None, 'Length', 'Float', 1.22, .02, 30., d); S(None, 'Height', 'Float', .1016, .03, .3, d); S(None, 'Thickness', 'Float', .003, .001, .012, d); S(None, 'Toe', 'Float', .014, 0., .04, d, 'How far the foot curves out over the floor. 0 makes a straight strip'); S(None, 'Loose', 'Float', .1, 0., 1., 'FACTOR', 'Places where the glue has let go')
    menu = common(I, S, ('Rubber',))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, H, T, toe = gi['Length'], gi['Height'], gi['Thickness'], gi['Toe']; c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); q.L(q.mx(2., add(1., mul(q.m('CEIL', div(L_, .06)), mid))), c.inputs['Vertices X']); q.L(fine(28., 14., 5.), c.inputs['Vertices Z']); X, Y, Z = q.sep(q.here()); n = q.sep(q.normal()); geo, K = q.keep(c.outputs[0], dict(x=mul(add(X, 1.), .5, L_), y=mul(add(Y, 1.), .5), z=mul(add(Z, 1.), .5), top=q.on_face(q.gt(q.ab(n[0]), .5))))
    h = q.pw(K['z'], 1.7); out = mul(toe, q.pw(q.cl(sub(1., div(mul(h, H), .016))), 2.)); thin = mul(T, sub(1., mul(q.pw(q.cl(sub(1., div(mul(h, H), .016))), 1.5), .55))); wave = mul(gi['Loose'], .004, q.pw(K['z'], 3.), q.ease(q.noise((K['x'], 0., gi['Seed']), 2.2, 2.), .55, .75), mid); y = add(out, wave, mul(K['y'], thin)); z = add(mul(h, sub(H, .0004)), mul(K['y'], q.cl(sub(1., mul(K['z'], 9.))), .0009)); z = sub(z, mul(K['y'], q.gt(K['z'], .985), .0008)); geo = q.move(geo, q.xyz(K['x'], mul(y, -1.), z)); geo = q.flip(geo); geo = q.paint(q.store(q.store(geo, 'UVMap', q.xyz(K['x'], add(z, K['y']), 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(mul(gi['Edge wear'], q.pw(K['z'], 8.)))), 'Rubber')
    end(q, geo); return g
