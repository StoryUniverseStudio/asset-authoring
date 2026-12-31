"""Builds the Eyelash node group: upper and lower lashes for both eyes."""
from human.files import offer
from human.on_body import body, few, hairs, rnd, scaled, start, store
from human.sums import X

NAME = 'Eyelash'


def eyelash():
    t, q = start('Eyelash'); S = t.setting
    S('Upper lashes', 'Int', 150, 0, 300, tip='For each eye'); S('Lower lashes', 'Int', 80, 0, 300); S('Length', 'Float', .0088, .002, .016, 'DISTANCE', 'Of the longest upper lash'); S('Curl', 'Float', 1., 0, 2, 'FACTOR'); S('Hair width', 'Float', .00010, .00002, .0003, 'DISTANCE'); S('Seed', 'Int', 1, 0, 1000); S('Hair', 'Material')
    skin = store(t, body(t), 'out', t.node('GeometryNodeInputNormal')); join = t.g.nodes.new('GeometryNodeJoinGeometry')
    for k, (line, sign, long, lean, count) in enumerate((('lash upper', 1., 1., .55, 'Upper lashes'), ('lash lower', -1., .52, .75, 'Lower lashes'))):
        c = t.node('GeometryNodeMeshToCurve', {'Mesh': skin, 'Selection': t.attr(line, 'BOOLEAN')}); c = t.node('GeometryNodeResampleCurve', {'Curve': c, 'Count': few(t, q, t[count])}); pts = t.node('GeometryNodeCurveToPoints', {'Curve': c}, 0, mode='EVALUATED')
        x, y, z = q.split(t.attr('rest')); s = q.math('SIGN', x); u = (q.abs(x) - 17.) / 25.; seed = X(q, t['Seed']) * 10. + 100. * k; r = lambda n, lo=-1., hi=1.: rnd(q, (seed + n).s, lo, hi)
        some = q.ramp(u, .06, .14) if k == 0 else q.ramp(u, .16, .24)   # none by the nose. They shrink away, because removing any would renumber the rest and make them flicker
        clump = q.noise(q.xyz(u * 9., s * 3. + seed, 1.), 1., 1.) - .5; fan = (u - .42) * 1.15 + r(1) * .16 + clump * 1.5
        n = q.split(t.attr('out')); face = t.xyz(0., -1., 0.); base = t.v('NORMALIZE', t.add(scaled(t, t.attr('out'), .55), t.scale(face, .8), q.xyz(s * fan, 0., sign * lean * .3 + r(2) * .07).s))
        pts = store(t, pts, 'root', t.add(t.node('GeometryNodeInputPosition'), q.xyz(0., r(3, 0., .00045), sign * r(4, 0., .00025)).s)); pts = store(t, pts, 'way', base); pts = store(t, pts, 'out', q.xyz(s * fan * .3, 0., sign).s); pts = store(t, pts, 'bend', q.xyz(0., .25, sign).s)
        angle = X(q, t.attr('lid turn', 'FLOAT')) * (1.75 if k == 0 else 1.); cs, sn = q.math('COSINE', angle), q.math('SINE', angle)
        for name_ in ('way', 'out', 'bend'): vx, vy, vz = q.split(t.attr(name_)); pts = store(t, pts, name_, q.xyz(vx, vy * cs - vz * sn, vz * cs + vy * sn).s)
        size = X(q, t['Length']) * long * some * (.5 + .5 * q.ramp(u, .05, .62)) * (1. - .22 * q.ramp(u, .82, 1.05)) * r(5, .5, 1.1); curl = X(q, t['Curl'])
        t.g.links.new(hairs(t, q, pts, size, .86, lambda f: .06 * f, some * X(q, t['Hair width']) * (.8 if k == 0 else .5) * r(6, .75, 1.1), t['Hair'], curl * (.72 if k == 0 else .42)), join.inputs[0])
    return t.done(join.outputs[0])


def build(): offer('Upper and lower lashes for both eyes', eyelash())
