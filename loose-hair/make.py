"""Builds the Loose hair node group: hair worn untied, from a tight afro to long and straight. It takes a Body, like Short hair, and grows from the same scalp.
Each strand is walked outwards in short steps. At each one it bends under its own weight and is kept outside the head, ears and shoulders. Curls are wound round that path afterwards."""
from human.on_body import start, body, rnd, store, scaled
from human.scalp import scalp, posed, lies_on, nearest
from human.sums import X
from human.files import offer

NAME = 'Loose hair'
STEPS = 26


def stopped(t, q, things, start, to):   # whether something is in the way between two points, where, and which way its surface faces there
    way = t.v('SUBTRACT', to, start); n = t.node('GeometryNodeRaycast', {'Target Geometry': things, 'Source Position': start, 'Ray Direction': way, 'Ray Length': t.v('LENGTH', way)}, None); face = t.v('NORMALIZE', n.outputs['Hit Normal'])
    return n.outputs['Is Hit'], n.outputs['Hit Position'], scaled(t, face, 1. - 2. * q.math('GREATER_THAN', X(q, t.v('DOT_PRODUCT', face, way)), 0.))


def hair():
    t, q = start(NAME); S = t.setting; m, v = t.m, t.v
    S('Clothes', 'Object', tip='Something else for it to rest on, such as a shirt. Leave it empty for none'); S('Hairs', 'Float', 120., 0, 300, tip='For each square centimetre at Hero'); S('Length', 'Float', .30, .01, .7, 'DISTANCE', 'Of the longest hair, along the strand')
    S('Layers', 'Float', .25, 0, 1, 'FACTOR', '0 cuts everything to one level, like a bob. 1 makes every hair the same length')
    S('Stand up', 'Float', 0., 0, 1, 'FACTOR', '0 hangs under its own weight. 1 stands straight out, like an afro'); S('Volume', 'Float', 1., 0, 3, 'FACTOR', 'How far it lies off the head')
    S('Parting', 'Float', .02, -.05, .05, 'DISTANCE', "Where it parts. Positive is towards the person's own left"); S('Swept back', 'Float', .45, 0, 1, 'FACTOR', '1 combs it straight back, with little parting')
    S('Curl', 'Float', 0., 0, 1, 'FACTOR', '0 is straight, about 0.3 is wavy, and 1 is full curls'); S('Curl size', 'Float', .012, .002, .05, 'DISTANCE', 'Across one curl'); S('Frizz', 'Float', .25, 0, 1, 'FACTOR', 'Hairs that leave their curl')
    S('Lock size', 'Float', .008, .002, .03, 'DISTANCE', 'Across the root of one lock of hair'); S('Clumping', 'Float', .6, 0, 1, 'FACTOR')
    S('Locs', 'Float', 0., 0, 1, 'FACTOR', '1 turns every lock into one solid rope of hair. Use a Lock size of about 0.02'); S('Plaited', 'Float', 0., 0, 1, 'FACTOR', 'With Locs. 1 plaits each one, for box braids')
    S('Hairline', 'Float', 0., -.012, .03, 'DISTANCE', 'Moves the front up'); S('Temples', 'Float', 0., 0, .04, 'DISTANCE', 'How far the hair has gone back at the temples')
    S('Hair width', 'Float', .00007, .00002, .0002, 'DISTANCE'); S('Seed', 'Int', 1, 0, 1000); S('Hair', 'Material'); S('Rests on', 'Collection', tip='Other things it rests on, such as a desk. Leave it empty for none')
    for s in ('left', 'right'): S(f'Tucked {s}', 'Float', 0., 0, 1, 'FACTOR', f"How much of the hair at the front is tucked behind the person's own {s} ear. Under 1, some locks are left loose")
    S('Behind the shoulders', 'Float', 0., 0, 1, 'FACTOR', 'How much of the long hair lies down the back and stays there when they lean. Hair at the front needs tucking too')
    whole = body(t); solid, flat, edge = scalp(t, q, whole); (turned, unturned, calm), (chest, _, _) = posed(t, whole); rest = t.attr('rest'); x, y, z = q.split(rest); uneven = (q.noise(rest, .22, 2.) - .5) * 7.
    clothes = t.node('GeometryNodeObjectInfo', {'Object': t['Clothes']}, None, transform_space='RELATIVE').outputs['Geometry']
    things = t.node('GeometryNodeRealizeInstances', {'Geometry': t.node('GeometryNodeCollectionInfo', {'Collection': t['Rests on']}, None, transform_space='RELATIVE').outputs[0]}, None).outputs[0]; pick = lambda sw, no, yes: t.node('GeometryNodeSwitch', {'Switch': sw, 'False': no, 'True': yes}, input_type='VECTOR')
    seam = q.bell(x - X(q, t['Parting']) * 1000., 14.) * (1. - X(q, t['Swept back'])) * q.ramp(y, 110., 70.); many = q.ramp(edge + uneven * (1. - .7 * seam), -1., 9. - 5. * seam * (1. - X(q, t['Locs'])) - 6.5 * X(q, t['Locs'])) * (1. + X(q, t.per(.9, 2.2, 3., kind='FLOAT')) * seam) * X(q, t['Hairs']) * 1e4 * X(q, t.per(1., .4, .12, kind='FLOAT'))
    n = t.node('GeometryNodeDistributePointsOnFaces', {'Mesh': flat, 'Seed': t['Seed']}, None, distribute_method='RANDOM'); t.put(many.s, next(s for s in n.inputs if s.name == 'Density' and s.enabled)); pts = n.outputs['Points']
    grows = edge; pts = store(t, pts, 'edge', edge, 'FLOAT'); edge = X(q, t.attr('edge', 'FLOAT')); seed = X(q, t['Seed']) * 10.; mine = lambda k, lo=0., hi=1.: rnd(q, (seed + k).s, lo, hi)
    # locks: hairs that share a cell stay together
    size = X(q, t['Lock size']) * 1000.; cell = q.node('ShaderNodeTexVoronoi', {'Vector': rest, 'Scale': 1. / size, 'Randomness': 1.}, None, feature='F1'); one = q.split(cell.outputs['Color'])
    tight = q.ramp(X(q, t['Curl']), .3, .9) * (1. - .9 * q.ramp(X(q, t['Frizz']), .25, .6)); rope, plait = X(q, t['Locs']), X(q, t['Plaited']) * X(q, t['Locs']); tight = q.most(tight, rope); girth = X(q, t['Lock size']) * .23   # hairs in a curly lock share one path, so the curl holds together. Straight and frizzy hairs each have their own
    def r(k, lo=0., hi=1.): same = q.math('FRACT', one[0] * (7.13 + 3.7 * k) + one[1] * (5.31 + 2.9 * k)) * (hi - lo) + lo; return mine(k, lo, hi) * (1. - tight) + same * tight
    def at_lock(val): n = t.node('GeometryNodeSampleNearestSurface', {'Mesh': flat, 'Sample Position': t.scale(cell.outputs['Position'], .001)}, None, data_type='FLOAT_VECTOR'); t.put(val, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    mixed = lambda a_, b_: t.add(scaled(t, a_, 1. - tight), scaled(t, b_, tight))
    n = t.node('GeometryNodeAccumulateField', {}, None, data_type='FLOAT', domain='POINT'); t.put(1., next(s for s in n.inputs if s.name == 'Value' and s.enabled)); q.put(q.math('FLOOR', one[0] * 30011.) + q.math('FLOOR', one[1] * 30011.) * 30011., next(s for s in n.inputs if s.name == 'Group ID')); held = X(q, next(s for s in n.outputs if s.name == 'Total' and s.enabled))
    outside = q.math('GREATER_THAN', rope, .5) * q.math('LESS_THAN', q.split(at_lock(q.xyz(grows, 0., 0.).s))[0], 1.5); few = q.math('GREATER_THAN', rope, .5) * q.math('LESS_THAN', held, X(q, t['Hairs']) * X(q, t.per(1., .4, .12, kind='FLOAT')) * size * size * .01 * .38)
    pts = store(t, pts, 'short', few, 'FLOAT'); pts = t.node('GeometryNodeDeleteGeometry', {'Geometry': pts, 'Selection': outside.s}, domain='POINT')   # a rope with only a few hairs would be a wisp across the face, so they stay short and flat. Those from outside the hairline go
    pts = store(t, pts, 'root', t.attr('here')); pts = store(t, pts, 'here', mixed(t.attr('here'), at_lock(t.attr('here')))); pts = store(t, pts, 'facing', mixed(t.attr('facing'), at_lock(t.attr('facing'))))
    middle = t.v('SUBTRACT', cell.outputs['Position'], rest); x, y, z = q.split(mixed(rest, cell.outputs['Position']))   # a lock never splits at the parting
    # which way it sets off
    out = v('NORMALIZE', unturned(t.attr('facing'))); stand, swept = X(q, t['Stand up']), X(q, t['Swept back']); part = x - X(q, t['Parting']) * 1000.; behind = q.ramp(y, 60., 125.)
    side = q.ramp(part + (q.noise(rest, .12, 1.) - .5) * 5. + r(10, -1.2, 1.2), -1., 1.) * 2. - 1.; fore = q.bell(part, 16.) * q.ramp(y, 90., 45.); way = q.xyz(side * (1. - swept) * (1. - .75 * behind) * (1. - .45 * fore), .25 + .55 * fore + 1.3 * swept + .8 * behind, -.25 - .6 * behind - .5 * q.ramp(z, 60., 0.)).s
    way = v('NORMALIZE', v('SUBTRACT', way, scaled(t, out, X(q, v('DOT_PRODUCT', way, out))))); loose = q.xyz(r(1, -1.), r(2, -1.), r(3, -1.)).s; group = v('SUBTRACT', cell.outputs['Color'], t.xyz(.5, .5, .5))
    crest = q.ramp(X(q, t.split(out)[2]), .35, .95) * (1. - q.ramp(stand, .45, .85)); lift = (.22 + .25 * q.least(X(q, t['Volume']), 2.)) * (1. - .45 * crest); rise = stand * (1. - .8 * crest)   # hair on top would balance on end
    go = t.add(scaled(t, way, 1. - rise), scaled(t, out, (lift + .10 * fore) * (1. - rise) + rise), scaled(t, loose, .06 + .16 * rise), scaled(t, group, .10 + .35 * rise)); go = v('NORMALIZE', go)
    steep = q.most(X(q, t.split(go)[2]) - .30 + .28 * rope - .70 * q.ramp(stand, .3, .8), 0.); go = v('NORMALIZE', t.add(go, q.xyz(side * steep * .8, steep * .2, steep * (-1. - .6 * rope)).s))   # combed back up the forehead, it would balance on end, so it leans to its own side
    # how long it is. With no layers, hair from lower down is shorter, so that the ends meet
    full = X(q, t['Length']); lay = q.most(X(q, t['Layers']), stand); drop = (105. - z) * .00105; long = q.most(full - drop * (1. - lay), .012) * (1. - .10 * lay * r(4)) * (1. - (.04 + .10 * tight * (1. - rope)) * mine(5)) * (.35 + .65 * q.most(q.ramp(edge, -1., 9.), rope))
    a_ = lambda n: X(q, t.attr(n, 'FLOAT')); layer = .0012 + (.0025 + .0065 * q.ramp(z, -40., 95.)) * X(q, t['Volume']) * (.35 + .65 * r(6))
    for name, val in (('go', turned(go)), ('calm', calm(t.attr('root'))), ('middle', turned(scaled(t, middle, .001))), ('off', v('SUBTRACT', t.attr('root'), t.attr('here'))), ('lead', q.xyz(one[0], one[1], one[2]).s)): pts = store(t, pts, name, val)
    for name, val in (('long', long * (1. - a_('short')) + q.least(long, .020) * a_('short')), ('layer', layer * (1. - .7 * a_('short'))), ('thick', X(q, t['Hair width']) * .5 * mine(7, .75, 1.15) * X(q, t.per(1., 2., 6., kind='FLOAT'))), ('own', mine(8)), ('fall', q.math('GREATER_THAN', y + (one[0] - .5) * 30., 62.) * 2. - 1.), ('perch', X(q, t.node('ShaderNodeValue')) * 0.), ('turnoff', mine(9))): pts = store(t, pts, name, val, 'FLOAT')
    # tucked hair goes by way of three places: above the ear, behind it, and behind the shoulder. They are found on this body, so they move with any face, age or pose
    spread = t.move(store(t, solid, 'here', t.node('GeometryNodeInputPosition')), t.scale(t.attr('rest'), .001)); there = lambda a, b, c_: nearest(t, spread, t.attr('here'), q.xyz(a * .001, b * .001, c_ * .001).s); gap = lambda a, b: X(q, t.v('DISTANCE', a, b))
    hand = q.math('GREATER_THAN', part + (q.noise(rest, .12, 1.) - .5) * 5., 0.) * 2. - 1.; lot = lambda k: q.math('FRACT', one[0] * (9.17 + 2.3 * k) + one[1] * (4.63 + 3.1 * k)); high_up = q.ramp(z, 10., 95.)
    w1, w2, w3 = there(hand * 74., 66. + 10. * lot(1), 15. + 16. * high_up + 5. * r(21)), there(hand * 72. * (1. - q.ramp(y, 85., 125.)) + x * q.ramp(y, 85., 125.), 88. + 9. * lot(2) + .9 * q.most(y - 74., 0.), -18. - 22. * r(22)), there(q.least(q.most(x * .62 + 52. * (r(23) - .5), -72.), 72.), 300., -165. - 130. * r(24))
    tuck = q.math('LESS_THAN', lot(3) * .999 + .0005, X(q, t['Tucked left']) * (hand * .5 + .5) + X(q, t['Tucked right']) * (.5 - hand * .5)); back_ = q.math('LESS_THAN', lot(4) * .999 + .0005, X(q, t['Behind the shoulders'])); root = t.attr('root')
    front, mid = q.math('LESS_THAN', y, 74.), q.math('LESS_THAN', y, 120.) * q.math('GREATER_THAN', z, -12.); reach1 = q.math('GREATER_THAN', q.most(long, full * .75), (gap(root, w1) + gap(w1, w2)) * 1.12 + .015); reach2 = q.math('GREATER_THAN', long, gap(root, w2) * 1.15 + .015); far3 = front * (gap(root, w1) + gap(w1, w2)) + (1. - front) * mid * gap(root, w2) + gap(w2, w3)
    lies = back_ * q.math('GREATER_THAN', long, far3 * 1.05 + .03); lies = lies * (1. - q.most(front, mid) * (1. - tuck)); by1, by2 = front * tuck * reach1, (1. - front) * mid * tuck * reach2; begin = 4. - 4. * by1 - 3. * by2 - 2. * lies * (1. - by1) * (1. - by2)
    for name, val in (('w1', w1), ('w2', w2), ('w3', w3)): pts = store(t, pts, name, val)
    pts = store(t, pts, 'stage', begin, 'FLOAT'); pts = store(t, pts, 'last', 9., 'FLOAT'); pts = store(t, pts, 'after', 4. - 2. * lies, 'FLOAT'); pts = store(t, pts, 'fall', q.most(a_('fall'), q.most(by1, by2) * 2. - 1.), 'FLOAT')
    pts = store(t, pts, 'strand', t.node('GeometryNodeInputIndex'), 'INT'); pts = store(t, pts, 'step', 0., 'FLOAT'); pts = store(t, pts, 'at', t.attr('here')); pts = store(t, pts, 'face', v('NORMALIZE', t.attr('facing')))
    pts = t.move(pts, t.add(t.attr('here'), scaled(t, v('NORMALIZE', t.attr('facing')), -.0005)))
    for name in ('here', 'facing', 'rest', 'edge', 'inside'): pts = t.node('GeometryNodeRemoveAttribute', {'Geometry': pts, 'Name': name})
    # the walk
    late = q.least(q.most(X(q, t['Curl size']) - .009, 0.) * 9., .06) * (1. - X(q, t['Stand up']))   # big curls start further from the head, or they would stand up in loops on top
    a = lambda n, k='FLOAT': X(q, t.attr(n, k)); P = lambda: t.node('GeometryNodeInputPosition')
    ri, ro = (t.g.nodes.new('GeometryNodeRepeat' + k) for k in ('Input', 'Output')); ri.pair_with_output(ro); ro.repeat_items.new('GEOMETRY', 'Trail'); ri.inputs['Iterations'].default_value = STEPS; t.put(pts, ri.inputs['Geometry']); t.put(pts, ri.inputs['Trail'])
    # short steps at the root and longer ones later, or the first would cut through the curve of the head and leave a bald strip
    g = ri.outputs['Geometry']; k = X(q, ri.outputs['Iteration']) + 1.; gone = a('long') * q.math('POWER', k / STEPS, 1.7); step = gone - a('long') * q.math('POWER', (k - 1.) / STEPS, 1.7); bent = 1. - q.math('EXPONENT', step * -34. * (1. - stand)); d = v('NORMALIZE', t.add(scaled(t, t.attr('go'), 1. - bent), scaled(t, t.xyz(0., 0., -1.), bent), scaled(t, chest(q.xyz(0., a('fall'), 0.).s), a('perch') * (1. - stand) * .8)))
    # on its way to a place, it follows the head towards it. Lying on the back, it runs down the back and weighs little
    stage = a('stage'); led = q.math('LESS_THAN', stage, 2.5); goal = pick(q.math('GREATER_THAN', stage, .5).s, t.attr('w1'), pick(q.math('GREATER_THAN', stage, 1.5).s, t.attr('w2'), t.attr('w3'))); to_go = v('SUBTRACT', goal, P()); flat_ = v('SUBTRACT', to_go, scaled(t, t.attr('face'), q.least(X(q, v('DOT_PRODUCT', to_go, t.attr('face'))), 0.))); way_ = v('NORMALIZE', flat_)
    down = v('NORMALIZE', t.add(chest(q.xyz(0., .12, -1.).s), t.xyz(0., 0., -.35))); d = pick(led.s, pick(q.math('LESS_THAN', stage, 3.5).s, d, v('NORMALIZE', t.add(scaled(t, t.attr('go'), .4), down))), v('NORMALIZE', t.add(scaled(t, t.attr('go'), .35 * q.ramp(gone, .05, 0.) + .15), way_)))
    left_ = X(q, v('LENGTH', flat_)); there_ = led * q.math('LESS_THAN', stage, 1.5) * q.math('LESS_THAN', left_, step * 1.05); near_ = led * q.math('GREATER_THAN', stage, 1.5) * q.math('LESS_THAN', left_, q.most(step * 1.05, .035)); past = led * (1. - there_) * q.math('GREATER_THAN', left_, a('last') - step * .15) * q.math('LESS_THAN', left_, .02); on_ = q.most(q.most(there_, past), near_)
    g = store(t, g, 'was', P()); g = store(t, g, 'go', d); to = pick(there_.s, t.add(P(), scaled(t, t.attr('go'), step)), goal); g = store(t, g, 'next', to); g = store(t, g, 'last', left_ + on_ * 9., 'FLOAT'); g = store(t, g, 'stage', stage + on_ * (1. + q.math('COMPARE', stage, 1., .1) * (a('after') - 2.)), 'FLOAT'); to = t.attr('next')
    g = t.move(g, to); under, faces = lies_on(t, q, solid, clothes, P()); g = store(t, g, 'at', under); g = store(t, g, 'face', faces)
    high = X(q, v('DOT_PRODUCT', v('SUBTRACT', P(), t.attr('at')), t.attr('face'))); want = (a('layer') + X(q, t['Curl']) * X(q, t['Curl size']) * .62 + rope * girth * (1. - a('short'))) * q.ramp(gone, 0., .03 + late * 1.3); push = q.most(want - high, 0.); g = store(t, g, 'push', push, 'FLOAT'); g = store(t, g, 'perch', q.ramp(X(q, t.split(t.attr('face'))[2]), .25, .8) * q.math('GREATER_THAN', push, 0.) * q.math('GREATER_THAN', X(q, t.split(t.attr('root'))[2]) - X(q, t.split(P())[2]), .10), 'FLOAT')   # lying on a shoulder, so it slips off to the front or the back
    g = t.move(g, t.add(P(), scaled(t, t.attr('face'), a('push')))); into = q.least(X(q, v('DOT_PRODUCT', t.attr('go'), t.attr('face'))), 0.) * q.math('GREATER_THAN', a('push'), 0.); g = store(t, g, 'go', v('NORMALIZE', v('SUBTRACT', t.attr('go'), scaled(t, t.attr('face'), into)))); g = store(t, g, 'step', k, 'FLOAT')
    # anything else in the way, such as a desk top. It's met along the way, so a strand can't jump through something thin. It stops there and lies down
    hit, spot, face = stopped(t, q, things, t.attr('was'), P()); g = t.node('GeometryNodeStoreNamedAttribute', {'Geometry': g, 'Name': 'met', 'Value': hit}, data_type='BOOLEAN', domain='POINT'); g = store(t, g, 'on', pick(t.attr('met', 'BOOLEAN'), P(), spot)); g = store(t, g, 'up', face); met = t.attr('met', 'BOOLEAN')
    along_ = t.add(t.attr('go'), scaled(t, v('SUBTRACT', t.attr('lead'), t.xyz(.5, .5, .5)), .35)); g = store(t, g, 'at', pick(met, t.attr('at'), t.attr('on'))); g = store(t, g, 'face', pick(met, t.attr('face'), t.attr('up'))); g = store(t, g, 'go', pick(met, t.attr('go'), v('NORMALIZE', v('SUBTRACT', along_, scaled(t, t.attr('up'), X(q, v('DOT_PRODUCT', along_, t.attr('up'))))))))
    g = t.move(g, pick(met, P(), t.add(t.attr('on'), scaled(t, t.attr('up'), a('layer')))))
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(g, j.inputs[0]); t.g.links.new(ri.outputs['Trail'], j.inputs[0]); t.put(g, ro.inputs['Geometry']); t.put(j.outputs[0], ro.inputs['Trail'])
    c = t.node('GeometryNodePointsToCurves', {'Points': ro.outputs['Trail'], 'Curve Group ID': t.attr('strand', 'INT'), 'Weight': t.attr('step', 'FLOAT')})
    # the curls
    curl = X(q, t['Curl']); wide = X(q, t['Curl size']); pitch = wide * 1.35; turns = q.most(a('long') / pitch * q.math('GREATER_THAN', curl, .001), a('long') / (girth * 5.) * rope)
    c = t.node('GeometryNodeCurveSplineType', {'Curve': c}, spline_type='CATMULL_ROM'); count = q.math('CEIL', q.least(q.most(turns * X(q, t.per(8., 6., 4., kind='FLOAT')), X(q, t.per(32., 27., 22., kind='FLOAT'))), X(q, t.per(160., 90., 30., kind='FLOAT')) * (1. + .6 * rope))); path = c; c = t.node('GeometryNodeResampleCurve', {'Curve': c, 'Count': count.s})
    sp = t.g.nodes.new('GeometryNodeSplineParameter'); f = q.math('POWER', X(q, sp.outputs['Factor']), 1. + .7 * (1. - q.most(q.ramp(X(q, t['Curl']), .3, .7), rope)))   # the points are closer together at the root too
    def along(val): n = t.node('GeometryNodeSampleCurve', {'Curves': path, 'Factor': f.s, 'Curve Index': t.node('GeometryNodeCurveOfPoint', {}, 'Curve Index')}, None, mode='FACTOR', data_type='FLOAT_VECTOR'); t.put(val, next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return n, next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    first, at = along(t.attr('at')); c = store(t, c, 'tang', first.outputs['Tangent']); c = store(t, c, 'spot', first.outputs['Position']); c = store(t, c, 'at', at); c = store(t, c, 'face', along(t.attr('face'))[1]); c = store(t, c, 'f', f, 'FLOAT'); c = store(t, c, 'far', f * X(q, t.node('GeometryNodeSplineLength', {}, 'Length')), 'FLOAT')
    c = t.move(c, t.attr('spot')); f, far, tang = a('f'), a('far'), t.attr('tang')
    e1 = v('NORMALIZE', v('CROSS_PRODUCT', tang, t.xyz(.35, .87, .31))); e2 = v('CROSS_PRODUCT', tang, e1)
    c = store(t, c, 'e1', e1); c = store(t, c, 'e2', e2); lead = q.split(t.attr('lead')); frizz = X(q, t['Frizz']); own = q.ramp(a('own'), 1. - frizz * .5, 1.) + .10 * frizz * frizz; clump = X(q, t['Clumping']) * (1. - .8 * own)
    wander = v('SUBTRACT', q.node('ShaderNodeTexNoise', {'Vector': t.add(scaled(t, t.attr('calm'), 45. * (1. - rope)), scaled(t, t.attr('lead'), 9.), q.xyz(0., 0., far * 14.).s), 'Scale': 1., 'Detail': 1.}, 'Color').s, t.xyz(.5, .5, .5)); stray = v('SUBTRACT', q.node('ShaderNodeTexNoise', {'Vector': q.xyz(a('own') * 800., a('turnoff') * 500., far * 60.).s, 'Scale': 1., 'Detail': 1.}, 'Color').s, t.xyz(.5, .5, .5))
    angle = 6.28318 * (far / (pitch * (.8 + .4 * lead[1])) + lead[0] + (a('turnoff') - .5) * (.10 + 1.0 * own)) * (q.math('GREATER_THAN', lead[2], .5) * 2. - 1.); rad = wide * .5 * curl * q.ramp(far, wide * .15, wide * 1.6 + late) * (.75 + .5 * lead[1]) * (1. + .5 * (a('own') - .5) * own)
    # locs: a hair keeps its place in a round rope. Plaited, the rope is three strands that cross over and under each other
    ir, ia = q.sqrt(a('own')), (a('turnoff') + far / (girth * 5.) * (1. - plait) * (.8 + .5 * lead[1])) * 6.28318; third = q.math('FLOOR', q.math('FRACT', a('turnoff') * 7.31 + a('own') * 3.7) * 2.9999); ph = (far / (girth * 5.) + lead[0]) * 6.28318 + third * 2.0944; thin = girth * (1. - .25 * f) * (1. + .34 * (q.noise(q.xyz(lead[0] * 90., lead[1] * 90., far * 55.), 1., 1.) - .5) * 2. * (1. - plait))
    bulk = ir * (1. - .48 * plait); r1 = thin * (bulk * q.math('COSINE', ia) + plait * .74 * q.math('SINE', ph)); r2 = thin * (bulk * q.math('SINE', ia) * (1. - .2 * plait) + plait * .40 * q.math('SINE', ph * 2.)); held = rope * q.ramp(far, 0., .018) * (1. - a('short'))
    narrow = q.least(clump * 1.15, .97) * (1. - .8 * a('short')) * q.ramp(far, 0., .02 + late * 1.6); c = t.move(c, t.add(P(), scaled(t, t.attr('off'), (1. - narrow) * (1. - held)), scaled(t, t.attr('e1'), r1 * held), scaled(t, t.attr('e2'), r2 * held), scaled(t, t.attr('middle'), (1. - tight) * q.least(clump * (.55 + .4 * f + .75 * q.least(curl * 1.5, 1.)), .95) * q.ramp(far, 0., .02)), scaled(t, wander, .020 * q.ramp(far, .0, .12) * (1. - .6 * stand)), scaled(t, stray, (.0004 + .0022 * frizz + .010 * own * frizz) * (1. - .5 * rope) * q.ramp(far, 0., .04)), scaled(t, t.attr('e1'), rad * q.math('COSINE', angle)), scaled(t, t.attr('e2'), rad * q.math('SINE', angle))))
    high = X(q, v('DOT_PRODUCT', v('SUBTRACT', P(), t.attr('at')), v('NORMALIZE', t.attr('face'))))
    c = t.move(c, t.add(P(), scaled(t, v('NORMALIZE', t.attr('face')), q.most(.0008 * q.ramp(far, .001, .006) - high, 0.) * q.math('GREATER_THAN', high, -.02) * q.math('GREATER_THAN', far, .001))))   # anything still under the skin is lifted out
    hit, spot, face = stopped(t, q, things, t.attr('spot'), P()); c = t.move(c, pick(hit, P(), t.add(spot, scaled(t, face, .0008))))
    c = t.node('GeometryNodeSetCurveRadius', {'Curve': c, 'Radius': (a('thick') * (1. - .6 * q.ramp(f, .7, 1.))).s})
    for n in ('calm', 'off', 'go', 'middle', 'root', 'lead', 'long', 'layer', 'thick', 'own', 'turnoff', 'strand', 'step', 'at', 'face', 'push', 'fall', 'perch', 'w1', 'w2', 'w3', 'stage', 'after', 'next', 'last', 'was', 'met', 'on', 'up', 'short', 'e1', 'e2', 'tang', 'spot', 'f', 'far'): c = t.node('GeometryNodeRemoveAttribute', {'Geometry': c, 'Name': n})
    return t.done(t.node('GeometryNodeSetMaterial', {'Geometry': c, 'Material': t['Hair']}))


def build(): offer('Hair worn loose, from a tight afro to long and straight, for the Human body', hair())
