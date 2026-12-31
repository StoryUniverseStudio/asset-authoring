"""Where hair grows on the Human body's head, in 'rest' millimetres. The parts that cover the scalp share it."""
from human.sums import X
from human.on_body import store

FRONT = (-30, 43), (0, 39), (20, 31), (35, 21), (50, 9), (60, -2), (68, -10), (76, -60)   # height, and how far back the hair begins there
LOW = (30, -13), (49, -15), (54, -3), (61, 8), (70, 10), (78, 5), (84, -14), (90, -38), (102, -54), (120, -68), (175, -73)   # how far back, and the lowest hair there. The arch is the ear


def line(q, v, points):   # straight lines through the points
    a, b = points[0][0], points[-1][0]; lo, hi = min(p[1] for p in points), max(p[1] for p in points); n = q.g.nodes.new('ShaderNodeFloatCurve'); c = n.mapping.curves[0]
    while len(c.points) < len(points): c.points.new(.5, .5)
    for p, (x, y) in zip(c.points, points): p.location = (x - a) / (b - a), (y - lo) / (hi - lo); p.handle_type = 'VECTOR'
    n.mapping.update(); q.put((v - a) / (b - a), n.inputs['Value']); return X(q, n.outputs[0]) * (hi - lo) + lo


def scalp(t, q, whole):   # what hair rests on, the same without the ears and laid out in rest shape, and how far each place is inside the hairline
    rest = t.attr('rest'); x, y, z = q.split(rest); ax = q.abs(x); outer = q.math('LESS_THAN', X(q, t.attr('inside', 'FLOAT')), .5)
    solid = t.node('GeometryNodeSeparateGeometry', {'Geometry': whole, 'Selection': (outer * q.math('GREATER_THAN', z, -560.)).s}, domain='FACE')
    ear = q.math('GREATER_THAN', ax, 68.5) * q.math('GREATER_THAN', y, 50.) * q.math('LESS_THAN', y, 84.) * q.math('LESS_THAN', z, 12.)
    skin = t.node('GeometryNodeSeparateGeometry', {'Geometry': solid, 'Selection': (q.math('GREATER_THAN', z, -95.) * (1. - ear)).s}, domain='FACE')
    skin = store(t, skin, 'here', t.node('GeometryNodeInputPosition')); skin = store(t, skin, 'facing', t.node('GeometryNodeInputNormal')); flat = t.move(skin, t.scale(rest, .001))
    up, back = X(q, t['Hairline']) * 1000., X(q, t['Temples']) * 1000.; front = line(q, z - up, FRONT) + back * q.bell(ax - 44., 17.) * q.ramp(z, 25., 45.) + 5. * q.bell(ax - 40., 12.) * q.ramp(z, 40., 55.)
    return solid, flat, q.least(y - front, z - line(q, y, LOW))


def posed(t, geo):   # how far the head and the chest have been turned by a rig. A body that isn't posed has none of these attributes, so they read as nothing and change nothing
    z = t.split(t.attr('rest'))[2]
    def of(sel):
        mean = lambda n, k: next(s for s in t.node('GeometryNodeAttributeStatistic', {'Geometry': geo, 'Selection': sel, next(i for i, s in enumerate(probe(t, k)) if s.name == 'Attribute' and s.enabled): t.attr(n, k)}, None, data_type=k).outputs if s.name == 'Mean' and s.enabled)
        w, r, shift = mean('bent w', 'FLOAT'), mean('bent v', 'FLOAT_VECTOR'), mean('bent shift', 'FLOAT_VECTOR'); cr = lambda a, b: t.v('CROSS_PRODUCT', a, b)
        spin = lambda p, r_: t.add(p, t.scale(cr(r_, t.add(cr(r_, p), t.scale(p, w))), 2.)); back = lambda p: spin(p, t.scale(r, -1.))
        return (lambda p: spin(p, r)), back, (lambda p: t.add(back(p), shift))   # with the head, against it, and where a point would be without the pose
    return of(t.m('GREATER_THAN', z, 20.)), of(t.m('LESS_THAN', z, -250.))


def probe(t, kind): n = t.g.nodes.new('GeometryNodeAttributeStatistic'); n.data_type = kind; s = [type('S', (), {'name': i.name, 'enabled': i.enabled}) for i in n.inputs]; t.g.nodes.remove(n); return s


def nearest(t, mesh, value, at):   # a value from the closest place on a surface
    n = t.node('GeometryNodeSampleNearestSurface', {'Mesh': mesh, 'Sample Position': at}, None, data_type='FLOAT_VECTOR'); t.put(value, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return next(s for s in n.outputs if s.name == 'Value' and s.enabled)


def lies_on(t, q, skin, clothes, at):   # the closest place on the skin, or on the clothes where they are further out, and which way it faces
    normal = lambda: t.node('GeometryNodeInputNormal'); here = lambda: t.node('GeometryNodeInputPosition'); gap = lambda p, n: X(q, t.v('DOT_PRODUCT', t.v('SUBTRACT', at, p), n))
    p0, n0, p1, n1 = nearest(t, skin, here(), at), t.v('NORMALIZE', nearest(t, skin, normal(), at)), nearest(t, clothes, here(), at), t.v('NORMALIZE', nearest(t, clothes, normal(), at))
    worn = (q.math('GREATER_THAN', X(q, t.v('LENGTH', n1)), .5) * q.math('LESS_THAN', X(q, t.v('DISTANCE', at, p1)), .05) * q.math('LESS_THAN', gap(p1, n1), gap(p0, n0))).s
    either = lambda a, b: t.node('GeometryNodeSwitch', {'Switch': worn, 'False': a, 'True': b}, input_type='VECTOR'); return either(p0, p1), either(n0, n1)
