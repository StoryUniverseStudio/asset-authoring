"""Builds the Short hair node group. It takes a Body, like the brows. Roots are scattered on the stored place of the skin ('rest', millimetres from the point between the eyes),
so the same hairs grow from the same skin whatever the face does. Each strand is then laid along the real scalp, at a height above it."""
from human import nodes
from human.on_body import start, body, rnd, store, scaled
from human.sums import X
from human.files import offer

NAME = 'Short hair'
FRONT = (-30, 43), (0, 39), (20, 31), (35, 21), (50, 9), (60, -2), (68, -10), (76, -60)   # height, and how far back the hair begins there
LOW = (30, -13), (49, -15), (54, -3), (61, 8), (70, 10), (78, 5), (84, -14), (90, -38), (102, -54), (120, -68), (175, -73)   # how far back, and the lowest hair there. The arch is the ear


def line(q, v, points):   # straight lines through the points
    a, b = points[0][0], points[-1][0]; lo, hi = min(p[1] for p in points), max(p[1] for p in points); n = q.g.nodes.new('ShaderNodeFloatCurve'); c = n.mapping.curves[0]
    while len(c.points) < len(points): c.points.new(.5, .5)
    for p, (x, y) in zip(c.points, points): p.location = (x - a) / (b - a), (y - lo) / (hi - lo); p.handle_type = 'VECTOR'
    n.mapping.update(); q.put((v - a) / (b - a), n.inputs['Value']); return X(q, n.outputs[0]) * (hi - lo) + lo


