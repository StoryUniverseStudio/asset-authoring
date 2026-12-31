"""Builds the Tied hair node group: hair drawn over the head to one or two ties, and then a ponytail, a braid or a bun. It takes a Body, like the other hair, and grows from the same scalp.
Each strand is walked over the skin to its tie. What comes after the tie follows one path, which hangs, rests on the shoulders or winds into a bun, and every strand keeps its own place around that path."""
from human.on_body import start, body, rnd, store, scaled
from human.scalp import scalp, nearest
from human.sums import X
from human.files import offer

NAME = 'Tied hair'; STEPS = 20; PATH = 40; PI = 3.14159265


def hair():
    t, q = start(NAME); S = t.setting; v = t.v; P = lambda: t.node('GeometryNodeInputPosition'); a = lambda n, k='FLOAT': X(q, t.attr(n, k)); dot = lambda a_, b_: X(q, v('DOT_PRODUCT', a_, b_)); unit = lambda a_: v('NORMALIZE', a_); sub = lambda a_, b_: v('SUBTRACT', a_, b_)
    t.g.interface.new_socket('Style', in_out='INPUT', socket_type='NodeSocketMenu').description = 'What the hair does after the tie'
    n = t.g.nodes.new('GeometryNodeMenuSwitch'); n.data_type = 'INT'; n.enum_items.clear(); [n.enum_items.new(k) for k in ('Ponytail', 'Braid', 'Bun')]
    for i in range(3): n.inputs[i + 1].default_value = i
    t.g.links.new(t['Style'], n.inputs[0]); style = X(q, n.outputs[0]); next(s for s in t.g.interface.items_tree if s.name == 'Style').default_value = 'Ponytail'; braid, bun = q.math('COMPARE', style, 1., .1), q.math('COMPARE', style, 2., .1)
    S('Clothes', 'Object', tip='Something else for it to rest on, such as a shirt. Leave it empty for none'); S('Two', 'Bool', False, tip='One on each side of the parting'); S('Height', 'Float', .5, 0, 1, 'FACTOR', 'Of the tie. 0 is at the nape and 1 is on top'); S('Apart', 'Float', .6, 0, 1, 'FACTOR', 'How far round to the side two ties are')
    S('Hairs', 'Float', 120., 0, 300, tip='For each square centimetre at Hero'); S('Length', 'Float', .32, .03, .8, 'DISTANCE', 'After the tie. A bun ignores it'); S('Thickness', 'Float', 1., .4, 2., 'FACTOR', 'Of the ponytail, braid or bun')
    S('Volume', 'Float', .3, 0, 1, 'FACTOR', 'How loosely it lies over the head. 0 is pulled tight'); S('Messy', 'Float', .3, 0, 1, 'FACTOR'); S('Parting', 'Float', .0, -.05, .05, 'DISTANCE', "With two ties. Positive is towards the person's own left")
    S('Curl', 'Float', .1, 0, 1, 'FACTOR', 'In a ponytail'); S('Curl size', 'Float', .03, .004, .06, 'DISTANCE', 'Across one curl')
    S('Hairline', 'Float', 0., -.012, .03, 'DISTANCE', 'Moves the front up'); S('Temples', 'Float', 0., 0, .04, 'DISTANCE', 'How far the hair has gone back at the temples'); S('Hair width', 'Float', .00007, .00002, .0002, 'DISTANCE'); S('Seed', 'Int', 1, 0, 1000); S('Hair', 'Material')
    solid, flat, edge = scalp(t, q, body(t)); two = X(q, t['Two']); seed = X(q, t['Seed']) * 10.; mine = lambda k, lo=0., hi=1.: rnd(q, (seed + k).s, lo, hi)
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(solid, j.inputs[0]); t.g.links.new(t.node('GeometryNodeObjectInfo', {'Object': t['Clothes']}, None, transform_space='RELATIVE').outputs['Geometry'], j.inputs[0]); floor = j.outputs[0]
    wide = .0115 * X(q, t['Thickness']) * (1. - .10 * two)   # half the width of the tie
    rise = (-38. + 118. * X(q, t['Height'])) * PI / 180.; cos, sin = lambda x: q.math('COSINE', x), lambda x: q.math('SINE', x)
    def tie(side):   # the middle of a tie, which way it faces, and which way is sideways there
        turn = side * X(q, t['Apart']) * 1.45; aim = q.xyz(sin(turn) * cos(rise) * .13, .060 + cos(turn) * cos(rise) * .13, .020 + sin(rise) * .13).s; out = unit(nearest(t, flat, t.attr('facing'), aim)); return t.add(nearest(t, flat, t.attr('here'), aim), scaled(t, out, wide * .35)), out, unit(v('CROSS_PRODUCT', t.add(out, t.xyz(0., .25, -.1)), t.xyz(0., 0., -1.)))
    # the path after each tie
    line = t.node('GeometryNodeMeshLine', {'Count': (1. + two).s}, 0); own = X(q, t.node('GeometryNodeInputIndex')); side = (own * 2. - 1.) * two; at, out, across = tie(side)
    for name, val in (('at', at), ('out', out), ('go', unit(t.add(out, t.xyz(0., 0., .15))))): line = store(t, line, name, val)
    line = store(t, line, 'who', own, 'FLOAT'); line = store(t, line, 'step', 0., 'FLOAT'); line = t.node('GeometryNodeMeshToPoints', {'Mesh': t.move(line, t.attr('at'))}, 0)
    ri, ro = (t.g.nodes.new('GeometryNodeRepeat' + k) for k in ('Input', 'Output')); ri.pair_with_output(ro); ro.repeat_items.new('GEOMETRY', 'Trail'); ri.inputs['Iterations'].default_value = PATH; t.put(line, ri.inputs['Geometry']); t.put(line, ri.inputs['Trail'])
    g = ri.outputs['Geometry']; k = X(q, ri.outputs['Iteration']) + 1.; step = X(q, t['Length']) * 1.02 / PATH; bent = 1. - q.math('EXPONENT', step * -30.); g = store(t, g, 'go', unit(t.add(scaled(t, t.attr('go'), 1. - bent), scaled(t, t.xyz(0., 0., -1.), bent)))); g = t.move(g, t.add(P(), scaled(t, t.attr('go'), step)))
    g = store(t, g, 'on', nearest(t, floor, P(), P())); g = store(t, g, 'face', unit(nearest(t, floor, t.node('GeometryNodeInputNormal'), P()))); push = q.most(wide * (1.25 - .35 * braid) * q.ramp(k, 0., 6.) - dot(sub(P(), t.attr('on')), t.attr('face')), 0.); g = store(t, g, 'push', push, 'FLOAT'); g = store(t, g, 'close', q.math('LESS_THAN', dot(sub(P(), t.attr('on')), t.attr('face')), .05), 'FLOAT')
    g = t.move(g, t.add(P(), scaled(t, t.attr('face'), a('push')))); g = store(t, g, 'go', unit(sub(t.attr('go'), scaled(t, t.attr('face'), q.least(dot(t.attr('go'), t.attr('face')), 0.) * q.math('GREATER_THAN', a('push'), 0.))))); g = store(t, g, 'step', k, 'FLOAT')
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(g, j.inputs[0]); t.g.links.new(ri.outputs['Trail'], j.inputs[0]); t.put(g, ro.inputs['Geometry']); t.put(j.outputs[0], ro.inputs['Trail'])
    # a bun winds round the tie, up and inwards, and tucks its end in
    s = a('step') / PATH; coil = 2. * PI * 1.9 * s; b_out = t.attr('out'); b_x = unit(v('CROSS_PRODUCT', t.add(b_out, t.xyz(0., .25, -.1)), t.xyz(0., 0., -1.))); b_x = unit(sub(b_x, scaled(t, b_out, dot(b_x, b_out)))); b_y = v('CROSS_PRODUCT', b_out, b_x); ring = wide * (1.95 * q.ramp(s, 0., .10) - 1.85 * q.ramp(s, .45, .95)) * (1. + .13 * sin(coil * 1.37 + 1.)); high = wide * (.95 + 1.05 * q.ramp(s, .40, .85) - .55 * q.ramp(s, .86, 1.) + .16 * sin(coil * 1.71))
    wound = t.add(t.attr('at'), scaled(t, b_out, high), scaled(t, b_x, ring * cos(coil)), scaled(t, b_y, ring * sin(coil)))
    trail = t.move(ro.outputs['Trail'], t.node('GeometryNodeSwitch', {'Switch': bun.s, 'False': P(), 'True': wound}, input_type='VECTOR'))
    path = t.node('GeometryNodeCurveSplineType', {'Curve': t.node('GeometryNodePointsToCurves', {'Points': trail, 'Curve Group ID': t.node('GeometryNodeInputNamedAttribute', {'Name': 'who'}, data_type='FLOAT'), 'Weight': t.attr('step', 'FLOAT')})}, spline_type='CATMULL_ROM'); path = t.node('GeometryNodeSetSplineResolution', {'Geometry': path, 'Resolution': 6})
    # the hairs, and which tie each goes to
    rest = t.attr('rest'); x, y, z = q.split(rest); part = x - X(q, t['Parting']) * 1000. + (q.noise(rest, .25, 1.) - .5) * 3.; seam = q.bell(part, 9.) * two; uneven = (q.noise(rest, .22, 2.) - .5) * 7.
    many = q.ramp(edge + uneven * (1. - .7 * seam), -1., 7.) * (1. + 1.2 * seam) * X(q, t['Hairs']) * 1e4 * X(q, t.per(1., .4, .12, kind='FLOAT')); n = t.node('GeometryNodeDistributePointsOnFaces', {'Mesh': flat, 'Seed': t['Seed']}, None, distribute_method='RANDOM'); t.put(many.s, next(s for s in n.inputs if s.name == 'Density' and s.enabled)); pts = n.outputs['Points']
    who = q.math('GREATER_THAN', part, 0.) * two; at, out, across = tie((who * 2. - 1.) * two)
    for name, val in (('at', at), ('out', out)): pts = store(t, pts, name, val)
    across = unit(sub(across, scaled(t, t.attr('out'), dot(across, t.attr('out'))))); pts = store(t, pts, 'across', across); pts = store(t, pts, 'down', v('CROSS_PRODUCT', t.attr('out'), t.attr('across')))
    for name, val in (('who', who), ('deep', mine(1)), ('one', mine(2)), ('two', mine(3)), ('thick', X(q, t['Hair width']) * .5 * mine(4, .75, 1.15) * X(q, t.per(1., 2., 5., kind='FLOAT'))), ('long', 1. - (.16 + .34 * (1. - braid)) * mine(5)), ('step', 0.)): pts = store(t, pts, name, val, 'FLOAT')
    pts = store(t, pts, 'strand', t.node('GeometryNodeInputIndex'), 'INT'); pts = store(t, pts, 'from', t.attr('here')); pts = t.move(pts, t.add(t.attr('here'), scaled(t, unit(t.attr('facing')), -.0005)))
    pts = store(t, pts, 'face', unit(t.attr('facing'))); pts = store(t, pts, 'spot', t.attr('rest'))
    # over the head to the tie
    ri, ro = (t.g.nodes.new('GeometryNodeRepeat' + k) for k in ('Input', 'Output')); ri.pair_with_output(ro); ro.repeat_items.new('GEOMETRY', 'Trail'); ri.inputs['Iterations'].default_value = STEPS; t.put(pts, ri.inputs['Geometry']); t.put(pts, ri.inputs['Trail'])
    g = ri.outputs['Geometry']; k = X(q, ri.outputs['Iteration']) + 1.; 
    to = sub(t.attr('at'), P()); far = X(q, v('LENGTH', to)); left = q.most(far * (1. + 6. * far * far) - wide, 0.); share = (2. * k - 1. + 3.) / ((STEPS + 1. - k) * (STEPS + k + 3.)); sx, sy, sz = q.split(t.attr('spot'))
    ear = q.math('GREATER_THAN', q.abs(sx), 45.) * q.bell(sy - 66., 24.) * q.ramp(sz, 24., 6.)   # up and over the ear
    way = t.add(to, scaled(t, t.xyz(0., 0., 1.), ear * far * 1.6)); way = unit(sub(way, scaled(t, t.attr('face'), dot(way, t.attr('face'))))); g = t.move(g, t.add(P(), scaled(t, way, left * share)))
    g = store(t, g, 'on', nearest(t, flat_here(t, flat), t.attr('here'), P())); g = store(t, g, 'face', unit(nearest(t, flat_here(t, flat), t.attr('facing'), t.attr('on')))); g = store(t, g, 'spot', nearest(t, flat_here(t, flat), t.attr('rest'), t.attr('on')))
    f = k / STEPS; near = X(q, v('LENGTH', sub(t.attr('at'), P()))); ridge = q.noise(q.xyz(q.math('ARCTAN2', dot(sub(t.attr('from'), t.attr('at')), t.attr('down')), dot(sub(t.attr('from'), t.attr('at')), t.attr('across'))) * 6.5, a('who') * 9., X(q, v('LENGTH', sub(t.attr('from'), t.attr('at')))) * 9.).s, 1., 2.); want = (.0009 + .0065 * q.ramp(ridge, .35, .68) * (.25 + X(q, t['Volume'])) * q.bell(f - .55, .42) + a('deep') * (.0016 + .55 * wide * q.bell(near / wide - 1., 2.2)) + .016 * X(q, t['Volume']) * (.35 + .65 * a('deep')) * sin(f * PI)) * q.ramp(f, 0., .18)
    g = t.move(g, t.add(t.attr('on'), scaled(t, t.attr('face'), want))); g = store(t, g, 'step', k, 'FLOAT'); j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(g, j.inputs[0]); t.g.links.new(ri.outputs['Trail'], j.inputs[0]); t.put(g, ro.inputs['Geometry']); t.put(j.outputs[0], ro.inputs['Trail'])
    # after the tie: more points for each strand, placed around the path
    end = store(t, ro.outputs['Geometry'], 'left it', P()); off = sub(P(), t.attr('at')); end = store(t, end, 'turn', q.math('ARCTAN2', dot(off, t.attr('down')), dot(off, t.attr('across'))), 'FLOAT')
    count = X(q, t.per(80, 46, 26)); dup = t.node('GeometryNodeDuplicateElements', {'Geometry': end, 'Amount': q.math('FLOOR', count + .5).s}, None, domain='POINT'); tail = store(t, dup.outputs['Geometry'], 'f', (X(q, dup.outputs['Duplicate Index']) + 1.) / count, 'FLOAT'); tail = store(t, tail, 'step', STEPS + a('f') * count, 'FLOAT')
    long = q.math('ADD', X(q, t['Length']) * (1. - bun), bun * wide * 2. * PI * 1.9 * 1.9); u = a('f') * a('long') * (1. - bun * .12 * a('one')); far = u * long
    n = t.node('GeometryNodeSampleCurve', {'Curves': path, 'Factor': u.s, 'Curve Index': q.math('FLOOR', a('who') + .5).s}, None, mode='FACTOR'); tail = store(t, tail, 'mid', n.outputs['Position']); tail = store(t, tail, 'tan', unit(n.outputs['Tangent'])); tan = t.attr('tan')
    ref = t.node('GeometryNodeSwitch', {'Switch': bun.s, 'False': t.attr('across'), 'True': t.attr('out')}, input_type='VECTOR'); tail = store(t, tail, 'e1', unit(sub(ref, scaled(t, tan, dot(ref, tan))))); tail = store(t, tail, 'e2', v('CROSS_PRODUCT', tan, t.attr('e1')))
    rad = q.sqrt(a('deep')); turn = a('turn')
    # ponytail: tight at the tie, full below it, thinner at the end
    full = wide * (1. + 1.25 * q.ramp(far, .002, .09)) * (1. - .68 * q.ramp(u, .45, 1.)); lock = q.math('FLOOR', a('one') * 46.); lk = lambda m: q.math('FRACT', lock * m + .137 * a('who')); ct = far / (X(q, t['Curl size']) * 2.2) * 2. * PI * (.85 + .3 * lk(.619)) + lk(.377) * 2. * PI; cr = X(q, t['Curl size']) * .5 * X(q, t['Curl']) * q.ramp(far, .01, .07)
    lr, la = q.sqrt(lk(.7549)), lk(.5698) * 2. * PI; gather = .30 * q.ramp(far, .02, .10) + .45 * q.ramp(u, .3, .95); sway = X(q, t['Length']) * .11 * q.ramp(u, .1, 1.); px = (rad * cos(turn) * (1. - gather) + lr * cos(la) * gather) * full * 1.2 + cr * cos(ct) + sway * (lk(.2954) - .5); py = (rad * sin(turn) * (1. - gather) + lr * sin(la) * gather) * full * .85 + cr * sin(ct) + sway * (lk(.8413) - .5)
    # braid: three strands that cross over and under each other, and a loose end
    lobe = q.math('FLOOR', q.math('FRACT', turn / (2. * PI) + 1.) * 2.9999); girth = wide * 1.12 * (1. - .42 * u); ph = far / (wide * 4.6) * 2. * PI + lobe * 2. * PI / 3.; tuft = q.ramp(u, .90, .92); on = q.ramp(far, .002, .022) * (1. - tuft); ir, ia = q.sqrt(a('one')), a('two') * 2. * PI
    bx = on * girth * .74 * sin(ph) + ir * cos(ia) * girth * (.50 - .22 * q.bell(u - .915, .012)) * (1. + .5 * q.ramp(u, .92, 1.)); by = on * girth * .40 * sin(ph * 2.) + ir * sin(ia) * girth * (.40 - .15 * q.bell(u - .915, .012)) * (1. + .5 * q.ramp(u, .92, 1.))
    # bun: one thick twisted rope
    tw = turn + far * 17.; body_ = wide * 1.55 * (.65 + .35 * q.ramp(u, 0., .12)) * (1. + .16 * sin(turn * 5. + a('who')) * q.ramp(u, .02, .1)) * (1. - .25 * q.ramp(u, .6, 1.)); nx, ny = rad * cos(tw) * body_, rad * sin(tw) * body_
    pony = 1. - braid - bun; ox = px * pony + bx * braid + nx * bun; oy = py * pony + by * braid + ny * bun
    placed = t.add(t.attr('mid'), scaled(t, t.attr('e1'), ox), scaled(t, t.attr('e2'), oy)); into = q.ramp(far, 0., .014); tail = t.move(tail, t.add(scaled(t, t.attr('left it'), 1. - into), scaled(t, placed, into)))
    n = t.node('GeometryNodeSampleCurve', {'Curves': path, 'Factor': u.s, 'Curve Index': q.math('FLOOR', a('who') + .5).s}, None, mode='FACTOR', data_type='FLOAT'); t.put(t.attr('close', 'FLOAT'), next(s for s in n.inputs if s.name == 'Value' and s.enabled)); touching = q.most(q.math('GREATER_THAN', X(q, next(s for s in n.outputs if s.name == 'Value' and s.enabled)), .01), q.most(bun, q.math('LESS_THAN', far, .05)))
    on, face = nearest(t, floor, P(), P()), unit(nearest(t, floor, t.node('GeometryNodeInputNormal'), P())); high = dot(sub(P(), on), face); tail = t.move(tail, t.add(P(), scaled(t, face, q.most(.0008 + .002 * a('two') - high, 0.) * q.math('GREATER_THAN', high, -.03))), touching.s)   # only hair that is close to the body has to be kept out of it
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(tail, j.inputs[0]); t.g.links.new(ro.outputs['Trail'], j.inputs[0])
    c = t.node('GeometryNodeCurveSplineType', {'Curve': t.node('GeometryNodePointsToCurves', {'Points': j.outputs[0], 'Curve Group ID': t.attr('strand', 'INT'), 'Weight': t.attr('step', 'FLOAT')})}, spline_type='CATMULL_ROM')
    messy = X(q, t['Messy']); f = X(q, t.g.nodes.new('GeometryNodeSplineParameter').outputs['Factor']); wander = lambda key: sub(q.node('ShaderNodeTexNoise', {'Vector': key, 'Scale': 1., 'Detail': 1.}, 'Color').s, t.xyz(.5, .5, .5)); stray = q.ramp(a('two'), 1. - .10 * messy, 1.)
    c = t.move(c, t.add(P(), scaled(t, wander(q.xyz(a('one') * 900., a('two') * 700., f * 7.).s), (.0012 * messy + .022 * stray * messy) * q.ramp(f, 0., .12)), scaled(t, wander(scaled(t, P(), 28.)), .006 * messy * q.ramp(f, 0., .12) * (1. - .6 * braid))))
    c = t.node('GeometryNodeSetCurveRadius', {'Curve': c, 'Radius': (a('thick') * (1. - .6 * q.ramp(f, .8, 1.))).s})
    # a lock of the same hair, wound round the tie
    num = X(q, t.per(150, 60, 24)); rings = t.node('GeometryNodeMeshToPoints', {'Mesh': t.node('GeometryNodeMeshLine', {'Count': q.math('FLOOR', num * (1. + two) * (1. - bun) + .5).s}, 0)}, 0); i = X(q, t.node('GeometryNodeInputIndex')); which = q.math('GREATER_THAN', i + .5, num) * two; along = rnd(q, (seed + 21.).s)
    n = t.node('GeometryNodeSampleCurve', {'Curves': path, 'Length': (.004 + .010 * along).s, 'Curve Index': which.s}, None, mode='LENGTH'); rings = t.move(rings, n.outputs['Position']); size = wide * (1.02 + .10 * rnd(q, (seed + 22.).s) * (1. - q.abs(along * 2. - 1.)) ) + .0006
    rings = store(t, rings, 'thick', X(q, t['Hair width']) * .5 * X(q, t.per(1.2, 2.4, 6., kind='FLOAT')), 'FLOAT'); hoop = t.node('GeometryNodeInstanceOnPoints', {'Points': rings, 'Instance': t.node('GeometryNodeCurvePrimitiveCircle', {'Resolution': t.per(40, 28, 16), 'Radius': 1.}, 0, mode='RADIUS'), 'Rotation': t.node('FunctionNodeAlignRotationToVector', {'Vector': t.add(n.outputs['Tangent'], scaled(t, q.xyz(rnd(q, (seed + 23.).s, -1.), rnd(q, (seed + 24.).s, -1.), 0.).s, .10))}, axis='Z'), 'Scale': q.xyz(size, size, size).s})
    hoop = t.node('GeometryNodeRealizeInstances', (hoop,)); hoop = t.node('GeometryNodeSetCurveRadius', {'Curve': hoop, 'Radius': t.attr('thick', 'FLOAT')})
    j = t.g.nodes.new('GeometryNodeJoinGeometry'); t.g.links.new(c, j.inputs[0]); t.g.links.new(hoop, j.inputs[0]); c = j.outputs[0]
    for n in ('here', 'facing', 'rest', 'edge', 'inside', 'at', 'out', 'across', 'down', 'who', 'deep', 'one', 'two', 'thick', 'long', 'step', 'strand', 'from', 'face', 'spot', 'on', 'left it', 'turn', 'close', 'f', 'mid', 'tan', 'e1', 'e2'): c = t.node('GeometryNodeRemoveAttribute', {'Geometry': c, 'Name': n})
    return t.done(t.node('GeometryNodeSetMaterial', {'Geometry': c, 'Material': t['Hair']}))


def flat_here(t, flat):   # the scalp where it really is
    if not hasattr(t, 'real'): t.real = t.move(flat, t.attr('here'))
    return t.real


def build(): offer('Hair tied back in a ponytail, braid or bun, one or two of them, for the Human body', hair())
