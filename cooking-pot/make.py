"""Builds the Cooking pot node group: a cast iron pot with three feet, ears and a wire handle, or its lid."""
import math
from shapes import group, join, new, PlainNodes

NAME = 'Cooking pot'
MATERIALS = {'Metal': ((.05, .05, .052), 1, .6), 'Handle metal': ((.10, .10, .105), 1, .55)}   # socket: (base colour, metallic, roughness), plain placeholders only


TAU = 6.283185307


def lathe(q, secs, cols):
    """A profile spun round Z. secs is a list of (rows, radius, height), where radius and height are functions of p, from 0 to 1 along that piece."""
    m, add, sub, mul, div = q.m, q.add, q.sub, q.mul, q.div; starts = [0.]
    for n, *_ in secs: starts.append(add(starts[-1], n))
    rows = starts[-1]; gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(rows, 1.), gr.inputs[2]); q.L(add(cols, 1.), gr.inputs[3])
    x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = m('ROUND', mul(add(x, .5), rows)); a = mul(div(m('ROUND', mul(add(y, .5), cols)), cols), TAU)
    k = add(*[q.gt(i, add(s, .5)) for s in starts[1:-1]]); p = q.cl(div(sub(i, q.pick(k, *starts[:-1])), q.pick(k, *[n for n, *_ in secs])))
    fl = q.N('GeometryNodeFlipFaces'); q.L(gr.outputs[0], fl.inputs[0])   # so that they face outwards
    return q.keep(fl.outputs[0], dict(r=q.pick(k, *[f(p) for _, f, _ in secs]), z=q.pick(k, *[f(p) for _, _, f in secs]), a=a, k=k, p=p))


def weld(q, geo, d=2e-6): n = q.N('GeometryNodeMergeByDistance'); q.L(geo, n.inputs[0]); n.inputs['Distance'].default_value = d; return n.outputs[0]


def tube(q, count, pos, rad, sides, squash=None, corner=0.):
    """A solid bar along a path. pos and rad are functions of f, from 0 to 1 along it. Returns the mesh, the distance along and the turn around."""
    ln = q.N('GeometryNodeCurvePrimitiveLine'); rs = q.N('GeometryNodeResampleCurve'); q.L(ln.outputs[0], rs.inputs[0]); q.L(count, rs.inputs['Count']); f = q.N('GeometryNodeSplineParameter').outputs['Factor']
    geo = q.move(rs.outputs[0], q.xyz(*pos(f))); nm = q.N('GeometryNodeSetCurveNormal'); nm.inputs['Mode'].default_value = 'Minimum Twist'; q.L(geo, nm.inputs[0]); sp = q.N('GeometryNodeSplineParameter'); ax = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    geo, C = q.keep(nm.outputs[0], dict(f=sp.outputs['Factor'], s=sp.outputs['Length'], r=rad(sp.outputs['Factor']), ax=ax[0], ay=ax[1], az=ax[2]))
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); ci.inputs['Radius'].default_value = 1.; q.L(sides, ci.inputs['Resolution']); prof = ci.outputs[0]
    if squash is not None: here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); b = q.mx(q.ab(here[0]), q.ab(here[1])); g = q.sw(corner, 1., q.mn(q.div(1., b), 1.24)); prof = q.move(prof, q.xyz(q.mul(here[0], g), q.mul(here[1], g, squash), 0.))
    pr, P = q.keep(prof, dict(v=q.N('GeometryNodeSplineParameter').outputs['Factor'])); cm = q.N('GeometryNodeCurveToMesh'); q.L(geo, cm.inputs['Curve']); q.L(pr, cm.inputs['Profile Curve']); cm.inputs['Fill Caps'].default_value = True; q.L(C['r'], cm.inputs['Scale']); return cm.outputs[0], C, P['v']


def turn_x(q, geo, angle, z):   # turns a piece about a line along X at this height
    x, y, h = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); h = q.sub(h, z); c, s = q.m('COSINE', angle), q.m('SINE', angle); return q.move(geo, q.xyz(x, q.sub(q.mul(y, c), q.mul(h, s)), q.add(z, q.mul(y, s), q.mul(h, c))))


