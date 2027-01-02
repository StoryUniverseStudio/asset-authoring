"""Builds the Human rig: a skeleton for the Human body, a point at each joint that follows the body's shape, and the node groups that bend the body and carry everything else along.

The limits, poses and controls aren't here. They are data in the recipe of whatever uses the skeleton, such as Human figure."""
import bpy, numpy as np
from mathutils import Vector
import library
from human import nodes, skeleton
from human.files import offer
from human.sums import Sums, X

NAME = 'Human rig'
SLOTS, SKIN, EASE = 6, skeleton.SKIN, .75   # bones that can move one point, points of the skin, and how far the shoulders go back to plain blending


def fitting_mesh():   # the plain body at its starting values
    link = lambda kind: library.link('human-body/Human body', kind, ['Human body'])[0]
    o = bpy.data.objects.new('fit', link('objects').data); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('b', 'NODES'); m.node_group = link('node_groups'); nodes.set_in(m, Fitting_mesh=True)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; read = lambda layer, key: (lambda v: (layer.foreach_get(key, v), v.reshape(-1, 3))[1])(np.empty(len(layer) * 3, 'f'))
    out = read(e.vertices, 'co').astype(float), [tuple(p.vertices) for p in e.polygons], read(e.attributes['rest'].data, 'vector'); assert len(out[0]) == skeleton.ALL
    bpy.data.objects.remove(o); [bpy.data.libraries.remove(l) for l in list(bpy.data.libraries)]; return out


def armature(k):
    a = bpy.data.armatures.new(NAME); o = bpy.data.objects.new(NAME, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); h = lambda n, s: k.head(f'{n}.{s}')
    for b, (parent, *_) in k.bones.items():
        n, _, s = b.partition('.'); w = n.split()[0]; e = a.edit_bones.new(b); e.head = k.head(b); e.tail = k.tail(b.replace(' twist', '') if n in ('upper arm twist', 'thigh twist') else b); e.parent = a.edit_bones[parent] if parent else None
        if b in k.hinges: hinge = k.hinges[b]   # local X is the axis a joint bends round
        elif w in ('upper', 'forearm', 'shoulder'): hinge = np.cross(h('forearm', s) - h('upper arm', s), h('hand', s) - h('forearm', s))
        elif w in ('thigh', 'shin', 'foot', 'toes', 'hips', 'spine', 'neck', 'head') or 'toe' in n: hinge = np.array([1., 0, 0])
        else: e.align_roll(Vector((0, -1, 0))); continue
        e.align_roll(Vector(hinge).cross((e.tail - e.head).normalized()))
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.scene.collection.objects.unlink(o); assert [b.name for b in a.bones] == k.names; return o


def put(me, name, kind, values): me.attributes.new(name, kind, 'POINT').data.foreach_set('vector' if kind == 'FLOAT_VECTOR' else 'value', np.asarray(values, 'i' if kind == 'INT' else bool if kind == 'BOOLEAN' else 'f').ravel())


def joint_points(k, rig):   # the skin points round each joint. Body joints turns them into one point for each bone, in the bones' order
    rows = [(i, p) for i, b in enumerate(k.names) for p in k.where(k.bones[b][1])]; which = [i for i, _ in rows]; head = np.array([k.head(b) for b in k.names]); up = [k.names.index(b[0]) if b[0] else -1 for b in k.bones.values()]; ax = [np.array(rig.data.bones[b].matrix_local.to_3x3()) for b in k.names]
    me = bpy.data.meshes.new('Joints'); me.from_pydata([(0, 0, 0)] * len(rows), [], []); add = lambda *a: put(me, *a)
    add('bone', 'INT', which); add('point', 'INT', [p for _, p in rows]); add('extra', 'BOOLEAN', [j > 0 and which[j-1] == i for j, i in enumerate(which)]); add('parent', 'INT', [max(up[i], 0) for i in which]); add('has parent', 'FLOAT', [float(up[i] >= 0) for i in which])
    add('start', 'FLOAT_VECTOR', head[which]); add('start parent', 'FLOAT_VECTOR', [head[up[i]] if up[i] >= 0 else (0, 0, 0) for i in which]); [add('axis ' + n, 'FLOAT_VECTOR', [ax[i][:, c] for i in which]) for c, n in enumerate('xyz')]
    return bpy.data.objects.new(NAME + ' joints', me)


