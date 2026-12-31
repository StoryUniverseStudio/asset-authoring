"""Builds the Leather tassel node group: strips of leather that hang from a knot, or a pair of ties."""
import math
from shapes import group, join, new, Nodes, swap

NAME = 'Leather tassel'
MATERIALS = {'Leather': ((.235, .115, .054), 0, .5), 'Knot leather': ((.012, .010, .009), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Leather tassel')
    p = I.new_panel('Size'); S(p, 'Strips', 'Int', 9, 1, 40); S(p, 'Length', 'Float', .165, .03, .6, 'DISTANCE'); S(p, 'Strip width', 'Float', .0055, .002, .04, 'DISTANCE'); S(p, 'Thickness', 'Float', .0015, .0006, .006, 'DISTANCE'); S(p, 'Gathered', 'Float', .0036, 0, .04, 'DISTANCE', 'From one strip to the next at the top'); S(p, 'Spread', 'Float', .0078, 0, .06, 'DISTANCE', 'From one strip to the next at the bottom')
    p = I.new_panel('Knot'); S(p, 'Knot', 'Bool', True, tip='A band wrapped round the strips'); S(p, 'Knot place', 'Float', .034, 0, .3, 'DISTANCE', 'From the top'); S(p, 'Knot size', 'Float', .020, .004, .08, 'DISTANCE')
    p = I.new_panel('Hang'); S(p, 'Bend', 'Float', 0., -12, 12, tip='Follows a curved surface. 1 divided by its radius in metres'); S(p, 'Untidy', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Leather', 'Material'); S(p, 'Knot leather', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); here = sep(q.here())
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(here[0], 0.), v))
        return q.paint(geo, mat)
    mess, W, T, LN = gi['Untidy'], gi['Strip width'], gi['Thickness'], gi['Length']
    def bent(x, s, h):   # s is the distance down from the top, h the height off the surface. It hangs along -Z and faces +Y
        k = add(gi['Bend'], 1e-4); a = mul(s, k); r = sub(div(1., k), mul(h, -1.)); return xyz(x, sub(mul(r, cos(a)), div(1., k)), mul(r, sin(a), -1.))
    ln = q.N('GeometryNodeMeshLine'); q.L(gi['Strips'], ln.inputs['Count']); pts, P = q.keep(ln.outputs[0], dict(i=q.index())); c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 7., 3., 2.), c.inputs[1]); q.L(pick(lvl, 90., 22., 6.), c.inputs[2]); q.L(pick(lvl, 6., 3., 2.), c.inputs[3]); box, B = q.keep(c.outputs[0], dict(x=here[0], y=here[1], t=here[2])); o = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, o.inputs['Points']); q.L(box, o.inputs['Instance']); rz = q.N('GeometryNodeRealizeInstances'); q.L(o.outputs[0], rz.inputs[0]); i, bx, f, bt = P['i'], B['x'], add(.5, mul(B['y'], -1.)), B['t']
    own = lambda n, lo=-1., hi=1.: add(lo, mul(sub(hi, lo), m('FRACT', mul(q.ab(sin(add(mul(i, 12.9898 + n * 3.1), mul(gi['Seed'], 4.137), n * 1.7))), 437.58))))   # a different number for each strip
    many = sub(gi['Strips'], 1.); mid = sub(i, mul(many, .5)); s = mul(f, LN, add(1., mul(mess, own(1, -.16, .03)))); fall = ease(f, .1, 1.); x0 = mul(mid, q.sw(q.pw(f, 1.2), gi['Gathered'], gi['Spread'])); sway = mul(mess, add(mul(own(2), fall, .010), mul(sin(add(mul(f, 5.5), mul(own(3), 3.))), fall, .0035)))
    rim = q.gt(q.ab(bx), .4999); width = mul(W, sub(1., mul(ease(f, .90, 1.), .45, own(4, 0., 1.)))); round_ = mul(rim, T, .75, sub(1., m('SQRT', mx(sub(1., mul(bt, bt, 3.96)), 0.)))); x = add(x0, sway, sub(mul(bx, width), mul(m('SIGN', bx), round_))); twist = mul(mess, fall, own(5), .55); layer = mul(m('MODULO', i, 3.), T, .75, sub(1., mul(fall, .5))); lift = add(layer, mul(mess, fall, q.ab(add(own(6), sin(add(mul(f, 7.), own(7))))), .0030)); h = add(mul(T, .5), lift, mul(bt, T), mul(bx, width, twist), mul(q.ab(bx), twist, .001)); h = mx(h, mul(add(bt, .5), T))
    geo = q.move(rz.outputs[0], bent(x, s, h)); p = (x, s, i); rub = mul(sub(1., ease(sub(.5, q.ab(bx)), .02, .25)), .6)
    strips = dress(q.flip(geo), 'Leather', add(s, mul(i, .137)), add(mul(bx, W), mul(i, .071)), edge=mul(rim, .7), wear=mul(gi['Edge wear'], cl(add(rub, mul(ease(f, .5, 1.), .3)))), grime=mul(gi['Dirt'], cl(add(.2, mul(noise(p, 14., 4., 9.), .4), mul(ease(f, .6, 1.), .4)))), tone=own(8, 0., 1.), cavity=mul(sub(1., ease(q.ab(sub(s, gi['Knot place'])), 0., .016)), gi['Knot'], .7))
    n = q.N('GeometryNodeMeshCylinder'); n.inputs['Radius'].default_value = 1.; n.inputs['Depth'].default_value = 1.; q.L(pick(lvl, 72., 20., 8.), n.inputs['Vertices']); q.L(pick(lvl, 72., 16., 3.), n.inputs['Side Segments']); geo, C = q.keep(n.outputs[0], dict(x=here[0], y=here[1], z=here[2])); z = C['z']; turns = 4.; wind = m('SQRT', mx(sub(1., q.pw(q.ab(sub(mul(m('FRACT', add(mul(add(z, .5), turns), div(m('ARCTAN2', C['y'], C['x']), math.tau), 1.)), 2.), 1.)), 2.4)), .02)); ends = m('SQRT', mx(sub(1., q.pw(mul(q.ab(z), 2.), 6.)), .05)); half = add(mul(many, gi['Gathered'], .5), mul(W, .55)); big = mul(ends, add(.86, mul(wind, .20)))
    x, y = mul(C['x'], add(half, .0025), big), mul(C['y'], add(mul(T, 2.6), .0014), big); geo = q.move(geo, bent(x, add(gi['Knot place'], mul(z, gi['Knot size'], -1.)), mx(add(y, mul(T, 1.6)), -.0011))); knot = dress(geo, 'Knot leather', add(mul(m('ARCTAN2', C['y'], C['x']), .012), 3.), mul(z, gi['Knot size']), wear=mul(gi['Edge wear'], wind, .5), cavity=mul(sub(1., wind), .8), grime=mul(gi['Dirt'], .5), tone=q.rnd(41))
    q.finish(join(q, strips, swap(q, gi['Knot'], None, knot)), q.gt(T, 0.), 1.0); menu.default_value = 'Hero'; return g