def bail(q, lvl, A, top, z, wire, g, across, tail, plane):
    """A wire handle: an arch, then a hook at each end that turns in through a hole. plane is 'X' if the hole faces sideways, 'Y' if it faces forwards."""
    m, add, sub, mul, div = q.m, q.add, q.sub, q.mul, q.div; H = 1.5707963; arch = mul(add(A, top), 1.5707963 * .5 * 1.05); L = (arch, mul(g, H), across, mul(g, H), tail); half = add(*L)
    def pos(f):
        c = sub(mul(f, 2.), 1.); side = q.sw(q.lt(c, 0.), 1., -1.); d = mul(q.ab(c), half); at = 0.; t = []
        for l in L: t.append(q.cl(div(sub(d, at), q.mx(l, 1e-6)))); at = add(at, l)
        ph = mul(t[0], H); a1, a2 = mul(t[1], H), mul(t[2 + 1], H); inn = add(mul(g, sub(1., m('COSINE', a1))), mul(across, t[2]), mul(g, m('SINE', a2))); h = add(mul(top, m('COSINE', ph)), mul(g, sub(1., m('SINE', a1))), mul(g, sub(1., m('COSINE', a2))), mul(tail, t[4])); r = mul(A, m('SINE', ph))
        off = mul(add(g, mul(across, .5)), 1.); return (mul(side, sub(r, inn)), 0., add(z, h)) if plane == 'X' else (mul(side, r), sub(off, inn), add(z, h))
    ends = lambda f: q.ease(q.mn(f, sub(1., f)), -.006, .012)
    geo, C, v = tube(q, q.pick(lvl, 420., 72., 29.), pos, lambda f: mul(wire, .5, add(.45, mul(.55, ends(f)))), q.pick(lvl, 24., 8., 4.)); return geo, C, v


def shape_id(q, geo, C, v, wire): return q.store(geo, 'UVMap', q.xyz(C['s'], q.mul(v, wire, 3.14159), 0.), 'FLOAT2', 'CORNER')


def knob(q, lvl, at, size, high):   # a rivet head or foot of a loop
    s = q.N('GeometryNodeMeshUVSphere'); q.L(q.pick(lvl, 28., 10., 5.), s.inputs[0]); q.L(q.pick(lvl, 14., 6., 3.), s.inputs[1]); s.inputs[2].default_value = 1.; p = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); return q.move(s.outputs[0], q.xyz(q.add(at[0], q.mul(p[0], high)), q.add(at[1], q.mul(p[1], size)), q.add(at[2], q.mul(p[2], size))))


def flat_uv(q, geo): p = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); return q.store(geo, 'UVMap', q.xyz(p[1], q.add(p[2], p[0]), 0.), 'FLOAT2', 'CORNER')


