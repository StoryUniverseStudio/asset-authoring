"""Builds the Turned part node group: anything shaped on a lathe or a potter's wheel, from an outline."""
import bpy, math
from shapes import group, new, Nodes

NAME = 'Turned part'
MATERIALS = {'Sides': ((.42, .30, .18), 0, .6), 'Ends': ((.36, .25, .15), 0, .7)}   # socket: (base colour, metallic, roughness), plain placeholders only


# Outlines are curves drawn as (distance from the middle, height), from the bottom to the top. A pot goes up the outside, over the rim and down the inside.
def bead(r, z, size, n=7): return [(r + size / 2 * math.sin(math.pi * i / n) ** .8, z + size * i / n) for i in range(n + 1)]   # a raised, rounded ring
def groove(r, z, deep, wide): return [(r, z - wide), (r - deep * .7, z - wide * .45), (r - deep, z), (r - deep * .7, z + wide * .45), (r, z + wide)]
def flow(pts, n=8):   # a smooth line through a few points
    P = [pts[0], *pts, pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for j in range(n): t = j / n; out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]


def capped(pts, r=.0012): a, b = pts[0], pts[-1]; return [(.0008, a[1]), (max(a[0] - r, .0009), a[1]), (a[0] - r * .3, a[1] + r * .3), (a[0], a[1] + r)] + pts[1:-1] + [(b[0], b[1] - r), (b[0] - r * .3, b[1] - r * .3), (max(b[0] - r, .0009), b[1]), (.0008, b[1])]   # closes both ends, with the edges just taken off


OUTLINES = {
    'Bamboo leg': capped(flow([(.0105, 0), (.0125, .05), (.0150, .118)]) + groove(.0150, .124, .0022, .0045) + flow([(.0152, .130), (.0172, .20), (.0186, .268)]) + groove(.0186, .275, .0024, .0045) + flow([(.0184, .281), (.0165, .35), (.0125, .43)])),
    'Bamboo spindle': capped(flow([(.0050, 0), (.0062, .05), (.0068, .115)]) + groove(.0068, .120, .0011, .0028) + flow([(.0068, .124), (.0074, .18), (.0070, .240)]) + groove(.0070, .245, .0011, .0028) + flow([(.0070, .249), (.0058, .36), (.0045, .48)]), .0008),
    'Bamboo stretcher': capped(flow([(.0070, 0), (.0100, .06), (.0122, .125)]) + groove(.0122, .131, .0018, .0036) + flow([(.0123, .136), (.0142, .20), (.0123, .264)]) + groove(.0122, .269, .0018, .0036) + flow([(.0122, .275), (.0100, .34), (.0070, .40)])),
    'Plain rod': capped([(.0095, 0), (.0095, .10), (.0095, .20), (.0095, .30), (.0095, .40)]),
    'Drawer knob': capped([(.0060, -.020), (.0060, 0)]) [:-4] + [(.0060, -.0005), (.0120, 0), (.0122, .0015), (.0085, .0035), (.0072, .0065), (.0080, .0095)] + flow([(.0120, .0125), (.0165, .0170), (.0172, .0205), (.0150, .0238), (.0085, .0260), (.0008, .0266)]),
    'Candlestick': [(.0008, .004), (.030, .004), (.0475, .0015), (.0500, 0), (.0512, .0008), (.0515, .0025), (.0500, .0045)] + flow([(.0490, .0052), (.0410, .0095), (.0370, .0125)]) + bead(.0355, .0130, .0042) + flow([(.0330, .0178), (.0200, .0225), (.0120, .0300)]) + bead(.0105, .0305, .0052) + flow([(.0090, .0365), (.0075, .0430), (.0095, .0580), (.0135, .0760), (.0125, .0840), (.0085, .0890)]) + bead(.0088, .0895, .0046) + flow([(.0080, .0950), (.0070, .1040), (.0080, .1180), (.0108, .1300)]) + bead(.0112, .1305, .0040) + [(.0122, .1350), (.0124, .1700)] + bead(.0124, .1702, .0030) + [(.0135, .1738), (.0200, .1752), (.0204, .1762), (.0200, .1772), (.0118, .1778), (.0110, .1770), (.0108, .1700), (.0108, .1420), (.0100, .1412), (.0008, .1412)],
    'Ink pot': [(.0008, .0012), (.022, .0012), (.0262, 0), (.0285, .0008), (.0296, .0030)] + flow([(.0300, .0060), (.0308, .0200), (.0300, .0330), (.0262, .0400), (.0205, .0432)]) + flow([(.0190, .0445), (.0182, .0490), (.0192, .0530)]) + [(.0205, .0545), (.0208, .0560), (.0200, .0574), (.0184, .0578), (.0166, .0572), (.0156, .0556)] + flow([(.0152, .0530), (.0150, .0480), (.0160, .0430)]) + flow([(.0200, .0400), (.0252, .0340), (.0262, .0220), (.0256, .0090), (.0230, .0052), (.0150, .0044), (.0008, .0042)]),
    'Bowl': [(.0008, .003), (.030, .003), (.0335, 0), (.0360, .0006), (.0368, .0040), (.0375, .0080)] + flow([(.0400, .0100), (.0700, .0230), (.0950, .0480), (.1030, .0720)]) + [(.1034, .0745), (.1025, .0766), (.1005, .0772), (.0988, .0760)] + flow([(.0975, .0720), (.0890, .0500), (.0640, .0280), (.0350, .0170), (.0008, .0140)]),
}


