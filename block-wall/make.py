"""Builds the Block wall node group: a wall of concrete blocks in running bond, with an opening."""
from shapes import boole, DETAIL, group, join, levels, new, Nodes, swap

NAME = 'Block wall'
MATERIALS = {'Block': ((.68, .66, .60), 0, .6), 'Mortar': ((.62, .60, .55), 0, .7)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def courses(q, across, up, pitch, tall, gap, shift, thick, edge, count, rough=0.):   # returns the pieces, lying in X and Y, with their backs at Z = 0
    nx, ny = add_(q, q.m('CEIL', q.div(across, pitch)), 2.), q.m('CEIL', q.sub(q.div(up, tall), .001)); line = q.N('GeometryNodeMeshLine'); line.inputs['Offset'].default_value = (0., 0., 0.); q.L(q.mul(nx, ny), line.inputs['Count']); i = q.index(); col, row = q.m('MODULO', i, nx), q.m('FLOOR', q.div(i, nx)); off = q.mul(q.m('MODULO', row, 2.), shift, pitch)
    x0 = q.sub(q.mul(q.sub(col, 1.), pitch), off); a, b = q.mx(x0, 0.), q.mn(q.add(x0, pitch), across); c, d = q.mul(row, tall), q.mn(q.mul(q.add(row, 1.), tall), up); keep = q.N('GeometryNodeDeleteGeometry', domain='POINT'); 
    r = q.N('FunctionNodeRandomValue', data_type='FLOAT'); q.L(i, r.inputs['ID']); q.L(q.gi['Seed'], r.inputs['Seed']); rnd = [s for s in r.outputs if s.type == 'VALUE'][0]; pts, K = q.keep(line.outputs[0], dict(bad=q.lt(q.mn(q.sub(b, a), q.sub(d, c)), q.add(gap, q.mul(edge, 3.), .002)), x=q.mul(q.add(a, b), .5), y=q.mul(q.add(c, d), .5), w=q.sub(q.mul(q.sub(b, a), .5), q.mul(gap, .5)), h=q.sub(q.mul(q.sub(d, c), .5), q.mul(gap, .5)), r=rnd, odd=q.m('MODULO', q.add(col, row), 2.))); q.L(pts, keep.inputs[0]); q.L(K['bad'], keep.inputs[1]); pts = keep.outputs[0]
    cube = q.N('GeometryNodeMeshCube'); cube.inputs['Size'].default_value = (2., 2., 2.); [q.L(count, cube.inputs['Vertices ' + v]) for v in 'XYZ']; box, F = q.hold(cube.outputs[0], u=q.here()); fc = q.N('GeometryNodeCaptureAttribute', domain='FACE'); fc.capture_items.new('VECTOR', 'n'); q.L(box, fc.inputs[0]); q.L(q.normal(), fc.inputs['n'])
    ins = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, ins.inputs['Points']); q.L(fc.outputs[0], ins.inputs['Instance']); rl = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], rl.inputs[0]); ux, uy, uz = q.sep(F['u']); sg = lambda v: q.m('SIGN', v); out = lambda v: q.gt(q.ab(v), .99); ox, oy, oz = out(ux), out(uy), out(uz); deep = lambda v: q.mul(edge, q.div(q.sub(1., q.ab(v)), .66667)); pinch = lambda p, r1, r2: q.mul(p, q.mul(edge, .293), q.mx(r1, r2))
    X = q.add(K['x'], q.mul(sg(ux), q.sub(K['w'], q.add(deep(ux), pinch(ox, oy, oz))))); Y = q.add(K['y'], q.mul(sg(uy), q.sub(K['h'], q.add(deep(uy), pinch(oy, ox, oz))))); half = q.mul(thick, .5); Z = q.add(half, q.mul(sg(uz), q.sub(half, q.add(deep(uz), pinch(oz, ox, oy)))))
    if not isinstance(rough, float): Z = q.add(Z, q.mul(q.sub(K['r'], .5), rough, q.gt(uz, 0.)))
    return q.move(rl.outputs[0], q.xyz(X, Y, Z)), K, q.sep(fc.outputs['n']), q.mx(q.mul(ox, oy), q.mx(q.mul(ox, oz), q.mul(oy, oz)))


def add_(q, a, b): return q.add(a, b)


