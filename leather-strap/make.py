"""Builds the Leather strap node group: a Metal sheet without its hammer marks, laid along a curve, with stitches."""
from shapes import group, join, new, PlainNodes, swap

NAME = 'Leather strap'
MATERIALS = {'Leather': ((.15, .07, .035), 0, .5), 'Thread': ((.6, .52, .4), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only
DEFAULT = dict(Stitched=True, Holes=5)
LINKED = (('metal-sheet', 'Metal sheet'),)   # linked, and passed to build() in this order


def build(sheet):
    g, I, S = group('Leather strap')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .6, .02, 50, 'DISTANCE', 'Not used when the object is a curve: the strap then follows the curve from end to end'); S(p, 'Width', 'Float', .028, .004, 1, 'DISTANCE'); S(p, 'Thickness', 'Float', .0035, .0006, .03, 'DISTANCE'); S(p, 'Edge radius', 'Float', .0011, .0001, .01, 'DISTANCE', 'How rounded the edges are'); S(p, 'Across', 'Vector', (0., 1., 0.), tip='The direction the width lies in, when it follows a curve'); S(p, 'Across in the middle', 'Vector', (0., 0., 0.), tip='For a strap that twists, such as slack webbing that stands on its edge where it doubles back. 0, 0, 0 keeps to Across all the way'); S(p, 'Face the surface', 'Bool', False, tip='For a curve laid down with Lay on surface: the strap turns to lie flat on what is under it. Across is still used where the curve was left as drawn')
    p = I.new_panel('Ends'); menus = [S(p, f'End {k}', 'Menu') for k in '12']; S(p, 'Tip length', 'Float', .03, .002, 1, 'DISTANCE', 'For pointed ends')
    p = I.new_panel('Holes'); S(p, 'Holes', 'Int', 0, 0, 200, tip='In a row near End 2. None at Background'); S(p, 'Hole size', 'Float', .0055, .001, .05, 'DISTANCE'); S(p, 'First hole', 'Float', .055, .004, 5, 'DISTANCE', 'From End 2'); S(p, 'Hole spacing', 'Float', .025, .003, 1, 'DISTANCE')
    p = I.new_panel('Sewing'); S(p, 'Stitched', 'Bool', False, tip='A row of stitches along each edge'); S(p, 'Stitch', 'Float', .006, .002, .05, 'DISTANCE', 'From one stitch to the next'); S(p, 'Stitch inset', 'Float', .0042, .001, .1, 'DISTANCE', 'From the edge'); S(p, 'Crease', 'Float', .5, 0, 1, 'FACTOR', 'The line pressed in along each edge')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different strap for each number'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', 'Stretched and slightly wavy'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Leather', 'Material'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, add, mul, sub, div, mn, mx, cl = q.gi, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); close = q.lt(lvl, 1.5)
    ends = [q.choose(f'End {k}', ('Square', 'Rounded', 'Pointed')) for k in '12']; pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0])
    size = q.N('GeometryNodeAttributeDomainSize', component='CURVE'); q.L(gi['Geometry'], size.inputs[0]); curved = q.gt(size.outputs['Point Count'], 1.); cl_ = q.N('GeometryNodeCurveLength'); q.L(gi['Geometry'], cl_.inputs[0]); L_ = q.sw(curved, gi['Length'], mx(cl_.outputs[0], .01)); W, T = gi['Width'], gi['Thickness']
    # the flat strap is a Metal sheet without its hammer marks
    n = q.N('GeometryNodeGroup', node_tree=sheet); holes = gi['Holes']; row = add(mul(gi['First hole'], 2.), mul(mx(sub(holes, 1.), 0.), gi['Hole spacing']))
    for name, v in {'Length': L_, 'Width': W, 'Thickness': T, 'Edge radius': gi['Edge radius'], 'Tip length': gi['Tip length'], 'Hole size': gi['Hole size'], 'Hole margin': gi['First hole'], 'Holes per flap': holes, 'Flap 2': mul(mn(row, mul(L_, .95)), q.gt(holes, .5)), 'Seed': gi['Seed'], 'Unevenness': mul(gi['Unevenness'], .6), 'Hammer marks': 0., 'Pitting': 0., 'Edge wear': gi['Edge wear'], 'Metal': gi['Leather']}.items(): q.put(v, n.inputs[name])
    for i, e in enumerate(ends):
        s = q.N('GeometryNodeIndexSwitch', data_type='MENU'); s.index_switch_items.new(); q.L(e, s.inputs[0]); q.L(s.outputs[0], n.inputs[f'End {i + 1}'])
        for j, name in enumerate(('Square', 'Rounded', 'Pointed')): s.inputs[j + 1].default_value = name
    s = q.N('GeometryNodeIndexSwitch', data_type='MENU'); q.L(q.gt(lvl, .5), s.inputs[0]); q.L(s.outputs[0], n.inputs['Detail']); s.inputs[1].default_value, s.inputs[2].default_value = 'Hero', 'Standard'
    # the lightest version is a plain bar with enough steps to bend
    c = q.N('GeometryNodeMeshCube'); q.L(q.xyz(L_, W, T), c.inputs[0]); q.L(add(2., q.m('ROUND', div(L_, .022))), c.inputs[1]); c.inputs[2].default_value = 2; c.inputs[3].default_value = 2; plain = q.move(c.outputs[0], q.xyz(pos[0], pos[1], add(pos[2], mul(T, .5))))
    plain = q.store(plain, 'UVMap', q.xyz(pos[0], pos[1], 0.), 'FLOAT2', 'CORNER'); body = swap(q, close, plain, n.outputs[0])
    inset = gi['Stitch inset']; edge = sub(mul(W, .5), q.ab(pos[1])); line = mul(gi['Crease'], close, q.gauss(div(sub(edge, mn(mul(inset, .55), mul(W, .2))), .0008))); face = sub(mul(q.gt(pos[2], mul(T, .5)), 2.), 1.); ends_ = q.ease(sub(mul(L_, .5), q.ab(pos[0])), .001, .006)
    body, C = q.keep(body, dict(line=mul(line, ends_), edge=sub(1., q.ease(edge, .0004, .0035)))); body = q.move(body, q.xyz(pos[0], pos[1], sub(pos[2], mul(C['line'], ends_, face, mn(.0005, mul(T, .12))))))
    # stitches, right through
    long = sub(L_, mul(2., add(gi['Tip length'], .006))); lines = []
    for k in (-1., 1.):
        ln = q.N('GeometryNodeMeshLine', mode='OFFSET'); count = mul(mx(q.m('ROUND', div(long, gi['Stitch'])), 0.), gi['Stitched'], close); q.L(count, ln.inputs['Count']); q.L(q.xyz(mul(long, -.5), mul(sub(mul(W, .5), inset), k), mul(T, .5)), ln.inputs['Start Location']); q.L(q.xyz(gi['Stitch'], 0., 0.), ln.inputs['Offset']); lines.append(ln.outputs[0])
    c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(q.pick(lvl, 7., 3., 2.), c.inputs[1]); q.L(q.pick(lvl, 5., 2., 2.), c.inputs[2]); q.L(q.pick(lvl, 4., 2., 2.), c.inputs[3]); rx = sub(1., mul(pos[0], pos[0], 3.)); shape = q.move(c.outputs[0], q.xyz(pos[0], mul(pos[1], add(.4, mul(rx, .6))), mul(pos[2], add(.7, mul(rx, .3)), q.m('SQRT', mx(sub(1., mul(pos[1], pos[1], 2.4)), .1)))))
    i = q.N('GeometryNodeInstanceOnPoints'); q.L(join(q, *lines), i.inputs['Points']); q.L(shape, i.inputs['Instance']); i.inputs['Rotation'].default_value = (0, 0, .12); q.L(q.xyz(mul(gi['Stitch'], .72), .0011, add(T, .0011)), i.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(i.outputs[0], r.inputs[0])
    thread = q.paint(q.store(r.outputs[0], 'UVMap', q.xyz(pos[0], pos[1], 0.), 'FLOAT2', 'CORNER'), 'Thread'); flat = (pos[0], pos[1], 0.)
    blot = add(.5, mul(q.noise(flat, 7., 5., 61.), .5)); hem = sub(1., q.ease(edge, 0., mul(W, .35))); body = q.paint(body, 'Leather')
    body = q.store(body, 'cavity', cl(add(mul(C['line'], .8), 0.))); body = q.store(body, 'edge', C['edge']); geo = join(q, body, thread); geo = q.store(geo, 'grime', mul(gi['Dirt'], cl(add(mul(q.ease(blot, .3, .85), .7), mul(hem, .4))))); geo = q.store(geo, 'tone', q.rnd(41))
    # lay it along the curve
    sway = mul(gi['Unevenness'], close, q.noise((pos[0], 0., 0.), 4., 1., 71.), mn(mul(W, .05), .003), curved); lift = mul(gi['Unevenness'], close, q.noise(flat, 16., 2., 73.), .0005)
    def v(op, a, b, out=0): n = q.N('ShaderNodeVectorMath', operation=op); q.put(a, n.inputs[0]); q.put(b, n.inputs[1]) if b is not None else None; return n.outputs[out]
    def scale(a, k): n = q.N('ShaderNodeVectorMath', operation='SCALE'); q.L(a, n.inputs[0]); q.put(k, n.inputs['Scale']); return n.outputs[0]
    def choose(f, a, b): n = q.N('GeometryNodeSwitch', input_type='VECTOR'); q.L(f, n.inputs[0]); q.put(a, n.inputs[1]); q.put(b, n.inputs[2]); return n.outputs[0]
    square = lambda a, t: v('NORMALIZE', v('SUBTRACT', a, scale(t, v('DOT_PRODUCT', a, t, 1))), None)
    # for a curve laid on a surface, the way across at each point: square to 'surface up' where it touches, and Across where it was left as drawn
    def named(name, t): n = q.N('GeometryNodeInputNamedAttribute', data_type=t); n.inputs['Name'].default_value = name; return next(o for o in n.outputs if o.name == 'Attribute' and o.enabled), n.outputs['Exists']
    out_, laid = named('surface up', 'FLOAT_VECTOR'); touch = named('contact', 'FLOAT')[0]; tp = v('NORMALIZE', q.N('GeometryNodeInputTangent').outputs[0], None); a = square(gi['Across'], tp); b = v('NORMALIZE', v('CROSS_PRODUCT', out_, tp), None); sign = lambda d: sub(mul(q.m('GREATER_THAN', d, -1e-6), 2.), 1.)
    b = scale(b, sign(v('DOT_PRODUCT', a, b, 1))); b = v('NORMALIZE', v('ADD', scale(a, sub(1., touch)), scale(b, touch)), None); b = choose(laid, a, b)
    st = q.N('GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); st.inputs['Name'].default_value = 'strap across'; q.L(gi['Geometry'], st.inputs['Geometry']); q.L(b, next(i for i in st.inputs if i.name == 'Value' and i.enabled)); b = named('strap across', 'FLOAT_VECTOR')[0]
    ix = q.N('GeometryNodeInputIndex').outputs[0]; back = q.N('GeometryNodeFieldAtIndex', data_type='FLOAT_VECTOR', domain='POINT'); q.L(mx(sub(ix, 1.), 0.), back.inputs['Index']); q.L(b, next(i for i in back.inputs if i.name == 'Value' and i.enabled)); flip = q.lt(v('DOT_PRODUCT', b, next(o for o in back.outputs if o.enabled), 1), 0.)
    ac = q.N('GeometryNodeAccumulateField', data_type='FLOAT', domain='POINT'); q.L(flip, next(i for i in ac.inputs if i.name == 'Value' and i.enabled)); turns = next(o for o in ac.outputs if o.name == 'Leading' and o.enabled); b = scale(b, sub(1., mul(q.m('MODULO', q.m('ROUND', turns), 2.), 2.)))   # it never turns over halfway along
    sc = q.N('GeometryNodeSampleCurve', mode='LENGTH', data_type='FLOAT_VECTOR'); q.L(st.outputs[0], sc.inputs['Curves']); q.L(b, next(i for i in sc.inputs if i.name == 'Value' and i.enabled)); q.L(cl(add(pos[0], mul(L_, .5)), 0., L_), sc.inputs['Length'])
    far = q.cl(q.div(add(pos[0], mul(L_, .5)), L_)); twist = mul(q.ease(far, .08, .38), q.ease(sub(1., far), .08, .38), q.m('GREATER_THAN', q.vm('LENGTH', gi['Across in the middle']), .01)); wide = v('ADD', scale(gi['Across'], sub(1., twist)), scale(gi['Across in the middle'], twist))
    tan = v('NORMALIZE', sc.outputs['Tangent'], None); a = choose(gi['Face the surface'], wide, next(o for o in sc.outputs if o.name == 'Value' and o.enabled)); side = square(a, tan); up = v('CROSS_PRODUCT', tan, side)
    on = v('ADD', v('ADD', sc.outputs['Position'], scale(side, add(pos[1], sway))), scale(up, add(sub(pos[2], mul(T, .5)), lift))); mix = q.N('ShaderNodeMix', data_type='VECTOR'); q.L(curved, mix.inputs[0]); q.L(q.xyz(pos[0], pos[1], add(pos[2], lift)), mix.inputs[4]); q.L(on, mix.inputs[5])
    q.finish(q.move(geo, mix.outputs[1]), q.gt(T, 0.), .9); menu.default_value = 'Hero'; menus[0].default_value, menus[1].default_value = 'Square', 'Pointed'; return g