def hair():
    t, q = start('Short hair'); S = t.setting
    S('Hairs', 'Float', 180., 0, 300, tip='For each square centimetre at Hero. Real heads have about 150 to 250'); S('Length on top', 'Float', .045, .003, .09, 'DISTANCE'); S('Length at the sides', 'Float', .018, .002, .05, 'DISTANCE'); S('Volume', 'Float', 1., 0, 2, 'FACTOR', 'How far it stands off the head')
    S('Comb direction', 'Float', .9, -3.14159, 3.14159, 'ANGLE', 'On top. 0 is forwards, positive is towards the left of the person'); S('Hairline', 'Float', 0., -.012, .03, 'DISTANCE', 'Moves the front up'); S('Temples', 'Float', 0., 0, .04, 'DISTANCE', 'How far the hair has gone back at the temples'); S('Clumping', 'Float', .65, 0, 1, 'FACTOR'); S('Messy', 'Float', .55, 0, 2, 'FACTOR'); S('Hair width', 'Float', .00007, .00002, .0002, 'DISTANCE'); S('Seed', 'Int', 1, 0, 1000); S('Hair', 'Material')
    skin = body(t); rest = t.attr('rest'); x, y, z = q.split(rest); ax = q.abs(x)
    ear = q.math('GREATER_THAN', ax, 68.5) * q.math('GREATER_THAN', y, 50.) * q.math('LESS_THAN', y, 84.) * q.math('LESS_THAN', z, 12.)
    skin = t.node('GeometryNodeSeparateGeometry', {'Geometry': skin, 'Selection': (q.math('GREATER_THAN', z, -95.) * q.math('LESS_THAN', X(q, t.attr('inside', 'FLOAT')), .5) * (1. - ear)).s}, domain='FACE')
    skin = store(t, skin, 'here', t.node('GeometryNodeInputPosition')); skin = store(t, skin, 'facing', t.node('GeometryNodeInputNormal')); flat = t.move(skin, t.scale(rest, .001))
    up, back = X(q, t['Hairline']) * 1000., X(q, t['Temples']) * 1000.; front = line(q, z - up, FRONT) + back * q.bell(ax - 44., 17.) * q.ramp(z, 25., 45.) + 5. * q.bell(ax - 40., 12.) * q.ramp(z, 40., 55.); low = line(q, y, LOW)
    edge = q.least(y - front, z - low); uneven = (q.noise(rest, .22, 2.) - .5) * 7.
    many = (1. + .9 * q.bell(q.sqrt((x - 8.) * (x - 8.) + (y - 142.) * (y - 142.) + (z - 78.) * (z - 78.)), 22.)) * q.ramp(edge + uneven, -1., 9.) * X(q, t['Hairs']) * 1e4 * X(q, t.per(1., .4, .13, kind='FLOAT'))
    n = t.node('GeometryNodeDistributePointsOnFaces', {'Mesh': flat, 'Seed': t['Seed']}, None, distribute_method='RANDOM'); t.put(many.s, next(s for s in n.inputs if s.name == 'Density' and s.enabled)); pts = n.outputs['Points']
    pts = store(t, pts, 'edge', q.least(y - front, z - low), 'FLOAT'); edge = X(q, t.attr('edge', 'FLOAT')); seed = X(q, t['Seed']) * 10.; r = lambda k, lo=0., hi=1.: rnd(q, (seed + k).s, lo, hi)
    # which way it lies
    top = q.ramp(z, 38., 82.); c = X(q, t['Comb direction']) + (q.noise(rest, .035, 1.) - .5) * 1.1; apart = q.sqrt((x - 8.) * (x - 8.) + (y - 142.) * (y - 142.) + (z - 78.) * (z - 78.)); crown = q.ramp(apart, 4., 50.)
    away = t.v('NORMALIZE', q.xyz(x - 8., y - 142., z - 78.).s); combed = q.xyz(q.math('SINE', c), -1. * q.math('COSINE', c), 0.).s; side = q.xyz(0., .30 + .5 * q.ramp(y, 60., 95.) * q.ramp(z, -30., 20.), -1.).s
    way = t.add(scaled(t, away, 1.15 - crown), scaled(t, t.v('CROSS_PRODUCT', t.attr('facing'), away), 1.1 * q.ramp(apart, 70., 10.)), scaled(t, combed, crown * top * q.ramp(y, 118., 70.)), scaled(t, side, crown * (1. - top)), scaled(t, q.xyz(r(1, -1.), r(2, -1.), r(3, -1.)).s, X(q, t['Messy']) * .28))
    out = t.v('NORMALIZE', t.attr('facing')); way = t.v('NORMALIZE', t.v('SUBTRACT', way, scaled(t, out, X(q, t.v('DOT_PRODUCT', way, out)))))
    high_up = q.ramp(z, -15., 92.) * (1. - .45 * q.ramp(y, 125., 165.)); long = X(q, t['Length at the sides']) * (1. - high_up) + X(q, t['Length on top']) * high_up; by_ear = q.between(y, 44., 52., 86., 94.) * q.ramp(z, 45., 25.); long = q.least(long, .004 - .0015 * by_ear + (.0011 - .0006 * by_ear) * q.most(edge + 2. * top * 40., 0.)) * r(4, .72, 1.08)
    cell = q.node('ShaderNodeTexVoronoi', {'Vector': rest, 'Scale': .11, 'Randomness': 1.}, None, feature='F1'); pull = scaled(t, t.v('SUBTRACT', t.scale(cell.outputs['Position'], 1.), rest), X(q, t['Clumping']) * .001)
    lock = scaled(t, t.v('SUBTRACT', cell.outputs['Color'], t.xyz(.5, .5, .5)), X(q, t['Messy']) * .8 * q.least(long / .03, 1.))
    for name, v in (('way', way), ('out', out), ('pull', pull), ('lock', lock)): pts = store(t, pts, name, v)
    pts = store(t, pts, 'long', long, 'FLOAT'); pts = store(t, pts, 'lift', X(q, t['Volume']) * (.13 + .30 * high_up + .16 * q.ramp(apart, 45., 5.)) * r(5, .55, 1.15), 'FLOAT'); pts = store(t, pts, 'thick', X(q, t['Hair width']) * .5 * r(6, .75, 1.15) * X(q, t.per(1., 2.2, 7., kind='FLOAT')), 'FLOAT')
    pts = t.node('GeometryNodeSetPosition', {'Geometry': pts, 'Position': (0., 0., 0.)})
    # one strand for each root, laid along the scalp
    strand = t.node('GeometryNodeResampleCurve', {'Curve': t.node('GeometryNodeCurvePrimitiveLine'), 'Count': t.per(9, 6, 4)}); c = t.node('GeometryNodeRealizeInstances', (t.node('GeometryNodeInstanceOnPoints', {'Points': pts, 'Instance': strand}),))
    f = X(q, t.g.nodes.new('GeometryNodeSplineParameter').outputs['Factor']); a = t.attr; far = f * X(q, a('long', 'FLOAT')); p = t.add(a('here'), scaled(t, a('way'), far), scaled(t, a('lock'), far * f), scaled(t, t.v('SUBTRACT', q.node('ShaderNodeTexNoise', {'Vector': t.add(t.scale(a('rest'), .09), scaled(t, a('way'), f * .9)), 'Scale': 1., 'Detail': 1.}, 'Color').s, t.xyz(.5, .5, .5)), far * X(q, t['Messy']) * .9 * q.least(X(q, a('long', 'FLOAT')) / .03, 1.)), scaled(t, a('pull'), f * f * q.least(X(q, a('long', 'FLOAT')) / .045, 1.)))
    def nearest(v): n = t.node('GeometryNodeSampleNearestSurface', {'Mesh': skin, 'Sample Position': p}, None, data_type='FLOAT_VECTOR'); t.put(v, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    high = far * X(q, a('lift', 'FLOAT')) * (1.9 - 1.15 * f) - .0004 * (1. - q.ramp(f, 0., .1)); c = t.move(c, t.add(nearest(t.node('GeometryNodeInputPosition')), scaled(t, t.v('NORMALIZE', nearest(t.node('GeometryNodeInputNormal'))), high)))
    c = t.node('GeometryNodeSetCurveRadius', {'Curve': c, 'Radius': (X(q, a('thick', 'FLOAT')) * (1. - .6 * q.ramp(f, .55, 1.))).s})
    for n in ('here', 'facing', 'rest', 'edge', 'way', 'out', 'pull', 'lock', 'long', 'lift', 'thick', 'inside'): c = t.node('GeometryNodeRemoveAttribute', {'Geometry': c, 'Name': n})
    return t.done(t.node('GeometryNodeSetMaterial', {'Geometry': c, 'Material': t['Hair']}))


def build(): offer('A head of short hair, strand by strand, for the Human body', hair())
