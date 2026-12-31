"""Builds the Wire shelf node group: a wire shelf, or the coil on the back of a fridge."""
import math
from shapes import DETAIL, group, join, lathe, levels, new, Nodes, place, points, rubbed, swap, tube

NAME = 'Wire shelf'
MATERIALS = {'Metal': ((.70, .70, .70), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def slab(q, L, W, T, r, steps, ends=0., least=(1., 1., 1.)):
    """A box with rounded edges. Its points are worked out flat, so the caller can bend it. `ends` leaves that much of the X ends sharp, as 0 or 1."""
    add, mul, sub, div = q.add, q.mul, q.sub, q.div; lvl = q.lvl; ke = q.pick(lvl, 3., 1., 0.); ke1 = q.mx(ke, 1.); half = [mul(v, .5) for v in (L, W, T)]; r = mul(q.mn(r, mul(q.mn(q.mn(L, W), T), .45)), q.mn(ke, 1.)); n = [q.mx(q.m('ROUND', div(v, s)), k) for v, s, k in zip((L, W, T), steps, least)]
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); [q.L(add(a, mul(ke, 2.), 1.), c.inputs[f'Vertices {b}']) for a, b in zip(n, 'XYZ')]; f = q.N('GeometryNodeCaptureAttribute', domain='FACE'); f.capture_items.new('VECTOR', 'side'); q.L(c.outputs[0], f.inputs[0]); q.L(q.normal(), f.inputs['side']); at = []
    for u, k, h_ in zip(q.sep(q.here()), n, half): i = q.m('ROUND', mul(add(u, 1.), .5, add(k, mul(ke, 2.)))); at.append(add(mul(h_, -1.), mul(div(q.mn(i, ke), ke1), r), mul(div(q.cl(sub(i, ke), 0., k), k), sub(mul(h_, 2.), mul(q.mn(ke, 1.), r, 2.))), mul(div(q.mx(sub(sub(i, ke), k), 0.), ke1), r)))
    geo, C = q.keep(f.outputs[0], dict(x=at[0], y=at[1], z=at[2])); inner = [q.cl(C[a], sub(r, h_), sub(h_, r)) for a, h_ in zip('xyz', half)]; d = [sub(C[a], b) for a, b in zip('xyz', inner)]; d[0] = mul(d[0], sub(1., ends)) if ends else d[0]; long = q.mx(q.m('SQRT', add(mul(d[0], d[0]), mul(d[1], d[1]), mul(d[2], d[2]))), 1e-9); d = [mul(v, q.gt(r, 1e-9)) for v in d]
    pos = [add(b, mul(div(e, long), r)) for b, e in zip(inner, d)]; pos[0] = C['x'] if ends else pos[0]; gaps = [sub(h_, q.ab(C[a])) for a, h_ in zip('xyz', half)]; lo, hi = q.mn(q.mn(*gaps[:2]), gaps[2]), q.mx(q.mx(*gaps[:2]), gaps[2]); edge = sub(sub(add(*gaps), lo), hi) if not ends else q.mx(gaps[1], gaps[2])   # how far each point is from the nearest edge
    return geo, dict(x=C['x'], y=C['y'], z=C['z'], pos=pos, edge=edge, side=q.sep(f.outputs['side']))


def build():
    g, I, S = group('Wire shelf'); shape = S(None, 'Shape', 'Menu', tip='A shelf, or the coil of pipe and wires on the back of a fridge'); S(None, 'Width', 'Float', .385, .05, 2., 'DISTANCE'); S(None, 'Depth', 'Float', .28, .05, 2., 'DISTANCE', 'Front to back, or top to bottom for a coil'); S(None, 'Wire width', 'Float', .003, .001, .01, 'DISTANCE'); S(None, 'Frame width', 'Float', .005, .002, .02, 'DISTANCE', 'The wire round the edge, or the pipe of a coil'); S(None, 'Spacing', 'Float', .020, .005, .2, 'DISTANCE', 'About how far apart the wires are'); S(None, 'Cross bars', 'Int', 2, 0, 20, None, 'Under a shelf'); S(None, 'Pipe spacing', 'Float', .050, .02, .3, 'DISTANCE', 'Between the runs of pipe in a coil'); S(None, 'Corner radius', 'Float', .015, .001, .1, 'DISTANCE'); S(None, 'Front lip', 'Float', 0., 0., .1, 'DISTANCE', 'Turns the front of the shelf down, or up at the back of a coil')
    S(None, 'Seed', 'Int', 1, 0, 100000); S(None, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR'); S(None, 'Metal', 'Material'); menu = S(None, 'Detail', 'Menu', tip=DETAIL)
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; fine, mid = levels(q, menu); kind = q.choose('Shape', ('Shelf', 'Coil')); shape.default_value = 'Shelf'; W, D, w, f, pitch = gi['Width'], gi['Depth'], gi['Wire width'], gi['Frame width'], gi['Pipe spacing']; hw, hd = mul(W, .5), mul(D, .5); wr, fr = mul(w, .5), mul(f, .5); sides = fine(12., 7., 4.)
    def bars(count, make, r):
        c = q.N('GeometryNodeMeshLine'); c.inputs['Offset'].default_value = (1., 0., 0.); q.L(count, c.inputs['Count']); i = q.index(); t = sub(mul(div(i, q.mx(sub(count, 1.), 1.)), 2.), 1.); at, turn, long = make(t); one = lathe(q, [(0., .5), (.7, .5), (1., .498), (1., -.498), (.7, -.5), (0., -.5)], 1., sides); X, Y, Z = q.sep(q.here()); one = q.move(one, q.xyz(mul(X, r), mul(Y, r), mul(Z, long))); return place(q, q.move(c.outputs[0], q.xyz(*at)), one, q.xyz(*turn))
    many = q.m('ROUND', add(div(W, gi['Spacing']), 0.)); half = math.pi / 2; gap = div(W, many)
    # a shelf: a frame with rounded corners, wires from front to back on top of it, and bars under them
    r = q.N('GeometryNodeCurvePrimitiveQuadrilateral'); q.L(sub(W, f), r.inputs['Width']); q.L(sub(D, f), r.inputs['Height']); fl = q.N('GeometryNodeFilletCurve'); fl.inputs['Mode'].default_value = 'Poly'; q.L(r.outputs[0], fl.inputs[0]); q.L(fine(10., 5., 2.), fl.inputs['Count']); q.L(gi['Corner radius'], fl.inputs['Radius']); fl.inputs['Limit Radius'].default_value = True; frame = tube(q, fl.outputs[0], fr, sides)
    top = mul(add(fr, wr), .92); inner = sub(many, 1.); wires = bars(inner, lambda t: ((mul(t, sub(hw, gap)), 0., top), (half, 0., 0.), sub(D, mul(f, .6))), wr); bar = bars(gi['Cross bars'], lambda t: ((0., mul(t, hd, .5), 0.), (0., half, 0.), sub(W, mul(f, .6))), fr); lip = gi['Front lip']; drop = bars(inner, lambda t: ((mul(t, sub(hw, gap)), sub(fr, hd), mul(lip, -.5)), (0., 0., 0.), q.mx(lip, .0001)), wr); low = bars(1., lambda t: ((0., sub(fr, hd), mul(lip, -1.)), (0., half, 0.), sub(W, mul(gi['Corner radius'], 2.))), fr)
    shelf = join(q, frame, wires, swap(q, q.gt(gi['Cross bars'], .5), None, bar), swap(q, q.gt(lip, .001), None, join(q, drop, low)))
    # a coil: one long pipe that runs from side to side, with upright wires on both faces
    runs = q.mx(q.m('ROUND', div(sub(D, f), pitch)), 1.); step = div(sub(D, f), runs); k = fine(12., 6., 2.); each = add(k, 1.)
    def snake(i):
        j = sub(i, 1.); n = q.m('FLOOR', div(j, each)); a = mul(div(sub(j, mul(n, each)), k), math.pi); n = q.cl(n, 0., sub(runs, 1.)); side = sub(1., mul(q.m('MODULO', n, 2.), 2.)); br = mul(step, .5); x = mul(side, add(sub(sub(hw, fr), br), mul(br, q.m('SINE', a)))); z = add(sub(hd, fr), mul(step, add(n, .5), -1.), mul(br, q.m('COSINE', a))); first, last = q.lt(i, .5), q.gt(j, sub(mul(runs, each), .5)); end = sub(1., mul(q.m('MODULO', runs, 2.), 2.)); return add(mul(sub(1., q.mx(first, last)), x), mul(first, sub(fr, hw)), mul(last, mul(end, sub(fr, hw)), -1.)), 0., sw(first, sw(last, z, sub(fr, hd)), sub(hd, fr))
    pipe = tube(q, points(q, add(mul(runs, each), 2.), 0, 0, 0, snake), fr, fine(16., 8., 4.)); off = mul(add(fr, wr), .92); up = bars(inner, lambda t: ((mul(t, sub(sub(hw, step), 0.)), mul(off, sub(mul(q.m('MODULO', q.index(), 2.), 2.), 1.)), 0.), (0., 0., 0.), sub(D, mul(f, .2))), wr); coil = join(q, pipe, up)
    geo = rubbed(q, swap(q, q.gt(kind, .5), shelf, coil), gi['Edge wear']); q.finish(q.paint(geo, 'Metal'), 1., .9); return g