def moving_points(k, faces, rest):   # the fitting mesh, where each point knows its bones and their shares
    W = k.weights; top = np.argsort(-W, 1)[:, :SLOTS]; share = np.take_along_axis(W, top, 1); share /= share.sum(1, keepdims=True); me = bpy.data.meshes.new('Motion'); me.from_pydata(k.points.tolist(), [], faces)
    for i in range(SLOTS): put(me, f'bone {i+1}', 'INT', top[:, i]); put(me, f'bone share {i+1}', 'FLOAT', share[:, i])
    put(me, 'ease', 'FLOAT', EASE * np.clip(2 * sum(W[:, k.names.index(b + s)] for b in ('collar', 'shoulder half', 'upper arm twist') for s in ('.L', '.R')), 0, 1)); put(me, 'rest', 'FLOAT_VECTOR', rest); return bpy.data.objects.new(NAME + ' motion', me)


def group(name): t = nodes.Tree(name); q = Sums(t.g); q.tree = t; return t, q, (lambda kind, i=None, o=0, **p: t.node(kind, i or {}, o, **p))
def look_at(t, name): return t.node('GeometryNodeObjectInfo', {'Object': t[name]}, None, transform_space='RELATIVE').outputs
def store(t, geo, name, v, kind): return t.node('GeometryNodeStoreNamedAttribute', {'Geometry': geo, 'Name': name, 'Value': v.s if isinstance(v, X) else v}, data_type=kind, domain='POINT')
def sample(t, geo, v, i, kind): return t.node('GeometryNodeSampleIndex', {'Geometry': geo, 'Value': v, 'Index': i}, data_type=kind)
def spin(t, r, v, p): cr = lambda a, b: t.v('CROSS_PRODUCT', a, b); return t.add(p, t.scale(cr(v, t.add(cr(v, p), t.scale(p, r.s))), 2.))   # p turned by the quaternion (r, v)
def slide(t, r, v, e, w): return t.scale(t.v('SUBTRACT', t.add(t.scale(w, r.s), t.v('CROSS_PRODUCT', v, w)), t.scale(v, e.s)), 2.)   # and how far its other half, (e, w), moves it
def unit(t, q, r, v, e, w): n = q.sqrt(r * r + X(q, t.v('DOT_PRODUCT', v, v))); k = (1. / n).s; return r / n, t.scale(v, k), e / n, t.scale(w, k)


def body_joints():   # one point for each bone, where that joint is in the body as it is shaped now, and how far that is from where the bone would be
    t, q, N = group('Body joints'); t.setting('Body', 'Object', tip='A Human body with Fitting mesh on, before it is bent'); P = lambda: N('GeometryNodeInputPosition'); geo = look_at(t, 'Body')['Geometry']; g = t.move(t['Geometry'], sample(t, geo, P(), t.attr('point', 'INT'), 'FLOAT_VECTOR'))
    mean = t.g.nodes.new('GeometryNodeFieldAverage'); mean.data_type = 'FLOAT_VECTOR'; t.put(P(), mean.inputs[0]); t.put(t.attr('bone', 'INT'), mean.inputs['Group Index' if 'Group Index' in mean.inputs else 'Group ID']); g = N('GeometryNodeDeleteGeometry', {'Geometry': t.move(g, mean.outputs[0]), 'Selection': t.attr('extra', 'BOOLEAN')})
    up = N('GeometryNodeFieldAtIndex', {'Index': t.attr('parent', 'INT'), 'Value': P()}, data_type='FLOAT_VECTOR'); d = t.v('SUBTRACT', t.v('SUBTRACT', P(), t.scale(up, t.attr('has parent', 'FLOAT'))), t.v('SUBTRACT', t.attr('start'), t.attr('start parent')))
    return t.done(store(t, g, 'shift', t.xyz(*[t.v('DOT_PRODUCT', d, t.attr('axis ' + n)) for n in 'xyz']), 'FLOAT_VECTOR'))


