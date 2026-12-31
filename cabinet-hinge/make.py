"""Builds the Cabinet hinge node group: a wrap-around hinge that lets a cupboard door fold right back."""
import math
from shapes import DETAIL, group, join, lathe, levels, new, Nodes, swap

NAME = 'Cabinet hinge'
MATERIALS = {'Metal': ((.60, .61, .64), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


# A leaf's cross-section, in millimetres, seen from above, for a door 19 thick on a side panel 20.5 thick. The pin is at 0, 0. x goes into the cabinet and y goes back from the door.
STEEL, BARREL, APART, DOOR, PANEL, LEAF_1, LEAF_2 = 1.9, 4.2, 1., 19., 20.5, 32., 50.   # the steel, the radius of the knuckles, from the pin to the middle of each leaf, and the usual sizes
def arc(at, r, a, b, step): n = max(1, math.ceil(abs(b - a) / step)); return [(at[0] + r * math.cos(math.radians(a + (b - a) * i / n)), at[1] + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def section(leaf, level):   # points along the middle of the steel, each with the part it belongs to: 0 the curl, 1 and 2 the bends, 3 the far end
    h = STEEL / 2; r = BARREL - h; step = (15., 32., 90.)[level]; b = 1.9; end = math.degrees(math.acos(-APART / r)); back = BARREL + DOOR + h if leaf else BARREL + DOOR + STEEL * 1.5 + .2
    curl = [(p, 0) for p in arc((0, 0), r, end - 60, end - 360, step)] if level < 2 else [((-APART, BARREL * .6), 0)]
    if leaf:   # it runs back along the door's edge, then across the back of the door
        curl = [((-x, y), g) for (x, y), g in curl]; turn = arc((APART + b, back - b), b, 180, 90, step) if level < 2 else [(APART, back)]; return curl + [(p, 1) for p in turn] + [((APART + h + LEAF_2, back), 3)]
    one = arc((-APART + b, back - b), b, 180, 90, step) if level < 2 else [(-APART, back)]; x = -APART - h + PANEL + h; two = arc((x - b, back + b), b, -90, 0, step) if level < 2 else [(x, back)]
    return curl + [(p, 1) for p in one] + [(p, 2) for p in two] + [((x, back + h + LEAF_1), 3)]   # along the door's edge, across the front of the panel, then along its inside


def outline(line, soft):   # both sides of the strip: (x, y, x, y, distance along, part). Its first and last rows are drawn in a little, to soften the cut edges
    pts = [p for p, _ in line]; way = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)); rows = []; far = 0.; h = STEEL / 2
    for i, (p, g) in enumerate(line):
        d0 = way(pts[max(i - 1, 0)], pts[max(i, 1)]); d1 = way(pts[min(i, len(pts) - 2)], pts[min(i + 1, len(pts) - 1)]); k = 1 / (1 + d0[0] * d1[0] + d0[1] * d1[1]); n = (-(d0[1] + d1[1]) * k, (d0[0] + d1[0]) * k); far += math.dist(pts[i - 1], p) if i else 0.
        full = lambda v, s: (v[0] + n[0] * s, v[1] + n[1] * s, v[0] - n[0] * s, v[1] - n[1] * s, far, g)
        if soft and i == 0: rows += [full(p, h * .6), full((p[0] + d1[0] * .3, p[1] + d1[1] * .3), h)]
        elif soft and i == len(pts) - 1: rows += [full((p[0] - d0[0] * .3, p[1] - d0[1] * .3), h), full(p, h * .6)]
        else: rows.append(full(p, h))
    return rows


def build():
    g, I, S = group('Cabinet hinge'); part = S(None, 'Part', 'Menu', tip='The leaf on the cabinet, the leaf on the door, or both'); S(None, 'Angle', 'Float', 0., 0., math.radians(270), 'ANGLE', 'How far the door is open. 0 is closed'); S(None, 'Height', 'Float', .070, .040, .20, 'DISTANCE'); S(None, 'Door thickness', 'Float', .019, .012, .05, 'DISTANCE'); S(None, 'Panel thickness', 'Float', .0205, .012, .05, 'DISTANCE', 'Of the side of the cabinet'); S(None, 'Cabinet leaf', 'Float', .032, .024, .10, 'DISTANCE', 'How far it reaches along the inside of the cabinet'); S(None, 'Door leaf', 'Float', .050, .040, .12, 'DISTANCE', 'How far it reaches across the back of the door'); S(None, 'Right', 'Bool', False, tip='For a door hinged on the right'); S(None, 'Screws', 'Bool', True)
    S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); S(None, 'Metal', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); half = q.choose('Part', ('Both', 'Cabinet leaf', 'Door leaf')); part.default_value = 'Both'; H, wear = gi['Height'], gi['Edge wear']; mm = lambda v: mul(v, .001); more = lambda n, usual: sub(gi[n], usual * .001); door, panel, one, two = more('Door thickness', DOOR), more('Panel thickness', PANEL), more('Cabinet leaf', LEAF_1), more('Door leaf', LEAF_2)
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
    def folded(leaf, level, s):   # a strip of steel bent round the pin and the wood
        rows = outline(section(leaf, level), level < 2); n = len(rows); c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); nz = (12., 5., 1.)[level]; c.inputs['Vertices X'].default_value = int(nz + 1); c.inputs['Vertices Y'].default_value = n; a, b, e = q.sep(q.here())
        i, r, side = q.m('ROUND', mul(add(a, 1.), .5, nz)), q.m('ROUND', mul(add(b, 1.), .5, n - 1.)), q.gt(e, 0.); col = lambda k: q.pick(r, *[v[k] for v in rows]); last = q.gt(i, nz - .5); f = side
        if level < 2: end = q.mx(q.lt(i, .5), last); f = sw(side, mul(end, .2), sub(1., mul(end, .2)))
        shift = lambda *v: q.pick(col(5), *v); X, Y = mm(sw(f, col(2), col(0))), mm(sw(f, col(3), col(1))); X, Y = (add(X, shift(0., 0., 0., two)), add(Y, shift(0., door, door, door))) if leaf else (add(X, shift(0., 0., panel, panel)), add(Y, shift(0., door, door, add(door, one)))); far = add(mm(col(4)), shift(0., door, door, add(door, two)) if leaf else shift(0., door, add(door, panel), add(door, panel, one)))
        Z = mul(sub(div(i, nz), .5), H) if level == 2 else sw(q.mx(q.lt(i, 1.5), q.gt(i, nz - 1.5)), mul(sub(div(i, nz), .5), H), sw(q.gt(i, nz * .5), add(mul(H, -.5), mul(i, .0003)), sub(mul(H, .5), mul(sub(nz, i), .0003))))
        near = q.mn(q.mn(r, sub(n - 1., r)), q.mn(i, sub(nz, i))); bend = mul(q.gt(col(5), .5), q.lt(col(5), 2.5), .45); rub = mul(q.cl(add(mul(q.lt(near, 1.5), .9), bend, mul(q.lt(col(5), .5), .5))), q.cl(add(.45, mul(q.noise((X, Y, Z), 60., 2., float(s)), .9))), wear); geo, K = q.keep(c.outputs[0], dict(x=X, y=Y, z=Z, v=far, r=rub)); geo = q.move(geo, q.xyz(K['x'], K['y'], K['z'])); return q.store(q.store(geo, 'UVMap', q.xyz(add(K['z'], q.rnd(s, 0., 3.)), add(K['v'], q.rnd(s + 1, 0., 3.)), 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(K['r']))
    F = add(mm(BARREL + DOOR + STEEL * 2 + .2), door); inner = add(mm(PANEL - APART), panel); reach = add(F, mm(LEAF_1), one); back = add(mm(BARREL + DOOR + STEEL), door); tip = add(mm(APART + STEEL / 2 + LEAF_2), two); SPOTS = ((8., .36), (8., -.36), (18., 0.))   # the front of the panel, the leaf inside the cabinet, and the back of the door's leaf
    def slots(own):   # room for the other leaf's knuckles
        out = []
        for k in range(5):
            if k % 2 == own: continue
            c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (1., 1., 1.); X, Y, Z = q.sep(q.here()); big = .0006 if k in (0, 4) else 0.; lo, hi = add(mul(H, k / 5 - .5), -.00012 - (.002 if k == 0 else 0.)), add(mul(H, (k + 1) / 5 - .5), .00012 + (.002 if k == 4 else 0.)); out.append(q.move(c.outputs[0], q.xyz(mul(X, .012), add(mm(.25), mul(Y, .0099)), add(mul(add(Z, .5), sub(hi, lo)), lo))))
        return out
    cabinet = q.paint(by_level(lambda i: folded(0, i, 110 + i) if i == 2 else cut(folded(0, i, 110 + i), slots(0) + [drill(lambda X, Y, Z, a=a, b=b: (add(inner, mul(Z, .008)), add(sub(reach, mm(a)), mul(X, .0022)), add(mul(H, b), mul(Y, .0022)))) for a, b in SPOTS])), 'Metal')
    leaf = q.paint(by_level(lambda i: folded(1, i, 120 + i) if i == 2 else cut(folded(1, i, 120 + i), slots(1) + [drill(lambda X, Y, Z, a=a, b=b: (add(sub(tip, mm(a)), mul(X, .0022)), add(back, mul(Z, -.008)), add(mul(H, b), mul(Y, .0022)))) for a, b in SPOTS])), 'Metal')
    tall = add(mul(H, .5), mm(.9)); pin = q.paint(lathe(q, [(0., tall), (.72, tall), (1., sub(tall, mm(.6))), (1., mul(sub(tall, mm(.6)), -1.)), (.72, mul(tall, -1.)), (0., mul(tall, -1.))], sw(mid, mm(BARREL), mm(BARREL - STEEL - .02)), fine(32., 16., 8.)), 'Metal')
    X, Y, Z = q.sep(q.here()); top = head(3.6, 1.7); tight = lambda a: (sub(mul(X, math.cos(a)), mul(Y, math.sin(a))), add(mul(X, math.sin(a)), mul(Y, math.cos(a))))
    def heads(at): return swap(q, mul(gi['Screws'], mid), None, q.paint(join(q, *[q.move(top, q.xyz(*at(*tight(.5 + k * 1.3), a, b))) for k, (a, b) in enumerate(SPOTS)]), 'Metal'))
    cabinet = join(q, cabinet, pin, heads(lambda u, v, a, b: (add(inner, mm(add(Z, STEEL / 2))), add(sub(reach, mm(a)), mm(u)), add(mul(H, b), mm(v)))))
    leaf = join(q, leaf, heads(lambda u, v, a, b: (add(sub(tip, mm(a)), mm(u)), add(back, mm(Z)), add(mul(H, b), mm(mul(v, -1.)))))); turn = mul(gi['Angle'], q.lt(half, .5)); co, si = q.m('COSINE', turn), q.m('SINE', turn); leaf = q.move(leaf, q.xyz(add(mul(X, co), mul(Y, si)), sub(mul(Y, co), mul(X, si)), Z))
    geo = join(q, swap(q, q.gt(half, 1.5), cabinet, None), swap(q, q.m('COMPARE', half, 1., .1), leaf, None)); geo = q.move(geo, q.xyz(mul(X, sub(1., mul(gi['Right'], 2.))), Y, Z)); n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(gi['Right'], n.inputs[0]); q.L(geo, n.inputs[1]); q.L(q.flip(geo), n.inputs[2]); q.finish(n.outputs[0], q.gt(mid, .5), .62); return g
