"""Builds the Magnetic catch node group: a cupboard door magnet and its plate."""
from shapes import DETAIL, group, join, lathe, levels, new, Nodes, swap

NAME = 'Magnetic catch'
MATERIALS = {'Case': ((.75, .74, .70), 0, .45), 'Metal': ((.60, .61, .64), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def build():
    g, I, S = group('Magnetic catch'); part = S(None, 'Part', 'Menu', tip='The magnet on the cabinet, the plate on the door, or both'); S(None, 'Width', 'Float', .058, .040, .15, 'DISTANCE', 'Over the ears'); S(None, 'Depth', 'Float', .016, .010, .05, 'DISTANCE', 'Front to back'); S(None, 'Height', 'Float', .013, .008, .04, 'DISTANCE'); S(None, 'Open', 'Float', 0., 0., .5, 'DISTANCE', 'Moves the plate away, when both are shown'); S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); [S(None, n, 'Material') for n in ('Case', 'Metal')]; menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); half = q.choose('Part', ('Both', 'Magnet', 'Plate')); part.default_value = 'Both'; W, D, H, wear = gi['Width'], gi['Depth'], gi['Height'], gi['Edge wear']; mm = lambda v: mul(v, .001); seeds = iter(range(100, 300, 4)); body = sub(W, mm(22.))
    def by_level(make):
        n = q.N('GeometryNodeIndexSwitch', data_type='GEOMETRY'); n.index_switch_items.new(); q.L(q.lvl, n.inputs[0])
        for i in range(3): v = make(i); q.L(v, n.inputs[i + 1]) if v is not None else None
        return n.outputs[0]
    def cut(geo, drills):   # takes the drills out of the shape
        X, Y, Z = q.sep(q.here()); c = q.store(join(q, *drills), 'UVMap', q.xyz(add(X, Y), Z, 0.), 'FLOAT2', 'CORNER'); b = q.N('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='EXACT'); q.L(geo, b.inputs['Mesh 1']); q.L(c, b.inputs['Mesh 2']); return b.outputs[0]
    def drill(at): c = q.N('GeometryNodeMeshCylinder'); q.L(fine(32., 16., 8.), c.inputs['Vertices']); c.inputs['Radius'].default_value = 1.; c.inputs['Depth'].default_value = 1.; return q.move(c.outputs[0], q.xyz(*at(*q.sep(q.here()))))
    def head(r, tall):   # a pan head with a cross in it, on the Z axis, in millimetres
        top = lathe(q, [(0., tall), (.45, tall * .97), (.80, tall * .78), (.97, tall * .42), (1., .05), (1., -.15), (0., -.15)], r, fine(32., 16., 8.)); X, Y, Z = q.sep(q.here()); arms = []
        for w, l in ((r * .18, r * 1.06), (r * 1.06, r * .18)): c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (1., 1., 1.); s = add(.55, mul(add(Z, .5), .45)); arms.append(q.move(c.outputs[0], q.xyz(mul(X, w, s), mul(Y, l, s), add(tall * .35, mul(add(Z, .5), tall)))))
        b = q.N('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='EXACT'); q.L(top, b.inputs['Mesh 1']); [q.L(a, b.inputs['Mesh 2']) for a in arms]; return swap(q, q.gt(q.lvl, .5), b.outputs[0], top)
    def block(size, at, mat, r, holes=()):   # a block with soft edges. Size and place are (across, back, up)
        s = next(seeds); geo, C = slab(q, *size, mm(r), (9., 9., 9.)); rub = mul(q.gauss(div(C['edge'], .0008)), q.cl(add(.5, mul(q.noise((C['x'], C['y'], C['z']), 70., 2., float(s)), .9))), wear); geo, K = q.keep(geo, dict(u=C['x'], v=add(C['y'], C['z']), r=rub)); geo = q.move(geo, q.xyz(*(add(a, p) for a, p in zip(at, C['pos'])))); geo = q.store(q.store(geo, 'UVMap', q.xyz(add(K['u'], q.rnd(s, 0., 3.)), add(K['v'], q.rnd(s + 1, 0., 3.)), 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(K['r']))
        return q.paint(swap(q, mid, geo, cut(geo, list(holes))) if holes else geo, mat)
    ear = mul(W, .5); sx = sub(ear, mm(5.6)); depth = q.mn(D, mm(14.)); X, Y, Z = q.sep(q.here()); low = mul(H, -1.); face = mm(.8); half_d = add(face, mul(D, .5))
    slot = lambda side: drill(lambda X, Y, Z: (add(mul(sx, side), mul(X, .0018)), add(half_d, mul(Y, .0018), mul(sub(q.gt(Y, .001), q.lt(Y, -.001)), depth, .14)), mul(Z, .02)))
    case = join(q, block((W, depth, mm(2.)), (0., half_d, mm(-1.)), 'Case', .5, (slot(1.), slot(-1.))), block((body, D, sub(H, mm(2.2))), (0., half_d, mul(add(H, mm(1.6)), -.5)), 'Case', 1.))   # hangs under a shelf, with an ear each side
    poles = [block((sub(body, mm(5.)), sub(D, mm(3.)), mm(1.6)), (0., add(mul(sub(D, mm(3.)), .5), 0.), mul(H, z)), 'Metal', .35) for z in (-.36, -.80)]; screw = lambda x: q.paint(q.move(head_, q.xyz(add(mul(sx, x), mm(X)), add(half_d, mm(mul(Y, -1.))), add(mm(-2.), mm(mul(Z, -1.))))), 'Metal')   # two steel strips, with the magnet between them
    head_ = head(3.2, 1.6); magnet = join(q, case, *poles, swap(q, mid, None, join(q, screw(1.), screw(-1.))))
    pw, ph = add(body, mm(2.)), add(H, mm(3.)); middle = mul(H, -.58); plate = join(q, block((pw, mm(1.4), ph), (0., mm(-.75), middle), 'Metal', .4, (drill(lambda X, Y, Z: (mul(X, .0018), mul(Z, .02), add(middle, mul(Y, .0018)))),)), swap(q, mid, None, q.paint(q.move(head(2.6, .5), q.xyz(mm(X), add(mm(-.05), mm(mul(add(Z, .15), .06))), add(middle, mm(mul(Y, -1.))))), 'Metal')))
    plate = q.move(plate, q.xyz(X, sub(Y, mul(gi['Open'], q.lt(half, .5))), Z)); geo = join(q, swap(q, q.gt(half, 1.5), magnet, None), swap(q, q.m('COMPARE', half, 1., .1), plate, None)); q.finish(geo, q.gt(mid, .5), .62); return g
