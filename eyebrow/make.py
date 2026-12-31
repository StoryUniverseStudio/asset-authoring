"""Builds the Eyebrow node group: a pair of eyebrows, hair by hair."""
from human.files import offer
from human.on_body import body, few, hairs, rnd, start, store
from human.sums import X

NAME = 'Eyebrow'


def eyebrow():
    t, q = start('Eyebrow'); S = t.setting
    S('Hairs', 'Int', 1700, 0, 4000, tip='For the pair'); S('Thickness', 'Float', 1., .3, 2, 'FACTOR'); S('Hair length', 'Float', .0085, .002, .02, 'DISTANCE'); S('Height', 'Float', 0., -.006, .006, 'DISTANCE'); S('Arch', 'Float', 1., 0, 2.5, 'FACTOR'); S('Hair width', 'Float', .00008, .00002, .0002, 'DISTANCE'); S('Seed', 'Int', 1, 0, 1000); S('Hair', 'Material')
    skin = body(t); x, y, z = q.split(t.attr('rest')); near = q.between(z, -4., -3.9, 39.9, 40.) * q.between(q.abs(x), 1., 1.1, 65.9, 66.) * q.math('LESS_THAN', y, 40.)
    skin = t.node('GeometryNodeSeparateGeometry', {'Geometry': skin, 'Selection': q.math('GREATER_THAN', near, .5).s}, domain='FACE'); skin = store(t, skin, 'here', t.node('GeometryNodeInputPosition')); skin = store(t, skin, 'facing', t.node('GeometryNodeInputNormal')); flat = t.move(skin, t.scale(t.attr('rest'), .001))
    i = X(q, t.node('GeometryNodeInputIndex')); seed = X(q, t['Seed']) * 10.; r = lambda k, lo=0., hi=1.: rnd(q, (seed + k).s, lo, hi); side = q.math('MODULO', i, 2.) * 2. - 1.; u = r(1) ** .93; v = (r(2) + r(3) + .35 * r(4)) / 2.35 * 2. - 1.
    arch = X(q, t['Arch']); mid = 13.2 + arch * 4.6 * q.math('SINE', q.least(u / .68, 1.) * 1.5708) - q.ramp(u, .62, 1.05) * (1.6 + 3. * arch); half = X(q, t['Thickness']) * (4.5 * q.ramp(u, -.16, .16) * (1. - .6 * q.ramp(u, .3, 1.02)))
    px = 14.5 + 39. * u; pz = mid + v * half + X(q, t['Height']) * 1000.; turn = 1.35 * q.ramp(u, .26, -.02) * (.6 + .4 * r(5)) + (.32 - .16 * u) - v * .42 * q.ramp(u, .1, .35) - .48 * q.ramp(u, .55, 1.) + r(6, -.16, .16)
    def hit(dx, dz, name):
        n = t.node('GeometryNodeRaycast', {'Target Geometry': flat, 'Source Position': q.xyz(side * (px + dx) * .001, -.2, (pz + dz) * .001).s, 'Ray Direction': (0, 1, 0), 'Ray Length': 1.}, None, data_type='FLOAT_VECTOR'); t.put(t.attr(name), next(s for s in n.inputs if s.name == 'Attribute' and s.enabled)); return n.outputs['Is Hit'], next(s for s in n.outputs if s.name == 'Attribute' and s.enabled)
    ok, root = hit(0., 0., 'here'); _, tip = hit(q.math('COSINE', turn) * 1.5, q.math('SINE', turn) * 1.5, 'here'); _, out = hit(0., 0., 'facing')
    pts = t.node('GeometryNodePoints', {'Count': few(t, q, t['Hairs'])}); pts = store(t, pts, 'root', root); pts = store(t, pts, 'way', t.v('NORMALIZE', t.v('SUBTRACT', tip, root))); pts = store(t, pts, 'out', out); pts = store(t, pts, 'bend', t.node('ShaderNodeCombineXYZ', (0., 0., -1.)))
    ok = X(q, ok); size = ok * X(q, t['Hair length']) * (.45 + .55 * q.ramp(u, 0., .3)) * (1. - .5 * q.ramp(u, .6, 1.)) * r(7, .65, 1.1)
    return t.done(hairs(t, q, pts, size, .97, lambda f: .24 * (1. - .75 * f) + .02, ok * X(q, t['Hair width']) * r(8, .4, .62), t['Hair'], .06))


def build(): offer('A pair of eyebrows, hair by hair', eyebrow())
