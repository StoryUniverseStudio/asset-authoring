"""What the parts that sit on the Human body share. Each takes a Body and reads only named attributes on it: 'rest' (millimetres, from the point between the eyes),
'lash upper' and 'lash lower' (the edges of the lids) and 'anchor' (points that carry the mouth)."""
from human import nodes
from human.sums import Sums, X


def start(name):
    t = nodes.Tree(name); t.setting('Body', 'Object', tip='The Human body to sit on'); t.detail(); q = Sums(t.g); q.tree = t; return t, q
def body(t): return t.node('GeometryNodeObjectInfo', {'Object': t['Body']}, None, transform_space='RELATIVE').outputs['Geometry']
def rnd(q, seed, lo=0., hi=1., key=None): n = q.node('FunctionNodeRandomValue', {}, None, data_type='FLOAT'); [q.put(v, next(s for s in n.inputs if s.name == k and s.enabled)) for k, v in (('Min', lo), ('Max', hi), ('Seed', seed), *([('ID', key)] if key is not None else []))]; return X(q, next(s for s in n.outputs if s.enabled))
def store(t, geo, name, v, kind='FLOAT_VECTOR'): return t.node('GeometryNodeStoreNamedAttribute', {'Geometry': geo, 'Name': name, 'Value': v.s if isinstance(v, X) else v}, data_type=kind, domain='POINT')
def scaled(t, a, f): return t.scale(a, f.s if isinstance(f, X) else f)


def hairs(t, q, pts, length, along, lift, width, mat, bend):   # one curve for each point, which holds 'root', 'way' and 'out'
    line = t.node('GeometryNodeResampleCurve', {'Curve': t.node('GeometryNodeCurvePrimitiveLine'), 'Count': t.per(7, 5, 3)}); width = width * X(q, t.per(1., 1.5, 3., kind='FLOAT')); pts = store(t, pts, 'length', length, 'FLOAT'); pts = store(t, pts, 'thick', width, 'FLOAT')   # chosen once for each hair
    c = t.node('GeometryNodeRealizeInstances', (t.node('GeometryNodeInstanceOnPoints', {'Points': pts, 'Instance': line}),)); f = X(q, t.g.nodes.new('GeometryNodeSplineParameter').outputs['Factor']); a = lambda n: t.attr(n)
    far = f * X(q, t.attr('length', 'FLOAT')); p = t.add(a('root'), scaled(t, a('way'), far * along), scaled(t, a('out'), far * lift(f)), scaled(t, a('bend'), far * f * bend)); c = t.move(c, p)
    c = t.node('GeometryNodeSetCurveRadius', {'Curve': c, 'Radius': (X(q, t.attr('thick', 'FLOAT')) * (1. - .75 * f)).s}); [c := t.node('GeometryNodeRemoveAttribute', {'Geometry': c, 'Name': n}) for n in ('root', 'way', 'out', 'bend', 'length', 'thick', 'rest')]
    return t.node('GeometryNodeSetMaterial', {'Geometry': c, 'Material': mat})


def few(t, q, n): return q.math('CEIL', X(q, n) * X(q, t.per(1., .5, .2, kind='FLOAT'))).s   # fewer and thicker hairs from further away


def carried(t, q, geo=None, at=None):   # where the mouth's guide points have gone. Returns two maps: with the skull and with the jaw
    points = t.node('GeometryNodeSeparateGeometry', {'Geometry': geo or body(t), 'Selection': q.math('GREATER_THAN', X(q, t.attr('anchor', 'INT')), .5).s}, domain='POINT')
    def mean(k, v): return t.node('GeometryNodeAttributeStatistic', {'Geometry': points, 'Selection': q.math('COMPARE', X(q, t.attr('anchor', 'INT')), float(k), .1).s, 'Attribute': v}, None, data_type='FLOAT_VECTOR').outputs['Mean']
    def frame(first, v):
        f, l, r = (mean(first + i, v) for i in range(3)); o = t.scale(t.v('ADD', l, r), .5); a = t.v('SUBTRACT', l, r); X_ = t.v('NORMALIZE', a); Z = t.v('NORMALIZE', t.v('CROSS_PRODUCT', X_, t.v('SUBTRACT', f, o))); return o, X_, t.v('CROSS_PRODUCT', Z, X_), Z, X(q, t.v('LENGTH', a)), X(q, t.v('LENGTH', t.v('SUBTRACT', f, o)))
    def go(first):
        o0, *a0, s0, d0 = frame(first, t.scale(t.attr('rest'), .001)); o1, *a1, s1, d1 = frame(first, t.node('GeometryNodeInputPosition')); infant = q.ramp(X(q, t['Age']), 2., 0.); wide, deep = 1. + (s1 / s0 - 1.) * (.5 + .5 * infant), d1 / d0; size = wide, q.least(wide, deep), 1. + (wide - 1.) * (.5 + .5 * infant)   # a wider head gets only half as much wider teeth. A baby's gums are as small as its mouth
        d = t.v('SUBTRACT', at or t.node('GeometryNodeInputPosition'), o0); return t.add(o1, *[scaled(t, b, X(q, t.v('DOT_PRODUCT', d, a)) * k) for a, b, k in zip(a0, a1, size)])
    return go(1), go(4)