def build():
    g, I, S = group('Cooking pot')
    piece = S(None, 'Piece', 'Menu', tip='The pot, or a lid that fits it')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .24, .06, 2, 'DISTANCE', 'Across the belly'); S(p, 'Height', 'Float', .19, .05, 2, 'DISTANCE', 'From the ground to the rim'); S(p, 'Rim width', 'Float', .216, .04, 2, 'DISTANCE', 'Across the opening, outside'); S(p, 'Feet', 'Float', .038, .005, .5, 'DISTANCE', 'Height of the feet'); S(p, 'Wall', 'Float', .0045, .002, .05, 'DISTANCE', 'Thickness of the iron')
    p = I.new_panel('Shape'); S(p, 'Bands', 'Float', 3., 0, 5, tip='Raised lines round the belly'); S(p, 'Casting marks', 'Float', .7, 0, 1, 'FACTOR', 'Seams from the mould, and the ridge underneath where the iron was poured in')
    p = I.new_panel('Handle'); S(p, 'Handle angle', 'Float', 0., -1.8, 1.8, 'ANGLE', '0 is upright, for hanging. About 95 degrees rests on the rim'); S(p, 'Handle height', 'Float', .125, .02, 1, 'DISTANCE', 'Above the ears'); S(p, 'Wire', 'Float', .007, .002, .05, 'DISTANCE', 'Thickness of the handle')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different pot for each number'); S(p, 'Roughness', 'Float', .5, 0, 1, 'FACTOR', 'The grain of the sand it was cast in, and small pits'); S(p, 'Soot', 'Float', .5, 0, 1, 'FACTOR', 'Smoke black, from the bottom up'); S(p, 'Wear', 'Float', .5, 0, 1, 'FACTOR', 'Rubbed edges'); S(p, 'Rust', 'Float', .2, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material'); S(p, 'Handle metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise, gauss = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise, q.gauss; cos, sin = lambda a: m('COSINE', a), lambda a: m('SINE', a)
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); islid = q.choose('Piece', ('Pot', 'Lid')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); size = div(gi['Width'], .24); Rw = mul(gi['Width'], .5); w = gi['Wall']; Rr = mul(gi['Rim width'], .5); Rn = mn(mul(Rr, .945), mul(Rw, .93)); zb = gi['Feet']; Hb = sub(gi['Height'], zb); zc = mul(Hb, .47); zn = mul(Hb, .83); q90 = 1.5707963; mm = 1.12
    lowr = lambda t, o: mul(sub(Rw, o), q.pw(sin(mul(t, q90)), .92)); lowz = lambda t, o: sub(zc, mul(sub(zc, o), q.pw(cos(mul(t, q90)), .90))); uppr = lambda t, o: sub(add(Rn, mul(sub(Rw, Rn), div(sub(cos(mul(t, mm)), math.cos(mm)), 1 - math.cos(mm)))), o); uppz = lambda t: add(zc, mul(sub(zn, zc), div(sin(mul(t, mm)), math.sin(mm)))); lip = mul(w, .5); fr = lambda t, o: sub(add(Rn, mul(sub(Rr, Rn), q.pw(t, 1.5))), o); fz = lambda t: add(zn, mul(sub(sub(Hb, lip), zn), t)); one = lambda t: sub(1., t)
    secs = [(pick(lvl, 130., 10., 3.), lambda t: lowr(t, 0.), lambda t: lowz(t, 0.)), (pick(lvl, 80., 7., 1.), lambda t: uppr(t, 0.), uppz), (pick(lvl, 34., 4., 1.), lambda t: fr(t, 0.), fz), (pick(lvl, 10., 4., 1.), lambda t: add(sub(Rr, lip), mul(lip, cos(mul(t, math.pi)))), lambda t: add(sub(Hb, lip), mul(lip, sin(mul(t, math.pi))))), (pick(lvl, 34., 4., 1.), lambda t: fr(one(t), w), lambda t: fz(one(t))), (pick(lvl, 80., 7., 1.), lambda t: uppr(one(t), w), lambda t: uppz(one(t))), (pick(lvl, 130., 10., 3.), lambda t: lowr(one(t), w), lambda t: lowz(one(t), w))]
    geo, C = lathe(q, secs, pick(lvl, 576., 48., 12.)); a, z, r, k = C['a'], C['z'], C['r'], C['k']; ca, sa = cos(a), sin(a); outer = q.lt(k, 2.5); here = (mul(r, ca), mul(r, sa), z); near = tuple(div(c, size) for c in here)
    # raised bands, mould seams, the pouring ridge and the grain of the sand
    band = 0.
    for i in range(5): h = add(zc, mul(sub(zn, zc), .10 + .135 * i)); band = add(band, mul(q.gt(gi['Bands'], i + .5), gauss(div(sub(z, h), mul(size, .0011)))))
    rim = gauss(div(sub(z, sub(Hb, mul(size, .0045))), mul(size, .0022))); cm_ = gi['Casting marks']; seam = add(*[gauss(div(mul(sin(sub(a, s)), r), mul(size, .0009))) for s in (1.5708, 1.5708)]) if False else gauss(div(mul(ca, r), mul(size, .0009))); gate = mul(ease(sub(mul(size, .0032), q.ab(here[1])), 0., mul(size, .0014)), ease(sub(mul(size, .05), q.ab(here[0])), 0., mul(size, .004)), q.lt(k, .5))
    sand = mul(gi['Roughness'], hero, add(mul(noise(near, 420., 4., 3.), .00022), mul(noise(near, 60., 3., 5.), .00045), mul(ease(noise(near, 210., 2., 9.), .42, .75), -.0007))); lump = mul(gi['Roughness'], mid, noise(near, 13., 2., 11.), .0016, size); push = add(lump, mul(outer, add(mul(mid, band, size, .0016), mul(mid, rim, size, .0018), mul(mid, seam, cm_, size, .0007), mul(hero, .0)))); push = add(push, sand)
    # outwards from the wall: along the bottom that is mostly down, further up mostly sideways
    tilt = q.sw(q.gt(add(q.lt(k, .5), q.gt(k, 5.5)), .5), 0., q.pw(sub(1., cl(div(z, zc))), .8)); io = 1.; drop = add(mul(push, tilt, -1.), mul(gate, cm_, mid, size, -.0042)); geo = q.move(geo, q.xyz(mul(ca, add(r, mul(push, sub(1., tilt), ease(r, 0., .01)))), mul(sa, add(r, mul(push, sub(1., tilt), ease(r, 0., .01)))), add(zb, z, drop)))
    fk = q.on_face(k); low = q.on_face(div(r, Rw)); isbase = mul(q.lt(low, .62), q.gt(add(q.lt(fk, .5), q.gt(fk, 5.5)), .5)); geo = q.store(geo, 'UVMap', q.xyz(q.sw(isbase, mul(sub(a, 1.5708), Rw), here[0]), q.sw(isbase, add(z, mul(q.gt(k, 3.5), .31)), here[1]), 0.), 'FLOAT2', 'CORNER'); geo = weld(q, geo)
    rise = cl(div(z, Hb)); patch = add(.5, mul(noise(near, 11., 5., 21.), .5)); smoke = mul(outer, cl(mul(gi['Soot'], 2.5)), cl(mul(1.5, sub(mul(gi['Soot'], 1.9), add(mul(rise, 1.25), mul(sub(patch, .5), .9)))))); red = mul(gi['Rust'], ease(add(patch, mul(rim, .15), mul(gi['Rust'], .35)), .62, .95))
    for n, v in dict(soot=smoke, wear=cl(mul(gi['Wear'], add(mul(band, outer, .8), mul(rim, outer, .7), mul(q.gt(k, 2.5), q.lt(k, 3.5), .8), mul(gate, .6)))), rust=red, cavity=mul(mid, outer, gauss(div(sub(z, zn), mul(size, .002))), .7)).items(): geo = q.store(geo, n, v)
    parts = [geo]
    # three splayed feet, each its own closed shape set into the bottom
    for i in range(3):
        t0 = 1.5708 + i * TAU / 3; tz = mul(sub(zb, 0.), 1.); hi = add(zb, mul(zc, .42))
        def pos(f, t0=t0): rad = add(mul(Rw, .60), mul(f, Rw, .13)); return mul(rad, math.cos(t0)), mul(rad, math.sin(t0)), mul(hi, sub(1., f))
        ft, F, v = tube(q, pick(lvl, 40., 9., 3.), pos, lambda f: mul(size, add(.0062, mul(.0125, q.pw(sub(1., f), 1.6)), mul(ease(f, .8, 1.), .0012))), pick(lvl, 32., 10., 5.)); fh = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); jig = mul(gi['Roughness'], mid, size, noise(fh, 90., 3., 41. + i), .0007); ft = q.move(ft, q.xyz(add(fh[0], jig), add(fh[1], jig), mx(fh[2], 0.))); ft = q.store(ft, 'UVMap', q.xyz(mul(v, .06), F['s'], 0.), 'FLOAT2', 'CORNER')
        for n, val in dict(soot=mul(gi['Soot'], .95), wear=mul(gi['Wear'], ease(F['f'], .85, 1.), .7), rust=mul(gi['Rust'], .4)).items(): ft = q.store(ft, n, val)
        parts.append(ft)
    # angular ears, from the rim out to a corner and back to the shoulder
    ew = mul(size, .0046); ez = add(zb, Hb, mul(size, -.0085)); out = mul(size, .027)
    for side in (1., -1.):
        A, B, D = (sub(Rr, mul(w, .6)), ez), (add(Rr, out), add(ez, mul(size, .001))), (sub(Rw, mul(w, .55)), add(zb, add(zc, mul(sub(zn, zc), .42)))); bend = mul(size, .0045)
        def pos(f, side=side):
            t = cl(div(f, .42)); s = cl(div(sub(f, .42), .58)); x = add(A[0], mul(sub(B[0], A[0]), t), mul(sub(D[0], B[0]), s)); h = add(A[1], mul(sub(B[1], A[1]), t), mul(sub(D[1], B[1]), s)); soft = gauss(div(sub(f, .42), .05)); return mul(side, sub(x, mul(soft, bend))), 0., sub(h, mul(soft, bend, .5))
        e, F, v = tube(q, pick(lvl, 64., 15., 5.), pos, lambda f: mul(ew, add(1., mul(q.pw(q.ab(sub(mul(f, 2.), 1.)), 4.), .35))), pick(lvl, 32., 8., 4.), 1., .7); fh = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); jig = mul(gi['Roughness'], mid, size, noise(fh, 90., 3., 51.), .0006); e = q.move(e, q.xyz(fh[0], add(fh[1], jig), add(fh[2], jig))); e = q.store(e, 'UVMap', q.xyz(mul(v, .03), F['s'], 0.), 'FLOAT2', 'CORNER')
        for n, val in dict(soot=mul(gi['Soot'], ease(noise(fh, 30., 3., 53.), -.2, .6), .7), wear=mul(gi['Wear'], ease(sub(ez, fh[2]), .004, -.004), .8), rust=mul(gi['Rust'], .3)).items(): e = q.store(e, n, val)
        parts.append(e)
    body = q.paint(join(q, *parts), 'Metal'); wr = gi['Wire']; gap = add(ew, mul(wr, .5), mul(size, .0006))
    geo, B, v = bail(q, lvl, add(Rr, mul(out, .52)), gi['Handle height'], sub(ez, gap), wr, gap, 0., mul(size, .016), 'Y'); geo = shape_id(q, geo, B, v, wr); hz = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); wob = mul(gi['Roughness'], mid, noise((hz[0], 0., 0.), 12., 1., 33.), .0022, size); geo = q.move(geo, q.xyz(hz[0], add(hz[1], wob), hz[2])); hz = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    for n, v in dict(soot=mul(gi['Soot'], ease(noise(hz, 40., 3., 37.), -.1, .6), .6), wear=mul(gi['Wear'], ease(sub(hz[2], add(ez, mul(gi['Handle height'], .75))), 0., .02), .8), rust=mul(gi['Rust'], .3)).items(): geo = q.store(geo, n, v)
    whole = join(q, body, q.paint(turn_x(q, geo, gi['Handle angle'], ez), 'Handle metal'))
    # the lid: a shallow dome with a flange that sits on the rim, and a looped handle. Its origin is where it rests
    Lr = add(Rr, mul(size, .003)); lt = mul(w, .8); dome = mul(size, .016); rin = sub(Rn, mul(w, 1.6)); dz = lambda x: mul(dome, sub(1., mul(x, x))); e2 = mul(lt, .5)
    ls = [(pick(lvl, 90., 8., 2.), lambda t: mul(rin, t), lambda t: dz(t)), (pick(lvl, 8., 3., 1.), lambda t: rin, lambda t: mul(size, -.006, ease(t, 0., 1.))), (pick(lvl, 8., 3., 1.), lambda t: add(rin, mul(lt, t)), lambda t: mul(size, -.006)), (pick(lvl, 8., 3., 1.), lambda t: add(rin, lt), lambda t: mul(size, -.006, sub(1., t))), (pick(lvl, 16., 3., 1.), lambda t: add(rin, lt, mul(sub(sub(Lr, e2), add(rin, lt)), t)), lambda t: 0.), (pick(lvl, 10., 4., 2.), lambda t: add(sub(Lr, e2), mul(e2, sin(mul(t, math.pi)))), lambda t: sub(e2, mul(e2, cos(mul(t, math.pi))))), (pick(lvl, 16., 3., 1.), lambda t: add(rin, mul(sub(sub(Lr, e2), rin), sub(1., t))), lambda t: lt), (pick(lvl, 90., 8., 2.), lambda t: mul(rin, sub(1., t)), lambda t: add(lt, dz(sub(1., t))))]
    ld, LC = lathe(q, ls, pick(lvl, 576., 48., 12.)); a, z, r, k = LC['a'], LC['z'], LC['r'], LC['k']; ca, sa = cos(a), sin(a); here = (mul(r, ca), mul(r, sa), z); near = tuple(div(c, size) for c in here); ring = mul(q.gt(k, 6.5), mid, add(gauss(div(sub(r, mul(rin, .62)), mul(size, .0013))), gauss(div(sub(r, mul(rin, .92)), mul(size, .0013))))); rough = mul(gi['Roughness'], add(mul(mid, noise(near, 13., 2., 61.), .0010, size), mul(hero, add(mul(noise(near, 420., 4., 63.), .0002), mul(noise(near, 60., 3., 65.), .0004), mul(ease(noise(near, 210., 2., 69.), .42, .75), -.0006)))))
    ld = q.move(ld, q.xyz(here[0], here[1], add(z, rough, mul(ring, size, .0014)))); ld = weld(q, q.store(ld, 'UVMap', q.xyz(here[0], add(here[1], mul(q.gt(q.on_face(k), 4.6), .31)), 0.), 'FLOAT2', 'CORNER')); pat = add(.5, mul(noise(near, 11., 5., 71.), .5))
    for n, v in dict(soot=mul(gi['Soot'], add(mul(q.lt(k, 4.5), .3), mul(ease(div(r, Lr), .5, 1.), ease(pat, .25, .7), .8))), wear=cl(mul(gi['Wear'], add(mul(ring, .7), mul(q.gt(k, 4.5), q.lt(k, 5.5), .7)))), rust=mul(gi['Rust'], ease(add(pat, mul(gi['Rust'], .35)), .62, .95)), cavity=mul(ring, 0.)).items(): ld = q.store(ld, n, v)
    def loop(f): an = mul(f, math.pi); return mul(size, .024, cos(an)), 0., add(lt, mul(dome, .93), mul(size, -.002), mul(size, .026, q.pw(sin(an), .7)))
    lp, F, v = tube(q, pick(lvl, 80., 17., 7.), loop, lambda f: mul(size, .0036, add(1., mul(q.pw(q.ab(sub(mul(f, 2.), 1.)), 6.), .7))), pick(lvl, 28., 8., 4.)); lp = q.store(lp, 'UVMap', q.xyz(mul(v, .023), F['s'], 0.), 'FLOAT2', 'CORNER')
    for n, val in dict(soot=mul(gi['Soot'], .3), wear=mul(gi['Wear'], sin(mul(F['f'], math.pi)), .8), rust=mul(gi['Rust'], .3)).items(): lp = q.store(lp, n, val)
    lid = q.paint(join(q, ld, lp), 'Metal'); sw = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(islid, sw.inputs[0]); q.L(whole, sw.inputs[1]); q.L(lid, sw.inputs[2]); q.finish(sw.outputs[0], q.gt(Rw, 0.), .9); piece.default_value = 'Pot'; menu.default_value = 'Hero'; return g
