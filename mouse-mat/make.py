"""Builds the Mouse mat node group: a cloth top on foam rubber, square or round, that can curl at a corner."""
from shapes import common, end, group, join, new, ready

NAME = 'Mouse mat'
MATERIALS = {'Top': ((.03, .06, .16), 0, .8), 'Base': ((.02, .02, .02), 0, .85)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; shape = S(None, 'Shape', 'Menu')
    S(None, 'Width', 'Float', .235, .10, .90, d, 'Side to side, or across a round one'); S(None, 'Depth', 'Float', .197, .10, .60, d, 'Front to back. A round one ignores it'); S(None, 'Thickness', 'Float', .006, .0015, .015, d); S(None, 'Corner radius', 'Float', .012, .001, .08, d); S(None, 'Curl', 'Float', 0., 0., 1., 'FACTOR', 'The front right corner lifts off the table'); S(None, 'Waves', 'Float', .2, 0., 1., 'FACTOR', 'Slightly uneven, from being rolled up or leaned on'); S(None, 'Picture width', 'Float', 0., 0., 2., d, 'For a printed top: how much of the picture fits across the mat. 0 leaves a material at its real size')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); round_ = q.choose('Shape', ('Rectangle', 'Round')); shape.default_value = 'Rectangle'
    W = gi['Width']; D = sw(round_, gi['Depth'], W); hw, hd = mul(W, .5), mul(D, .5); T = gi['Thickness']; R = sw(round_, q.mn(gi['Corner radius'], mul(q.mn(hw, hd), .98)), hw); step = fine(.0020, .0048, .030); cloth = .0008
    def layer(z0, z1, inset, mat):
        c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (2., 2., 2.); [q.L(add(q.mx(q.m('ROUND', div(v, step)), 2.), 1.), c.inputs[k]) for k, v in ((1, W), (2, D))]; c.inputs[3].default_value = 2; X, Y, Z = q.sep(q.here()); x, y = mul(X, hw), mul(Y, hd)
        u, v = [div(q.mx(sub(q.ab(a), sub(h, R)), 0.), R) for a, h in ((x, hw), (y, hd))]; bend = lambda a, h, m, n: mul(q.m('SIGN', a), add(q.mn(q.ab(a), sub(h, R)), mul(R, m, q.m('SQRT', sub(1., mul(n, n, .5))))))   # square corners become quarter circles
        x, y = mul(bend(x, hw, u, v), sub(1., div(inset, hw))), mul(bend(y, hd, v, u), sub(1., div(inset, hd))); geo, K = q.keep(c.outputs[0], dict(x=x, y=y, up=q.gt(Z, 0.), rim=q.mx(q.ab(X), q.ab(Y)))); x, y = K['x'], K['y']
        far = q.mx(div(sub(sub(div(x, hw), div(y, hd)), .55), 1.45), 0.); lift = add(mul(far, far, gi['Curl'], W, .20), mul(mid, gi['Waves'], .0016, q.mx(add(q.noise((x, y, 0.), 14., 1.), .1), 0.))); geo = q.move(geo, q.xyz(x, y, add(lift, sw(K['up'], z0, z1))))
        size = sw(q.gt(gi['Picture width'], .001), 1., div(gi['Picture width'], W)); geo = q.store(geo, 'UVMap', q.xyz(mul(add(x, hw), size), mul(add(y, hd, mul(K['up'], z1)), size), 0.), 'FLOAT2', 'CORNER'); worn = q.cl(mul(gi['Edge wear'], add(mul(q.ease(K['rim'], .965, 1.), mid), mul(.25, q.ease(q.noise((x, y, 0.), 30., 3.), .2, .9))))); return q.paint(q.store(geo, 'wear', worn), mat)
    end(q, join(q, layer(0., sub(T, cloth - .0001), .0002, 'Base'), layer(sub(T, cloth), T, 0., 'Top'))); return g