def flatmap(q, geo, n, turn=None):   # a map in metres, taken straight on from whichever way each face looks
    X, Y, Z = q.sep(q.here()); u, v = q.sw(q.gt(q.ab(n[0]), .5), X, Y), q.sw(q.gt(q.ab(n[2]), .5), Z, Y)
    if turn is not None: u, v = q.sw(turn, u, v), q.sw(turn, v, u)
    return q.store(geo, 'UVMap', q.xyz(u, v, 0.), 'FLOAT2', 'CORNER')


def build():
    g, I, S = group('Block wall'); d = 'DISTANCE'
    p = I.new_panel('Wall'); S(p, 'Length', 'Float', 3.66, .2, 30., d, 'Along X'); S(p, 'Height', 'Float', 2.44, .2, 10., d); S(p, 'Thickness', 'Float', .0925, .03, .4, d)
    p = I.new_panel('Blocks'); S(p, 'Block length', 'Float', .4064, .05, 1., d, 'With its joint'); S(p, 'Block height', 'Float', .2032, .03, .6, d, 'With its joint'); S(p, 'Joint', 'Float', .0095, .001, .03, d, 'The width of the mortar'); S(p, 'Joint depth', 'Float', .0055, 0., .02, d, 'How far the mortar sits back'); S(p, 'Edge radius', 'Float', .003, .0002, .02, d); S(p, 'Unevenness', 'Float', .0015, 0., .01, d, 'Some blocks stand out more than others')
    p = I.new_panel('Opening'); S(p, 'Opening', 'Bool', False, tip='A hole for a window or door'); S(p, 'Opening start', 'Float', 1.2, 0., 30., d, 'From the left end of the wall'); S(p, 'Opening width', 'Float', 1.2, .05, 10., d); S(p, 'Opening bottom', 'Float', .9, -.1, 8., d, 'Less than 0 for a door'); S(p, 'Opening height', 'Float', 1.2, .05, 10., d)
    S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .15, 0., 1., 'FACTOR'); S(None, 'Block', 'Material'); S(None, 'Mortar', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); L_, H, T, jd = gi['Length'], gi['Height'], gi['Thickness'], gi['Joint depth']
    blocks, K, n, rim = courses(q, L_, H, gi['Block length'], gi['Block height'], gi['Joint'], .5, T, q.mn(gi['Edge radius'], mul(T, .2)), fine(4., 4., 2.), gi['Unevenness']); X, Y, Z = q.sep(q.here()); wear = q.cl(mul(rim, gi['Edge wear'], add(.6, q.noise((X, Y, Z), 9., 3.)))); blocks = q.store(blocks, 'wear', wear); blocks = flatmap(q, blocks, n); blocks = q.paint(blocks, 'Block')
    m = q.N('GeometryNodeMeshCube'); mb = q.sub(T, mul(jd, 2.)); q.L(q.xyz(sub(L_, .002), sub(H, .002), mb), m.inputs['Size']); X, Y, Z = q.sep(q.here()); bed = q.move(m.outputs[0], q.xyz(add(X, mul(L_, .5)), add(Y, mul(H, .5)), add(Z, mul(T, .5)))); fn = q.sep(q.normal()); bed = q.paint(q.store(flatmap(q, bed, fn), 'cavity', .85), 'Mortar')
    c = q.N('GeometryNodeMeshCube'); q.L(q.xyz(gi['Opening width'], gi['Opening height'], mul(T, 3.)), c.inputs['Size']); X, Y, Z = q.sep(q.here()); hole = q.move(c.outputs[0], q.xyz(add(X, gi['Opening start'], mul(gi['Opening width'], .5)), add(Y, gi['Opening bottom'], mul(gi['Opening height'], .5)), Z)); hole = flatmap(q, hole, q.sep(q.normal())); hole = q.paint(hole, 'Block')
    X, Y, Z = q.sep(q.here()); mx_, my_ = add(gi['Opening start'], mul(gi['Opening width'], .5)), add(gi['Opening bottom'], mul(gi['Opening height'], .5)); wide = q.move(hole, q.xyz(add(X, mul(q.m('SIGN', sub(X, mx_)), .0015)), add(Y, mul(q.m('SIGN', sub(Y, my_)), .0015)), Z)); geo = swap(q, gi['Opening'], join(q, blocks, bed), join(q, boole(q, blocks, [hole]), boole(q, bed, [wide]))); X, Y, Z = q.sep(q.here()); geo = q.move(geo, q.xyz(X, sub(T, Z), Y)); geo = q.flip(geo) if False else geo; q.finish(geo, 1., .5); return g