def body_shape():
    t, q, N = group('Body shape'); t.setting('Body', 'Object', tip='A Human body with Fitting mesh on, before it is bent'); return t.done(t.move(t['Geometry'], sample(t, look_at(t, 'Body')['Geometry'], N('GeometryNodeInputPosition'), N('GeometryNodeInputIndex'), 'FLOAT_VECTOR')))


def same_shape(): t, q, N = group('Same shape'); t.setting('Object', 'Object', tip='The piece to repeat here'); return t.done(look_at(t, 'Object')['Geometry'])


def body_motion(names):   # works out how each point of the skin moves: a turn and a shift that go together (a dual quaternion), so that bent joints and twisted arms keep their thickness
    t, q, N = group('Body motion'); t.setting('Joints', 'Object', tip='The piece with Body joints'); t.setting('Rig', 'Object', tip='The skeleton'); t.setting('On the floor', 'Float', 0., 0, 1, tip='1 moves the figure up or down until its lowest skin is on the floor')
    P = N('GeometryNodeInputPosition'); A = lambda n, k='FLOAT': t.attr(n, k); at = lambda n, k, i: N('GeometryNodeFieldAtIndex', {'Index': i, 'Value': A(n, k)}, data_type=k); dot = lambda a, b: X(q, t.v('DOT_PRODUCT', a, b)); V = 'FLOAT_VECTOR'
    g = look_at(t, 'Joints')['Geometry']; now, rest = [t.g.nodes.new('GeometryNodeIndexSwitch') for _ in 'ab']
    for s in (now, rest): s.data_type = 'MATRIX'; [s.index_switch_items.new() for _ in range(len(names) - 2)]; t.put(N('GeometryNodeInputIndex'), s.inputs[0])
    for i, b in enumerate(names, 1): o = N('GeometryNodeBoneInfo', {'Armature': t['Rig'], 'Bone Name': b}, None, transform_space='RELATIVE').outputs; t.put(o['Pose'], now.inputs[i]); t.put(o['Rest Pose'], rest.inputs[i])
    home = N('FunctionNodeCombineTransform', {'Translation': P, 'Rotation': N('FunctionNodeSeparateTransform', {0: rest.outputs[0]}, None).outputs['Rotation']}); whole = N('FunctionNodeMatrixMultiply', (now.outputs[0], N('FunctionNodeInvertMatrix', (home,))))
    s = N('FunctionNodeSeparateTransform', {0: whole}, None).outputs; z = N('FunctionNodeRotationToQuaternion', {0: s['Rotation']}, None).outputs
    for n, v, k in (('whole', whole, 'FLOAT4X4'), ('qw', z[0], 'FLOAT'), ('qv', t.xyz(z[1], z[2], z[3]), V), ('tr', s['Translation'], V)): g = store(t, g, n, v, k)
    # each bone's numbers take the sign nearest its parent's, so that they blend the short way along the whole body
    up = A('parent', 'INT'); g = store(t, g, 'sign', q.math('GREATER_THAN', X(q, A('qw')) * X(q, at('qw', 'FLOAT', up)) + dot(A('qv', V), at('qv', V, up)), 0.) * 2. - 1., 'FLOAT'); g = store(t, g, 'up', up, 'INT')
    for _ in range(5): g = store(t, g, 'sign', X(q, A('sign')) * X(q, at('sign', 'FLOAT', A('up', 'INT'))), 'FLOAT'); g = store(t, g, 'up', at('up', 'INT', A('up', 'INT')), 'INT')
    r = v = e = w = plain = None; more = lambda a, b: b if a is None else a + b if isinstance(b, X) else t.add(a, b)
    for k in range(1, SLOTS + 1):
        i = A(f'bone {k}', 'INT'); share = A(f'bone share {k}'); a = X(q, share) * X(q, sample(t, g, A('sign'), i, 'FLOAT')); r1 = X(q, sample(t, g, A('qw'), i, 'FLOAT')); v1, T = (sample(t, g, A(n, V), i, V) for n in ('qv', 'tr'))
        r = more(r, r1 * a); v = more(v, t.scale(v1, a.s)); e = more(e, dot(T, v1) * -.5 * a); w = more(w, t.scale(t.add(t.scale(T, r1.s), t.v('CROSS_PRODUCT', T, v1)), (a * .5).s)); plain = more(plain, t.scale(N('FunctionNodeTransformPoint', (P, sample(t, g, A('whole', 'FLOAT4X4'), i, 'FLOAT4X4'))), share))
    u = unit(t, q, r, v, e, w); bent = t.add(spin(t, u[0], u[1], P), slide(t, *u)); extra = t.scale(t.v('SUBTRACT', plain, bent), A('ease')); skin = lambda op: t.m(op, N('GeometryNodeInputIndex'), SKIN - .5)
    low = t.g.nodes.new('GeometryNodeAttributeStatistic'); low.data_type = 'FLOAT'; low.domain = 'POINT'; on = lambda ss, n: next(s for s in ss if s.name == n and s.enabled); t.put(t['Geometry'], low.inputs['Geometry']); t.put(skin('LESS_THAN'), low.inputs['Selection']); t.put(t.split(t.add(bent, extra))['Z'], on(low.inputs, 'Attribute'))
    floor = t.xyz(0., 0., (X(q, on(low.outputs, 'Min')) * X(q, t['On the floor']) * -1.).s); extra = t.add(extra, floor); g = store(t, t['Geometry'], 'floor', floor, V)   # how far that is, for a skeleton that has to come along
    for n, x, k in (('m plain', extra, V), ('m qw', r, 'FLOAT'), ('m qv', v, V), ('m dw', e, 'FLOAT'), ('m dv', w, V)): g = store(t, g, n, x, k)
    return t.done(N('GeometryNodeDeleteGeometry', {'Geometry': g, 'Selection': skin('GREATER_THAN')}))


