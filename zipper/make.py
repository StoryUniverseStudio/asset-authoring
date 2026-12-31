"""Builds the Zipper node group: two tapes, two interlocked coils and up to two sliders. It's straight, or follows its own curve."""
import math
from shapes import boxer, common, follow, group, join, length_of, new, points, ready, swap, tube

NAME = 'Zipper'
MATERIALS = {'Tape': ((.02, .02, .022), 0, .8), 'Coil': ((.02, .02, .022), 0, .4), 'Metal': ((.6, .6, .6), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; S(None, 'Length', 'Float', .20, .03, 5., d, 'Not used when the object is a curve: the zip then follows it from end to end'); S(None, 'Tape width', 'Float', .030, .010, .08, d, 'Both sides together'); S(None, 'Coil width', 'Float', .0062, .003, .012, d); S(None, 'Pitch', 'Float', .00135, .0008, .004, d, 'From one turn of the coil to the next'); S(None, 'Sliders', 'Int', 2, 0, 2); S(None, 'Slider 1', 'Float', .12, 0., 1., 'FACTOR', 'Where it is, from one end to the other'); S(None, 'Slider 2', 'Float', .20, 0., 1., 'FACTOR'); S(None, 'Open', 'Float', 0., 0., .5, d, 'How far the two sides part, between the sliders. With one slider, from it to the end'); S(None, 'Across', 'Vector', (0., 1., 0.), tip='The direction the width lies in, when it follows a curve that doesn\'t say which way is up')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); neg = lambda v: mul(v, -1.); L = length_of(q, gi['Length']); W, C = mul(gi['Tape width'], .5), gi['Coil width']; t = .0006; low = q.gt(q.lvl, 1.5)
    def strip(y0, y1, z0, z1, step, across, mat):   # a thin flat piece with enough steps to bend
        c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (1., 1., 1.); q.L(q.mx(q.m('ROUND', div(L, step)), 2.), c.inputs['Vertices X']); q.L(across, c.inputs['Vertices Y']); X, Y, Z = q.sep(q.here()); x, y, z = mul(X, L), add(mul(add(Y, .5), sub(y1, y0)), y0), add(mul(add(Z, .5), sub(z1, z0)), z0); m = q.store(q.move(c.outputs[0], q.xyz(x, y, z)), 'UVMap', q.xyz(X, y, 0.), 'FLOAT2', 'CORNER'); a, b, c_ = q.sep(q.here()); return q.paint(q.store(m, 'UVMap', q.xyz(a, add(b, c_), 0.), 'FLOAT2', 'CORNER'), mat)
    slide = lambda n: q.cl(sub(mul(L, q.cl(gi[f'Slider {n}'], .02, .98)), mul(L, .5)), add(mul(L, -.5), .012), sub(mul(L, .5), .012)); from_ = sw(q.gt(gi['Sliders'], .5), mul(L, -.5), slide(1)); to = sw(q.gt(gi['Sliders'], 1.5), mul(L, .5), slide(2))
    def half(geo, s):   # one side of the zip. It remembers which, so that something else can pull the two apart
        X, Y, Z = q.sep(q.here()); f = q.cl(div(sub(X, from_), q.mx(sub(to, from_), .001))); y = add(Y, mul(s * .5, gi['Open'], q.pw(q.m('SINE', mul(f, math.pi)), 1.3))); return q.move(q.store(geo, 'side', s), q.xyz(X, y, Z))
    parts = [half(strip(neg(W), neg(.0003), 0., t, fine(.004, .010, .03), fine(5., 3., 2.), 'Tape'), -1.), half(strip(.0003, W, 0., t, fine(.004, .010, .03), fine(5., 3., 2.), 'Tape'), 1.)]
    per = fine(14., 7., 4.); turns = q.m('FLOOR', div(sub(L, .006), gi['Pitch'])); coils = []; r = mul(gi['Pitch'], .235); rz = mul(C, .17); ry = mul(C, .285)
    for s in (-1., 1.):   # each coil is half a turn behind the other, so their loops lock together
        def at(i, s=s): a = mul(i, div(6.283185, per)); c = q.m('COSINE', a); return add(sub(mul(i, div(gi['Pitch'], per)), mul(turns, gi['Pitch'], .5)), .25 * 0 + 0., mul(gi['Pitch'], .5 * (s > 0))), mul(s, sub(mul(C, .235), mul(ry, c))), add(t, r, rz, mul(rz, q.m('SINE', a), -s))
        coils.append(half(q.paint(tube(q, points(q, add(mul(turns, per), 1.), 0, 0, 0, at), r, fine(6., 4., 3.)), 'Coil'), s))
    plain = join(q, half(strip(mul(C, -.5), -.0001, t, add(t, mul(rz, 2.)), .03, 2., 'Coil'), -1.), half(strip(.0001, mul(C, .5), t, add(t, mul(rz, 2.)), .03, 2., 'Coil'), 1.)); parts.append(swap(q, low, join(q, *coils), plain)); stops = []
    for s in (-1., 1.): x = mul(s, sub(mul(L, .5), .0022)); stops.append(box((sub(x, .0010), add(x, .0010)), (mul(C, -.52), mul(C, .52)), (sub(t, .0004), add(t, mul(rz, 2.4))), .0004, 'Metal'))
    parts += stops; k = div(C, .0062); top = add(t, mul(rz, 2.), mul(r, 2.), .0002); sliders = []
    for n in (1, 2):
        at = slide(n); w = 1. if n == 1 else -1.; X_ = lambda a, b: (add(at, mul(k, min(a * w, b * w))), add(at, mul(k, max(a * w, b * w)))); Y_ = lambda a, b: (mul(k, a), mul(k, b)); up = lambda a, b: (add(top, mul(k, a)), add(top, mul(k, b)))
        body = [box(X_(-.0050, .0050), Y_(-.0040, .0040), up(0., .0011), .0005, 'Metal'), box(X_(.0020, .0062), Y_(-.0054, .0054), up(-.00005, .0010), .0005, 'Metal'), box(X_(-.0050, .0058), Y_(-.0054, -.0043), (add(t, .0002), add(top, mul(k, .0009))), .0004, 'Metal'), box(X_(-.0050, .0058), Y_(.0043, .0054), (add(t, .0002), add(top, mul(k, .0009))), .0004, 'Metal')]
        bridge = [box(X_(-.0044, -.0030), Y_(-.0012, .0012), up(.0006, .0040), .0004, 'Metal'), box(X_(.0036, .0050), Y_(-.0012, .0012), up(.0006, .0040), .0004, 'Metal'), box(X_(-.0044, .0050), Y_(-.0012, .0012), up(.0031, .0043), .0005, 'Metal')]
        pull = [box(X_(-.0028, -.0016), Y_(-.0034, .0034), up(.0014, .0026), .0005, 'Metal')] + [box(X_(-.0100, -.0018), Y_(s * .0034 - .0007, s * .0034 + .0007), up(.0014, .0026), .0005, 'Metal') for s in (-1, 1)] + [box(X_(-.0290, -.0088), Y_(-.0040, .0040), up(.0013, .0027), .0006, 'Metal'), box(X_(-.0275, -.0105), Y_(-.0026, .0026), up(.0010, .0030), .0005, 'Metal')]
        sliders.append(swap(q, q.gt(gi['Sliders'], n - .5), None, join(q, *body, *bridge, *pull)))
    geo = follow(q, join(q, *parts, *sliders), L, gi['Across']); q.finish(geo, 1., .6); return g
