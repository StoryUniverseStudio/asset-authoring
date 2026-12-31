"""Builds the Human eye, a round eye with a clear, bulging cornea, and the Tear line. The eye's origin is its middle and it looks along -Y."""
import bpy, math
from human import nodes
from human.files import offer, plain
from human.on_body import body, start
from human.sums import X

NAME, FILES = '', ('Human eye', 'Tear line')


def eye():
    t = nodes.Tree('Human eye'); S = t.setting; m = t.m
    S('Diameter', 'Float', .024, .014, .028, 'DISTANCE'); S('Cornea width', 'Float', .0117, .009, .014, 'DISTANCE'); S('Cornea bulge', 'Float', .0011, .0005, .002, 'DISTANCE', 'How far it stands out beyond the round of the eye'); S('Pupil', 'Float', .0035, .0015, .008, 'DISTANCE')
    S('Segments', 'Int', 128, 16, 512, tip='At most 48 at Standard and 20 at Background'); t.detail(); [S(n, 'Material') for n in ('Sclera', 'Cornea', 'Iris', 'Pupil material')]
    R = m('MULTIPLY', t['Diameter'], .5); half = m('MULTIPLY', t['Cornea width'], .5); tau = 2 * math.pi
    around = m('MINIMUM', t['Segments'], t.per(512, 48, 20))
    def disc(rows):   # a sheet whose X runs outwards from the front and whose Y runs round
        g = t.node('GeometryNodeMeshGrid', {'Size X': 1., 'Size Y': 1., 'Vertices X': rows, 'Vertices Y': m('ADD', around, 1)}); p = t.split(t.node('GeometryNodeInputPosition')); return g, m('ADD', p[0], .5), m('MULTIPLY', m('ADD', p[1], .5), tau)
    def shape(rows, make, mat):
        g, u, a = disc(rows); rad, depth = make(u); g = t.move(g, t.xyz(m('MULTIPLY', rad, m('COSINE', a)), m('MULTIPLY', depth, -1.), m('MULTIPLY', rad, m('SINE', a))))
        g = t.node('GeometryNodeMergeByDistance', {'Geometry': g, 'Distance': 1e-7}); return t.node('GeometryNodeSetMaterial', {'Geometry': t.node('GeometryNodeSetShadeSmooth', (g,)), 'Material': mat})
    rim = m('ARCSINE', m('DIVIDE', half, R))
    def ball(lo, hi):
        def make(u):
            ang = m('ADD', lo, m('MULTIPLY', u, m('SUBTRACT', hi, lo))); c = m('COSINE', ang); r = nodes.eye_surface(t, c, R, t['Cornea width'], t['Cornea bulge'])[0]; return m('MULTIPLY', r, m('SINE', ang)), m('MULTIPLY', r, c)
        return make
    back = m('MULTIPLY', R, m('COSINE', rim)); hole = m('MULTIPLY', t['Pupil'], .5)
    iris = lambda u: (m('ADD', hole, m('MULTIPLY', u, m('SUBTRACT', half, hole))), m('SUBTRACT', back, m('MULTIPLY', m('SUBTRACT', 1., u), .0003)))
    dark = lambda u: (m('MULTIPLY', u, m('MULTIPLY', half, .9)), m('SUBTRACT', back, .001))
    join = t.g.nodes.new('GeometryNodeJoinGeometry')
    for g in (shape(t.per(97, 37, 13), ball(rim, math.pi), t['Sclera']), shape(t.per(33, 13, 5), ball(0., rim), t['Cornea']), shape(t.per(33, 9, 3), iris, t['Iris']), shape(3, dark, t['Pupil material'])): t.g.links.new(g, join.inputs[0])
    return t.done(join.outputs[0])


def tear_line():
    t, q = start('Tear line'); S = t.setting; S('Width', 'Float', .0007, .0002, .002, 'DISTANCE'); S('Water', 'Material'); w = X(q, t['Width'])
    c = t.node('GeometryNodeMeshToCurve', {'Mesh': body(t), 'Selection': t.attr('lash lower', 'BOOLEAN')}); c = t.node('GeometryNodeResampleCurve', {'Curve': c, 'Count': t.per(160, 60, 16)}); c = t.move(c, t.add(t.node('GeometryNodeInputPosition'), q.xyz(0., w * .55, w * .12).s))
    f = X(q, t.g.nodes.new('GeometryNodeSplineParameter').outputs['Factor']); size = w * .5 * q.ramp(f, 0., .06) * q.ramp(f, 1., .94) + 1e-6; g = t.node('GeometryNodeCurveToMesh', {'Curve': c, 'Profile Curve': t.node('GeometryNodeCurvePrimitiveCircle', {'Resolution': t.per(14, 8, 4), 'Radius': 1.}), 'Scale': size.s})
    return t.done(t.node('GeometryNodeSetMaterial', {'Geometry': t.node('GeometryNodeSetShadeSmooth', (g,)), 'Material': t['Water']}))


def build(which):
    if which == 'Tear line': offer('The line of water along the lower lid', tear_line()); return
    g = eye(); o = bpy.data.objects.new(which, bpy.data.meshes.new(which)); o.modifiers.new(which, 'NODES').node_group = g
    plain(o, 'Sclera', (.8, .78, .75)); plain(o, 'Cornea', (1, 1, 1), .95); plain(o, 'Iris', (.2, .1, .04)); plain(o, 'Pupil material', (.005, .005, .005)); offer('A round eye with a clear, bulging cornea', g, o)