def follow(middle):   # moves any piece with the skin nearest to it
    t, q, N = group('Follow the body'); t.setting('Motion', 'Object', tip='The piece with Body motion'); t.setting('Strands', 'Bool', False, tip='For hair: each strand moves as one, with the skin at its root'); t.setting('Head only', 'Bool', False, tip='Moves the whole piece with the head, unbent'); t.setting('Skin', 'Bool', False, tip='For the body itself')
    m = look_at(t, 'Motion'); src, back = m['Geometry'], m['Transform']; V = 'FLOAT_VECTOR'; here = lambda: N('GeometryNodeInputPosition'); P = N('FunctionNodeTransformPoint', (here(), N('FunctionNodeInvertMatrix', (back,)))); rest = lambda: t.scale(t.attr('rest'), .001)
    root = N('GeometryNodeFieldAtIndex', {'Index': N('GeometryNodePointsOfCurve', {'Curve Index': N('GeometryNodeCurveOfPoint', {}, None).outputs['Curve Index'], 'Sort Index': 0}, None).outputs['Point Index'], 'Value': here()}, data_type=V)
    where = t.pick(t['Skin'], t.pick(t['Strands'], here(), root, 'VECTOR'), rest(), 'VECTOR'); where = t.pick(t['Head only'], where, sample(t, src, here(), middle, V), 'VECTOR'); surface = t.pick(t['Skin'], src, N('GeometryNodeSetPosition', {'Geometry': src, 'Position': rest()}), 'GEOMETRY')
    def got(n, k): s = N('GeometryNodeSampleNearestSurface', {}, None, data_type=k); on = lambda ss: next(x for x in ss if x.name == 'Value' and x.enabled); t.put(surface, s.inputs['Mesh']); t.put(where, s.inputs['Sample Position']); t.put(t.attr(n, k), on(s.inputs)); return on(s.outputs)
    r, v, e, w = unit(t, q, X(q, got('m qw', 'FLOAT')), got('m qv', V), X(q, got('m dw', 'FLOAT')), got('m dv', V)); moved = t.add(spin(t, r, v, P), slide(t, r, v, e, w), got('m plain', V)); undone = spin(t, r, t.scale(v, -1.), moved); g = said = t['Geometry']
    for n, x, k in (('bent w', r, 'FLOAT'), ('bent v', v, V), ('bent shift', t.v('SUBTRACT', P, undone), V)): said = store(t, said, n, x, k)   # for hair that grows on the bent body
    return t.done(t.move(t.pick(t['Skin'], g, said, 'GEOMETRY'), N('FunctionNodeTransformPoint', (moved, back))))


