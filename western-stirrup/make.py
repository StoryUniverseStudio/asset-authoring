"""Builds the Western stirrup node group: a wide stirrup covered in sewn leather."""
import math
from shapes import group, join, new, Nodes, swap

NAME = 'Western stirrup'
MATERIALS = {'Leather': ((.235, .115, .054), 0, .5), 'Thread': ((.86, .84, .78), 0, .8)}   # socket: (base colour, metallic, roughness), plain placeholders only


SHAPE = [(0, 0), (.030, -.004), (.052, -.035), (.064, -.085), (.070, -.135), (.055, -.158), (0, -.162), (-.055, -.158), (-.070, -.135), (-.064, -.085), (-.052, -.035), (-.030, -.004)]   # (y, z), from the top, round


def path(n=97):   # evenly spaced round the loop: y, z, and the direction outwards
    m = len(SHAPE); P = []
    for k in range(960):
        t = k / 960 * m; i = int(t); f = t - i; a, b, c, d = (SHAPE[(i + j) % m] for j in (-1, 0, 1, 2)); P.append(tuple(q + .5 * f * (r - p + f * (2 * p - 5 * q + 4 * r - s + f * (3 * (q - r) + s - p))) for p, q, r, s in zip(a, b, c, d)))
    P.append(P[0]); L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    out = []; j = 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < 959 and L[j + 1] < s: j += 1
        a, b = P[j], P[j + 1]; f = (s - L[j]) / (L[j + 1] - L[j]); p0, p1 = P[(j - 3) % 960], P[(j + 4) % 960]; l = math.dist(p0, p1); out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, -(p1[1] - p0[1]) / l, (p1[0] - p0[0]) / l))
    return out, L[-1]


