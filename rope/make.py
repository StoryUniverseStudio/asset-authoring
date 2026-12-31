"""Builds the Rope node group: twisted strands that follow a curve."""
from shapes import group, join, new, PlainNodes, swap

NAME = 'Rope'
MATERIALS = {'Fibre': ((.36, .27, .16), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only


def curve_in(q):   # the curve this modifier sits on, if there is one
    d = q.N('GeometryNodeAttributeDomainSize', component='CURVE'); q.L(q.gi['Geometry'], d.inputs[0]); return q.gt(d.outputs['Point Count'], 1.)


def build():
    g, I, S = group('Rope')
    p = I.new_panel('Path'); S(p, 'Length', 'Float', 1., .01, 100, 'DISTANCE', 'Only used when the modifier is not on a curve'); S(p, 'Coil', 'Float', 0., 0, 5, 'DISTANCE', 'The width of the coil. 0 is straight. Only used when the modifier is not on a curve')
    p = I.new_panel('Rope'); S(p, 'Thickness', 'Float', .012, .001, .2, 'DISTANCE'); S(p, 'Strands', 'Int', 3, 2, 6); S(p, 'Twist', 'Float', 1., .2, 3, tip='How tightly the strands are twisted'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different rope for each number')
    p = I.new_panel('Wear'); S(p, 'Uneven', 'Float', .5, 0, 1, 'FACTOR', 'Thick and thin places'); S(p, 'Fuzz', 'Float', .5, 0, 1, 'FACTOR', 'Loose fibres. Hero only'); S(p, 'Frayed ends', 'Float', .4, 0, 1, 'FACTOR', 'How far the strands come apart at the ends'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Fibre', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); D = gi['Thickness']; tau = 6.283185; far = q.gt(lvl, 1.5)
    # the path: this object's own curve, or a straight or coiled one
    ln = q.N('GeometryNodeCurvePrimitiveLine'); q.L(q.xyz(gi['Length'], 0., 0.), ln.inputs['End']); coiled = q.gt(gi['Coil'], .001); rs = q.N('GeometryNodeResampleCurve'); q.L(ln.outputs[0], rs.inputs[0]); q.L(add(2., mul(coiled, m('ROUND', div(gi['Length'], mul(add(gi['Coil'], .01), .05))))), rs.inputs['Count'])
    f = q.N('GeometryNodeSplineParameter').outputs['Factor']; turns = div(gi['Length'], mul(mx(gi['Coil'], .001), .88 * 3.14159)); a = mul(f, turns, tau); lay = m('FLOOR', div(mul(f, turns), 4.)); part = m('FRACT', div(mul(f, turns), 4.)); up = m('MODULO', lay, 2.); inn = q.sw(up, part, sub(1., part))
    rad = sub(mul(gi['Coil'], .5), mul(D, 4.4, inn)); wob = lambda s: mul(noise((mul(f, turns), 0., 0.), 2.3, 2., s), D, .35); cz = add(mul(D, .55), mul(D, .86, add(lay, mul(ease(part, .9, 1.), 1.))), mul(q.ab(wob(13.)), .3))
    here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); pos = q.xyz(q.sw(coiled, here[0], mul(add(rad, wob(5.)), m('COSINE', a))), q.sw(coiled, 0., mul(add(rad, wob(9.)), m('SINE', a))), q.sw(coiled, mul(D, .5), cz)); own = q.move(rs.outputs[0], pos)
    path = swap(q, curve_in(q), own, gi['Geometry']); st = q.N('GeometryNodeSetSplineResolution'); q.L(path, st.inputs[0]); st.inputs['Resolution'].default_value = 24
    rs = q.N('GeometryNodeResampleCurve'); q.put('Length', rs.inputs['Mode']) if False else None; rs.inputs['Mode'].default_value = 'Length'; q.L(st.outputs[0], rs.inputs[0]); q.L(mul(D, pick(lvl, .11, .45, 2.2)), rs.inputs['Length'])
    nm = q.N('GeometryNodeSetCurveNormal'); nm.inputs['Mode'].default_value = 'Minimum Twist'; q.L(rs.outputs[0], nm.inputs[0]); geo = nm.outputs[0]
    # one copy of the path for each strand, wound round it
    du = q.N('GeometryNodeDuplicateElements', domain='SPLINE'); q.L(geo, du.inputs[0]); count = q.sw(far, gi['Strands'], 1.); q.L(count, du.inputs['Amount'])
    sp = q.N('GeometryNodeSplineParameter'); s = sp.outputs['Length']; sl = q.N('GeometryNodeSplineLength').outputs[0]; k = mul(du.outputs['Duplicate Index'], 1.); pitch = div(mul(D, 3.4), gi['Twist']); cy = q.N('GeometryNodeInputSplineCyclic').outputs[0]
    end = mul(sub(1., cy), sub(1., ease(mn(s, sub(sl, s)), 0., mul(D, 3.5)))); fr = mul(gi['Frayed ends'], end); near = tuple(div(c, D) for c in here); th = add(mul(div(s, pitch), tau), mul(div(k, count), tau), mul(fr, noise((k, mul(s, 0.), 0.), 3.1, 1., 21.), .9))
    R = mul(D, .268, sub(1., far), add(1., mul(fr, add(1.6, mul(noise((k, div(s, D), 0.), 1.7, 1., 27.), 1.2))))); sr = mul(D, q.sw(far, .245, .46), add(1., mul(gi['Uneven'], noise((div(s, D), mul(k, 7.), 0.), .35, 2., 31.), .16)), sub(1., mul(fr, .25)))
    N, T = q.N('GeometryNodeInputNormal').outputs[0], q.N('GeometryNodeInputTangent').outputs[0]
    def vec(op, *v):
        n = q.N('ShaderNodeVectorMath', operation=op)
        for i, c in enumerate(v): q.L(c, n.inputs['Scale'] if op == 'SCALE' and i == 1 else n.inputs[i])
        return n.outputs[0]
    off = vec('ADD', vec('SCALE', N, mul(R, m('COSINE', th))), vec('SCALE', vec('CROSS_PRODUCT', T, N), mul(R, m('SINE', th)))); geo, C = q.keep(du.outputs[0], dict(s=s, k=k, sr=sr, end=end)); sp2 = q.N('GeometryNodeSetPosition'); q.L(geo, sp2.inputs['Geometry']); q.L(off, sp2.inputs['Offset']); nm = q.N('GeometryNodeSetCurveNormal'); nm.inputs['Mode'].default_value = 'Minimum Twist'; q.L(sp2.outputs[0], nm.inputs[0])
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); ci.inputs['Radius'].default_value = 1.; q.L(pick(lvl, 30., 8., 5.), ci.inputs['Resolution']); pr, P = q.keep(ci.outputs[0], dict(v=q.N('GeometryNodeSplineParameter').outputs['Factor']))
    cm = q.N('GeometryNodeCurveToMesh'); q.L(nm.outputs[0], cm.inputs['Curve']); q.L(pr, cm.inputs['Profile Curve']); cm.inputs['Fill Caps'].default_value = True; q.L(C['sr'], cm.inputs['Scale']); geo = cm.outputs[0]
    # yarns: fine ridges that wind the other way
    yarn = mul(add(mul(P['v'], 7.), mul(div(C['s'], pitch), -2.3), mul(noise((div(C['s'], D), mul(C['k'], 5.), 0.), .8, 2., 41.), .12)), tau); ridge = q.ab(m('COSINE', mul(yarn, .5))); hero = q.lt(lvl, .5); fine = noise(near, (5.), 3., 47.)
    n = q.N('GeometryNodeSetPosition'); q.L(geo, n.inputs['Geometry']); q.L(vec('SCALE', q.N('GeometryNodeInputNormal').outputs[0], mul(C['sr'], hero, sub(add(mul(q.pw(ridge, .6), .24), mul(fine, .035)), .15))), n.inputs['Offset']); geo = n.outputs[0]
    fc = q.N('GeometryNodeInputMeshFaceArea') if False else None; big = add(div(noise(near, .09, 3., 53.), 2.), .5); geo = q.store(geo, 'UVMap', q.xyz(C['s'], mul(P['v'], C['sr'], tau), 0.), 'FLOAT2', 'CORNER')
    for name, v in dict(cavity=mul(hero, q.pw(sub(1., ridge), 2.)), grime=mul(gi['Dirt'], ease(big, .3, .75)), wear=mul(gi['Dirt'], ease(sub(1., big), .5, .85), .7)).items(): geo = q.store(geo, name, v)
    # loose fibres: thin, bent, closed slivers
    ds = q.N('GeometryNodeDistributePointsOnFaces'); q.L(geo, ds.inputs['Mesh']); q.L(mul(gi['Fuzz'], hero, div(7., mul(D, D))), ds.inputs['Density']); q.L(gi['Seed'], ds.inputs['Seed']); ha = q.N('GeometryNodeMeshCone'); ha.inputs['Vertices'].default_value = 3; ha.inputs['Side Segments'].default_value = 5; ha.inputs['Radius Top'].default_value = .004; ha.inputs['Radius Bottom'].default_value = .011; ha.inputs['Depth'].default_value = 1.
    z = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); hair = q.move(ha.outputs[0], q.xyz(add(z[0], mul(z[2], z[2], .38)), z[1], mul(z[2], sub(1., mul(z[2], .2))))); io = q.N('GeometryNodeInstanceOnPoints'); q.L(ds.outputs[0], io.inputs['Points']); q.L(hair, io.inputs['Instance'])
    def each(i, a, b):
        n = q.N('FunctionNodeRandomValue', data_type='FLOAT'); w = [v for v in n.inputs if v.type == 'VALUE']; w[0].default_value, w[1].default_value = a, b; q.L(add(mul(gi['Seed'], 31.), i), n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    al = q.N('FunctionNodeAlignRotationToVector', axis='Z'); q.L(vec('ADD', ds.outputs['Normal'], q.xyz(each(1., -1.3, 1.3), each(2., -1.3, 1.3), each(3., -1.3, 1.3))), al.inputs['Vector']); ro = q.N('FunctionNodeRotateRotation', rotation_space='LOCAL'); q.L(al.outputs[0], ro.inputs[0]); eu = q.N('FunctionNodeEulerToRotation'); q.L(q.xyz(0., 0., each(4., 0., tau)), eu.inputs[0]); q.L(eu.outputs[0], ro.inputs[1]); q.L(ro.outputs[0], io.inputs['Rotation']); hs = mul(D, add(.10, mul(q.pw(each(5., 0., 1.), 3.), .42))); q.L(q.xyz(mul(D, .32), mul(D, .32), hs), io.inputs['Scale'])
    re = q.N('GeometryNodeRealizeInstances'); q.L(io.outputs[0], re.inputs[0]); fz = q.store(re.outputs[0], 'UVMap', q.xyz(here[0], here[1], 0.), 'FLOAT2', 'CORNER'); fz = q.store(fz, 'cavity', mul(here[0], 0.))
    q.finish(q.paint(join(q, geo, fz), 'Fibre'), q.gt(D, 0.), 1.2); menu.default_value = 'Hero'; return g
