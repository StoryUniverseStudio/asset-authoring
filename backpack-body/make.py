"""Builds the Backpack body node group: the soft main compartment and front pocket of a school backpack, and the zips that open them. Every part works its shape out from the same sizes, so they fit together."""
import math
from shapes import common, group, join, new, points, ready, swap, tube

NAME = 'Backpack body'
MATERIALS = {'Fabric': ((.014, .038, .12), 0, .6), 'Lining': ((.12, .12, .125), 0, .8), 'Base': ((.12, .07, .04), 0, .9), 'Piping': ((.014, .014, .015), 0, .6), 'Thread': ((.2, .2, .21), 0, .8), 'Zip tape': ((.014, .014, .015), 0, .8), 'Zip coil': ((.02, .02, .022), 0, .4), 'Zip metal': ((.6, .6, .6), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only
LINKED = (('zipper', 'Zipper'),)


def build(zipper):
    g, I, S = group(NAME); d = 'DISTANCE'; f = 'FACTOR'; part = S(None, 'Part', 'Menu', tip='Which piece to make')
    p = I.new_panel('Bag'); S(p, 'Width', 'Float', .33, .15, .6, d); S(p, 'Height', 'Float', .43, .2, .8, d); S(p, 'Depth', 'Float', .165, .06, .4, d, 'At the bottom, without the pocket'); S(p, 'Top corners', 'Float', .115, .02, .3, d, 'How round they are'); S(p, 'Bottom corners', 'Float', .045, .01, .2, d); S(p, 'Base height', 'Float', .075, 0., .3, d, 'The part covered in the second material. 0 for none')
    p = I.new_panel('Pocket'); S(p, 'Pocket width', 'Float', .265, .08, .5, d); S(p, 'Pocket height', 'Float', .235, .08, .6, d); S(p, 'Pocket depth', 'Float', .050, .02, .15, d, 'At the bottom'); S(p, 'Pocket from', 'Float', .030, .01, .4, d, 'Its lowest edge, from the bottom of the bag')
    p = I.new_panel('Contents'); S(p, 'Fullness', 'Float', .55, 0., 1., f); S(p, 'Slouch', 'Float', .35, 0., 1., f, 'How much the top sinks and leans forward'); S(p, 'Wrinkles', 'Float', .55, 0., 1., f)
    p = I.new_panel('Zips'); S(p, 'Zip width', 'Float', .021, .015, .06, d); S(p, 'Slider 1', 'Float', .10, 0., 1., f); S(p, 'Slider 2', 'Float', .17, 0., 1., f)
    p = I.new_panel('Opening'); S(p, 'Main open', 'Float', 0., 0., 1., f, 'How far the front folds down. It opens between the two sliders, so move those apart too'); S(p, 'Pocket open', 'Float', 0., 0., 1., f, 'The same for the pocket, from its slider to the end'); S(p, 'Pocket slider', 'Float', .90, 0., 1., f); S(p, 'Sleeve', 'Bool', True, tip='A flat pocket inside, against the back')
    p = I.new_panel('Position'); rest = S(p, 'Position', 'Menu', tip='How the weight pulls the cloth. This doesn\'t turn the bag, so turn the object to match')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); pick = q.choose('Part', ('Main', 'Pocket', 'Main zip', 'Pocket zip')); part.default_value = 'Main'; neg = lambda v: mul(v, -1.); sin, cos = (lambda a: q.m('SINE', a)), (lambda a: q.m('COSINE', a)); FU, HP = gi['Fullness'], math.pi / 2; H = gi['Height']; w0 = mul(gi['Width'], .5); D = gi['Depth']

    lying = q.choose('Position', ('Standing', 'On its back', 'On its front', 'Hanging')); rest.default_value = 'Standing'; TH = .0016   # the cloth and its lining

    def outline(f_, w, h, rb, rt):   # a place on the outline, going round from the middle of the bottom, and which way is out
        one = q.lt(f_, .5); sg = sw(one, -1., 1.); a = sub(1., q.ab(sub(1., mul(f_, 2.)))); L1, side, L5 = sub(w, rb), sub(h, add(rb, rt)), sub(w, rt); P = add(L1, mul(rb, HP), side, mul(rt, HP), L5); s = mul(a, P); s1 = add(L1, mul(rb, HP)); s2 = add(s1, side); s3 = add(s2, mul(rt, HP)); p1, p2 = q.cl(div(sub(s, L1), rb), 0., HP), q.cl(div(sub(s, s2), rt), 0., HP)
        x = sub(add(q.mn(s, L1), mul(rb, sin(p1))), add(mul(rt, sub(1., cos(p2))), q.cl(sub(s, s3), 0., 1e3))); z = add(mul(rb, sub(1., cos(p1))), q.cl(sub(s, s1), 0., side), mul(rt, sin(p2))); ph = add(p1, p2); return mul(sg, x), z, mul(sg, sin(ph)), neg(cos(ph)), mul(sg, s), P
    lim = lambda r, w, h: q.mn(r, mul(q.mn(w, mul(h, .5)), .96)); mainO = lambda f_: outline(f_, w0, H, lim(gi['Bottom corners'], w0, H), lim(gi['Top corners'], w0, H)); wp = q.mn(mul(gi['Pocket width'], .5), sub(w0, .012)); zp = gi['Pocket from']; hp = q.mn(gi['Pocket height'], sub(H, add(zp, .04))); pockO = lambda f_: outline(f_, wp, hp, lim(.040, wp, hp), lim(.055, wp, hp)); DP = gi['Pocket depth']

    under = lambda x, z: mul(q.ease(sub(add(wp, .016), q.ab(x)), 0., .014), q.ease(sub(z, sub(zp, .016)), 0., .014), q.ease(sub(add(zp, hp, .016), z), 0., .014))   # where the pocket is sewn on, the cloth behind it lies flat

    def front(x, z):   # how far the front panel stands out, everywhere on it
        ex, ez = q.cl(sub(1., q.pw(q.ab(div(x, w0)), 2.6))), q.cl(sub(1., q.pw(q.ab(sub(mul(div(z, H), 2.), .85)), 2.6))); low = sub(1., mul(.42, q.pw(q.cl(div(z, H)), 1.6))); return add(mul(D, low), mul(add(.010, mul(FU, .030)), mul(q.ease(ex, 0., .85), q.ease(ez, 0., .85))))
    def folds(x, y, z, o, size, along, near):   # cloth over books: wide soft hollows, slanting pulls, and puckers that run in from the seams
        big = mul(q.noise((x, y, z), (6.5, 6.5, 5.5), 1., o), .0070); r = q.noise((x, y, z), 5., 1., o + 3.); pull = mul(q.noise((add(x, mul(z, .55), mul(r, .05)), y, sub(z, mul(x, .35))), (6., 9., 24.), 1., o + 7.), .0052, q.ease(r, -.35, .45)); tight = mul(q.noise((mul(along, 46.), mul(near, 9.), 0.), 1., 1., o + 11.), .0040, q.m('EXPONENT', mul(near, -34.)), q.ease(near, .11, .07)); fine_ = mul(q.noise((x, y, z), (22., 26., 34.), 3., o + 13.), .0016); return mul(gi['Wrinkles'], mid, size, add(big, pull, tight, fine_))

    flatter = lambda z: sub(.97, mul(sub(1., FU), .55, q.ease(z, mul(gi['Base height'], .5), mul(H, .55))))   # lying down, the cloth sinks where the bag isn't full. The assembly works out the same thing

    def lean(x, y, z):   # the weight of the bag, the same for every part
        top = q.mx(sub(z, add(zp, hp)), 0.); down = mul(y, flatter(z)); over = mul(top, top, sub(1., mul(FU, .5))); u, v = q.cl(sub(1., q.pw(q.ab(div(x, w0)), 2.))), q.cl(div(neg(y), D)); low = sub(1., q.ease(z, 0., mul(H, .35)))
        pull = mul(.016, q.gauss(div(x, mul(w0, .42))), q.ease(z, mul(H, .72), H), sub(1., mul(v, .8))); sag = mul(.014, u, v, sub(1., v), 4., low); belly = mul(low, u, .012, q.ease(v, .3, 1.)); X1, Y1, Z1 = stand(x, y, z)
        return q.pick(lying, X1, x, x, mul(x, sub(1., mul(.06, q.ease(z, mul(H, .6), H))))), q.pick(lying, Y1, down, sub(down, over), sub(y, belly)), q.pick(lying, Z1, z, z, add(z, pull, neg(sag)))

    def stand(x, y, z):
        t = q.cl(div(z, H), 0., 1.2); sl = gi['Slouch']; soft = sub(1., mul(FU, .5)); fall = mul(sl, soft, q.pw(t, 2.)); return add(x, mul(sl, soft, .010, sin(mul(t, 4.2)))), sub(y, mul(fall, .030)), sub(z, mul(fall, .030, add(.6, mul(.4, q.cl(div(neg(y), D))))))

    def whole_(pocket, f_, k, t, region):   # a place on the skin: `region` 0 is the back, 1 the side and 2 the front. k goes from the middle to the edge, and t from back to front
        x0, z0, nx, nz, s, P = (pockO if pocket else mainO)(f_); h = hp if pocket else H; base = zp if pocket else 0.; cz = mul(h, .5); x, z = mul(x0, k), add(cz, mul(sub(z0, cz), k)); zz = add(z, base); ze = add(z0, base); r1, r2 = q.gt(region, .5), q.gt(region, 1.5); onside = mul(r1, sub(1., r2)); by = front(x, zz) if pocket else 0.; be = front(x0, ze) if pocket else 0.
        dip = q.ease(sub(1., k), 0., .07)
        if pocket: deep = lambda zq: mul(DP, sub(1., mul(.46, q.pw(q.cl(div(zq, h)), 1.4)))); bulge = mul(add(.006, mul(FU, .016)), mul(q.ease(sub(1., q.pw(q.ab(div(x, wp)), 2.4)), 0., .85), q.ease(sub(1., q.pw(q.ab(sub(mul(div(z, h), 2.), .9)), 2.4)), 0., .85))); out = add(by, deep(z), mul(bulge, dip)); edge_ = add(be, mul(t, deep(z0))); inner = add(by, .0003); wr = .8
        else: edgeD = lambda zq: mul(D, sub(1., mul(.42, q.pw(q.cl(div(zq, H)), 1.6)))); out = sw(dip, mul(edgeD(z), 1.), front(x, z)); edge_ = mul(t, edgeD(z0)); inner = mul(neg(.006), sub(1., q.pw(k, 6.)), 1.); wr = 1.
        y = neg(sw(r1, inner, sw(r2, edge_, out))); fw_calm = 1. if pocket else sub(1., mul(r2, under(x, zz))); belly = mul(onside, sin(mul(t, math.pi)), add(.003, mul(FU, .009))); ztape = q.gauss(div(sub(t, .62 if not pocket else .50), .20)); calm = sub(1., mul(.92, ztape, q.gt(ze, mul(h, .30)))); under_ = q.ease(neg(nz), .30, .95); foot = sub(1., mul(.8, onside, under_)); away = sw(onside, mul(sub(1., k), mul(w0, .9)), mul(q.mn(t, sub(1., t)), D)); fw = mul(folds(x, y, zz, 3. if pocket else 0., wr, s, away), fw_calm); edge2 = add(.25, mul(.75, q.ease(sub(1., k), 0., .10))); gus = mul(onside, fw, calm, foot, sin(mul(t, math.pi)))
        x = add(x, mul(nx, add(belly, gus))); zz = add(zz, mul(nz, add(belly, mul(gus, foot)), sub(1., mul(onside, under_)))); y = sub(y, mul(r2, fw, edge2, dip)); y = add(y, mul(sub(1., r1), fw, .35, dip, 0. if pocket else 1.)); return x, y, zz, (nx, nz), s, P

    def flat(pocket):   # `skin` is long and used in many places, so it's kept in a group of its own
        f = q.apart('Pocket skin' if pocket else 'Bag skin', 4, lambda *a: (lambda r: (*r[:3], *r[3], *r[4:]))(whole(pocket, *a))); return lambda *a: (lambda o: (o[0], o[1], o[2], (o[3], o[4]), o[5], o[6]))(f(*a))
    whole = whole_; skins = flat(False), flat(True); skin = lambda pocket, *a: skins[int(pocket)](*a)

    F0, F1, TZ, PF0, PF1, PTZ = .215, .785, .62, .26, .74, .50   # where the zips start and end round the outline, and how far forward they are
    GAUSS = ((.0694318, .1739274), (.3300095, .3260726), (.6699905, .3260726), (.9305682, .1739274))
    def fold(pocket):   # everything beyond a straight line between the two sliders bends forward and down. Nothing moves on the line itself, so the flap stays joined on
        O_, base = (pockO, zp) if pocket else (mainO, 0.); a, b = (gi['Pocket slider'], 1.) if pocket else (gi['Slider 1'], gi['Slider 2']); lo, hi = (PF0, PF1) if pocket else (F0, F1)
        x1, z1 = O_(add(lo, mul(q.cl(a, .02, .98), hi - lo)))[:2]; x2, z2 = O_(add(lo, mul(q.cl(b, .02, .98), hi - lo)))[:2]; dx, dz = sub(x2, x1), sub(z2, z1); far = q.m('SQRT', add(mul(dx, dx), mul(dz, dz), 1e-9)); nx, nz = div(dz, far), div(neg(dx), far); A = mul(gi['Pocket open' if pocket else 'Main open'], q.ease(far, .02, .09)); top = mul(hp, .42) if pocket else mul(H, .52); most = 1.55 if pocket else 1.50; p_ = 1.0 if pocket else 1.4
        def bend(x, y, z):
            h = q.mx(add(mul(sub(x, x1), nx), mul(sub(z, add(z1, base)), nz)), 0.); way = lambda v: mul(A, most, q.pw(q.mn(div(v, top), 1.25), p_)); mid_ = neg(add(front(0., add(base, mul(hp, .6))), mul(DP, .75))) if pocket else mul(D, -.72); o = sub(mid_, y); up = mul(h, add(*[mul(cos(way(mul(h, u))), w) for u, w in GAUSS])); out = mul(h, add(*[mul(sin(way(mul(h, u))), w) for u, w in GAUSS])); ph = way(h); h2 = sub(up, mul(o, sin(ph))); o2 = add(out, mul(o, cos(ph)))
            return add(x, mul(nx, sub(h2, h))), sub(mid_, o2), add(z, mul(nz, sub(h2, h)))
        def crease(x, y, z):   # the cloth buckles where it folds
            h = add(mul(sub(x, x1), nx), mul(sub(z, add(z1, base)), nz)); along = add(mul(x, nz), mul(z, mul(nx, -1.))); return mul(A, mid, gi['Wrinkles'], .010 if not pocket else .003, q.gauss(div(sub(h, mul(top, .45)), mul(top, .38))), q.gt(h, 0.), q.ease(h, 0., mul(top, .2)), q.noise((mul(along, 5.), mul(h, 34.), 0.), 1., 1., 31.))
        return bend, crease
    fold_main, crease_main = fold(False); fold_pocket, crease_pocket = fold(True)

    # the ground, when the bag lies down: everything beyond it is pressed onto it. The assembly works out the same place
    ends = lambda z: add(mul(D, sub(1., mul(.42, q.pw(div(z, H), 1.6)))), .010, mul(FU, .046), .006, mul(DP, sub(1., mul(.46, q.pw(div(sub(z, zp), hp), 1.4))))); full = ends; ends = lambda z: mul(full(z), flatter(z)); za, zb = add(zp, mul(hp, .3)), add(zp, mul(hp, .85)); fa, fb = ends(za), ends(zb); steep = mul(.4, div(sub(fa, fb), sub(zb, za))); GAP = mul(DP, .5)
    def press(x, y, z):   # a soft stop, so the cloth rounds off onto the ground
        soft = lambda over: sub(over, mul(.5, add(over, q.m('SQRT', add(mul(over, over), .000009)))))   # below 0 it changes hardly anything, and above it stays near 0
        level = sub(sub(fa, mul(sub(z, za), steep)), GAP); y1 = neg(add(level, soft(sub(neg(y), level)))); y2 = soft(sub(y, -.0005)); return x, q.pick(lying, y, add(y2, -.0005), y1, add(y2, -.0005)), z

    def moved(x, y, z, flap, pocket):   # where a place on the closed bag ends up. `flap` is 1 for what is in front of the zip
        if pocket: a, b, c = fold_pocket(x, sub(y, crease_pocket(x, y, z)), z); x, y, z = sw(flap, x, a), sw(flap, y, b), sw(flap, z, c); flap = 1.
        a, b, c = fold_main(x, sub(y, mul(crease_main(x, y, z), 0. if pocket else sub(1., under(x, z)))), z); return press(*lean(sw(flap, x, a), sw(flap, y, b), sw(flap, z, c)))
    places = [q.apart(n, 4, lambda x, y, z, f, p=p: moved(x, y, z, f, p)) for n, p in (('Bag settled', False), ('Pocket settled', True))]; settle = lambda x, y, z, f, pocket: tuple(places[int(pocket)](x, y, z, f))[:3]
    opened = q.gt(q.mx(gi['Main open'], 0.), .001); opened_p = q.gt(gi['Pocket open'], .001)

    def shell(pocket, cols, kb, kg, kf, half=None):   # the whole skin, or only the `half` behind (0) or in front of (1) the zip
        tz = PTZ if pocket else TZ; rows = add(kb, kg, kf) if half is None else add(kb, kg) if half == 0 else add(kg, kf); gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(rows, 1.), gr.inputs[2]); q.L(add(cols, 1.), gr.inputs[3]); a, b, _ = q.sep(q.here()); i, j = q.m('ROUND', mul(add(a, .5), rows)), q.m('ROUND', mul(add(b, .5), cols)); fr = div(q.m('MODULO', add(j, mul(cols, .5)), cols), cols); raw = gr.outputs[0]
        if half == 1: i = add(i, kb)   # it starts at the zip
        region = add(q.gt(i, add(kb, .5 if half != 1 else -.5)), q.gt(i, add(kb, kg, -.5)) if half != 0 else 0.); total = add(kb, kg, kf)
        snap = lambda z_: sw(mul(q.gt(gi['Base height'], .001), q.lt(q.ab(sub(z_, gi['Base height'])), .0016)), z_, gi['Base height'])
        k = q.mn(q.cl(div(i, kb)), q.cl(div(sub(total, i), kf))) if half is None else q.cl(div(i, kb)) if half == 0 else q.cl(div(sub(total, i), kf)); t = q.cl(div(sub(i, kb), kg)); t = t if half is None else mul(t, tz) if half == 0 else add(tz, mul(t, 1. - tz)); flap = q.gt(t, tz + .0001) if half is None else float(half); x, y, z, n, s, P = skin(pocket, fr, k, t, region); real_s = sw(q.gt(j, sub(cols, .5)), s, neg(P)); u, v = sw(mul(q.gt(region, .5), q.lt(region, 1.5)), x, real_s), sw(mul(q.gt(region, .5), q.lt(region, 1.5)), z, y); near = q.mx(q.gauss(mul(sub(i, kb), .55)) if half != 1 else 0., q.gauss(mul(sub(i, add(kb, kg)), .55)) if half != 0 else 0.)
        z = z if pocket else snap(z); X_, Y_, Z_ = settle(x, y, z, flap, pocket); geo, K = q.keep(raw, dict(x=X_, y=Y_, z=Z_, u=u, v=v, c=near, z0=z)); geo = q.store(geo, 'UVMap', q.xyz(K['u'], K['v'], 0.), 'FLOAT2', 'CORNER'); low = q.lt(q.on_face(K['z0']), sub(gi['Base height'], .0001)); geo = q.move(geo, q.xyz(K['x'], K['y'], K['z'])); geo = q.store(geo, 'cavity', mul(.5, K['c'])); X, Y, Z = q.sep(q.here()); geo = q.store(geo, 'wear', q.cl(mul(gi['Edge wear'], add(mul(K['c'], .6), mul(q.noise((X, Y, Z), 22., 3.), .6))))); geo = q.flip(q.paint(geo, 'Fabric')); geo = geo if pocket else q.paint(geo, 'Base', low)
        def weld(g_): w = q.N('GeometryNodeMergeByDistance'); w.inputs['Distance'].default_value = 1e-7; q.L(g_, w.inputs[0]); return w.outputs[0]
        if half is None: return weld(geo)
        # the lining is the same sheet again, a little further in. Its last row comes back out to meet the cloth, so the edge has a real thickness
        out = weld(geo); near_ = q.N('GeometryNodeSampleNearest', domain='POINT'); q.L(out, near_.inputs[0]); q.L(q.xyz(X_, Y_, Z_), near_.inputs['Sample Position']); n_ = q.N('GeometryNodeSampleIndex', data_type='FLOAT_VECTOR', domain='POINT'); q.L(out, n_.inputs[0]); q.L(q.normal(), next(v_ for v_ in n_.inputs if v_.name == 'Value' and v_.enabled)); q.L(near_.outputs[0], n_.inputs['Index']); N = q.sep(n_.outputs[0]); lin, M = q.keep(raw, dict(x=sub(X_, mul(N[0], TH)), y=sub(Y_, mul(N[1], TH)), z=sub(Z_, mul(N[2], TH)), u=u, v=v)); lin = q.move(q.store(lin, 'UVMap', q.xyz(M['u'], M['v'], 0.), 'FLOAT2', 'CORNER'), q.xyz(M['x'], M['y'], M['z'])); lin = q.paint(lin, 'Lining')
        rim = q.N('GeometryNodeMeshGrid'); rim.inputs[0].default_value = rim.inputs[1].default_value = 1.; rim.inputs[2].default_value = 2; q.L(add(cols, 1.), rim.inputs[3]); a_, b_, _ = q.sep(q.here()); e = q.gt(a_, 0.); jr = q.m('ROUND', mul(add(b_, .5), cols)); at_ = add(mul((rows if half == 0 else 0.), add(cols, 1.)), jr)
        def of(src): v_ = q.N('GeometryNodeSampleIndex', data_type='FLOAT_VECTOR', domain='POINT'); q.L(src, v_.inputs[0]); q.L(q.here(), next(w_ for w_ in v_.inputs if w_.name == 'Value' and w_.enabled)); q.L(at_, v_.inputs['Index']); return v_.outputs[0]
        m_ = q.N('GeometryNodeSwitch', input_type='VECTOR'); q.L(e, m_.inputs[0]); q.L(of(geo), m_.inputs[1]); q.L(of(lin), m_.inputs[2]); edge_f = q.store(q.move(rim.outputs[0], m_.outputs[0]), 'UVMap', q.xyz(mul(jr, .002), mul(e, TH), 0.), 'FLOAT2', 'CORNER'); edge_f = q.paint(edge_f if half == 1 else q.flip(edge_f), 'Zip tape')
        return weld(join(q, out, lin, edge_f))

    def cord(pocket, t, n):   # piping, sewn into the seam round a panel
        def at(i): fr = div(q.m('MODULO', i, n), n); x, y, z, (nx, nz), _, _ = skin(pocket, fr, 1., t, 1.); return settle(add(x, mul(nx, .0008)), add(y, -.0008 if t > .5 else .0008), add(z, mul(nz, .0008, q.gt(nz, -.6))), float(t > .5), pocket)
        return q.paint(tube(q, points(q, add(n, 1.), 0, 0, 0, at), .0021, fine(10., 6., 4.)), 'Piping')

    def sewn(pocket, inset, n):   # a row of stitches just inside the piping of the front panel
        w = wp if pocket else w0
        def at(i): fr = div(q.m('MODULO', i, n), n); return settle(*skin(pocket, fr, sub(1., div(inset, w)), 1., 2.)[:3], 1., pocket)
        c = points(q, add(n, 1.), 0, 0, 0, at); p = q.N('GeometryNodeCurveToPoints', mode='LENGTH'); q.L(c, p.inputs[0]); p.inputs['Length'].default_value = .0036; b = q.N('GeometryNodeMeshCube'); b.inputs['Size'].default_value = (1., 1., 1.); q.L(fine(5., 3., 2.), b.inputs['Vertices X']); q.L(fine(4., 2., 2.), b.inputs['Vertices Y']); q.L(fine(4., 2., 2.), b.inputs['Vertices Z']); X, Y, Z = q.sep(q.here()); r = sub(1., mul(Z, Z, 2.4)); k = div(q.mx(q.ab(X), q.ab(Y)), q.mx(q.m('SQRT', add(mul(X, X), mul(Y, Y))), 1e-6)); st = q.store(q.move(b.outputs[0], q.xyz(mul(X, k, r, .0011), mul(Y, k, r, .0011), mul(Z, .0027))), 'UVMap', q.xyz(X, Z, 0.), 'FLOAT2', 'CORNER'); n_ = q.N('GeometryNodeInstanceOnPoints'); q.L(p.outputs['Points'], n_.inputs['Points']); q.L(st, n_.inputs['Instance']); q.L(p.outputs['Rotation'], n_.inputs['Rotation']); r_ = q.N('GeometryNodeRealizeInstances'); q.L(n_.outputs[0], r_.inputs[0]); return swap(q, q.gt(q.lvl, 1.5), q.paint(r_.outputs[0], 'Thread'), None)

    def zip_(pocket, t, f0, f1, n, s1, s2):   # lies on the side of the bag, a hair above it
        step = lambda i: add(f0, mul(sub(f1, f0), div(i, sub(n, 1.)))); at = lambda i: skin(pocket, step(i), 1., t, 1.)
        def spot(i): x, y, z, (nx, nz), _, _ = at(i); e = div(i, sub(n, 1.)); up = sub(.0004, mul(.0075, q.pw(sub(1., q.cl(div(q.mn(e, sub(1., e)), .035))), 1.5))); return add(x, mul(nx, up)), y, add(z, mul(nz, up))
        line = points(q, n, 0, 0, 0, spot); _, _, _, (nx, nz), _, _ = at(q.index()); line = q.store(line, 'surface up', q.xyz(nx, 0., nz), 'FLOAT_VECTOR'); z = q.N('GeometryNodeGroup', node_tree=zipper); q.L(line, z.inputs['Geometry']); m = q.N('GeometryNodeIndexSwitch', data_type='MENU'); m.index_switch_items.new(); q.L(q.lvl, m.inputs[0]); q.L(m.outputs[0], z.inputs['Detail'])
        for k, v in enumerate(('Hero', 'Standard', 'Background')): m.inputs[k + 1].default_value = v
        for k, v in {'Tape width': gi['Zip width'], 'Sliders': s2 and 2 or 1, 'Slider 1': s1, 'Slider 2': s2 or .5, 'Seed': gi['Seed'], 'Edge wear': gi['Edge wear'], 'Tape': gi['Zip tape'], 'Coil': gi['Zip coil'], 'Metal': gi['Zip metal']}.items(): q.put(v, z.inputs[k])
        sd = q.named('side'); X, Y, Z = q.sep(q.here()); return q.move(z.outputs[0], q.xyz(*settle(X, Y, Z, q.gt(sd, .5), pocket)))   # each half goes with the cloth on its own side
    def seam(skin_, n):   # the cord that covers the top of the base panel. It's drawn round the bag, then pressed onto it
        B = gi['Base height']; i = mul(div(q.m('MODULO', q.index(), sub(n, 1.)), sub(n, 1.)), 4.); leg = lambda k: q.cl(sub(i, k)); a, m, b, back = [leg(float(k)) for k in range(4)]; x = mul(sub(mul(sub(m, back), 2.), 1.), add(w0, .004)); y = neg(mul(D, sub(a, b))); y = add(y, mul(q.gt(i, 3.), .012)); out = mul(.030, m, sub(1., m), 4., FU); l = points(q, n, 0, 0, 0, lambda k: press(*lean(x, sub(y, out), B))); pr = q.N('GeometryNodeProximity'); q.L(skin_, pr.inputs[0]); X, Y, Z = q.sep(pr.outputs['Position']); return swap(q, q.gt(B, .001), None, q.paint(tube(q, q.move(l, q.xyz(X, Y, Z)), .0017, fine(10., 6., 4.)), 'Piping'))
    def bound(t, n):   # tape sewn round the seams inside
        def at(i): fr = div(q.m('MODULO', i, n), n); x, y, z, (nx, nz), _, _ = skin(False, fr, 1., t, 1.); return settle(sub(x, mul(nx, .0034)), add(y, .0034 if t > .5 else -.0034), sub(z, mul(nz, .0034)), float(t > .5), False)
        return q.paint(tube(q, points(q, add(n, 1.), 0, 0, 0, at), .0022, fine(8., 5., 3.)), 'Zip tape')
    def sleeve(back):   # a flat pocket against the back, for folders and papers
        c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); q.L(fine(90., 36., 9.), c.inputs['Vertices X']); q.L(fine(70., 28., 7.), c.inputs['Vertices Z']); a, b, c_ = q.sep(q.here()); x = mul(a, w0, .80); z = add(mul(H, .10), mul(add(c_, 1.), .5, H, .50)); pr = q.N('GeometryNodeProximity'); q.L(back, pr.inputs[0]); q.L(q.xyz(*press(*lean(x, -.012, z))), next(v for v in pr.inputs if v.name in ('Sample Position', 'Source Position'))); px, py, pz = q.sep(pr.outputs['Position']); side_, low_ = q.ease(sub(1., q.ab(a)), 0., .10), q.ease(add(c_, 1.), 0., .14); up = add(-.0002, mul(side_, low_, add(.0052, mul(q.ease(c_, .2, 1.), sub(1., mul(a, a)), .0065), mul(q.noise((x, 0., z), 14., 2., 41.), .0012, mid)))); geo, K = q.keep(c.outputs[0], dict(x=x, z=z, y=sub(sub(py, up), mul(b, -.0007)), t=c_)); geo = q.store(q.move(geo, q.xyz(px, K['y'], pz)), 'UVMap', q.xyz(K['x'], K['z'], 0.), 'FLOAT2', 'CORNER'); return q.paint(q.paint(geo, 'Lining'), 'Zip tape', q.gt(q.on_face(K['t']), sub(1., div(.028, H))))
    def facing(back):   # the double cloth inside, where the straps are sewn through
        c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); q.L(fine(80., 30., 9.), c.inputs['Vertices X']); q.L(fine(30., 14., 5.), c.inputs['Vertices Z']); a, b, c_ = q.sep(q.here()); x = mul(a, q.mn(mul(w0, .74), .112)); z = add(sub(H, .060), mul(c_, .042)); pr = q.N('GeometryNodeProximity'); q.L(back, pr.inputs[0]); q.L(q.xyz(*press(*lean(x, -.012, z))), next(v for v in pr.inputs if v.name in ('Sample Position', 'Source Position'))); px, py, pz = q.sep(pr.outputs['Position']); up = add(-.0002, mul(.0058, q.ease(sub(1., q.ab(a)), 0., .12), q.ease(sub(1., q.ab(c_)), 0., .16))); geo, K = q.keep(c.outputs[0], dict(x=x, z=z, y=sub(sub(py, up), mul(b, -.0007)))); return q.paint(q.store(q.move(geo, q.xyz(px, K['y'], pz)), 'UVMap', q.xyz(K['x'], K['z'], 0.), 'FLOAT2', 'CORNER'), 'Lining')
    cols = lambda a, b, c: q.m('ROUND', fine(a, b, c)); skin0 = shell(False, cols(600., 200., 48.), fine(64., 24., 5.), fine(60., 22., 5.), fine(90., 30., 6.)); kr, kfr = fine(40., 14., 3.), fine(26., 9., 2.); C1 = cols(600., 200., 48.); behind = shell(False, C1, fine(64., 24., 5.), kr, 1., 0); ahead = shell(False, C1, 0., kfr, fine(90., 30., 6.), 1); inside = join(q, bound(0., cols(480., 180., 48.)), bound(1., cols(480., 180., 48.)), facing(behind), swap(q, gi['Sleeve'], None, sleeve(behind)))
    main = join(q, swap(q, opened, skin0, join(q, behind, ahead, inside)), sewn(False, .0075, 300.), seam(skin0, cols(401., 161., 41.)), cord(False, 0., cols(480., 180., 48.)), cord(False, 1., cols(480., 180., 48.)))
    C2 = cols(440., 150., 40.); pocket = join(q, sewn(True, .0070, 240.), swap(q, opened_p, shell(True, C2, 4., fine(24., 8., 4.), fine(70., 24., 6.)), join(q, shell(True, C2, fine(30., 12., 3.), fine(12., 4., 2.), 1., 0), shell(True, C2, 0., fine(12., 4., 2.), fine(70., 24., 6.), 1))), cord(True, 1., cols(360., 140., 40.)))
    z1 = zip_(False, TZ, F0, F1, cols(240., 100., 32.), gi['Slider 1'], gi['Slider 2']); z2 = zip_(True, PTZ, PF0, PF1, cols(140., 60., 20.), gi['Pocket slider'], None); geo = swap(q, q.gt(pick, 1.5), swap(q, q.gt(pick, .5), main, pocket), swap(q, q.gt(pick, 2.5), z1, z2)); q.finish(geo, 1., 1.1); return g
