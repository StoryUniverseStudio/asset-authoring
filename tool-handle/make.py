"""Builds the Tool handle node group: a shaped wooden handle, with one end sized to fit a tool head."""
import math
from shapes import group, new, PlainNodes

NAME = 'Tool handle'
MATERIALS = {'Wood': ((.42, .27, .15), 0, .5), 'End grain': ((.30, .19, .10), 0, .7)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Tool handle')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .81, .08, 2.5, 'DISTANCE', 'The whole handle, including the part inside the head'); S(p, 'Grip width', 'Float', .036, .008, .12, 'DISTANCE', 'Front to back'); S(p, 'Grip thickness', 'Float', .025, .008, .12, 'DISTANCE', 'Side to side'); S(p, 'Flat sides', 'Float', .25, 0, 1, 'FACTOR', '0 is oval, 1 has flat sides'); S(p, 'Curve', 'Float', 0., -1, 1, 'FACTOR', '0 is straight. Later axes have a curved handle'); S(p, 'Sideways bend', 'Float', 0., -.3, .3, 'DISTANCE', 'How far the far end leans to the left, or to the right if negative. For broad axes')
    p = I.new_panel('Head end'); S(p, 'Eye length', 'Float', .046, .006, .2, 'DISTANCE', 'Front to back, to match the hole in the head'); S(p, 'Eye width', 'Float', .019, .004, .1, 'DISTANCE', 'Side to side'); S(p, 'Eye point', 'Float', .3, 0, .8, 'FACTOR', 'How much the front of the hole narrows'); S(p, 'Eye depth', 'Float', .075, .005, .4, 'DISTANCE', 'How much of the handle is inside the head'); S(p, 'Stands out', 'Float', .003, 0, .1, 'DISTANCE', 'How far the end sticks out of the top of the head'); S(p, 'Shoulder', 'Float', .10, .005, .6, 'DISTANCE', 'How gradually it changes from the head end to the grip')
    p = I.new_panel('Far end'); S(p, 'Swell', 'Float', .25, 0, 1.5, 'FACTOR', 'A thicker end, so it does not slip out of the hand'); S(p, 'Swell length', 'Float', .07, .005, .5, 'DISTANCE'); S(p, 'End rounding', 'Float', .006, .0005, .05, 'DISTANCE')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different handle for each number')
    for n, d, tip in (('Unevenness', .4, 'Slightly wavy, from being shaped by hand'), ('Tool marks', .5, 'Long, shallow flats left by a drawknife'), ('Knocks', .35, 'Dents. More of them near the head'), ('Hand wear', .6, 'Polished where hands hold it'), ('Cracks', .25, 'Fine drying cracks at the ends. Hero only')): S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    p = I.new_panel('Materials'); S(p, 'Wood', 'Material'); S(p, 'End grain', 'Material'); S(p, 'Grain position', 'Float', .05, 0, 10, 'DISTANCE', 'Slides the wood picture around the handle, to choose which grain shows')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, cl, sw, pick, ease, gauss, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.sw, q.pick, q.ease, q.gauss, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = pick(lvl, 1., 0., 0.); mid = pick(lvl, 1., 1., 0.); Ln = gi['Length']; pi = math.pi
    # a grid, wrapped into a tube. s runs from the head end (0) to the far end
    nc = pick(lvl, 112., 20., 8.); cap = pick(lvl, 14., 4., 2.); nb = pick(lvl, mx(m('ROUND', div(Ln, .00095)), 60.), mx(m('ROUND', div(Ln, .011)), 16.), 16.); nr = add(nb, mul(cap, 2.))
    gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = 1.; gr.inputs[1].default_value = 1.; q.L(add(nr, 1.), gr.inputs[2]); q.L(add(nc, 1.), gr.inputs[3])
    px, py, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = m('ROUND', mul(add(px, .5), nr)); j = m('ROUND', mul(add(py, .5), nc))
    r1 = .0012; r2 = gi['End rounding']; at1 = cl(div(i, cap)); at2 = cl(div(sub(nr, i), cap)); fill = pick(lvl, .62, .5, .5)   # each end: flat first, then rounded over
    def end(t, r):
        a = mul(cl(div(sub(t, fill), sub(1., fill))), pi / 2); return cl(div(t, fill)), mul(r, sub(1., m('COSINE', a))), mul(r, sub(1., m('SINE', a)))
    f1, d1, in1 = end(at1, r1); f2, d2, in2 = end(at2, r2); body = cl(div(sub(i, cap), nb))
    # Background keeps more of its rows where the shape changes
    body = sw(mid, pick(m('ROUND', mul(body, 16.)), 0., .03, .06, .09, .115, .14, .17, .21, .27, .38, .52, .66, .78, .86, .92, .96, 1.), body)
    s = add(d1, sub(0., 0.), mul(body, sub(Ln, add(r1, r2)))); s = sw(q.lt(at2, .9999), s, sub(Ln, d2)); inset = add(in1, in2); part = mn(f1, f2)
    depth = add(gi['Eye depth'], gi['Stands out']); t = ease(s, depth, add(depth, gi['Shoulder'])); far = gauss(div(sub(Ln, s), mul(gi['Swell length'], .6)))
    settle = mul(ease(s, mul(depth, .9), depth), sub(1., t), .035)   # stands slightly proud, just under the head
    grow = add(1., mul(gi['Swell'], far), settle); hw = mul(sw(t, mul(gi['Eye length'], .5), mul(gi['Grip width'], .5)), grow); ht = mul(sw(t, mul(gi['Eye width'], .5), mul(gi['Grip thickness'], .5)), add(1., mul(gi['Swell'], far, .55), settle))
    a = mul(div(j, nc), 2 * pi); ca, sa = m('COSINE', a), m('SINE', a); pw = sub(1., mul(gi['Flat sides'], t, .45)); sq = lambda v, e: mul(m('SIGN', v), q.pw(q.ab(v), e))
    ex = mul(sq(ca, pw), hw); narrow = sub(1., mul(gi['Eye point'], sub(1., t), mul(add(ca, 1.), .5))); ey = mul(sq(sa, pw), ht, narrow)
    k1 = mul(part, mx(sub(1., div(inset, mul(hw, .9))), .02)); k2 = mul(part, mx(sub(1., div(inset, mul(ht, .9))), .02))
    geo, C = q.keep(gr.outputs[0], dict(s=s, x=mul(ex, k1), y=mul(ey, k2), ca=ca, sa=sa, a=a, part=part, t=t, i=i, far=far))
    s, x, y, t = C['s'], C['x'], C['y'], C['t']; at = (x, y, s); un = gi['Unevenness']; free = cl(mul(t, 3.))   # nothing may change where it has to fit the head
    u = div(s, Ln); bow = mul(gi['Curve'], Ln, .055, add(m('SINE', mul(sub(u, .12), 5.6)), mul(q.pw(u, 6.), 1.2)), ease(s, depth, add(depth, mul(Ln, .2)))); w = cl(div(sub(s, depth), sub(Ln, depth))); lean = mul(gi['Sideways bend'], div(sub(w, mul(.15, sub(1., m('EXPONENT', div(w, -.15))))), .85))   # leaves the head straight, then leans
    wob = mul(noise((s, 0., 0.), 5., 1., 4.), un, .0022, free)
    flats = q.cells((mul(C['ca'], .018), mul(C['sa'], .018), s), (.0085, .0085, .16), .1); marks = mul(sub(mul(flats, flats), .35), gi['Tool marks'], -.0024, free, mid)
    wave = mul(add(mul(noise(at, 26., 1., 7.), .0009), mul(noise(at, (200., 200., 12.), 2., 3.), .00018)), un, free, mid)
    spots = q.cells(at, .031, .05); spread = add(.45, mul(gauss(div(sub(s, mul(depth, 1.9)), .09)), .9)); hits = mul(cl(sub(1., div(spots, add(.05, mul(cl(noise(at, 19., 1., 13.)), .24, spread))))), gi['Knocks'], free, mid); hits = mul(hits, hits)
    grain = noise((x, y, s), (900., 900., 9.), 2., 23.); near = add(gauss(div(s, .035)), gauss(div(sub(Ln, s), .05))); crack = mul(q.ease(grain, .62, .80), cl(near), gi['Cracks'], hero, C['part'])
    push = add(marks, wave, mul(hits, -.0034), mul(crack, -.0007)); grip = add(gauss(div(sub(u, .86), .13)), mul(gauss(div(sub(u, .48), .2)), .75)); wear = cl(mul(gi['Hand wear'], add(mul(cl(grip), add(.75, mul(noise(at, 24., 2., 17.), .35))), mul(hits, .5))))
    outx, outy = add(mul(x, 1.), mul(C['ca'], push, C['part'])), add(y, mul(C['sa'], push, C['part']))
    z = sub(depth, s); z = sub(z, div(gi['Eye depth'], 2.))   # the middle of the head is at 0
    geo = q.move(geo, q.xyz(add(outx, bow, wob), add(outy, lean), z))
    rim = mul(sub(1., C['part']), 1.); isend = q.lt(q.on_face(C['part']), .985)
    around = mul(C['a'], mul(add(gi['Grip width'], gi['Grip thickness']), .25)); U = sw(isend, s, add(x, .17)); V = sw(isend, add(around, gi['Grain position']), add(y, .15))
    for n, v, ty, dom in (('UVMap', q.xyz(U, V, 0.), 'FLOAT2', 'CORNER'), ('wear', wear, 'FLOAT', 'POINT'), ('cavity', cl(add(crack, mul(hits, .45))), 'FLOAT', 'POINT')): geo = q.store(geo, n, v, ty, dom)
    n = q.N('GeometryNodeMergeByDistance'); q.L(geo, n.inputs[0]); n.inputs['Distance'].default_value = 4e-6; geo = n.outputs[0]
    n = q.N('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='FACE'); n.inputs['Name'].default_value = 'is_end'; geo2 = geo
    q.g.nodes.remove(n); geo = q.paint(q.paint(geo, 'Wood'), 'End grain', isend); q.finish(geo, q.gt(mid, .5), .9); menu.default_value = 'Hero'; return g
