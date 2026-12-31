"""Builds the Mini blind node group: a blind of thin curved slats that tilt and stack."""
import math
from shapes import boxer, common, end, group, join, new, points, ready, tube

NAME = 'Mini blind'
MATERIALS = {'Slats': ((0.75, 0.74, 0.71), 0, 0.5), 'Rails': ((0.75, 0.74, 0.71), 0, 0.5), 'Cords': ((0.75, 0.74, 0.71), 0, 0.5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Mini blind'); d = 'DISTANCE'
    S(None, 'Width', 'Float', 1.40, .2, 4., d); S(None, 'Height', 'Float', 1.20, .2, 4., d, 'All the way down'); S(None, 'Lowered', 'Float', 1., .0, 1., 'FACTOR'); S(None, 'Tilt', 'Float', .5, -1.35, 1.35, 'ANGLE', '0 is level, and lets in the most light'); S(None, 'Slat width', 'Float', .025, .01, .1, d); S(None, 'Slat spacing', 'Float', .0205, .008, .1, d); S(None, 'Bent slats', 'Float', .25, 0., 1., 'FACTOR', 'Kinks from years of use')
    menu = common(I, S, ('Slats', 'Rails', 'Cords'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H, sp, wd = gi['Width'], gi['Height'], gi['Slat spacing'], gi['Slat width']; hw = mul(W, .5); n = q.mx(q.m('FLOOR', div(sub(H, .055), sp)), 1.); drop = q.mx(sub(H, .055), .01); stack = .0022; down = add(mul(n, stack), mul(gi['Lowered'], sub(drop, mul(n, stack))))
    ln = q.N('GeometryNodeMeshLine'); ln.inputs['Offset'].default_value = (0., 0., 0.); q.L(n, ln.inputs['Count']); i = add(q.index(), .5); free = mul(i, sp); held = sub(down, mul(sub(n, i), stack)); z = q.mn(free, held); hung = q.ease(sub(held, free), -.004, .02); rn = q.N('FunctionNodeRandomValue', data_type='FLOAT'); q.L(q.index(), rn.inputs['ID']); q.L(gi['Seed'], rn.inputs['Seed']); r = [s for s in rn.outputs if s.type == 'VALUE'][0]
    pts, P = q.keep(ln.outputs[0], dict(z=z, a=add(mul(gi['Tilt'], hung), mul(sub(r, .5), .05, hung)), r=r, h=hung)); c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); q.L(fine(60., 24., 2.), c.inputs['Vertices X']); q.L(fine(9., 5., 3.), c.inputs['Vertices Y']); one, U = q.hold(c.outputs[0], u=q.here()); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, ins.inputs['Points']); q.L(one, ins.inputs['Instance']); rl = q.N('GeometryNodeRealizeInstances'); q.L(ins.outputs[0], rl.inputs[0]); ux, uy, uz = q.sep(U['u'])
    kinkx = sub(mul(q.m('FRACT', mul(P['r'], 17.3)), 1.8), .9); kink = mul(q.gt(P['r'], sub(1., mul(gi['Bent slats'], .4))), mid, q.gauss(div(sub(ux, kinkx), .035)), .55, P['h']); a = add(P['a'], kink); y, zz = mul(uy, wd, .5), add(mul(sub(1., mul(uy, uy)), wd, .085), mul(uz, .00016), mul(kink, -.005)); co, si = q.m('COSINE', a), q.m('SINE', a); slats = q.move(rl.outputs[0], q.xyz(mul(ux, sub(hw, .004)), sub(mul(y, co), mul(zz, si)), sub(add(mul(y, si), mul(zz, co)), add(P['z'], .038)))); slats = q.paint(q.store(q.store(slats, 'UVMap', q.xyz(add(mul(ux, hw), P['r']), add(y, mul(P['r'], 9.)), 0.), 'FLOAT2', 'CORNER'), 'wear', q.cl(mul(q.pw(q.ab(uy), 8.), gi['Edge wear']))), 'Slats')
    foot = mul(add(down, .046), -1.); rails = [box((mul(hw, -1.), hw), (-.0135, .0135), (-.028, 0.), .001, 'Rails'), box((sub(.003, hw), sub(hw, .003)), (mul(wd, -.48), mul(wd, .48)), (sub(foot, .009), foot), .003, 'Rails')]; cords = []
    for x in (-.78, 0., .78):
        for y_ in (-.54, .54): cords.append(q.paint(tube(q, points(q, 2., 0, 0, 0, lambda i, x=x, y_=y_: (mul(hw, x), mul(wd, y_), sw(q.gt(i, .5), -.026, sub(foot, .003)))), .0006, fine(6., 5., 3.)), 'Cords'))
    wand = q.paint(tube(q, points(q, 2., 0, 0, 0, lambda i: (mul(hw, -.86), sub(-.018, mul(i, .012)), sw(q.gt(i, .5), -.022, mul(H, -.62)))), .0038, 6.), 'Rails'); geo = join(q, slats, *rails, *cords, wand)
    end(q, geo); return g
