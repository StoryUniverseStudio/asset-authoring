"""Builds the Door seal node group: the soft magnetic seal round a fridge door."""
import math
from shapes import DETAIL, group, levels, new, Nodes, swap

NAME = 'Door seal'
MATERIALS = {'Rubber': ((.70, .70, .68), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


# The cross-section in millimetres, for a seal 16 wide and 10 thick: (across, away from the door). It has a flat foot, a soft pleat and a square bulb with a magnet inside
SHAPE = [(-7., 0.), (7., 0.), (8., .6), (7.6, 1.6), (5.2, 2.2), (4.2, 3.4), (4.4, 4.4), (6.6, 5.0), (7.6, 6.0), (7.8, 8.6), (7., 9.7), (5.6, 10.), (-5.6, 10.), (-7., 9.7), (-7.8, 8.6), (-7.6, 6.), (-6.6, 5.), (-4.4, 4.4), (-4.2, 3.4), (-5.2, 2.2), (-7.6, 1.6), (-8., .6)]
PLAIN = [(-8., 0.), (8., 0.), (8., 10.), (-8., 10.)]


def build():
    g, I, S = group('Door seal'); S(None, 'Width', 'Float', .43, .05, 3., 'DISTANCE', 'Over the outside'); S(None, 'Height', 'Float', .60, .05, 3., 'DISTANCE'); S(None, 'Seal width', 'Float', .016, .006, .05, 'DISTANCE'); S(None, 'Thickness', 'Float', .010, .004, .04, 'DISTANCE', 'Away from the door'); S(None, 'Waviness', 'Float', .25, 0., 1., 'FACTOR', 'Old seals lose their shape'); S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Dirt', 'Float', .3, 0., 1., 'FACTOR', 'In the pleat'); S(None, 'Edge wear', 'Float', .2, 0., 1., 'FACTOR'); S(None, 'Rubber', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); W, H, w, T = gi['Width'], gi['Height'], gi['Seal width'], gi['Thickness']
    def ring(shape, cells):   # four mitred sides. Every row is one point of the cross-section, all the way round
        rows = len(shape); n = q.N('GeometryNodeMeshGrid'); n.inputs[0].default_value = n.inputs[1].default_value = 1.; n.inputs[2].default_value = rows + 1; cols = mul(cells, 4.); q.L(add(cols, 1.), n.inputs[3]) if hasattr(cols, 'links') else n.inputs[3].__setattr__('default_value', int(cols) + 1); a, b, _ = q.sep(q.here()); i, j = q.m('ROUND', mul(add(a, .5), rows)), q.m('MODULO', q.m('ROUND', mul(add(b, .5), cols)), cols); pts = shape + shape[:1]
        far = [0.]; [far.append(far[-1] + math.dist(p, o)) for p, o in zip(pts, pts[1:])]; d, up = mul(q.pick(i, *[p[0] / 16 for p in pts]), w), mul(q.pick(i, *[p[1] / 10 for p in pts]), T); side = q.m('FLOOR', div(add(j, .001), cells)); t = sub(mul(div(sub(j, mul(side, cells)), cells), 2.), 1.); hx, hz = add(mul(sub(W, w), .5), d), add(mul(sub(H, w), .5), d); x = q.pick(side, mul(t, hx), hx, mul(t, hx, -1.), mul(hx, -1.)); z = q.pick(side, mul(hz, -1.), mul(t, hz), hz, mul(t, hz, -1.)); bend = mul(q.noise((x, 0., z), 9., 1.), gi['Waviness'], .0016, div(up, T), q.ease(sub(1., q.ab(t)), 0., .1)); x, z = add(x, mul(q.pick(side, 0., 1., 0., -1.), bend)), add(z, mul(q.pick(side, -1., 0., 1., 0.), bend))
        soil = mul(q.pick(i, *[1. if 1.8 < p[1] < 4.6 else 0. for p in pts]), gi['Dirt'], q.cl(add(.6, q.noise((x, 0., z), 30., 3.)))); rub = mul(q.pick(i, *[1. if p[1] > 9.9 else .1 for p in pts]), gi['Edge wear'], q.cl(add(.5, q.noise((x, 0., z), 25., 2., 7.)))); along = sw(q.m('MODULO', side, 2.), x, z)
        geo, K = q.keep(n.outputs[0], dict(x=x, y=up, z=z, v=mul(q.pick(i, *far), .001), s=soil, r=rub)); geo = q.move(geo, q.xyz(K['x'], K['y'], K['z'])); on = q.on_face(along); geo = q.store(geo, 'UVMap', q.xyz(sw(q.gt(q.on_face(q.m('MODULO', side, 2.)), .5), K['x'], K['z']), K['v'], 0.), 'FLOAT2', 'CORNER'); geo = q.store(q.store(geo, 'cavity', K['s']), 'wear', K['r']); m = q.N('GeometryNodeMergeByDistance'); m.inputs['Distance'].default_value = 1e-6; q.L(geo, m.inputs[0]); return m.outputs[0]
    long = q.mx(W, H); geo = swap(q, mid, ring(PLAIN, 1.), ring(SHAPE, q.mx(q.m('ROUND', div(long, fine(.015, .06, .2))), 4.))); q.finish(q.paint(geo, 'Rubber'), q.gt(mid, .5), .75); return g
