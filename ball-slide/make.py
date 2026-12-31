"""Builds the Ball slide node group: a full-extension drawer slide with ball bearings."""
import math
from shapes import DETAIL, group, join, lathe, levels, new, Nodes, place, swap

NAME = 'Ball slide'
MATERIALS = {'Metal': ((.60, .61, .64), 1, .3), 'Balls': ((.75, .75, .75), 1, .1), 'Plastic': ((.02, .02, .02), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


# The cross-sections, in millimetres, for a slide 45.5 high and 12.7 deep: the upper half of each, along the middle of the steel. x is out from the cabinet, z is up from the centre.
BALL, STEEL, UPPER, LOWER = 2., 1.2, (4.1, 19.55), (8.2, 15.4)   # the balls' radius, the steel, and where the two pairs of ball tracks are
def arc(at, r, a, b, step): n = max(1, math.ceil(abs(b - a) / step)); return [(at[0] + r * math.cos(math.radians(a + (b - a) * i / n)), at[1] + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def sections(level):
    if level == 2: return [(.6, 22.15), (6.6, 22.15), (6.6, 20.)], [(2.4, 17.3), (10.4, 17.3)], [(12.1, 12.7), (6.7, 12.7)]
    step = (15., 32.)[level]; r = BALL + STEEL / 2
    return [(.6, 19.7), (.95, 20.4), *arc(UPPER, r, 150, -5, step)], [(2.4, 15.9), (2.9, 16.6), (4.1, 16.92), (5.2, 17.15), (6.2, 17.68), *arc(LOWER, r, 100, 10, step)], [(12.1, 11.6), (11.85, 12.2), (11.3, 12.62), (10., 12.88), (8.2, 12.78), (7.3, 12.93), (6.6, 13.25)]


def outline(half, soft):   # both sides of the whole strip: (x, z, x, z, distance along). Its first and last rows are drawn in a little, to soften the cut edges
    line = [(x, -z) for x, z in half[::-1]] + list(half); way = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); rows = []; far = 0.
    for i, p in enumerate(line):
        d0 = way(line[max(i - 1, 0)], line[max(i, 1)]); d1 = way(line[min(i, len(line) - 2)], line[min(i + 1, len(line) - 1)]); k = 1 / (1 + d0[0] * d1[0] + d0[1] * d1[1]); n = (-(d0[1] + d1[1]) * k, (d0[0] + d1[0]) * k); far += math.dist(line[i - 1], p) if i else 0.; h = STEEL / 2
        full = lambda q, s: (q[0] + n[0] * s, q[1] + n[1] * s, q[0] - n[0] * s, q[1] - n[1] * s, far)
        if soft and i == 0: rows += [full(p, h * .6), full((p[0] + d1[0] * .25, p[1] + d1[1] * .25), h)]
        elif soft and i == len(line) - 1: rows += [full((p[0] - d0[0] * .25, p[1] - d0[1] * .25), h), full(p, h * .6)]
        else: rows.append(full(p, h))
    return rows


def build():
    g, I, S = group('Ball slide'); part = S(None, 'Part', 'Menu', tip='The half on the cabinet, the half on the drawer, or both'); S(None, 'Length', 'Float', .457, .15, 1., 'DISTANCE'); S(None, 'Open', 'Float', 0., 0., 1., 'DISTANCE', 'How far the drawer is pulled out. The middle piece follows at half speed. It stops at Length'); S(None, 'Height', 'Float', .0455, .034, .1, 'DISTANCE'); S(None, 'Gap', 'Float', .0127, .0095, .02, 'DISTANCE', 'Between the cabinet and the drawer'); S(None, 'Left', 'Bool', False, tip='For the left side of the cabinet')
    S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); [S(None, n, 'Material') for n in ('Metal', 'Balls', 'Plastic')]; menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); half = q.choose('Part', ('Both', 'Cabinet half', 'Drawer half')); part.default_value = 'Both'; L, k = gi['Length'], div(gi['Gap'], .0127); mm = mul(k, .001); H = q.mx(gi['Height'], mul(mm, 36.)); hand = sub(1., mul(gi['Left'], 2.)); pull = q.mn(gi['Open'], L); more = sub(mul(H, .5), mul(mm, 22.75)); zc = mul(H, .5)   # `more` is how much taller than usual it is
    short = mul(mm, 8.); lift = lambda z: add(zc, mul(mm, abs(z)) if z > 0 else mul(mm, z), more if z > 0 else mul(more, -1.)); wear = gi['Edge wear']; seeds = iter(range(100, 300, 4))
    def by_level(make):
        n = q.N('GeometryNodeIndexSwitch', data_type='GEOMETRY'); n.index_switch_items.new(); q.L(q.lvl, n.inputs[0])
        for i in range(3): v = make(i); q.L(v, n.inputs[i + 1]) if v is not None else None
        return n.outputs[0]
    def folded(which, long, s, level):   # a strip of steel folded along its length
        rows = outline(sections(level)[which], level < 2); c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); nx = q.mx(q.m('ROUND', div(long, (.02, .08, 9.)[level])), 1. if level == 2 else 3.); c.inputs['Vertices Y'].default_value = len(rows); q.L(add(nx, 1.), c.inputs['Vertices X']); a, b, e = q.sep(q.here())
        i, r, side = q.m('ROUND', mul(add(a, 1.), .5, nx)), q.m('ROUND', mul(add(b, 1.), .5, len(rows) - 1.)), q.gt(e, 0.); col = lambda n: q.pick(r, *[v[n] for v in rows]); xa, za, xb, zb, far = (col(n) for n in range(5)); last = q.gt(i, sub(nx, .5)); end = q.mx(q.lt(i, .5), last) if level < 2 else 0.; f = sw(side, mul(end, .2), sub(1., mul(end, .2))); x, z = sw(f, xb, xa), sw(f, zb, za); up = sub(mul(q.gt(r, len(rows) / 2 - .5), 2.), 1.)
        y = mul(div(i, nx), long) if level == 2 else sw(q.mx(q.lt(i, 1.5), q.gt(i, sub(nx, 1.5))), mul(div(i, nx), long), sw(q.gt(i, mul(nx, .5)), mul(i, mm, .25), sub(long, mul(sub(nx, i), mm, .25))))
        near = q.mn(q.mn(r, sub(len(rows) - 1., r)), q.mn(i, sub(nx, i))); rub = mul(q.lt(near, 1.5), q.cl(add(.45, mul(q.noise((mul(i, .02), mul(far, .001), 0.), 40., 2., float(s)), .9))), wear); track = mul(q.gauss(div(sub(q.ab(sub(r, (len(rows) - 1) / 2)), len(rows) / 2 - 3.), 1.6)), wear, .35)
        geo, K = q.keep(c.outputs[0], dict(x=x, y=y, z=add(zc, mul(z, mm), mul(up, more)), v=mul(far, .001), r=q.cl(add(rub, track)))); geo = q.move(geo, q.xyz(mul(K['x'], mm, -1.), K['y'], K['z'])); geo = q.store(q.store(geo, 'UVMap', q.xyz(add(K['y'], q.rnd(s, 0., 3.)), add(K['v'], q.rnd(s + 1, 0., 3.)), 0.), 'FLOAT2', 'CORNER'), 'wear', K['r']); return geo
    def cut(geo, holes, x):   # screw holes and slots through the flat of the steel. Each is (distance along, length)
        drills = []
        for at, slot in holes: c = q.N('GeometryNodeMeshCylinder'); q.L(fine(32., 16., 8.), c.inputs['Vertices']); c.inputs['Radius'].default_value = 1.; c.inputs['Depth'].default_value = 1.; X, Y, Z = q.sep(q.here()); drills.append(q.move(c.outputs[0], q.xyz(add(mul(x, mm, -1.), mul(Z, mm, 3.)), add(at, mul(X, mm, 2.1), mul(sub(q.gt(X, .001), q.lt(X, -.001)), mm, slot / 2)), add(zc, mul(Y, mm, 2.1)))))
        X, Y, Z = q.sep(q.here()); c = q.store(join(q, *drills), 'UVMap', q.xyz(Y, add(X, Z), 0.), 'FLOAT2', 'CORNER'); b = q.N('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='EXACT'); q.L(geo, b.inputs['Mesh 1']); q.L(c, b.inputs['Mesh 2']); return b.outputs[0]
    def member(which, long, s, x, holes): return q.paint(by_level(lambda i: folded(which, long, s + i, i) if i == 2 else cut(folded(which, long, s + i, i), holes, x)), 'Metal')
    def shift(geo, d): X, Y, Z = q.sep(q.here()); return q.move(geo, q.xyz(X, add(Y, d), Z))
    def turned(shape, r, cols): return lathe(q, shape, r, cols)
    def block(size, at, mat, r=.35): geo, C = slab(q, *[mul(v, mm) for v in size], mul(mm, r), (9., 9., 9.)); geo, K = q.keep(geo, dict(u=C['x'], v=add(C['y'], C['z']))); geo = q.move(geo, q.xyz(add(mul(at[0], mm, -1.), C['pos'][0]), add(at[1], C['pos'][1]), add(zc, at[2], C['pos'][2]))); return q.paint(q.store(geo, 'UVMap', q.xyz(K['u'], K['v'], 0.), 'FLOAT2', 'CORNER'), mat)   # size and place are (out, along, up)
    def screws(at, x, tall, facing):   # pan heads with a cross in them, looking away from what they hold
        head = turned([(0., tall), (.45, tall * .97), (.80, tall * .78), (.97, tall * .42), (1., .05), (1., -.15), (0., -.15)], 3.4, fine(32., 16., 8.)); X, Y, Z = q.sep(q.here()); arms = []
        for w, l in ((.62, 3.6), (3.6, .62)): c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (1., 1., 1.); t = add(.55, mul(add(Z, .5), .45)); arms.append(q.move(c.outputs[0], q.xyz(mul(X, w, t), mul(Y, l, t), add(tall * .35, mul(add(Z, .5), tall)))))
        b = q.N('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='EXACT'); q.L(head, b.inputs['Mesh 1']); [q.L(a, b.inputs['Mesh 2']) for a in arms]; one = swap(q, q.gt(q.lvl, .5), b.outputs[0], head); out = []
        for i, y in enumerate(at): a = .4 + i * 1.1; u, v = sub(mul(X, math.cos(a)), mul(Y, math.sin(a))), add(mul(X, math.sin(a)), mul(Y, math.cos(a))); out.append(q.move(one, q.xyz(mul(add(x, mul(Z, facing)), mm, -1.), add(y, mul(u, mm)), add(zc, mul(v, mm, -facing)))))
        return q.paint(join(q, *out), 'Metal')
    def balls(track, start, s):   # a dark strip with a row of balls in it, above and below
        run = mul(L, .5); n = q.mx(q.m('FLOOR', div(run, mul(mm, 9.))), 2.); ball = q.N('GeometryNodeMeshUVSphere'); ball.inputs['Radius'].default_value = 1.; q.L(fine(16., 8., 4.), ball.inputs['Segments']); q.L(fine(10., 6., 3.), ball.inputs['Rings']); X, Y, Z = q.sep(q.here()); one = q.store(q.move(ball.outputs[0], q.xyz(*(mul(v, mm, BALL * .985) for v in (X, Y, Z)))), 'UVMap', q.xyz(X, Z, 0.), 'FLOAT2', 'CORNER'); out = []
        for up in (1., -1.):
            line = q.N('GeometryNodeMeshLine'); q.L(n, line.inputs['Count']); i = q.index(); out.append(q.paint(place(q, q.move(line.outputs[0], q.xyz(mul(track[0], mm, -1.), add(start, mul(run, div(add(i, .5), n))), lift(track[1] * up))), one), 'Balls'))
            geo, C = slab(q, mul(mm, 3.4), run, mul(mm, .7), mul(mm, .12), (9., 9., 9.)); geo, K = q.keep(geo, dict(u=C['y'], v=C['x'])); out.append(q.paint(q.store(q.move(geo, q.xyz(add(mul(track[0], mm, -1.), C['pos'][0]), add(start, mul(run, .5), C['pos'][1]), add(lift(track[1] * up), C['pos'][2]))), 'UVMap', q.xyz(K['u'], K['v'], 0.), 'FLOAT2', 'CORNER'), 'Plastic'))
        return join(q, *out)
    from_front = lambda v: mul(mm, v); from_back = lambda v: sub(L, mul(mm, v)); mids = lambda v: mul(L, v); step = mul(pull, .5); inside = lambda *v: join(q, *v)
    cab = inside(member(0, L, 110, .6, [(from_front(22.), 5.5), (from_front(35.), 0.), (mids(.42), 0.), (add(mids(.42), from_front(13.)), 5.5), (from_back(35.), 0.), (from_back(48.), 5.5)]), block((8.8, 6.5, 11.), (5.9, from_back(3.9), 0.), 'Plastic', .8))
    middle = member(1, sub(L, short), 120, 2.4, [(from_front(35.), 7.), (mids(.42), 7.), (from_back(48.), 7.)]); draw = member(2, sub(L, short), 130, 12.1, [(from_front(7.), 0.), (from_front(19.), 5.5), (from_front(32.), 0.), (from_front(45.), 5.5), (mids(.36), 0.), (add(mids(.36), from_front(13.)), 5.5), (from_back(60.), 5.5), (from_back(47.), 0.)])
    small = inside(balls(UPPER, sub(mul(L, .25), mul(step, .5)), 140), balls(LOWER, sub(mul(L, .25), mul(step, 1.5)), 150), screws([from_front(35.), from_back(35.)], 1.2, .5, 1.)); cab = inside(cab, shift(middle, mul(step, -1.)), swap(q, mid, None, small))
    draw = inside(draw, swap(q, mid, None, inside(screws([from_front(32.), mids(.36), from_back(47.)], 11.5, 2., -1.), block((1.6, 30., 8.), (10.75, mids(.60), 0.), 'Plastic'), block((3.0, 9., 4.4), (9.7, add(mids(.60), from_front(8.)), 0.), 'Plastic', .7))))
    draw = shift(draw, mul(pull, q.lt(half, .5), -1.)); geo = inside(swap(q, q.gt(half, 1.5), cab, None), swap(q, q.m('COMPARE', half, 1., .1), draw, None)); X, Y, Z = q.sep(q.here()); geo = q.move(geo, q.xyz(mul(X, hand), Y, Z)); n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(gi['Left'], n.inputs[0]); q.L(geo, n.inputs[1]); q.L(q.flip(geo), n.inputs[2]); q.finish(n.outputs[0], q.gt(mid, .5), .62); return g