def raise_by_sole():   # Body motion has put the lowest skin on the floor. In shoes, the lowest corner of the soles goes there instead, or a bare knee if that is lower
    t, q, N = group('Raise by the sole'); t.setting('Sole height', 'Float', 0., 0, .2, tip='How thick the soles are'); P = lambda: N('GeometryNodeInputPosition'); V = 'FLOAT_VECTOR'; A = lambda n, k='FLOAT': t.attr(n, k); thick = X(q, t['Sole height'])
    def least(v): s = t.node('GeometryNodeAttributeStatistic', {'Geometry': t['Geometry']}, None, data_type='FLOAT', domain='POINT'); on = lambda ss, n: next(x for x in ss if x.name == n and x.enabled); t.put(v.s, on(s.inputs, 'Attribute')); return X(q, on(s.outputs, 'Min'))
    r, v, e, w = unit(t, q, X(q, A('m qw')), A('m qv', V), X(q, A('m dw')), A('m dv', V)); z = lambda p: q.split(p)[2]; here = z(t.add(spin(t, r, v, P()), slide(t, r, v, e, w), A('m plain', V)))
    nx, ny, _ = q.split(N('GeometryNodeInputNormal')); under = q.math('LESS_THAN', z(P()) - least(z(P())), .02); out = t.scale(t.v('NORMALIZE', t.xyz(nx.s, ny.s, 0.)), (q.least(thick, .018)).s)   # how far a sole reaches past the rounded edge of a foot
    lift = least(here) - least(here + z(spin(t, r, v, t.add(out, t.xyz(0., 0., (thick * -1.).s)))) * under); lift = t.pick(t.m('GREATER_THAN', t['Sole height'], 0.), 0., lift.s)
    return t.done(store(t, t['Geometry'], 'floor', t.add(t.attr('floor'), t.xyz(0., 0., lift)), 'FLOAT_VECTOR'))


def room_for_cloth():   # a slightly thicker lap for hands to rest on, wherever the legs are
    t, q, N = group('Room for cloth'); t.setting('Thickness', 'Float', 0., 0, .03, tip='How far above the thighs the cloth is'); x, _, z = N('ShaderNodeSeparateXYZ', {'Vector': t.attr('rest')}, None).outputs; leg = t.m('MULTIPLY', t.m('LESS_THAN', t.m('ABSOLUTE', x), 230.), t.m('LESS_THAN', z, -450.))   # rest is in mm from between the eyes
    return t.done(N('GeometryNodeSetPosition', {'Geometry': t['Geometry'], 'Offset': t.scale(N('GeometryNodeInputNormal'), t.m('MULTIPLY', leg, t['Thickness']))}))


def build():
    points, faces, rest = fitting_mesh(); k = skeleton.Skeleton(points, faces); rig = armature(k); middle = int(np.argmax(np.where(np.arange(len(points)) < SKIN, k.weights[:, k.names.index('head')] + points[:, 2] * 1e-3, 0)))
    offer('A skeleton for the Human body, with fingers, toes and twisting arms', rig); offer('The skin points round each joint, for Body joints', joint_points(k, rig)); offer('The fitting mesh with the bones that move each point, for Body shape and Body motion', moving_points(k, faces, rest))
    offer('Finds each joint in a body of any shape', body_joints()); offer('Gives the moving points the shape of a body', body_shape()); offer('Works out how the skin moves with the skeleton', body_motion(k.names)); offer('Moves a piece with the skin nearest to it', follow(middle)); offer('Repeats the shape of another piece', same_shape()); offer('Raises the figure by the height of its soles', raise_by_sole()); offer('Leaves room for cloth on the legs, for hands to rest on', room_for_cloth())