def build():
    g, I, S = group('Western stirrup')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .14, .09, .22, 'DISTANCE', 'Across the widest part'); S(p, 'Height', 'Float', .162, .1, .25, 'DISTANCE'); S(p, 'Top width', 'Float', .052, .02, .12, 'DISTANCE', 'Front to back, where the strap goes'); S(p, 'Tread width', 'Float', .076, .03, .16, 'DISTANCE', 'Front to back, under the foot'); S(p, 'Thickness', 'Float', .015, .006, .04, 'DISTANCE')
    p = I.new_panel('Sewing'); S(p, 'Stitch', 'Float', .0062, .003, .03, 'DISTANCE', 'From one stitch to the next'); S(p, 'Stitch inset', 'Float', .006, .002, .02, 'DISTANCE', 'From the edge')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number'); S(p, 'Creases', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Edge wear', 'Float', .6, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Leather', 'Material'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); here = sep(q.here())
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(here[0], 0.), v))
        return q.paint(geo, mat)
    F, LEN = path(); sy, sz, T = div(gi['Width'], .14), div(gi['Height'], .162), mul(gi['Thickness'], .5); half = lambda f: mul(.5, q.sw(ease(curve(f, [-p[1] / .162 for p in F]), .25, .95), gi['Top width'], gi['Tread width']))
    def at(f, across, out): y, z, ny, nz = (curve(f, [p[k] for p in F]) for k in range(4)); return xyz(across, add(mul(y, sy), mul(ny, out)), add(mul(z, sz), mul(nz, out)))
    ci = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 300., 72., 20.), ci.inputs['Resolution']); pr = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(pick(lvl, 72., 20., 8.), pr.inputs['Resolution']); fac = q.N('GeometryNodeSplineParameter').outputs['Factor']; c1, C1 = q.keep(ci.outputs[0], dict(f=fac)); c2, C2 = q.keep(pr.outputs[0], dict(b=mul(add(fac, .5 / 8), math.tau))); cm = q.N('GeometryNodeCurveToMesh'); q.L(c1, cm.inputs[0]); q.L(c2, cm.inputs[1]); f, b = C1['f'], C2['b']
    c, s = cos(b), sin(b); e = q.pw(add(q.pw(q.ab(c), 5.), q.pw(q.ab(s), 5.)), -.2); w = half(f); across, out = mul(c, e, w), mul(s, e, T); edge = sub(w, q.ab(across)); press = mul(hero, q.gauss(div(sub(edge, gi['Stitch inset']), .0011)), q.gt(q.ab(out), mul(T, .8))); wrap = mul(gi['Creases'], close, add(mul(noise((mul(f, LEN), across, 0.), 30., 3., 5.), .0006), mul(noise((mul(f, LEN), across, 0.), (120., 14., 1.), 2., 7.), .00025)))
    geo = q.move(cm.outputs[0], at(f, across, add(out, mul(m('SIGN', out), sub(wrap, mul(press, .0005)))))); foot = q.gauss(div(sub(f, .5), .10)); uf = mul(f, LEN); p = (uf, across, m('SIGN', out))
    geo = dress(geo, 'Leather', uf, add(across, mul(q.lt(out, 0.), .4)), edge=mul(sub(1., ease(edge, .0005, .004)), .6), wear=mul(gi['Edge wear'], cl(add(mul(foot, .9), mul(sub(1., ease(edge, .001, .010)), .6)))), grime=mul(gi['Dirt'], cl(add(.2, mul(noise(p, 16., 4., 11.), .4), mul(foot, .5)))), cavity=mul(press, .5), tone=q.rnd(31)); geo = q.flip(geo) if FLIP else geo
    cb = q.N('GeometryNodeMeshCube'); cb.inputs[0].default_value = (1., 1., 1.); q.L(pick(lvl, 5., 2., 2.), cb.inputs[1]); q.L(pick(lvl, 4., 2., 2.), cb.inputs[2]); q.L(pick(lvl, 3., 2., 2.), cb.inputs[3]); rx = sub(1., mul(here[0], here[0], 3.)); one = q.move(cb.outputs[0], xyz(here[0], mul(here[1], add(.4, mul(rx, .6))), mul(here[2], add(.5, mul(rx, .5)), m('SQRT', mx(sub(1., mul(here[1], here[1], 2.6)), .1))))); rows = []
    for side in (-1., 1.):   # along both edges, on the outside
        ci = q.N('GeometryNodeCurvePrimitiveCircle'); ci.inputs['Resolution'].default_value = 400; line, N_ = q.keep(ci.outputs[0], dict(f=fac)); f = N_['f']; line = q.move(line, at(f, mul(side, sub(half(f), gi['Stitch inset'])), add(T, .0001))); out = xyz(0., curve(f, [p[2] for p in F]), curve(f, [p[3] for p in F])); line, H_ = q.hold(line, N=out); cp = q.N('GeometryNodeCurveToPoints', mode='LENGTH'); q.L(line, cp.inputs[0]); q.L(gi['Stitch'], cp.inputs['Length'])
        r = q.N('FunctionNodeAlignRotationToVector', axis='X'); q.L(cp.outputs['Tangent'], r.inputs['Vector']); r2 = q.N('FunctionNodeAlignRotationToVector', axis='Z', pivot_axis='X'); q.L(r.outputs[0], r2.inputs['Rotation']); q.L(H_['N'], r2.inputs['Vector']); i = q.N('GeometryNodeInstanceOnPoints'); q.L(cp.outputs[0], i.inputs['Points']); q.L(one, i.inputs['Instance']); q.L(r2.outputs[0], i.inputs['Rotation']); q.L(xyz(mul(gi['Stitch'], .74), .0017, .0022), i.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(i.outputs[0], r.inputs[0]); rows.append(swap(q, close, None, dress(r.outputs[0], 'Thread', here[1], here[2], grime=mul(gi['Dirt'], .6))))
    q.finish(join(q, geo, *rows), q.gt(T, 0.), 1.1); menu.default_value = 'Hero'; return g


FLIP = True
