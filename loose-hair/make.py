"""Builds the Loose hair node group: hair worn untied, from a tight afro to long and straight. It takes a Body, like Short hair, and grows from the same scalp.
Each strand is walked outwards in short steps. At each one it bends under its own weight and is kept outside the head, ears and shoulders. Curls are wound round that path afterwards."""
from human.on_body import start, body, rnd, store, scaled
from human.sums import X
from human.files import offer

NAME = 'Loose hair'
FRONT = (-30, 43), (0, 39), (20, 31), (35, 21), (50, 9), (60, -2), (68, -10), (76, -60)   # height, and how far back the hair begins there
LOW = (30, -13), (49, -15), (54, -3), (61, 8), (70, 10), (78, 5), (84, -14), (90, -38), (102, -54), (120, -68), (175, -73)   # how far back, and the lowest hair there. The arch is the ear
STEPS = 26


def line(q, v, points):   # straight lines through the points
    a, b = points[0][0], points[-1][0]; lo, hi = min(p[1] for p in points), max(p[1] for p in points); n = q.g.nodes.new('ShaderNodeFloatCurve'); c = n.mapping.curves[0]
    while len(c.points) < len(points): c.points.new(.5, .5)
    for p, (x, y) in zip(c.points, points): p.location = (x - a) / (b - a), (y - lo) / (hi - lo); p.handle_type = 'VECTOR'
    n.mapping.update(); q.put((v - a) / (b - a), n.inputs['Value']); return X(q, n.outputs[0]) * (hi - lo) + lo


