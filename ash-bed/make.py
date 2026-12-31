"""Builds the Ash bed node group: a low heap of ash with bits of charcoal in it."""
from shapes import group, new, PlainNodes

NAME = 'Ash bed'
MATERIALS = {'Ash': ((.45, .44, .43), 0, 1), 'Charcoal': ((.02, .02, .02), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Ash bed')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .7, .05, 10, 'DISTANCE'); S(p, 'Width', 'Float', .66, .05, 10, 'DISTANCE'); S(p, 'Height', 'Float', .035, .002, 1, 'DISTANCE', 'How high the middle is heaped')
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different heap for each number'); S(p, 'Uneven edge', 'Float', .5, 0, 1, 'FACTOR', 'How far the outline wanders from an oval'); S(p, 'Lumps', 'Float', .5, 0, 1, 'FACTOR', 'Soft mounds and dips'); S(p, 'Hollow', 'Float', 0., 0, 1, 'FACTOR', 'Sinks the middle, as if raked out or rained on')
    p = I.new_panel('Charcoal'); S(p, 'Bits', 'Float', .5, 0, 1, 'FACTOR', 'How many pieces of charcoal. None at Background'); S(p, 'Bit size', 'Float', .016, .003, .1, 'DISTANCE', 'The biggest ones')
    p = I.new_panel('Edge'); S(p, 'Soot', 'Float', .8, 0, 1, 'FACTOR', 'Blackens the outer part'); S(p, 'Fade', 'Float', .5, .02, 1, 'FACTOR', 'How much of the edge thins out and lets the ground show')
    p = I.new_panel('Materials'); S(p, 'Ash', 'Material'); S(p, 'Charcoal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); mid = pick(lvl, 1., 1., 0.); hx, hy = mul(gi['Length'], .5), mul(gi['Width'], .5); mean = mul(add(gi['Length'], gi['Width']), .5)
    def surface(u, v):   # u, v inside a circle of radius 1. Gives the place on top of the heap
        r = m('SQRT', add(mul(u, u), mul(v, v))); a, b = div(u, mx(r, 1e-5)), div(v, mx(r, 1e-5)); out = sub(1., mul(gi['Uneven edge'], add(.13, mul(noise((a, b, 0.), 1.3, 3., 3.), .15)))); x, y = mul(u, out, hx), mul(v, out, hy); rel = (div(x, mean), div(y, mean), 0.)
        foot = div(r, sub(1., mul(gi['Fade'], .55))); heap = q.pw(sub(1., mul(foot, foot)), 1.3); dip = mul(gi['Hollow'], q.gauss(mul(r, 1.9)), .85); lumps = mul(add(mul(noise(rel, 4.5, 3., 11.), .55), mul(noise(rel, 13., 3., 17.), .22)), gi['Lumps'])
        z = mul(gi['Height'], add(heap, mul(heap, lumps), mul(heap, dip, -1.))); fine = mul(add(mul(noise((x, y, 0.), 70., 4., 23.), .0011), mul(noise((x, y, 0.), 260., 3., 29.), .0004)), ease(sub(1., r), 0., .2), mid); return x, y, add(mx(z, 0.), fine, .0012), r, rel
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (2., 2., 1.); n = pick(lvl, cl(m('ROUND', mul(mean, 560.)), 80., 400.), 34., 9.); q.L(n, cu.inputs[1]); q.L(n, cu.inputs[2]); cu.inputs[3].default_value = 2
    px, py, pz = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); ln = mx(m('SQRT', add(mul(px, px), mul(py, py))), 1e-6); k = div(mx(q.ab(px), q.ab(py)), ln); geo, C = q.keep(cu.outputs[0], dict(u=mul(px, k), v=mul(py, k), top=q.gt(pz, 0.)))
    x, y, z, r, rel = surface(C['u'], C['v']); geo, E = q.keep(geo, dict(r=r, top=C['top'], w=noise(rel, 7., 4., 37.))); geo = q.move(geo, q.xyz(x, y, q.sw(C['top'], mul(mul(mean, -.02), add(.4, mul(sub(1., r), .6))), z)))
    edge = add(E['r'], mul(E['w'], .10)); fade = mx(ease(edge, sub(1., gi['Fade']), 1.), q.lt(E['top'], .5)); soot = mul(gi['Soot'], ease(add(edge, mul(E['w'], .22)), .30, .72))
    pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    def finishing(geo, vals):
        geo = q.store(geo, 'UVMap', q.xyz(pos[0], pos[1], 0.), 'FLOAT2', 'CORNER')
        for name, v in vals.items(): geo = q.store(geo, name, v)
        return geo
    zero = mul(E['r'], 0.); geo = q.paint(finishing(geo, dict(fade=fade, soot=soot, cavity=zero)), 'Ash')
    # charcoal: the same number of pieces at Hero and Standard, in the same places
    ix = q.N('GeometryNodeInputIndex').outputs[0]
    def each(i, a, b):   # a random number for each piece
        n = q.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value, f[1].default_value = a, b; q.L(ix, n.inputs['ID']); q.L(add(mul(gi['Seed'], 31.), i), n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    rr, an = mul(m('SQRT', each(1., 0., 1.)), .82), each(2., 0., 6.2832); bx, by, bz, _, _ = surface(mul(rr, m('COSINE', an)), mul(rr, m('SINE', an))); pts = q.N('GeometryNodePoints'); q.L(m('ROUND', mul(gi['Bits'], 420., mid)), pts.inputs['Count']); q.L(q.xyz(bx, by, bz), pts.inputs['Position'])
    bit = q.N('GeometryNodeMeshCube'); bit.inputs[0].default_value = (1., .62, .5); [q.L(pick(lvl, 9., 2., 2.), bit.inputs[i]) for i in (1, 2, 3)]; inst = q.N('GeometryNodeInstanceOnPoints'); q.L(pts.outputs[0], inst.inputs['Points']); q.L(bit.outputs[0], inst.inputs['Instance'])
    eu = q.N('FunctionNodeEulerToRotation'); q.L(q.xyz(each(3., -.5, .5), each(4., -.5, .5), each(5., 0., 6.2832)), eu.inputs[0]); q.L(eu.outputs[0], inst.inputs['Rotation']); sz = mul(gi['Bit size'], add(.13, mul(q.pw(each(6., 0., 1.), 4.), .84))); q.L(q.xyz(sz, mul(sz, each(7., .6, 1.2)), mul(sz, each(8., .6, 1.2))), inst.inputs['Scale'])
    inst2 = q.keep(inst.outputs[0], dict(s=sz), 'INSTANCE') if False else None; real = q.N('GeometryNodeRealizeInstances'); q.L(inst.outputs[0], real.inputs[0]); s = gi['Bit size']; at = tuple(div(c, s) for c in pos)
    bits = q.move(real.outputs[0], q.xyz(*(add(c, mul(noise(at, 2.2, 2., 41. + i * 7), s, .10)) for i, c in enumerate(pos)))); crack = ease(noise(at, (3., 7., 7.), 2., 71.), .15, .6); bits = q.paint(finishing(bits, dict(fade=mul(pos[0], 0.), soot=mul(pos[0], 0.), cavity=crack)), 'Charcoal')
    j = q.N('GeometryNodeJoinGeometry'); q.L(bits, j.inputs[0]); q.L(geo, j.inputs[0]); q.finish(j.outputs[0], q.gt(mid, -1.), .8); menu.default_value = 'Hero'; return g
