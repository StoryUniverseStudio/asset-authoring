"""Builds the Saddle node group: the leather body of an English saddle."""
import math
from mathutils import Vector
from shapes import group, join, new, PlainNodes, swap

NAME = 'Saddle'
MATERIALS = {'Leather': ((.12, .055, .027), 0, .5), 'Lining': ((.55, .49, .39), 0, .95), 'Thread': ((.6, .52, .4), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only


# The saddle is made flat and then laid over a back. A place on it is (x, a, h): x towards the horse's head, a measured outwards along the horse's back from the spine, and h away from it.
P1, L1, START, DROP = 1.0472, .155, .175, .1248   # the slope of the back, how soon it is reached, where the flaps begin to follow the horse or the ground, and how high the spine is above the ground


def place(x, a, h, spread, length=.45):
    """The same sums as the node group, for putting straps and nails on the saddle. Gives the position and the direction away from the horse."""
    ease = lambda v, p, q: (lambda t: t * t * (3 - 2 * t))(min(max((v - p) / (q - p), 0), 1)); side, a = (-1 if a < 0 else 1), abs(a); l2, p2 = .34 + (.07 - .34) * spread, 1.36 * (1 - spread)
    over = max(a - START, 0); a += spread * min(over * h / max(l2 / P1 - h, .012), P1 * h)   # the inside of a bend is shorter
    r1 = L1 / P1; f = min(a, L1) / r1; y, z = r1 * math.sin(f), -r1 * (1 - math.cos(f)); s = min(max(a - L1, 0), START - L1); y += s * math.cos(P1); z -= s * math.sin(P1)
    s = min(max(a - START, 0), l2); k = (p2 - P1) / l2; g = P1 + k * s; y += (math.sin(g) - math.sin(P1)) / k; z += (math.cos(g) - math.cos(P1)) / k; s = max(a - START - l2, 0); y += s * math.cos(p2); z -= s * math.sin(p2); f = f if a < L1 else g
    X = x / (length / 2); fall = 1 - ease(a, .12, .26); rise = (.03 + .072 * ease(-X, .30, 1.05) + .046 * ease(X, .30, 1.05)) * (1 - .35 * (min(a, .165) / .165) ** 2); low = r1 * (1 - math.cos(min(a, L1) / r1)); w = ease(h, .0, .03)
    return Vector((x, side * (y + h * math.sin(f)), z + h * math.cos(f) + DROP + w * fall * (rise + low * .5 * (1 - ease(X, -.5, .25))))), Vector((0, side * math.sin(f), math.cos(f)))


def build():
    g, I, S = group('Saddle')
    parts = S(None, 'Part', 'Menu', tip='All of it, or one part, so that each can be its own object'); S(None, 'Spread', 'Float', 0., 0, 1, 'FACTOR', '0 is on a horse, 1 is on the ground with the flaps lying flat')
    p = I.new_panel('Size'); S(p, 'Seat length', 'Float', .45, .3, .6, 'DISTANCE', 'From the front of the pommel to the back of the cantle'); S(p, 'Seat width', 'Float', .33, .24, .42, 'DISTANCE', 'At the back, over the curve'); S(p, 'Flap length', 'Float', .43, .2, .7, 'DISTANCE'); S(p, 'Flap width', 'Float', .33, .2, .5, 'DISTANCE'); S(p, 'Leather thickness', 'Float', .0035, .001, .01, 'DISTANCE'); S(p, 'Padding', 'Float', .016, 0, .04, 'DISTANCE', 'In the seat')
    p = I.new_panel('Sewing'); S(p, 'Stitch', 'Float', .0055, .002, .03, 'DISTANCE', 'From one stitch to the next'); S(p, 'Piping', 'Float', .0055, .001, .02, 'DISTANCE', 'Thickness of the cord round the seat')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different saddle for each number'); S(p, 'Creases', 'Float', .5, 0, 1, 'FACTOR', 'Wrinkles, and flaps that no longer lie flat'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Leather', 'Material'); S(p, 'Lining', 'Material', tip='Covers the pads'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); close = q.lt(lvl, 1.5); which = q.choose('Part', ('Whole', 'Seat', 'Skirts', 'Flaps', 'Pads')); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v))
    half, T, D = mul(gi['Seat length'], .5), gi['Leather thickness'], gi['Spread']; cell = pick(lvl, .0020, .0085, .034); mess = gi['Creases']
    def rounded(s, t, n):   # turns a square into a smooth rounded shape, and gives how near the edge each point is
        big = mx(q.ab(s), q.ab(t)); far = q.pw(add(q.pw(q.ab(s), n), q.pw(q.ab(t), n), 1e-9), 1. / n); f = div(big, far); return mul(s, f), mul(t, f), big
    def warp(kind, X, Y):   # from the rounded shape to flat leather
        if kind == 'seat': w = mul(gi['Seat width'], .5, add(.53, mul(.47, sub(1., ease(X, -.55, .22))))); return mul(X, half), mul(Y, w)
        if kind == 'skirt': return add(mul(X, .088), .088, mul(Y, -.012)), add(mul(Y, .078), .142)
        if kind == 'pad': return add(mul(X, half, .88), -.012), add(mul(Y, .094), .124)
        lng = mul(gi['Flap length'], .5); return add(mul(X, gi['Flap width'], .5, add(.90, mul(ease(Y, -1., .5), .10))), .055, mul(ease(Y, -.8, .9), .035)), add(mul(Y, lng), lng, .062)
    SHAPE = dict(seat=(2.7, .45, .34), skirt=(2.6, .176, .156), pad=(4., .40, .19), flap=(5., .33, .43))
    def slab(kind, layers, bulge):   # a closed slab with rounded edges. Gives flat x and a, height 0 to 1, and nearness to the edge
        n, lx, ly = SHAPE[kind]; c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(add(1., mx(m('ROUND', div(lx, cell)), 6.)), c.inputs[1]); q.L(add(1., mx(m('ROUND', div(ly, cell)), 6.)), c.inputs[2]); q.L(layers, c.inputs[3])
        X, Y, rho = rounded(mul(pos[0], 2.), mul(pos[1], 2.), n); rim = q.gt(rho, .9999); out = add(1., mul(rim, bulge, sub(m('SQRT', mx(sub(1., mul(pos[2], pos[2], 3.99)), 0.)), 0.))); x, a = warp(kind, mul(X, out), mul(Y, out)); nr = q.sep(q.N('GeometryNodeInputNormal').outputs[0]); fc, F = q.keep(c.outputs[0], dict(ex=q.gt(q.ab(nr[0]), .9), ey=q.gt(q.ab(nr[1]), .9)), 'FACE'); geo, C = q.keep(fc, dict(x=x, a=a, t=add(pos[2], .5), rho=rho, X=X, Y=Y)); return geo, dict({n_: C[n_] for n_ in ('x', 'a', 't', 'rho', 'X', 'Y')}, box=(F['ex'], F['ey']))
    def dress(geo, mat, x, a, h, uo, box=None, **k):
        U, V = add(x, h), add(a, mul(h, .5))
        if box: U, V = q.sw(box[0], q.sw(box[1], x, x), a), q.sw(box[0], q.sw(box[1], a, h), h)   # the ends and sides of thick pieces are mapped on their own
        geo = q.store(geo, 'UVMap', q.xyz(add(U, uo), add(V, uo * 1.7), 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(pos[0], 0.), v))
        return q.paint(geo, mat)
    def stitches(kind, inset, h):   # along the edge, a little way in
        n, lx, ly = SHAPE[kind]; ci = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 400., 160., 8.), ci.inputs['Resolution']); ci.inputs['Radius'].default_value = 1.; e = q.pw(add(q.pw(q.ab(pos[0]), n), q.pw(q.ab(pos[1]), n)), -1. / n); x, a = warp(kind, mul(pos[0], e, 1. - inset * 2 / lx), mul(pos[1], e, 1. - inset * 2 / ly)); path = q.move(ci.outputs[0], q.xyz(x, a, h))
        cp = q.N('GeometryNodeCurveToPoints', mode='LENGTH'); q.L(path, cp.inputs[0]); q.L(gi['Stitch'], cp.inputs['Length']); al = q.N('FunctionNodeAlignRotationToVector', axis='X'); q.L(cp.outputs['Tangent'], al.inputs['Vector']); c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 6., 2., 2.), c.inputs[1]); q.L(pick(lvl, 5., 2., 2.), c.inputs[2]); q.L(pick(lvl, 4., 2., 2.), c.inputs[3]); rx = sub(1., mul(pos[0], pos[0], 3.)); shape = q.move(c.outputs[0], q.xyz(pos[0], mul(pos[1], add(.4, mul(rx, .6))), mul(pos[2], add(.6, mul(rx, .4)), m('SQRT', mx(sub(1., mul(pos[1], pos[1], 2.4)), .1)))))
        i = q.N('GeometryNodeInstanceOnPoints'); q.L(cp.outputs[0], i.inputs['Points']); q.L(shape, i.inputs['Instance']); q.L(al.outputs[0], i.inputs['Rotation']); q.L(q.xyz(mul(gi['Stitch'], .72), .0012, add(T, .0014)), i.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(i.outputs[0], r.inputs[0]); return swap(q, close, None, dress(r.outputs[0], 'Thread', pos[0], pos[1], pos[2], 0.))
    def sheet(kind, base, inset, uo):   # one thickness of leather. base is the height of its underside
        geo, C = slab(kind, pick(lvl, 5., 3., 2.), div(T, SHAPE[kind][2])); n, lx, ly = SHAPE[kind]; edge = mul(sub(1., C['rho']), min(lx, ly) / 2); groove = mul(q.gauss(div(sub(edge, inset * .5), .0011)), close); face = sub(mul(C['t'], 2.), 1.); h = add(base, mul(C['t'], T), mul(groove, face, -.0005)); rim = sub(1., ease(edge, .0005, .005)); flat = (C['x'], C['a'], uo)
        geo = q.move(geo, q.xyz(C['x'], C['a'], h)); return geo, C, edge, groove, rim, flat, h
    # flaps, skirts and pads for one side
    past = lambda a: ease(a, .18, add(.38, mul(D, -.10))); under = lambda a: add(.0445, mul(past(a), -.0410))   # past the pads, the flaps lie closer to the horse or the ground
    made = {}
    for kind, base, inset, uo in (('flap', under(pos[1]), .011, 3.), ('skirt', None, .009, 7.)):
        geo, C, edge, groove, rim, flat, h = sheet(kind, 0., inset, uo); rub = cl(add(mul(rim, .7), mul(q.gauss(div(sub(C['x'], .075), .05)), ease(C['a'], .16, .3), .55) if kind == 'flap' else mul(ease(noise(flat, 9., 2., 5.), .1, .9), .4)))
        geo = dress(geo, 'Leather', C['x'], C['a'], h, uo, cavity=mul(groove, .7), edge=rim, wear=mul(gi['Edge wear'], rub), grime=mul(gi['Dirt'], cl(add(mul(ease(noise(flat, 6., 5., 17.), -.4, .7), .5), mul(ease(C['a'], .3, .5), .5)))), tone=q.rnd(31 if kind == 'flap' else 32))
        made[kind] = join(q, geo, stitches(kind, inset, mul(T, .5)))
    lift_f = q.move(made['flap'], q.xyz(pos[0], pos[1], add(pos[2], under(pos[1])))); lift_s = q.move(made['skirt'], q.xyz(pos[0], pos[1], add(pos[2], .0600, mul(ease(pos[1], .15, .24), -.0030), mul(past(pos[1]), -.0385))))
    geo, C = slab('pad', pick(lvl, 14., 5., 3.), .05); full = q.pw(sub(1., q.pw(C['rho'], 5.)), .5); fat = mul(.0385, add(.62, mul(full, .38)), sub(1., mul(ease(C['a'], .16, .222), .55))); flat = (C['x'], C['a'], 0.); lumps = mul(noise(flat, 22., 2., 41.), .0016, mess, full); mid = mul(fat, sub(1., full), .4); h = add(mid, mul(C['t'], sub(fat, mul(mid, 2.))), mul(lumps, sub(mul(C['t'], 2.), 1.)), mul(C['t'], .0004)); geo = q.move(geo, q.xyz(C['x'], C['a'], h))
    pads = dress(geo, 'Lining', C['x'], C['a'], h, 11., box=C['box'], grime=mul(gi['Dirt'], cl(add(.25, mul(ease(noise(flat, 7., 5., 19.), -.4, .7), .6)))))
    # seat: padded, with a cord sewn round the edge
    geo, C = slab('seat', pick(lvl, 7., 4., 3.), .012); up = q.pw(sub(1., q.pw(C['rho'], 3.)), .75); flat = (C['x'], C['a'], 2.); w0 = mul(noise(flat, (16., 38., 1.), 3., 51.), .0011, mess, up); w1 = mul(sub(q.pw(sub(1., q.ab(noise(flat, (26., 60., 1.), 2., 53.))), 7.), .3), -.0010, mess, up, close); h = add(.0630, mul(C['t'], add(.0062, mul(up, gi['Padding']), w0, w1))); edge = mul(sub(1., C['rho']), .12); sit = mul(q.gauss(div(add(C['X'], .15), .5)), q.gauss(div(C['Y'], .75)))
    geo = q.move(geo, q.xyz(C['x'], C['a'], h)); seat = dress(geo, 'Leather', C['x'], C['a'], h, 15., cavity=mul(sub(1., ease(edge, 0., .004)), .5), wear=mul(gi['Edge wear'], cl(add(mul(sit, .75), mul(ease(C['X'], .75, 1.), .5), mul(ease(C['X'], -.7, -1.), .5)))), grime=mul(gi['Dirt'], cl(add(mul(ease(noise(flat, 6., 5., 21.), -.4, .7), .4), mul(sub(1., ease(edge, 0., .03)), .5)))), tone=q.rnd(33))
    geo, C = slab('seat', pick(lvl, 14., 5., 3.), .03); h = add(.0300, mul(C['t'], .0350)); tuck = add(.93, mul(C['t'], .055)); geo = q.move(geo, q.xyz(mul(C['x'], tuck), mul(C['a'], tuck), h)); under_ = dress(geo, 'Leather', C['x'], C['a'], h, 27., box=C['box'], edge=.25, grime=mul(gi['Dirt'], .5), tone=q.rnd(34))
    cy = q.N('GeometryNodeMeshGrid'); cy.inputs[0].default_value = 1.; cy.inputs[1].default_value = 1.; q.L(pick(lvl, 760., 150., 36.), cy.inputs[2]); q.L(pick(lvl, 13., 7., 4.), cy.inputs[3]); u, b = mul(add(pos[0], .5), 6.2831853), mul(add(pos[1], .5), 6.2831853); n = SHAPE['seat'][0]; c, s = cos(u), sin(u); e = q.pw(add(q.pw(q.ab(c), n), q.pw(q.ab(s), n)), -1. / n); r = mul(gi['Piping'], .5); grow = add(1., mul(cos(b), div(r, .16))); x, a = warp('seat', mul(c, e, grow), mul(s, e, grow)); geo, C = q.keep(cy.outputs[0], dict(u=mul(u, .2), b=mul(b, r))); geo = q.move(geo, q.xyz(x, a, add(.0650, mul(sin(b), r)))); mg = q.N('GeometryNodeMergeByDistance'); q.L(geo, mg.inputs[0]); mg.inputs['Distance'].default_value = 2e-5
    cord = q.store(dress(mg.outputs[0], 'Leather', pos[0], pos[1], pos[2], 21., wear=mul(gi['Edge wear'], .5), edge=.35), 'UVMap', q.xyz(C['u'], C['b'], 0.), 'FLOAT2', 'CORNER')
    # lay everything over the back
    def lay(geo, side=None):
        x, a, h = pos; s1 = m('SIGN', add(a, 1e-9)) if side is None else side; a = q.ab(a); l2, p2 = add(.34, mul(D, .07 - .34)), mul(1.36, sub(1., D)); a = add(a, mul(D, mn(div(mul(mx(sub(a, START), 0.), h), mx(sub(l2 / P1 if isinstance(l2, float) else div(l2, P1), h), .012)), mul(h, P1)))); r1 = L1 / P1; f1 = div(mn(a, L1), r1); st = cl(sub(a, L1), 0., START - L1); s = cl(sub(a, START), 0., l2); k = div(sub(p2, P1), l2); g_ = add(P1, mul(k, s)); s3 = mx(sub(a, add(START, l2)), 0.)
        y = add(mul(r1, sin(f1)), mul(st, math.cos(P1)), div(sub(sin(g_), math.sin(P1)), k), mul(s3, cos(p2))); z = add(mul(-r1, sub(1., cos(f1))), mul(st, -math.sin(P1)), div(sub(cos(g_), math.cos(P1)), k), mul(s3, sin(p2), -1.)); f = q.sw(q.lt(a, L1), g_, f1); X = div(x, half); fall = sub(1., ease(a, .12, .26)); aw = div(mn(a, .165), .165)
        rise = mul(add(.03, mul(ease(mul(X, -1.), .30, 1.05), .072), mul(ease(X, .30, 1.05), .046)), sub(1., mul(aw, aw, .35))); low = mul(r1, sub(1., cos(f1)), .5, sub(1., ease(X, -.5, .25))); loose = mul(mess, ease(a, .16, .40)); p = (x, mul(a, s1), 0.); wave = mul(loose, add(mul(add(1., noise(p, 5.5, 2., 91.)), .0065), mul(add(1., noise(p, 14., 2., 93.)), .0013))); h = add(h, wave)
        return q.move(geo, q.xyz(x, mul(s1, add(y, mul(h, sin(f)))), add(z, mul(h, cos(f)), DROP, mul(ease(sub(h, wave), 0., .03), fall, add(rise, low)))))
    def pair(geo):
        fl = q.N('GeometryNodeFlipFaces'); q.L(lay(geo, -1.), fl.inputs[0]); return join(q, lay(geo, 1.), fl.outputs[0])
    pieces = [(1., lay(join(q, seat, cord, under_))), (2., pair(lift_s)), (3., pair(lift_f)), (4., pair(pads))]; geo = join(q, *[swap(q, q.gt(add(q.lt(which, .5), mul(q.gt(which, i - .5), q.lt(which, i + .5))), .5), None, v) for i, v in pieces])
    q.finish(geo, q.gt(T, 0.), 1.1); menu.default_value = 'Hero'; parts.default_value = 'Whole'; return g
