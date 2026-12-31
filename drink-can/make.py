"""Builds the Drink can node group: a thin aluminium can with a real lid, tab and mouth, and words wrapped round it."""
import math
from shapes import boole, common, group, join, new, points, ready, rubbed, spin, swap, tube, turned

NAME = 'Drink can'
MATERIALS = {'Print': ((.15, .01, .018), .7, .3), 'Lettering': ((.86, .85, .84), 0, .35), 'Metal': ((.9, .905, .91), 1, .2)}   # socket: (base colour, metallic, roughness), plain placeholders only
DEFAULT = {'Words': 'COLA', 'Small_words': '12 FL OZ (355 mL)'}
T = .00011   # how thick the wall is


def build():
    g, I, S = group(NAME); d = 'DISTANCE'
    S(None, 'Diameter', 'Float', .0662, .045, .09, d, 'Of the body'); S(None, 'Height', 'Float', .1222, .07, .20, d); S(None, 'Lid diameter', 'Float', .0540, .042, .07, d, 'Across the rolled rim')
    S(None, 'Open', 'Bool', False, tip='Folds the mouth down inside'); S(None, 'Tab lift', 'Float', 0., 0., 1.6, 'ANGLE'); S(None, 'Tab turn', 'Float', 0., -3.1416, 3.1416, 'ANGLE'); S(None, 'Dents', 'Float', 0., 0., 1., 'FACTOR', 'How far fingers have pushed the side in')
    S(None, 'Words', 'String', 'COLA', tip='On the front and the back. Long words shrink to fit'); S(None, 'Word size', 'Float', .030, .004, .08, d); S(None, 'Word height', 'Float', .063, .01, .18, d, 'The middle of the words, from the bottom'); S(None, 'Word turn', 'Float', 1.5708, -3.1416, 3.1416, 'ANGLE', '90 degrees reads upwards'); S(None, 'Small words', 'String', '12 FL OZ (355 mL)', tip='Low on the front')
    menu = common(I, S, MATERIALS, .2); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); R, H, L = mul(gi['Diameter'], .5), gi['Height'], mul(gi['Lid diameter'], .5); L = q.mn(L, sub(R, .0025)); N = sub(L, .0009); real = q.gt(1.5, q.lvl); sides = fine(192., 72., 20.); neck = q.mn(.0135, mul(sub(R, N), 2.2))
    # the body: down the neck and side, under the base and up into its dome
    top = sub(H, .0031)
    out = [(N, top), (N, sub(H, .0046))] + [(add(N, mul(sub(R, N), .5 - .5 * math.cos(math.pi * k / 10))), sub(sub(H, .0046), mul(neck, k / 10))) for k in range(1, 11)]; z0 = sub(sub(H, .0046), neck); out += [(R, add(.0110, mul(sub(z0, .0110), 1 - k / 28))) for k in range(1, 29)]
    low = [(.0003, .0088), (.0014, .0066), (.0034, .0043), (.0058, .0024), (.0076, .0011), (.0086, .0003), (.0095, 0.), (.0104, .0003), (.0111, .0013), (.0115, .0030), (.0120, .0052), (.0127, .0064)]; out += [(sub(R, a), b) for a, b in low]; r1 = sub(R, .0127); out += [(mul(r1, 1 - k / 8), .0064 + .0046 * (1 - (1 - k / 8) ** 2)) for k in range(1, 9)]
    n = len(out); inner = []
    for i, (r, z) in enumerate(out):
        if i == 0: inner.append((r, z)); continue
        k = i - 40; dr, dz = (-1., 0.) if i < 42 else ((-.7, .7) if k < 5 else (-.25, 1.) if k < 6 else (0., 1.) if k < 7 else (.4, .9) if k < 8 else (1., .1) if k < 11 else (.5, .8) if k < 12 else (0., 1.)); inner.append((add(r, dr * T) if i < n - 1 else 0., add(z, dz * T)))
    side = lambda w, i: (mul(w, R), q.pick(i, *[v[1] for v in out])); outer, K = turned(q, out, sides, side); outer = q.paint(q.paint(outer, 'Metal'), 'Print', q.on_face(q.gt(q.sep(q.here())[2], .0072)))
    lining, _ = turned(q, inner, sides, side); lining = q.flip(q.paint(lining, 'Metal')); w = q.N('GeometryNodeMergeByDistance'); w.inputs['Distance'].default_value = 1e-7; q.L(join(q, outer, lining), w.inputs[0]); body = w.outputs[0]
    # the lid: rolled rim, sloping wall, groove and flat panel
    P = sub(H, .0046); rim = [(.0002, .0030), (0., .0026), (0., .0006), (.0002, .0002), (.0005, 0.), (.0009, 0.), (.0012, .0002), (.0014, .0006), (.0020, .0024), (.0034, .0056), (.0037, .0062), (.0042, .0065), (.0047, .0062), (.0050, .0056), (.0052, .0050), (.0056, .0047), (.0061, .0046), (.0074, .0046), (.0078, .0049)]; first = (sub(L, .0008), sub(H, .0030)); t = .00022
    over = [first] + [(sub(L, a), sub(H, b)) for a, b in rim] + [(0., sub(H, .0049))]; under = [first, (sub(L, .0019), sub(H, .0030)), (sub(L, .0032), sub(H, .0056)), (sub(L, .0034), sub(H, .0063)), (sub(L, .0042), sub(H, .0067)), (sub(L, .0050), sub(H, .0063)), (sub(L, .0053), sub(H, .0055)), (sub(L, .0058), sub(H, .0049)), (sub(L, .0074), sub(H, .0048)), (sub(L, .0078), sub(H, .0051)), (0., sub(H, .0051))]
    flat = lambda w_, i: (mul(w_, L), mul(i, .002)); a, _ = turned(q, over, sides, flat); b, _ = turned(q, under, sides, flat); w = q.N('GeometryNodeMergeByDistance'); w.inputs['Distance'].default_value = 1e-7; q.L(join(q, q.flip(a), b), w.inputs[0]); lid = w.outputs[0]; face = sub(H, .0049); k = div(sub(L, .0078), .0192)   # the panel's own size, where 19.2 mm is usual
    mx_, my_, ax, ay = 0., mul(k, -.0104), mul(k, .0112), mul(k, .0076)
    def oval(sx, sy, z, z1, inset=0.):   # an oval plug
        m, _ = turned(q, [(0., z1), (1., z1), (1., z), (0., z)], fine(96., 40., 12.), lambda w_, i: (mul(w_, .01), mul(i, .001))); X, Y, Z = q.sep(q.here()); return q.move(m, q.xyz(add(mx_, mul(X, sx)), add(my_, mul(Y, sy)), Z))
    ring_n = fine(97., 41., 9.); ring = lambda sx, sy, z, r_: tube(q, points(q, ring_n, 0, 0, 0, lambda i: (add(mx_, mul(sx, q.m('SINE', mul(q.m('MODULO', i, sub(ring_n, 1.)), div(6.283185, sub(ring_n, 1.)))))), add(my_, mul(sy, q.m('COSINE', mul(q.m('MODULO', i, sub(ring_n, 1.)), div(6.283185, sub(ring_n, 1.)))))), z)), r_, fine(8., 6., 4.), caps=True)
    hole = boole(q, lid, [q.paint(oval(ax, ay, sub(face, .002), add(face, .002)), 'Metal')]); lid = swap(q, mul(real, gi['Open']), lid, hole); bead = ring(add(ax, .0010), add(ay, .0010), add(face, -.00005), .00028); score = ring(ax, ay, face, .00012)
    flap = oval(sub(ax, .0002), sub(ay, .0002), sub(face, .00022), face); flap = spin(q, flap, (1., 0., 0.), 1.25, (0., add(my_, ay), sub(face, .0004)), (0., 0., -.0004)); mouth = join(q, bead, swap(q, gi['Open'], score, flap))
    # the tab: a plate with a rolled edge and a finger hole, held by a rivet
    zt = add(face, .0013); lens = fine(65., 33., 13.); hw = lambda s: add(.0072, mul(.0010, s)); arc = lambda i: mul(q.m('MODULO', i, sub(lens, 1.)), div(6.283185, sub(lens, 1.))); pw = lambda v, e: mul(q.m('SIGN', v), q.pw(q.ab(v), e))
    def shape(i): c, s = q.m('COSINE', arc(i)), q.m('SINE', arc(i)); return mul(hw(s), pw(c, .72)), add(.0030, mul(.0122, pw(s, .80)))
    edge = tube(q, points(q, lens, 0, 0, 0, lambda i: (*shape(i), zt)), .00078, fine(12., 8., 4.)); cv = points(q, lens, 0, 0, 0, lambda i: (*shape(i), 0.)); cy = q.N('GeometryNodeSetSplineCyclic'); q.L(cv, cy.inputs[0]); next(v for v in cy.inputs if v.name == 'Cyclic').default_value = True
    pm, _ = turned(q, [(0., .00028), (1., .00028), (1., -.00028), (0., -.00028)], sub(lens, 1.), lambda w_, i: (mul(w_, .008), mul(i, .0005))); X, Y, Z = q.sep(q.here()); plate = q.move(pm, q.xyz(mul(hw(Y), pw(X, .72)), add(.0030, mul(.0122, pw(Y, .80))), add(zt, Z)))
    def plug(cx, cy_, sx, sy): m, _ = turned(q, [(0., .003), (1., .003), (1., -.003), (0., -.003)], fine(48., 24., 8.), lambda w_, i: (mul(w_, .01), mul(i, .001))); X, Y, Z = q.sep(q.here()); return q.move(m, q.xyz(add(cx, mul(X, sx)), add(cy_, mul(Y, sy)), add(zt, Z)))
    eye = lambda cx, cy_, sx, sy, r_: tube(q, points(q, lens, 0, 0, 0, lambda i: (add(cx, mul(sx, q.m('COSINE', arc(i)))), add(cy_, mul(sy, q.m('SINE', arc(i)))), zt)), r_, fine(10., 6., 4.)); cut = boole(q, plate, [q.paint(plug(0., .0089, .0051, .0037), 'Metal')]); plate = swap(q, real, plate, cut); tab = join(q, edge, plate, eye(0., .0089, .0053, .0039, .00062), eye(0., -.0001, .0043, .0040, .00030))
    tab = spin(q, tab, (1., 0., 0.), gi['Tab lift'], (0., -.0040, zt)); tab = spin(q, tab, (0., 0., 1.), gi['Tab turn']); rv, _ = turned(q, [(0., .0022), (.0010, .00215), (.0021, .0019), (.0027, .00150), (.0027, .00125), (.0022, .0011), (.0022, -.0001), (0., -.0001)], fine(48., 24., 8.), lambda w_, i: (mul(w_, .002), mul(i, .0005))); rivet = q.move(rv, q.vm('ADD', q.here(), q.xyz(0., 0., add(face, .0003)))); X, Y, Z = q.sep(q.here()); fit = lambda m: q.move(m, q.xyz(mul(X, k), mul(Y, k), Z)); lid = q.paint(join(q, lid, mouth, fit(join(q, tab, rivet))), 'Metal')
    # words, bent round the side a hair above it
    def words(sock, size, turn, z, steps, faces):
        s = q.N('GeometryNodeStringToCurves'); q.L(gi[sock], s.inputs['String']); s.inputs['Size'].default_value = 1.; s.inputs['Align X'].default_value = 'Center'; s.inputs['Align Y'].default_value = 'Middle'; r = q.N('GeometryNodeRealizeInstances'); q.L(s.outputs[0], r.inputs[0]); thin = q.N('GeometryNodeSetCurveRadius'); q.L(r.outputs[0], thin.inputs[0]); thin.inputs['Radius'].default_value = 0.; bb = q.N('GeometryNodeBoundBox'); q.L(thin.outputs[0], bb.inputs[0]); wide = q.mx(sub(q.sep(bb.outputs['Max'])[0], q.sep(bb.outputs['Min'])[0]), .01); up = q.ab(q.m('SINE', turn)); size = q.mn(size, div(sw(up, mul(R, 2.0), mul(H, .56)), wide)); f = q.N('GeometryNodeFillCurve'); f.inputs['Mode'].default_value = 'Triangles'; tr = q.N('GeometryNodeTransform'); q.L(r.outputs[0], tr.inputs[0]); q.L(q.xyz(size, size, 1.), tr.inputs['Scale']); q.L(tr.outputs[0], f.inputs['Curve']); sd = q.N('GeometryNodeSubdivideMesh'); q.L(f.outputs[0], sd.inputs[0]); q.L(steps, sd.inputs['Level']); X, Y, Z = q.sep(q.here()); c, s_ = q.m('COSINE', turn), q.m('SINE', turn); geo, C = q.keep(sd.outputs[0], dict(x=sub(mul(X, c), mul(Y, s_)), y=add(mul(X, s_), mul(Y, c)))); done = []
        for a0 in faces: an = add(div(C['x'], R), a0); r_ = add(R, .00004); done.append(q.store(q.move(geo, q.xyz(mul(r_, q.m('SINE', an)), mul(r_, q.m('COSINE', an), -1.), add(z, C['y']))), 'UVMap', q.xyz(C['x'], C['y'], 0.), 'FLOAT2', 'CORNER'))
        return join(q, *done)
    text = join(q, words('Words', gi['Word size'], gi['Word turn'], gi['Word height'], fine(4., 3., 2.), (0., math.pi)), swap(q, real, None, words('Small words', .0036, 0., .0205, fine(2., 1., 0.), (0.,)))); text = q.paint(text, 'Lettering'); body = join(q, body, text)
    # dents: a few places pushed in, with a crease above and below
    X, Y, Z = q.sep(q.here()); an = q.m('ARCTAN2', X, mul(Y, -1.)); push = 0.
    for i, (a0, z_) in enumerate(((.75, .56), (-1.15, .50), (.95, .34), (2.6, .60))): da = sub(an, add(a0, q.rnd(60 + i, -.35, .35))); u = mul(q.m('SINE', mul(da, .5)), 2., R); v = sub(Z, mul(H, add(z_, q.rnd(70 + i, -.08, .08)))); s = q.rnd(80 + i, .55, 1.2); r_ = q.m('SQRT', add(mul(u, u, 7000.), mul(v, v, 11000.))); push = add(push, mul(s, .0062, sub(q.gauss(mul(r_, .95)), mul(q.gauss(mul(sub(r_, 1.75), 3.)), .16))))
    push = mul(push, gi['Dents'], q.ease(Z, .012, .034), q.ease(sub(H, Z), .020, .045)); long = q.mx(q.m('SQRT', add(mul(X, X), mul(Y, Y))), 1e-6); scale = sub(1., div(push, long)); body = q.move(body, q.xyz(mul(X, scale), mul(Y, scale), Z)); body = q.store(body, 'dent', q.cl(mul(push, 200.)))
    q.finish(rubbed(q, join(q, body, lid), gi['Edge wear']), 1., .60); return g
