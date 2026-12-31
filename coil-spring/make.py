"""Builds the Coil spring node group: a wire wound into coils, with hooks, plain ends or squared ends."""
import math
from shapes import group, new, Nodes

NAME = 'Coil spring'
MATERIALS = {'Metal': ((.45, .45, .46), 1, .35)}   # socket: (base colour, metallic, roughness), plain placeholders only


ENDS = ('Hooks', 'Plain', 'Squared')


def build():
    g, I, S = group('Coil spring')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .060, .002, 3., 'DISTANCE', 'Over everything, along X'); S(p, 'Width', 'Float', .016, .0015, .5, 'DISTANCE', 'Across the outside of the coils'); S(p, 'Wire width', 'Float', .0025, .0001, .05, 'DISTANCE'); S(p, 'Coils', 'Int', 9, 1, 200, tip='Turns of the wire, without the hooks. They are never closer than the wire is thick'); S(p, 'Left-handed', 'Bool', False)
    p = I.new_panel('Ends'); ends = S(p, 'Ends', 'Menu'); S(p, 'Hook opening', 'Float', .15, 0., .8, 'FACTOR', 'How much of each hook is left open'); S(p, 'Hook turn', 'Float', 0., -7., 7., 'ANGLE', 'Turns the hook at the +X end')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR', 'Rubbed where the hooks pull, and on the outside of the coils'); S(p, 'Bend', 'Float', 0., -1.5, 1.5, 'ANGLE', 'Bends the whole spring')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; kind = q.choose('Ends', ENDS); ends.default_value = 'Hooks'; pi = math.pi; cos, sin = (lambda v: q.m('COSINE', v)), (lambda v: q.m('SINE', v)); fine = lambda *v: q.pick(lvl, *v)
    hook, square = q.m('COMPARE', kind, 0., .1), q.m('COMPARE', kind, 2., .1); w = gi['Wire width']; R = q.mx(sub(mul(gi['Width'], .5), mul(w, .5)), mul(w, .6)); n = q.mx(q.m('ROUND', mul(gi['Coils'], 1.)), 1.); loop = mul(R, .93)
    body = q.mx(sub(gi['Length'], add(w, mul(hook, loop, 4.))), mul(n, w, 1.03)); half = mul(body, .5)
    # the path. `a` runs over the coils in turns, and past each end it goes round the hook
    each = fine(40., 14., 7.); steps = add(q.m('ROUND', mul(add(n, mul(hook, 2.5)), each)), 1.); line = q.N('GeometryNodeCurvePrimitiveLine'); line.inputs[1].default_value = (1., 0., 0.); rs = q.N('GeometryNodeResampleCurve'); q.L(line.outputs[0], rs.inputs[0]); q.L(steps, rs.inputs['Count'])
    f = div(q.index(), sub(steps, 1.)); turns = sub(mul(f, add(n, mul(hook, 2.5))), mul(hook, 1.25)); a = q.cl(turns, 0., 1e6); a = q.mn(a, n); hand = sub(1., mul(gi['Left-handed'], 2.)); ang = mul(a, 2 * pi)
    t = div(a, n); tight = mul(q.mn(w, div(body, n)), 1.02); inner = q.mx(sub(n, 2.), .01); flat = sw(q.gt(a, 1.), mul(a, tight), sw(q.gt(a, sub(n, 1.)), add(tight, mul(div(sub(a, 1.), inner), sub(body, mul(tight, 2.)))), sub(body, mul(sub(n, a), tight)))); along = sw(mul(square, q.gt(n, 2.5)), mul(t, body), flat)
    helix = (sub(along, half), mul(R, sin(ang), hand), mul(R, cos(ang), -1.)); past = [q.cl(mul(turns, -1.), 0., 2.), q.cl(sub(turns, n), 0., 2.)]; P = list(helix)
    for e, sign in enumerate((-1., 1.)):   # each hook is a circle on the axis, standing across the end of the coils
        g0 = 0. if e == 0 else mul(n, 2 * pi); go = q.mn(div(past[e], 1.25), 1.); cx = add(half, loop)
        # start on the coil at the bottom, cross to the axis, then go round
        bend = q.ease(go, 0., .30); th = mul(go, 2 * pi, sub(1., mul(gi['Hook opening'], .8))); ox = sub(cx, mul(loop, cos(th))); oz = mul(loop, sin(th), -1.); px = add(mul(sub(1., bend), add(half, mul(past[e], w, 1.))), mul(bend, ox)); pz = add(mul(sub(1., bend), mul(R, -1., cos(mul(past[e], 2 * pi)))), mul(bend, oz)); py = mul(sub(1., bend), R, sin(mul(past[e], 2 * pi)), sign, hand)
        tw = gi['Hook turn'] if e else 0.; base = mul(g0, hand) if e else 0.; an = add(base, tw); y2, z2 = sub(mul(py, cos(an)), mul(pz, sin(an))), add(mul(py, sin(an)), mul(pz, cos(an))); on = mul(hook, q.gt(past[e], 0.)); P = [sw(on, old, new) for old, new in zip(P, (mul(px, sign), y2, z2))]
    geo = q.move(rs.outputs[0], q.xyz(*P)); bl = q.N('GeometryNodeBlurAttribute', data_type='FLOAT_VECTOR'); q.L(q.here(), bl.inputs['Value'] if 'Value' in bl.inputs else bl.inputs[0]); q.L(fine(5., 1., 0.), bl.inputs['Iterations']); near = mul(hook, q.gt(q.mx(q.gt(add(past[0], past[1]), 0.), q.mx(q.lt(a, .12), q.gt(a, sub(n, .12)))), .5)); q.put(near, bl.inputs['Weight']); geo = q.move(geo, bl.outputs[0])
    wear = q.cl(add(mul(q.gt(add(past[0], past[1]), .45), hook, .9), .18)); geo, C = q.keep(geo, dict(rub=wear))
    # a round wire along the path
    rows, cols = add(steps, 5.), fine(16., 8., 5.); gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(add(rows, 1.), gr.inputs[2]); q.L(add(cols, 1.), gr.inputs[3]); x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = q.m('ROUND', mul(add(x, .5), rows)); j = q.m('ROUND', mul(add(y, .5), cols)); ph = mul(div(q.m('MODULO', j, cols), cols), 2 * pi)
    k = q.cl(sub(i, 3.), 0., sub(steps, 1.)); cap = q.mx(sub(3., i), sub(i, sub(rows, 3.))); cap = q.cl(cap, 0., 3.); r = mul(w, .5, q.pick(cap, 1., .98, .82, 0.)); out = mul(w, .5, q.pick(cap, 0., .06, .16, .16)); fac = div(k, sub(steps, 1.))
    sc = q.N('GeometryNodeSampleCurve', mode='FACTOR', data_type='FLOAT', use_all_curves=False); q.L(geo, sc.inputs[0]); q.L(C['rub'], sc.inputs['Value']); q.L(fac, sc.inputs['Factor']); at, tan, nor = sc.outputs['Position'], sc.outputs['Tangent'], sc.outputs['Normal']; rub = next(o for o in sc.outputs if o.name == 'Value' and o.enabled); lc = q.N('GeometryNodeCurveLength'); q.L(geo, lc.inputs[0]); long = lc.outputs[0]
    bi = q.vm('CROSS_PRODUCT', tan, nor); side = sub(mul(q.gt(i, mul(rows, .5)), 2.), 1.); pos = q.vm('ADD', q.vm('ADD', at, q.vm('SCALE', tan, scale=mul(out, side))), q.vm('ADD', q.vm('SCALE', nor, scale=mul(r, cos(ph))), q.vm('SCALE', bi, scale=mul(r, sin(ph), -1.))))
    px, py, pz = q.sep(pos); bb = gi['Bend']; safe = sw(q.lt(q.ab(bb), .001), bb, .001); rad = div(gi['Length'], safe); an = div(px, rad); bent = q.xyz(mul(sub(rad, pz), sin(an)), py, sub(rad, mul(sub(rad, pz), cos(an)))); pos = q.vm('ADD', q.vm('SCALE', pos, scale=q.lt(q.ab(bb), .001)), q.vm('SCALE', bent, scale=sub(1., q.lt(q.ab(bb), .001))))
    geo, K = q.keep(gr.outputs[0], dict(u=add(mul(fac, long), mul(out, side)), v=mul(div(j, cols), pi, w), rub=rub, out=q.pick(cap, 1., 1., .4, .2))); geo = q.move(geo, pos); geo = q.store(geo, 'UVMap', q.xyz(add(K['u'], q.rnd(21, 0., 3.)), add(K['v'], q.rnd(22, 0., 3.)), 0.), 'FLOAT2', 'CORNER'); geo = q.store(geo, 'wear', q.cl(mul(K['rub'], gi['Edge wear'], add(.7, mul(.5, q.noise(q.sep(q.here()), 300., 2.))))))
    md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-7; q.L(geo, md.inputs[0]); q.finish(q.paint(md.outputs[0], 'Metal'), q.gt(fine(1., 1., 0.), .5), 1.2); return g
