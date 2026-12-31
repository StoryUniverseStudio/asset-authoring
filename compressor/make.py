"""Builds the Compressor node group: the sealed black pump behind a fridge."""
import math
from shapes import DETAIL, group, join, lathe, levels, new, Nodes, rubbed, smooth, swap, tube

NAME = 'Compressor'
MATERIALS = {'Case': ((.012, .012, .013), 0, .35), 'Rubber': ((.02, .02, .02), 0, .8), 'Plastic': ((.03, .03, .03), 0, .5), 'Pipe': ((.60, .33, .20), 1, .35)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def build():
    g, I, S = group('Compressor'); S(None, 'Width', 'Float', .165, .08, .4, 'DISTANCE'); S(None, 'Depth', 'Float', .130, .08, .4, 'DISTANCE'); S(None, 'Height', 'Float', .150, .08, .5, 'DISTANCE', 'With its feet'); S(None, 'Pipes', 'Float', .05, 0., .3, 'DISTANCE', 'How far the pipes stick out'); S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Dust', 'Float', .5, 0., 1., 'FACTOR', 'On top, for materials that show dirt'); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); [S(None, n, 'Material') for n in ('Case', 'Rubber', 'Plastic', 'Pipe')]; menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); W, D, H = gi['Width'], gi['Depth'], gi['Height']; foot = .014; base = foot - .004; tall = sub(H, base); hw, hd = mul(W, .5), mul(D, .5)
    dome = lambda r0, z0, z1, n: [(r0 * math.cos(math.pi / 2 * i / n) ** .62, z0 + (z1 - z0) * math.sin(math.pi / 2 * i / n)) for i in range(n, -1, -1)]
    def pot(n): up = dome(.965, .60, 1., n); down = [(r / .965, .56 - (z - .60) * .56 / .40) for r, z in dome(.965, .60, 1., n)][::-1]; return up + [(.965, .575), (.985, .570), (1.012, .567), (1.018, .560), (1.0, .553)] + down   # two pressed steel cups. The top one sits inside the bottom one, with a weld between them
    def shell(n, cols): s = pot(n); s = [(0., s[0][1])] + s[1:-1] + [(0., s[-1][1])]; geo = lathe(q, s, 1., cols); X, Y, Z = q.sep(q.here()); a = q.m('ARCTAN2', Y, X); c, s_ = q.ab(q.m('COSINE', a)), q.ab(q.m('SINE', a)); sq = q.pw(add(q.pw(c, 2.6), q.pw(s_, 2.6)), -1 / 2.6); return q.move(geo, q.xyz(mul(X, hw, sq), mul(Y, hd, sq), add(base, mul(Z, tall))))   # slightly squarer than an oval
    body = swap(q, mid, shell(4, 14.), shell(14, fine(96., 36., 14.))); X, Y, Z = q.sep(q.here()); body = q.store(body, 'UVMap', q.xyz(add(X, mul(Y, .7)), add(Z, mul(Y, .7)), 0.), 'FLOAT2', 'CORNER')
    def block(size, at, r):
        geo, C = slab(q, *size, r, (1., 1., 1.)); geo, K = q.keep(geo, dict(u=C['x'], v=add(C['y'], C['z']))); geo = q.move(geo, q.xyz(*(add(a, p) for a, p in zip(at, C['pos'])))); return q.store(geo, 'UVMap', q.xyz(K['u'], K['v'], 0.), 'FLOAT2', 'CORNER')
    fx, fy = mul(W, .56), mul(D, .30); feet = [block((mul(W, 1.26), .036, .003), (0., mul(fy, s), foot + .0015), .001) for s in (-1., 1.)]
    grommet = lathe(q, [(0., .0205), (.42, .0205), (.62, .0200), (.62, .0172), (1., .0168), (1., .0150), (.60, .0140), (.60, .0125), (1., .0110), (1.05, .0040), (.95, 0.), (0., 0.)], .011, fine(32., 14., 6.)); bolt = lathe(q, [(0., .0252), (.80, .0252), (1., .0244), (1., .0204), (0., .0204)], .0052, fine(6., 6., 6.)); X, Y, Z = q.sep(q.here()); four = lambda piece: join(q, *[q.move(piece, q.xyz(add(X, mul(fx, a)), add(Y, mul(fy, b)), Z)) for a in (-1., 1.) for b in (-1., 1.)])
    box = join(q, block((.022, .052, .060), (add(hw, .008), mul(D, -.10), add(base, mul(tall, .42))), .004), block((.004, .056, .064), (add(hw, .001), mul(D, -.10), add(base, mul(tall, .42))), .0012))   # the starter, under a plastic cover
    def pipe(pts, r): return tube(q, smooth(q, pts, fine(24., 10., 5.)), r, fine(16., 8., 4.))
    out = gi['Pipes']; lo = add(base, mul(tall, .34)); hi = add(base, mul(tall, .46)); pipes = join(q, *[pipe([(add(mul(hw, -.80), 0.), y, z), (sub(mul(hw, -1.), mul(out, .35)), y, z), (sub(mul(hw, -1.), mul(out, .7)), y, add(z, mul(out, .12))), (sub(mul(hw, -1.), mul(out, .85)), y, add(z, mul(out, .5))), (sub(mul(hw, -1.), mul(out, .85)), y, add(z, out))], r) for y, z, r in ((mul(D, -.24), hi, .0040), (mul(D, .02), lo, .0032), (mul(D, .24), lo, .0032))])
    geo = join(q, q.paint(join(q, body, *feet), 'Case'), q.paint(four(grommet), 'Rubber'), swap(q, mid, None, q.paint(four(bolt), 'Pipe')), q.paint(box, 'Plastic'), swap(q, q.gt(out, .002), None, q.paint(pipes, 'Pipe')))
    X, Y, Z = q.sep(q.here()); N = q.sep(q.normal()); geo = q.store(geo, 'grime', q.cl(mul(q.ease(N[2], .15, .9), gi['Dust'], add(.75, q.noise((X, Y, Z), 40., 3.))))); q.finish(rubbed(q, geo, gi['Edge wear']), 1., .62); return g
