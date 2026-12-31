"""Builds the Drawer slide node group: a coated steel runner with plastic rollers, in two halves."""
import math
from shapes import DETAIL, group, join, lathe, levels, new, Nodes, swap

NAME = 'Drawer slide'
MATERIALS = {'Metal': ((.62, .60, .55), 0, .4), 'Roller': ((.75, .75, .73), 0, .45)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def build():
    g, I, S = group('Drawer slide'); part = S(None, 'Part', 'Menu', tip='The half on the cabinet, the half on the drawer, or both'); S(None, 'Length', 'Float', .45, .1, 1.5, 'DISTANCE'); S(None, 'Open', 'Float', 0., 0., 1.2, 'DISTANCE', 'Moves the drawer half, when both are shown'); S(None, 'Height', 'Float', .036, .02, .1, 'DISTANCE'); S(None, 'Gap', 'Float', .0125, .009, .05, 'DISTANCE', 'Between the cabinet and the drawer'); S(None, 'Steel thickness', 'Float', .0012, .0005, .004, 'DISTANCE'); S(None, 'Left', 'Bool', False, tip='For the left side of the cabinet')
    S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); S(None, 'Metal', 'Material'); S(None, 'Roller', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); half = q.choose('Part', ('Both', 'Cabinet half', 'Drawer half')); part.default_value = 'Both'; L, H, G, t = gi['Length'], gi['Height'], gi['Gap'], gi['Steel thickness']; rad = sub(mul(H, .5), mul(t, 2.4)); hand = sub(1., mul(gi['Left'], 2.)); Q = math.pi / 2
    def strip(corners):   # a strip of steel folded along its length, through these corners (out from the cabinet, up)
        lens = [q.m('SQRT', add(mul(sub(b[0], a[0]), sub(b[0], a[0])), mul(sub(b[1], a[1]), sub(b[1], a[1])))) for a, b in zip(corners, corners[1:])]; wide = add(*lens); n = len(lens); per = fine(5., 3., 1.); geo, C = slab(q, L, wide, t, mul(t, .3), (fine(.02, .08, 9.), div(wide, mul(per, n)), 9.)); ke = q.mn(q.pick(q.lvl, 3., 1., 0.), 1.); r = mul(t, .3, ke); f = mul(q.cl(div(add(C['y'], mul(wide, .5), mul(r, -1.)), sub(wide, mul(r, 2.)))), n); a, b = corners[0]; first = last = None
        ways = [(div(sub(e[0], s[0]), l), div(sub(e[1], s[1]), l)) for s, e, l in zip(corners, corners[1:], lens)]; mitre = [(mul(ways[0][1], -1.), ways[0][0])]
        for d0, d1 in zip(ways, ways[1:]): k = div(1., add(1., mul(d0[0], d1[0]), mul(d0[1], d1[1]))); mitre.append((mul(add(d0[1], d1[1]), k, -1.), mul(add(d0[0], d1[0]), k)))
        mitre.append((mul(ways[-1][1], -1.), ways[-1][0])); v = C['pos'][2]; x, z = add(a, mul(v, mitre[0][0])), add(b, mul(v, mitre[0][1]))
        for i in range(n): w = q.cl(sub(f, float(i))); x = add(x, mul(w, add(sub(corners[i + 1][0], corners[i][0]), mul(v, sub(mitre[i + 1][0], mitre[i][0]))))); z = add(z, mul(w, add(sub(corners[i + 1][1], corners[i][1]), mul(v, sub(mitre[i + 1][1], mitre[i][1])))))
        rub = mul(q.gauss(div(C['edge'], .0011)), q.cl(add(.5, mul(q.noise((C['x'], C['y'], 0.), 30., 2.), .8))), gi['Edge wear']); geo, K = q.keep(geo, dict(u=C['x'], v=C['y'], r=rub)); geo = q.move(geo, q.xyz(mul(x, -1.), add(C['pos'][0], mul(L, .5)), z)); return q.store(q.store(geo, 'UVMap', q.xyz(add(K['u'], q.rnd(61, 0., 3.)), add(K['v'], q.rnd(62, 0., 3.)), 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(K['r']))
    c = mul(t, .5); e = sub(G, c); body = lambda geo: q.paint(geo, 'Metal'); cab = body(strip([(sub(e, mul(t, 1.6)), mul(H, .17)), (sub(e, mul(t, 1.6)), c), (c, c), (c, sub(H, c)), (mul(G, .55), sub(H, c))]))
    draw = body(strip([(mul(G, .42), mul(H, .60)), (mul(G, .42), sub(H, mul(t, 2.4))), (e, sub(H, mul(t, 2.4))), (e, mul(H, .20))]))
    def turned(shape, r, cols, at, mat): m = lathe(q, shape, r, cols); X, Y, Z = q.sep(q.here()); return q.paint(q.move(m, q.xyz(add(Z, at[0]), add(Y, at[1]), add(mul(X, -1.), at[2]))), mat)   # its axis points out from the cabinet, along X
    wheel = lambda y, z, x: turned([(0., .0032), (.30, .0032), (.34, .0026), (.90, .0026), (1., .0018), (1., -.0018), (.90, -.0026), (.34, -.0026), (0., -.0026)], mul(H, .27), fine(40., 18., 8.), (mul(x, -1.), y, z), 'Roller')
    screw = lambda y, x, z, flip: turned([(0., .0010 * 1), (.55, .0009), (.92, .0004), (1., -.0004), (0., -.0004)], .0036, fine(24., 12., 6.), (mul(x, -1.), y, z), 'Metal')
    cab = join(q, cab, wheel(.014, sub(sub(H, mul(t, 2.9)), mul(H, .27)), mul(G, .5)), *[screw(mul(L, k), add(t, -.0002), mul(H, .55), 1.) for k in (.12, .5, .9)]); draw = join(q, draw, wheel(sub(L, .014), add(t, mul(H, .27)), mul(G, .5)), *[screw(mul(L, k), sub(e, c), mul(H, .50), 1.) for k in (.10, .55)])
    X, Y, Z = q.sep(q.here()); moved = q.move(draw, q.xyz(X, sub(Y, mul(gi['Open'], q.lt(half, .5))), Z)); geo = join(q, swap(q, q.gt(half, 1.5), cab, None), swap(q, q.m('COMPARE', half, 1., .1), moved, None)); X, Y, Z = q.sep(q.here()); geo = q.move(geo, q.xyz(mul(X, hand), Y, Z)); n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(gi['Left'], n.inputs[0]); q.L(geo, n.inputs[1]); q.L(q.flip(geo), n.inputs[2]); q.finish(n.outputs[0], q.gt(mid, .5), .6); return g