def draw(name, points):   # makes an outline that you can edit in Blender
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; s = c.splines.new('POLY'); s.points.add(len(points) - 1)
    for p, q in zip(s.points, points): p.co = (q[0], 0, q[1], 1) if len(q) == 2 else (*q, 1)
    o = bpy.data.objects.new(name, c); o.hide_render = True; return o


def build(first=None):
    g, I, S = group('Turned part')
    S(None, 'Outline', 'Object', tip='A curve that shows one side of the shape, from the bottom to the top. Its X is the distance from the middle, and its Z is the height')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', 0., 0, 5, 'DISTANCE', '0 keeps the length of the outline. Ignored when there is a path'); S(p, 'Width', 'Float', 0., 0, 2, 'DISTANCE', 'Across the widest place. 0 keeps the width of the outline'); S(p, 'Path', 'Object', tip='Optional. Another curve, which the part is bent along')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number'); S(p, 'Turning marks', 'Float', .4, 0, 1, 'FACTOR', 'Fine rings left by the tool or the potter'); S(p, 'Unevenness', 'Float', .3, 0, 1, 'FACTOR', 'From turned by machine to turned by hand'); S(p, 'Out of round', 'Float', .3, 0, 1, 'FACTOR', 'Wood shrinks more one way than the other as it dries. Leave at 0 for metal'); S(p, 'Knocks', 'Float', .3, 0, 1, 'FACTOR'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .4, 0, 1, 'FACTOR', 'In the grooves')
    p = I.new_panel('Materials'); S(p, 'Sides', 'Material'); S(p, 'Ends', 'Material', tip='End grain, for wood. Use the same one as the sides for anything else')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    if first: next(s for s in I.items_tree if s.item_type == 'SOCKET' and s.name == 'Outline').default_value = first
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5)
    def curve_of(sock): n = q.N('GeometryNodeObjectInfo'); n.transform_space = 'ORIGINAL'; q.L(gi[sock], n.inputs['Object']); return n.outputs['Geometry']
    line, path = curve_of('Outline'), curve_of('Path'); size = lambda c: (lambda n: (q.L(c, n.inputs[0]), n.outputs[0])[1])(q.N('GeometryNodeCurveLength')); L0 = mx(size(line), .001); Lp = size(path); bent = q.gt(Lp, .0001)
    st = q.N('GeometryNodeAttributeStatistic', data_type='FLOAT_VECTOR', domain='POINT'); q.L(line, st.inputs[0]); q.L(q.here(), next(s for s in st.inputs if s.name == 'Attribute' and s.enabled)); low, high = (sep(next(o for o in st.outputs if o.name == k and o.enabled)) for k in ('Min', 'Max')); H0 = mx(sub(high[2], low[2]), 1e-5); R0 = mx(high[0], 1e-5)
    want = q.sw(bent, gi['Length'], Lp); sl = q.sw(q.gt(want, .0001), 1., div(want, H0)); sr = q.sw(q.gt(gi['Width'], .0001), 1., div(gi['Width'], mul(R0, 2.))); wide = mul(R0, sr); long_ = mx(mul(L0, mx(sl, .2)), mul(L0, .2))
    around = m('ROUND', pick(lvl, cl(div(mul(wide, 6.2832), .0009), 40., 320.), cl(div(mul(wide, 6.2832), .006), 14., 40.), 8.)); rings = m('ROUND', pick(lvl, cl(div(long_, .0006), 40., 1500.), cl(div(long_, .0035), 14., 260.), cl(div(long_, .03), 8., 24.)))
    cy = q.N('GeometryNodeMeshCylinder', fill_type='TRIANGLE_FAN'); q.L(around, cy.inputs['Vertices']); q.L(rings, cy.inputs['Side Segments']); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 2.
    x, y, z = sep(q.here()); mid_cap = q.lt(add(mul(x, x), mul(y, y)), .25); a0 = m('FRACT', add(div(m('ARCTAN2', y, x), math.tau), 1.00001)); geo, C = q.keep(cy.outputs[0], dict(t=cl(mul(add(z, 1.), .5)), a=a0, c=mid_cap)); t, a = C['t'], C['a']; rim = sub(1., C['c'])
    def along(c, f, by_length=False):   # the place and direction at a distance along a curve
        n = q.N('GeometryNodeSampleCurve', mode='LENGTH' if by_length else 'FACTOR', data_type='FLOAT'); n.use_all_curves = True; q.L(c, n.inputs['Curves']); q.put(f, n.inputs['Length' if by_length else 'Factor']); return n.outputs
    e = div(.0022, L0); s0 = along(line, t); P = sep(s0['Position']); T = sep(s0['Tangent']); A, B = sep(along(line, cl(sub(t, e)))['Position']), sep(along(line, cl(add(t, e)))['Position']); nx, nz = T[2], mul(T[0], -1.); turn = mul(add(mul(sub(div(add(A[0], B[0]), 2.), P[0]), nx), mul(sub(div(add(A[2], B[2]), 2.), P[2]), nz)), -1.)   # above 0 on ridges, and below 0 in grooves
    ridge, dip = cl(div(turn, .00035)), cl(div(mul(turn, -1.), .00035)); r, h = mul(P[0], sr, rim), mul(sub(P[2], low[2]), sl); cs, sn = m('COSINE', mul(a, math.tau)), m('SINE', mul(a, math.tau)); at = (mul(r, cs), mul(r, sn), h)
    marks = mul(add(mul(m('SINE', mul(add(h, mul(a, .0011)), 5711.)), .5), mul(noise((h, h, h), 700., 2., 5.), .8)), gi['Turning marks'], .000035, hero); hand = mul(add(mul(noise((0., 0., h), 16., 2., 7.), .7), mul(noise(at, 45., 2., 9.), .4)), gi['Unevenness'], wide, .035, mid)
    dent = mul(cl(mul(sub(noise(at, 52., 2., 11.), .60), 2.6)), gi['Knocks'], -.0010, mid, cl(div(wide, .012))); rub = mul(ridge, gi['Edge wear'], cl(add(.6, mul(noise(at, 60., 2., 13.), .8)))); push = mul(add(marks, hand, dent, mul(rub, -.00035, mid)), rim)
    oval = mul(gi['Out of round'], .022); r2 = mx(add(r, mul(push, nx)), 0.); h2 = add(h, mul(push, nz)); px, py = mul(r2, cs, add(1., oval)), mul(r2, sn, sub(1., oval)); shape = xyz(px, py, add(h2, mul(low[2], sl)))
    s1 = along(path, cl(h2, 0., 100.), True); Tn = s1['Tangent']; Nn = s1['Normal']; Bn = q.vm('CROSS_PRODUCT', Tn, Nn); bend = q.vm('ADD', s1['Position'], q.vm('ADD', q.vm('SCALE', Nn, scale=px), q.vm('SCALE', Bn, scale=py))); pos = q.N('GeometryNodeSwitch', input_type='VECTOR'); q.L(bent, pos.inputs[0]); q.L(shape, pos.inputs[1]); q.L(bend, pos.inputs[2])
    geo, F = q.keep(geo, dict(a=a, x=px, y=py, t=t, end=mx(C['c'], q.gt(ab(nz), .80)), wear=cl(mul(add(mul(rub, 1.2), mul(gi['Edge wear'], .10, cl(add(.3, mul(noise(at, 30., 3., 15.), .9))))), 1.)), cav=cl(mul(dip, gi['Dirt'], 1.2)), grime=cl(mul(gi['Dirt'], add(.15, mul(dip, .6), mul(noise(at, 22., 3., 17.), .25)))))); geo = q.move(geo, pos.outputs[0])
    end = q.gt(q.on_face(F['end']), .6); first_, last_ = q.lt(F['a'], div(.5, around)), q.gt(F['a'], sub(1., div(1.5, around))); wrap = mul(q.gt(q.on_face(first_), .2), q.gt(q.on_face(last_), .2)); turnv = add(F['a'], mul(wrap, first_)); U = q.sw(end, add(mul(F['t'], long_), q.rnd(21, 0., 3.)), add(F['x'], .225)); V = q.sw(end, add(mul(turnv, wide, 5.2), q.rnd(22, 0., 3.)), add(F['y'], .20))
    geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
    for name, val in (('wear', F['wear']), ('cavity', F['cav']), ('grime', F['grime'])): geo = q.store(geo, name, val)
    q.finish(q.paint(q.paint(geo, 'Sides'), 'Ends', end), q.gt(t, -1.), .75); menu.default_value = 'Hero'; return g


def lay_out(s, g, slots):   # the outlines go in the file too, laid out in a row, so other shapes can start from them
    c = bpy.data.collections.new('Outlines'); s.collection.children.link(c); got = {}; x = .15
    for n, pts in OUTLINES.items(): o = got[n] = draw(n, pts); c.objects.link(o); o.location = (x, 0, 0); x += max(p[0] for p in pts) + .05
    next(t for t in g.interface.items_tree if t.name == 'Outline').default_value = got['Bamboo leg']; new(NAME, g, s.collection, Detail='Standard', Outline=got['Bamboo leg'], **slots).asset_mark()
