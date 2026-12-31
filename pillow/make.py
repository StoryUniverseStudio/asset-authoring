"""Builds the Pillow node group: a bed pillow or cushion in its case."""
from shapes import DETAIL, group, join, levels, new, Nodes

NAME = 'Pillow'
MATERIALS = {'Cover': ((.75, .75, .74), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def build():
    g, I, S = group('Pillow'); f = 'FACTOR'; d = 'DISTANCE'
    p = I.new_panel('Pillow'); S(p, 'Length', 'Float', .66, .1, 2., d, 'Along X'); S(p, 'Width', 'Float', .508, .1, 2., d); S(p, 'Fullness', 'Float', .15, .02, .5, d, 'At its thickest'); S(p, 'Hem', 'Float', .10, 0., .4, d, 'The open end of the pillowcase, past the pillow'); S(p, 'Flange', 'Float', 0., 0., .15, d, 'A flat border all round, as on a sham')
    p = I.new_panel('Condition'); S(p, 'Dent', 'Float', .35, 0., 1., f, 'Where a head has been'); S(p, 'Wrinkles', 'Float', .5, 0., 1.5); S(p, 'Droop', 'Float', .75, 0., 1., f, 'Lets the ends sink towards the bed'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Edge wear', 'Float', .2, 0., 1., f)
    p = I.new_panel('Materials'); S(p, 'Cover', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL); q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu)
    F, hem = gi['Flange'], gi['Hem']; hl, hw = mul(gi['Length'], .5), mul(gi['Width'], .5); lo, hi = add(hl, F), add(hl, q.mx(F, hem)); step = fine(.0045, .014, .055); cols, rows = q.mx(q.m('ROUND', div(add(lo, hi), step)), 8.), q.mx(q.m('ROUND', div(mul(add(hw, F), 2.), step)), 6.); H = gi['Fullness']; wr = mul(gi['Wrinkles'], mid)
    out = []
    for s in (1., -1.):
        n = q.N('GeometryNodeMeshGrid'); n.inputs[0].default_value = n.inputs[1].default_value = 1.; q.L(add(cols, 1.), n.inputs[2]); q.L(add(rows, 1.), n.inputs[3]); a, b, _ = q.sep(q.here()); x, y = sub(mul(add(a, .5), add(lo, hi)), lo), mul(b, 2., add(hw, F)); u, v = div(x, hl), div(y, hw); e = q.mn(q.mn(add(x, lo), sub(hi, x)), sub(add(hw, F), q.ab(y)))
        iu, iv = q.mx(sub(1., q.pw(q.ab(u), 2.4)), 0.), q.mx(sub(1., q.pw(q.ab(v), 2.4)), 0.); full = q.pw(mul(iu, iv), .46); inside = q.gt(mul(iu, iv), 0.); corner = mul(q.pw(q.ab(u), 3.), q.pw(q.ab(v), 3.))   # a stuffed bag: fat in the middle, pointed at the corners
        px, py = mul(x, sub(1., mul(.075, q.pw(q.cl(sub(1., mul(v, v))), 1.2), q.cl(q.ab(u)), .9))), mul(y, sub(1., mul(.095, q.pw(q.cl(sub(1., mul(u, u))), 1.2), q.cl(q.ab(v)), .9)))
        # wrinkles run in from the seams and out of the corners
        nx = q.ease(sub(sub(hl, q.ab(x)), sub(hw, q.ab(y))), -.05, .05); g1, g2 = q.noise((x, y, s * 3.), (9., 34., 1.), 2., 5.), q.noise((x, y, s * 3.), (34., 9., 1.), 2., 9.); by = q.m('EXPONENT', div(q.mn(q.ab(sub(hl, q.ab(x))), q.ab(sub(hw, q.ab(y)))), -.05)); seam = mul(sw(nx, g1, g2), by, .0075)
        fold = lambda fr, o: q.pw(q.mx(sub(1., mul(q.ab(q.noise((add(x, mul(q.noise((x, y, s), 5., 1., 31.), .04)), y, s * 2.), fr, 1., o)), 2.4)), 0.), 3.); loose = mul(add(mul(fold((5., 11., 1.), 13.), .0085), mul(fold((12., 6., 1.), 19.), .0060)), full); dent = mul(gi['Dent'], H, .42, q.gauss(div(sub(x, mul(hl, .1)), mul(hl, .42))), q.gauss(div(y, mul(hw, .50)))) if s > 0 else 0.
        flatz = mul(q.noise((x, y, 0.), 12., 2., 27.), .0035, wr); thin = mul(.0011, q.pw(sub(1., q.m('EXPONENT', div(e, -.0012))), .5)); rise = q.mx(add(mul(H, .74 if s > 0 else .26, full), mul(wr, add(seam, loose), inside, q.cl(mul(full, 3.)))), 0.); rise = q.mx(sub(rise, dent), mul(inside, full, H, .12)); z = add(mul(s, q.gt(e, 1e-5), add(thin, rise)), flatz, mul(q.noise((x, y, 0.), (20., 30., 1.), 1., 33.), .004, wr, q.ease(x, hl, hi)))
        drop = mul(gi['Droop'], H, .26, sub(1., full), -1.); fat = q.noise((x, y, s), 30., 2., 71.); stitch = q.m('EXPONENT', mul(-1., q.pw(div(q.ab(sub(x, add(hl, .004))), .003), 2.))); geo, K = q.keep(n.outputs[0], dict(u=x, v=y, wear=q.cl(mul(gi['Edge wear'], q.m('EXPONENT', div(e, -.010)), add(.8, mul(fat, .4)))), cavity=q.cl(mul(stitch, .5, q.gt(hem, .01))))); geo = q.move(geo, q.xyz(px, py, add(z, drop, mul(H, .26)))); geo = q.flip(geo) if s < 0 else geo
        geo = q.store(geo, 'UVMap', q.xyz(add(K['u'], q.rnd(81, 0., 3.), 0. if s > 0 else 3.), add(K['v'], q.rnd(82, 0., 3.)), 0.), 'FLOAT2', 'CORNER'); geo = q.store(q.store(geo, 'wear', K['wear']), 'cavity', K['cavity']); out.append(q.paint(geo, 'Cover'))
    m = q.N('GeometryNodeMergeByDistance'); m.inputs['Distance'].default_value = 1e-6; q.L(join(q, *out), m.inputs[0]); q.finish(m.outputs[0], 1., 1.1); return g