def hair():
    t, q = start(NAME); S = t.setting; m, v = t.m, t.v
    S('Clothes', 'Object', tip='Something else for it to rest on, such as a shirt. Leave it empty for none'); S('Hairs', 'Float', 120., 0, 300, tip='For each square centimetre at Hero'); S('Length', 'Float', .30, .01, .7, 'DISTANCE', 'Of the longest hair, along the strand')
    S('Layers', 'Float', .25, 0, 1, 'FACTOR', '0 cuts everything to one level, like a bob. 1 makes every hair the same length')
    S('Stand up', 'Float', 0., 0, 1, 'FACTOR', '0 hangs under its own weight. 1 stands straight out, like an afro'); S('Volume', 'Float', 1., 0, 3, 'FACTOR', 'How far it lies off the head')
    S('Parting', 'Float', .02, -.05, .05, 'DISTANCE', "Where it parts. Positive is towards the person's own left"); S('Swept back', 'Float', .45, 0, 1, 'FACTOR', '1 combs it straight back, with little parting')
    S('Curl', 'Float', 0., 0, 1, 'FACTOR', '0 is straight, about 0.3 is wavy, and 1 is full curls'); S('Curl size', 'Float', .012, .002, .05, 'DISTANCE', 'Across one curl'); S('Frizz', 'Float', .25, 0, 1, 'FACTOR', 'Hairs that leave their curl')
    S('Lock size', 'Float', .008, .002, .03, 'DISTANCE', 'Across the root of one lock of hair'); S('Clumping', 'Float', .6, 0, 1, 'FACTOR')
    S('Hairline', 'Float', 0., -.012, .03, 'DISTANCE', 'Moves the front up'); S('Temples', 'Float', 0., 0, .04, 'DISTANCE', 'How far the hair has gone back at the temples')
    S('Hair width', 'Float', .00007, .00002, .0002, 'DISTANCE'); S('Seed', 'Int', 1, 0, 1000); S('Hair', 'Material')
    whole = body(t); rest = t.attr('rest'); x, y, z = q.split(rest); ax = q.abs(x); outer = q.math('LESS_THAN', X(q, t.attr('inside', 'FLOAT')), .5)
    solid = t.node('GeometryNodeSeparateGeometry', {'Geometry': whole, 'Selection': (outer * q.math('GREATER_THAN', z, -560.)).s}, domain='FACE')   # what the hair rests on
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(solid, j.inputs[0]); t.g.links.new(t.node('GeometryNodeObjectInfo', {'Object': t['Clothes']}, None, transform_space='RELATIVE').outputs['Geometry'], j.inputs[0]); floor = j.outputs[0]
    ear = q.math('GREATER_THAN', ax, 68.5) * q.math('GREATER_THAN', y, 50.) * q.math('LESS_THAN', y, 84.) * q.math('LESS_THAN', z, 12.)
    skin = t.node('GeometryNodeSeparateGeometry', {'Geometry': solid, 'Selection': (q.math('GREATER_THAN', z, -95.) * (1. - ear)).s}, domain='FACE')
    skin = store(t, skin, 'here', t.node('GeometryNodeInputPosition')); skin = store(t, skin, 'facing', t.node('GeometryNodeInputNormal')); flat = t.move(skin, t.scale(rest, .001))
    up, back = X(q, t['Hairline']) * 1000., X(q, t['Temples']) * 1000.; front = line(q, z - up, FRONT) + back * q.bell(ax - 44., 17.) * q.ramp(z, 25., 45.) + 5. * q.bell(ax - 40., 12.) * q.ramp(z, 40., 55.); low = line(q, y, LOW)
    edge = q.least(y - front, z - low); uneven = (q.noise(rest, .22, 2.) - .5) * 7.
    seam = q.bell(x - X(q, t['Parting']) * 1000., 14.) * (1. - X(q, t['Swept back'])) * q.ramp(y, 110., 70.); many = q.ramp(edge + uneven * (1. - .7 * seam), -1., 9. - 5. * seam) * (1. + X(q, t.per(.9, 2.2, 3., kind='FLOAT')) * seam) * X(q, t['Hairs']) * 1e4 * X(q, t.per(1., .4, .12, kind='FLOAT'))
    n = t.node('GeometryNodeDistributePointsOnFaces', {'Mesh': flat, 'Seed': t['Seed']}, None, distribute_method='RANDOM'); t.put(many.s, next(s for s in n.inputs if s.name == 'Density' and s.enabled)); pts = n.outputs['Points']
    pts = store(t, pts, 'edge', edge, 'FLOAT'); edge = X(q, t.attr('edge', 'FLOAT')); seed = X(q, t['Seed']) * 10.; mine = lambda k, lo=0., hi=1.: rnd(q, (seed + k).s, lo, hi)
    # locks: hairs that share a cell stay together
    size = X(q, t['Lock size']) * 1000.; cell = q.node('ShaderNodeTexVoronoi', {'Vector': rest, 'Scale': 1. / size, 'Randomness': 1.}, None, feature='F1'); one = q.split(cell.outputs['Color'])
    tight = q.ramp(X(q, t['Curl']), .3, .9) * (1. - .9 * q.ramp(X(q, t['Frizz']), .25, .6))   # hairs in a curly lock share one path, so the curl holds together. Straight and frizzy hairs each have their own
    def r(k, lo=0., hi=1.): same = q.math('FRACT', one[0] * (7.13 + 3.7 * k) + one[1] * (5.31 + 2.9 * k)) * (hi - lo) + lo; return mine(k, lo, hi) * (1. - tight) + same * tight
    def at_lock(val): n = t.node('GeometryNodeSampleNearestSurface', {'Mesh': flat, 'Sample Position': t.scale(cell.outputs['Position'], .001)}, None, data_type='FLOAT_VECTOR'); t.put(val, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    mixed = lambda a_, b_: t.add(scaled(t, a_, 1. - tight), scaled(t, b_, tight))
    pts = store(t, pts, 'root', t.attr('here')); pts = store(t, pts, 'here', mixed(t.attr('here'), at_lock(t.attr('here')))); pts = store(t, pts, 'facing', mixed(t.attr('facing'), at_lock(t.attr('facing'))))
    middle = t.v('SUBTRACT', cell.outputs['Position'], rest); x, y, z = q.split(mixed(rest, cell.outputs['Position']))   # a lock never splits at the parting
    # which way it sets off
    out = v('NORMALIZE', t.attr('facing')); stand, swept = X(q, t['Stand up']), X(q, t['Swept back']); part = x - X(q, t['Parting']) * 1000.; behind = q.ramp(y, 60., 125.)
    side = q.ramp(part + (q.noise(rest, .12, 1.) - .5) * 5. + r(10, -1.2, 1.2), -1., 1.) * 2. - 1.; fore = q.bell(part, 16.) * q.ramp(y, 90., 45.); way = q.xyz(side * (1. - swept) * (1. - .75 * behind) * (1. - .45 * fore), .25 + .55 * fore + 1.3 * swept + .8 * behind, -.25 - .6 * behind - .5 * q.ramp(z, 60., 0.)).s
    way = v('NORMALIZE', v('SUBTRACT', way, scaled(t, out, X(q, v('DOT_PRODUCT', way, out))))); loose = q.xyz(r(1, -1.), r(2, -1.), r(3, -1.)).s; group = v('SUBTRACT', cell.outputs['Color'], t.xyz(.5, .5, .5))
    crest = q.ramp(X(q, t.split(out)[2]), .35, .95) * (1. - q.ramp(stand, .45, .85)); lift = (.22 + .25 * q.least(X(q, t['Volume']), 2.)) * (1. - .45 * crest); rise = stand * (1. - .8 * crest)   # hair on top would balance on end
    go = t.add(scaled(t, way, 1. - rise), scaled(t, out, (lift + .10 * fore) * (1. - rise) + rise), scaled(t, loose, .06 + .16 * rise), scaled(t, group, .10 + .35 * rise)); go = v('NORMALIZE', go)
    steep = q.most(X(q, t.split(go)[2]) - .30 - .70 * q.ramp(stand, .3, .8), 0.); go = v('NORMALIZE', t.add(go, q.xyz(side * steep * .8, steep * .2, steep * -1.).s))   # combed back up the forehead, it would balance on end, so it leans to its own side
    # how long it is. With no layers, hair from lower down is shorter, so that the ends meet
    full = X(q, t['Length']); lay = q.most(X(q, t['Layers']), stand); drop = (105. - z) * .00105; long = q.most(full - drop * (1. - lay), .012) * (1. - .10 * lay * r(4)) * (1. - (.04 + .10 * tight) * mine(5)) * (.35 + .65 * q.ramp(edge, -1., 9.))
    layer = .0012 + (.0025 + .0065 * q.ramp(z, -40., 95.)) * X(q, t['Volume']) * (.35 + .65 * r(6))
    for name, val in (('go', go), ('middle', scaled(t, middle, .001)), ('off', v('SUBTRACT', t.attr('root'), t.attr('here'))), ('lead', q.xyz(one[0], one[1], one[2]).s)): pts = store(t, pts, name, val)
    for name, val in (('long', long), ('layer', layer), ('thick', X(q, t['Hair width']) * .5 * mine(7, .75, 1.15) * X(q, t.per(1., 2., 6., kind='FLOAT'))), ('own', mine(8)), ('fall', q.math('GREATER_THAN', y + (one[0] - .5) * 30., 62.) * 2. - 1.), ('perch', X(q, t.node('ShaderNodeValue')) * 0.), ('turnoff', mine(9))): pts = store(t, pts, name, val, 'FLOAT')
    pts = store(t, pts, 'strand', t.node('GeometryNodeInputIndex'), 'INT'); pts = store(t, pts, 'step', 0., 'FLOAT'); pts = store(t, pts, 'at', t.attr('here')); pts = store(t, pts, 'face', v('NORMALIZE', t.attr('facing')))
    pts = t.move(pts, t.add(t.attr('here'), scaled(t, v('NORMALIZE', t.attr('facing')), -.0005)))
    for name in ('here', 'facing', 'rest', 'edge', 'inside'): pts = t.node('GeometryNodeRemoveAttribute', {'Geometry': pts, 'Name': name})
    # the walk
    late = q.least(q.most(X(q, t['Curl size']) - .009, 0.) * 9., .06) * (1. - X(q, t['Stand up']))   # big curls start further from the head, or they would stand up in loops on top
    a = lambda n, k='FLOAT': X(q, t.attr(n, k)); P = lambda: t.node('GeometryNodeInputPosition')
    ri, ro = (t.g.nodes.new('GeometryNodeRepeat' + k) for k in ('Input', 'Output')); ri.pair_with_output(ro); ro.repeat_items.new('GEOMETRY', 'Trail'); ri.inputs['Iterations'].default_value = STEPS; t.put(pts, ri.inputs['Geometry']); t.put(pts, ri.inputs['Trail'])
    # short steps at the root and longer ones later, or the first would cut through the curve of the head and leave a bald strip
    g = ri.outputs['Geometry']; k = X(q, ri.outputs['Iteration']) + 1.; gone = a('long') * q.math('POWER', k / STEPS, 1.7); step = gone - a('long') * q.math('POWER', (k - 1.) / STEPS, 1.7); bent = 1. - q.math('EXPONENT', step * -34. * (1. - stand)); d = v('NORMALIZE', t.add(scaled(t, t.attr('go'), 1. - bent), scaled(t, t.xyz(0., 0., -1.), bent), scaled(t, q.xyz(0., a('fall'), 0.).s, a('perch') * (1. - stand) * .8)))
    g = store(t, g, 'go', d); to = t.add(P(), scaled(t, t.attr('go'), step))
    def surface(val, pos): n = t.node('GeometryNodeSampleNearestSurface', {'Mesh': floor, 'Sample Position': pos}, None, data_type='FLOAT_VECTOR'); t.put(val, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    g = t.move(g, to); g = store(t, g, 'at', surface(P(), P())); g = store(t, g, 'face', v('NORMALIZE', surface(t.node('GeometryNodeInputNormal'), P())))
    high = X(q, v('DOT_PRODUCT', v('SUBTRACT', P(), t.attr('at')), t.attr('face'))); want = (a('layer') + X(q, t['Curl']) * X(q, t['Curl size']) * .62) * q.ramp(gone, 0., .03 + late * 1.3); push = q.most(want - high, 0.); g = store(t, g, 'push', push, 'FLOAT'); g = store(t, g, 'perch', q.ramp(X(q, t.split(t.attr('face'))[2]), .25, .8) * q.math('GREATER_THAN', push, 0.) * q.math('GREATER_THAN', X(q, t.split(t.attr('root'))[2]) - X(q, t.split(P())[2]), .10), 'FLOAT')   # lying on a shoulder, so it slips off to the front or the back
    g = t.move(g, t.add(P(), scaled(t, t.attr('face'), a('push')))); into = q.least(X(q, v('DOT_PRODUCT', t.attr('go'), t.attr('face'))), 0.) * q.math('GREATER_THAN', a('push'), 0.); g = store(t, g, 'go', v('NORMALIZE', v('SUBTRACT', t.attr('go'), scaled(t, t.attr('face'), into)))); g = store(t, g, 'step', k, 'FLOAT')
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(g, j.inputs[0]); t.g.links.new(ri.outputs['Trail'], j.inputs[0]); t.put(g, ro.inputs['Geometry']); t.put(j.outputs[0], ro.inputs['Trail'])
    c = t.node('GeometryNodePointsToCurves', {'Points': ro.outputs['Trail'], 'Curve Group ID': t.attr('strand', 'INT'), 'Weight': t.attr('step', 'FLOAT')})
    # the curls
    curl = X(q, t['Curl']); wide = X(q, t['Curl size']); pitch = wide * 1.35; turns = a('long') / pitch * q.math('GREATER_THAN', curl, .001)
    c = t.node('GeometryNodeCurveSplineType', {'Curve': c}, spline_type='CATMULL_ROM'); count = q.math('CEIL', q.least(q.most(turns * X(q, t.per(8., 6., 4., kind='FLOAT')), X(q, t.per(32., 27., 22., kind='FLOAT'))), X(q, t.per(160., 90., 30., kind='FLOAT')))); path = c; c = t.node('GeometryNodeResampleCurve', {'Curve': c, 'Count': count.s})
    sp = t.g.nodes.new('GeometryNodeSplineParameter'); f = q.math('POWER', X(q, sp.outputs['Factor']), 1. + .7 * (1. - q.ramp(X(q, t['Curl']), .3, .7)))   # the points are closer together at the root too
    def along(val): n = t.node('GeometryNodeSampleCurve', {'Curves': path, 'Factor': f.s, 'Curve Index': t.node('GeometryNodeCurveOfPoint', {}, 'Curve Index')}, None, mode='FACTOR', data_type='FLOAT_VECTOR'); t.put(val, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return n, next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    first, at = along(t.attr('at')); c = store(t, c, 'tang', first.outputs['Tangent']); c = store(t, c, 'spot', first.outputs['Position']); c = store(t, c, 'at', at); c = store(t, c, 'face', along(t.attr('face'))[1]); c = store(t, c, 'f', f, 'FLOAT'); c = store(t, c, 'far', f * X(q, t.node('GeometryNodeSplineLength', {}, 'Length')), 'FLOAT')
    c = t.move(c, t.attr('spot')); f, far, tang = a('f'), a('far'), t.attr('tang')
    e1 = v('NORMALIZE', v('CROSS_PRODUCT', tang, t.xyz(.35, .87, .31))); e2 = v('CROSS_PRODUCT', tang, e1)
    c = store(t, c, 'e1', e1); c = store(t, c, 'e2', e2); lead = q.split(t.attr('lead')); frizz = X(q, t['Frizz']); own = q.ramp(a('own'), 1. - frizz * .5, 1.) + .10 * frizz * frizz; clump = X(q, t['Clumping']) * (1. - .8 * own)
    wander = v('SUBTRACT', q.node('ShaderNodeTexNoise', {'Vector': t.add(scaled(t, t.attr('root'), 45.), scaled(t, t.attr('lead'), 9.), q.xyz(0., 0., far * 14.).s), 'Scale': 1., 'Detail': 1.}, 'Color').s, t.xyz(.5, .5, .5)); stray = v('SUBTRACT', q.node('ShaderNodeTexNoise', {'Vector': q.xyz(a('own') * 800., a('turnoff') * 500., far * 60.).s, 'Scale': 1., 'Detail': 1.}, 'Color').s, t.xyz(.5, .5, .5))
    angle = 6.28318 * (far / (pitch * (.8 + .4 * lead[1])) + lead[0] + (a('turnoff') - .5) * (.10 + 1.0 * own)) * (q.math('GREATER_THAN', lead[2], .5) * 2. - 1.); rad = wide * .5 * curl * q.ramp(far, wide * .15, wide * 1.6 + late) * (.75 + .5 * lead[1]) * (1. + .5 * (a('own') - .5) * own)
    narrow = q.least(clump * 1.15, .97) * q.ramp(far, 0., .02 + late * 1.6); c = t.move(c, t.add(P(), scaled(t, t.attr('off'), 1. - narrow), scaled(t, t.attr('middle'), (1. - tight) * q.least(clump * (.55 + .4 * f + .75 * q.least(curl * 1.5, 1.)), .95) * q.ramp(far, 0., .02)), scaled(t, wander, .020 * q.ramp(far, .0, .12) * (1. - .6 * stand)), scaled(t, stray, (.0004 + .0022 * frizz + .010 * own * frizz) * q.ramp(far, 0., .04)), scaled(t, t.attr('e1'), rad * q.math('COSINE', angle)), scaled(t, t.attr('e2'), rad * q.math('SINE', angle))))
    high = X(q, v('DOT_PRODUCT', v('SUBTRACT', P(), t.attr('at')), v('NORMALIZE', t.attr('face'))))
    c = t.move(c, t.add(P(), scaled(t, v('NORMALIZE', t.attr('face')), q.most(.0008 * q.ramp(far, .001, .006) - high, 0.) * q.math('GREATER_THAN', high, -.02) * q.math('GREATER_THAN', far, .001))))   # anything still under the skin is lifted out
    c = t.node('GeometryNodeSetCurveRadius', {'Curve': c, 'Radius': (a('thick') * (1. - .6 * q.ramp(f, .7, 1.))).s})
    for n in ('off', 'go', 'middle', 'root', 'lead', 'long', 'layer', 'thick', 'own', 'turnoff', 'strand', 'step', 'at', 'face', 'push', 'fall', 'perch', 'e1', 'e2', 'tang', 'spot', 'f', 'far'): c = t.node('GeometryNodeRemoveAttribute', {'Geometry': c, 'Name': n})
    return t.done(t.node('GeometryNodeSetMaterial', {'Geometry': c, 'Material': t['Hair']}))


def build(): offer('Hair worn loose, from a tight afro to long and straight, for the Human body', hair())
