"""Builds the Bed cover node group: a comforter, quilt, blanket or sheet that drapes over a bed."""
import bpy, math
from shapes import DETAIL, group, join, levels, new, Nodes, place

NAME = 'Bed cover'
MATERIALS = {'Front': ((.10, .16, .30), 0, .9), 'Back': ((.7, .7, .7), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def sheet(q, cols, rows, make, mats):   # a thin cushion: two grids, back to back, that meet along the edge. `make` gives the middle, the direction it faces, its thickness and its other values
    out = []
    for s, mat in ((1., mats[0]), (-1., mats[1])):
        n = q.N('GeometryNodeMeshGrid'); n.inputs[0].default_value = n.inputs[1].default_value = 1.; q.L(q.add(cols, 1.), n.inputs[2]); q.L(q.add(rows, 1.), n.inputs[3]); a, b, _ = q.sep(q.here()); mid, face, thick, vals = make(q.add(a, .5), q.add(b, .5), s)
        geo, K = q.keep(n.outputs[0], vals); geo = q.move(geo, q.vm('ADD', mid, q.vm('SCALE', face, scale=q.mul(thick, .5 * s)))); geo = q.flip(geo) if s < 0 else geo; geo = q.store(geo, 'UVMap', q.xyz(q.add(K['u'], 0. if s > 0 else 5.), K['v'], 0.), 'FLOAT2', 'CORNER')
        for name in ('wear', 'cavity'): geo = q.store(geo, name, K[name])
        out.append(q.paint(geo, mat))
    m = q.N('GeometryNodeMergeByDistance'); m.inputs['Distance'].default_value = 1e-6; q.L(join(q, *out), m.inputs[0]); return m.outputs[0]


def shared(name, floats):   # a group that is used several times, so the big one stays small
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Place', in_out='OUTPUT', socket_type='NodeSocketVector')
    for n in floats: g.interface.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat' if n != 'Seed' else 'NodeSocketInt')
    return g, Nodes(g)


def call(q, g, **k):
    n = q.N('GeometryNodeGroup'); n.node_tree = g; [q.put(v, n.inputs[a.replace('_', ' ')]) for a, v in k.items()]; return n.outputs[0]


DRAPE = ('U', 'V', 'Half width', 'Foot', 'Roundness', 'Lift', 'Folds', 'Rumpled', 'Seed')
def drape():   # where a point of a flat cloth ends up on a bed. U is across the bed and V is up from the foot
    g, q = shared('Bed cover drape', DRAPE); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; u, v, R, up = gi['U'], gi['V'], gi['Roundness'], gi['Lift']; hx = sub(gi['Half width'], R); side = q.m('SIGN', add(u, 1e-7))
    dx, dy = q.mx(sub(q.ab(u), hx), 0.), q.mx(sub(add(gi['Foot'], R), v), 0.); a = q.m('SQRT', add(mul(dx, dx), mul(dy, dy), 1e-10)); nx, ny = div(dx, a), div(dy, a); both = mul(nx, ny, 2.); r = add(R, up); turn = q.mn(div(a, r), math.pi / 2); down = q.mx(sub(a, mul(r, math.pi / 2)), 0.)
    # rumples on top: soft lumps, and a few long creases
    warp = add(v, mul(q.noise((u, v, 0.), 2.2, 1., 3.), .16)); crease = lambda f, o: q.pw(q.mx(sub(1., mul(q.ab(q.noise((u, warp, 0.), f, 0., o)), 1.9)), 0.), 2.); lump = mul(add(q.noise((u, v, 0.), 3.1, 2., 7.), .9), .011); wr = mul(gi['Rumpled'], add(lump, mul(crease((2.6, 5.5, 1.), 11.), .015), mul(crease((6.5, 2.8, 1.), 17.), .009)))
    # folds in the part that hangs: they start small at the edge of the bed and open out
    along = sw(q.gt(nx, ny), mul(u, 1.), v); along = add(along, mul(q.noise((v, u, 0.), 1.7, 1., 23.), .10)); w1, w2 = q.m('SINE', mul(along, 23.)), q.m('SINE', add(mul(along, 41.), 2.)); size = q.cl(add(.62, mul(q.noise((v, side, 0.), 2.6, 1., 29.), .7)), .1, 1.3); wave = add(mul(add(w1, 1.), .5), mul(add(w2, 1.), .16)); open_ = q.ease(down, -.02, .32)
    out = mul(gi['Folds'], add(mul(wave, size, open_, .085), mul(both, down, .42), mul(down, .07))); hem = mul(q.noise((v, side, 0.), 4., 1., 37.), .012, q.ease(down, .05, .3), gi['Folds'])
    far = add(mul(r, q.m('SINE', turn)), out, mul(wr, q.m('SINE', turn), .6)); x = sw(q.gt(q.ab(u), hx), u, mul(side, add(hx, mul(nx, far)))); y = sw(q.gt(dy, 0.), v, sub(add(gi['Foot'], R), mul(ny, far))); z = add(mul(r, q.m('COSINE', turn)), mul(R, -1.), mul(down, -1.), hem, mul(wr, q.m('COSINE', turn)))
    q.L(q.xyz(x, y, z), q.N('NodeGroupOutput').inputs[0]); return g


def build():
    g, I, S = group('Bed cover'); f = 'FACTOR'; d = 'DISTANCE'
    p = I.new_panel('Cover'); S(p, 'Width', 'Float', 1.727, .3, 3., d, 'Of the cloth, laid flat'); S(p, 'Length', 'Float', 2.286, .3, 3., d); S(p, 'Thickness', 'Float', .046, .001, .10, d, 'Where it is fullest'); quilt = S(p, 'Quilting', 'Menu', tip='How the stitches run'); S(p, 'Stitch spacing', 'Float', .30, .03, 1.5, d)
    p = I.new_panel('Bed'); S(p, 'Mattress width', 'Float', .914, .3, 3., d); S(p, 'Mattress length', 'Float', 2.032, .5, 4., d); S(p, 'Edge roundness', 'Float', .055, .01, .3, d, 'How tightly it bends over the edge')
    p = I.new_panel('How it lies'); S(p, 'Foot overhang', 'Float', -.02, -2., 1., d, 'Past the end of the mattress. Less than 0 stops short of it'); S(p, 'Turned back', 'Float', .22, 0., 2., d, 'The end that is folded down at the head'); S(p, 'Sideways', 'Float', .015, -.6, .6, d); S(p, 'Turned', 'Float', .008, -.5, .5, 'ANGLE', 'Not quite square on the bed'); S(p, 'Folds', 'Float', .9, 0., 1.5, None, 'Where it hangs'); S(p, 'Rumpled', 'Float', .45, 0., 2., None, 'Lumps and creases on top')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Edge wear', 'Float', .2, 0., 1., f)
    p = I.new_panel('Materials'); S(p, 'Front', 'Material'); S(p, 'Back', 'Material')
    menu = S(None, 'Detail', 'Menu', tip=DETAIL); dg = drape(); q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); kind = q.choose('Quilting', ('Boxes', 'Channels', 'Diamonds', 'None')); quilt.default_value = 'Boxes'
    W, L_, T = gi['Width'], gi['Length'], gi['Thickness']; step = fine(.0065, .022, .085); cols, rows = q.mx(q.m('ROUND', div(W, step)), 6.), q.mx(q.m('ROUND', div(L_, step)), 8.); half = mul(gi['Mattress length'], .5); bend = add(mul(T, .62), .003); back = q.mn(gi['Turned back'], sub(L_, .1)); long = sub(L_, back); co, si = q.m('COSINE', gi['Turned']), q.m('SINE', gi['Turned'])
    def place(u, v):   # from the flat cloth to the bed, with the head end folded over
        w = sub(v, long); on = mul(q.gt(w, 0.), q.gt(back, .005)); arc = div(w, bend); halfway = q.lt(arc, math.pi); vv = sw(on, v, sw(halfway, sub(long, sub(w, mul(bend, math.pi))), add(long, mul(bend, q.m('SINE', arc))))); lift = mul(on, sw(halfway, mul(bend, 2.), mul(bend, sub(1., q.m('COSINE', arc)))))
        lift = add(lift, mul(on, q.ease(sub(w, mul(bend, math.pi)), 0., .12), .004)); x, y = add(mul(u, co), mul(sub(vv, mul(L_, .5)), si, -1.), gi['Sideways']), add(mul(u, si), mul(sub(vv, mul(L_, .5)), co), mul(L_, .5)); return call(q, dg, U=x, V=sub(y, add(half, gi['Foot overhang'])), Half_width=add(mul(gi['Mattress width'], .5), mul(T, .52)), Foot=sub(mul(half, -1.), mul(T, .52)), Roundness=gi['Edge roundness'], Lift=lift, Folds=gi['Folds'], Rumpled=gi['Rumpled'], Seed=gi['Seed'])
    def make(a, b, s):
        u, v = mul(sub(a, .5), W), mul(b, L_); h = .004; P, Pu, Pv = place(u, v), place(add(u, h), v), place(u, add(v, h)); face = q.vm('NORMALIZE', q.vm('CROSS_PRODUCT', q.vm('SUBTRACT', Pu, P), q.vm('SUBTRACT', Pv, P)))
        # it is pinched along the stitches and thin at the hem, with little gathers beside both
        e = q.mn(sub(mul(W, .5), q.ab(u)), q.mn(v, sub(L_, v))); sp = gi['Stitch spacing']; near = lambda t: q.ab(q.m('SINE', mul(div(t, sp), math.pi))); n1, n2 = near(add(u, mul(sp, .5))), near(v); d1, d2 = near(mul(add(u, v), .7071)), near(mul(sub(u, v), .7071)); st = q.pick(kind, q.mn(n1, n2), n1, q.mn(d1, d2), 1.); puff = add(.10, mul(.90, q.pw(q.cl(st), .55)))
        gather = add(1., mul(q.noise((u, v, 0.), 38., 2., 41.), .24, sub(1., q.cl(mul(st, 1.4))), mid, q.gt(sub(2.5, kind), 0.))); hem = q.pw(sub(1., q.m('EXPONENT', div(e, q.mx(mul(T, -.45), -.012)))), .5); band = sub(1., mul(q.m('EXPONENT', mul(-1., div(sub(e, .022), .004), div(sub(e, .022), .004))), .45)); thick = mul(T, puff, gather, hem, band)
        line = q.cl(sub(1., mul(st, 9.))); return P, face, thick, dict(u=u, v=v, wear=q.cl(mul(gi['Edge wear'], add(q.m('EXPONENT', div(e, -.012)), mul(line, .3)), add(.8, mul(q.noise((u, v, 0.), 30., 2., 51.), .5)))), cavity=mul(line, .35, q.lt(kind, 2.5)))
    geo = q.move(sheet(q, cols, rows, make, ('Front', 'Back')), q.vm('ADD', q.here(), q.xyz(0., 0., mul(T, .52)))); X, Y, Z = q.sep(q.here()); geo = q.move(geo, q.xyz(Y, mul(X, -1.), Z)); q.finish(geo, 1., 1.1); return g
