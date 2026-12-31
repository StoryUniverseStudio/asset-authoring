"""Builds the Ceiling light body node group: the tray, wiring cover, end caps or ribbed cover of a long fluorescent light."""
import math
from shapes import boxer, common, end, group, join, lathe, new, ready, rubbed, swap

NAME = 'Ceiling light body'
MATERIALS = {'Metal': ((.75, .74, .71), 0, .5), 'Cover': ((.9, .9, .88), 0, .4), 'Ends': ((.75, .74, .71), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; part = S(None, 'Part', 'Menu', tip='Four separate pieces, which fit together')
    S(None, 'Length', 'Float', 1.24, .3, 2.6, d, 'Along X, with the end caps'); S(None, 'Width', 'Float', .27, .13, .8, d); S(None, 'Depth', 'Float', .085, .08, .3, d, 'How far it hangs down'); S(None, 'Ribs', 'Float', .6, 0., 1., 'FACTOR', 'Fine lines moulded in the cover')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); neg = lambda v: mul(v, -1.); pi = math.pi; pick = q.choose('Part', ('Tray', 'Wiring cover', 'Ends', 'Cover')); part.default_value = 'Tray'
    hl, hw, D = mul(gi['Length'], .5), sub(mul(gi['Width'], .5), .002), sub(gi['Depth'], .002); EDGE = .012; low = sub(D, EDGE); inner = sub(hl, .0045)   # hw and D are the outside of the cover. The end caps go 2 mm further out
    def outline(way, out, square):   # a place on the outline, at an angle, moved out by a distance. The bottom is a wide curve, and the top is nearly square
        c, s = q.m('COSINE', way), q.m('SINE', way); r = lambda n: q.m('POWER', add(q.m('POWER', q.ab(c), n), q.m('POWER', q.ab(s), n)), -1. / n); up = q.gt(s, 0.); k = sw(up, r(2.6), square and r(9.) or r(2.6)); return mul(add(hw, out), c, k), add(-EDGE, mul(sw(up, add(low, out), add(.010, out)), s, k))
    def bend(cols, rows, make):   # a closed sheet, bent. `make` turns (how far across, 0 to 1; which side, 0 or 1; which end, -1 or 1) into a place
        c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); q.put(cols, c.inputs['Vertices X']); q.put(rows, c.inputs['Vertices Y']); X, Y, Z = q.sep(q.here()); geo, K = q.keep(c.outputs[0], dict(t=mul(add(X, 1.), .5), e=Y, k=mul(add(Z, 1.), .5))); x, y, z, u = make(K['t'], K['k'], K['e']); geo = q.move(geo, q.xyz(x, y, z)); return q.store(geo, 'UVMap', q.xyz(x, u, 0.), 'FLOAT2', 'CORNER')
    def folded(pts, thick, long):   # sheet metal folded along X, the same on both sides. `pts` is the right half of its outline from the middle out, with the way its thickness goes
        full = [((neg(y), z), (-a, b)) for (y, z), (a, b) in pts[::-1]] + pts; n = len(full); far = [0.]
        for (p, _), (r, _) in zip(full, full[1:]): e, f = sub(r[0], p[0]), sub(r[1], p[1]); far.append(add(far[-1], q.m('SQRT', add(mul(e, e), mul(f, f)))))
        def make(t, k, e): i = q.m('ROUND', mul(t, n - 1.)); return mul(e, long), add(q.pick(i, *[p[0] for p, _ in full]), mul(k, thick, q.pick(i, *[a for _, (a, _) in full]))), add(q.pick(i, *[p[1] for p, _ in full]), mul(k, thick, q.pick(i, *[b for _, (_, b) in full]))), q.pick(i, *far)
        return q.paint(bend(n, 2, make), 'Metal')
    # the tray lies against the ceiling, with its long edges turned down and its ends closed
    side = sub(hw, .0034); r = .0022; arc = [((sub(side, r - r * math.sin(a)), -r + r * math.cos(a)), (-math.sin(a), -math.cos(a))) for a in (0., pi / 6, pi / 3, pi / 2)]; tray = folded([*arc, ((side, -.0200), (-1., 0.))], .0008, sub(inner, .0004)); a0, b0 = mul(gi['Width'], .42), mul(gi['Width'], .36); a1 = q.mn(a0, sub(side, .004))
    plates = [box((sub(mul(s, sub(inner, .0010)), .0005), add(mul(s, sub(inner, .0010)), .0005)), (neg(add(a1, .0004)), add(a1, .0004)), (-.0305, -.0006), .0004, 'Metal') for s in (-1., 1.)]; tray = join(q, tray, *plates)
    # the wiring cover is a shallow channel. The tube holders stand on it
    r = .0030; b1 = q.mn(b0, sub(a1, .012)); chan = folded([((sub(b1, r * 1.2), -.0300), (0., 1.)), ((sub(b1, r * .35), -.0293), (-.4, .92)), ((add(b1, .0008), -.0272), (-.8, .6)), ((sub(a1, .0010), -.0032), (-.92, .4)), ((sub(a1, .0008), -.0012), (-1., 0.))], .0007, sub(inner, .0018)); chan = q.flip(chan)
    # the end caps are shallow cups, which the ends of the cover go into
    def cap(s):
        at = lambda v: v; rows = [(None, at(0.)), (-.0030, at(0.)), (.0008, at(.0002)), (.0016, at(.0007)), (.0020, at(.0018)), (.0020, at(.0150)), (.0016, at(.0154)), (.0008, at(.0154)), (.0004, at(.0150)), (.0004, at(.0040)), (None, at(.0040))]; rows = rows if s > 0 else rows[::-1]   # the rim stops short along the top, where the tray is
        m = lathe(q, [(0. if o is None else 1., float(-i)) for i, (o, _) in enumerate(rows)], 1., fine(256., 96., 32.)); X, Y, Z = q.sep(q.here()); i = q.m('ROUND', neg(Z)); y, z = outline(q.m('ARCTAN2', Y, X), q.pick(i, *[o or 0. for o, _ in rows]), True); full = q.gt(add(mul(X, X), mul(Y, Y)), .25); v = q.pick(i, *[x for _, x in rows]); up = mul(q.gt(Y, 0.), sub(1., q.ease(q.ab(outline(q.m('ARCTAN2', Y, X), 0., True)[0]), sub(hw, .0006), sub(hw, .0001)))); v = add(q.mn(v, .0040), mul(q.mx(sub(v, .0040), 0.), sw(up, 1., .02))); m = q.move(m, q.xyz(mul(s, sub(hl, v)), mul(y, full), sw(full, mul(D, -.4), z))); X, Y, Z = q.sep(q.here()); return q.paint(q.store(m, 'UVMap', q.xyz(add(Y, X), add(Z, X), 0.), 'FLOAT2', 'CORNER'), 'Ends')
    # the cover hooks over the edges of the tray. Its ribs are on the outside
    cols = fine(1100., 160., 32.); real = q.gt(q.sub(1.5, q.lvl), 1.); count = q.m('ROUND', div(add(hw, low), .0045))
    def lens(t, k, e):
        u = mul(sub(mul(t, 1.03), .015), pi); way = add(pi, q.cl(u, 0., pi)); over = mul(q.mx(q.mx(neg(u), sub(u, pi)), 0.), .005 / (.015 * pi)); rib = mul(gi['Ribs'], .00045, sub(q.m('COSINE', mul(u, count, 2.)), 1.), real, sub(1., k), q.ease(q.mn(u, sub(pi, u)), .06, .16)); y, z = outline(way, add(mul(k, -.0022), rib), False); return mul(e, inner), y, add(z, over), mul(u, add(hw, low), .5)
    cover = q.paint(q.flip(bend(cols, 2, lens)), 'Cover'); geo = swap(q, q.gt(pick, .5), tray, swap(q, q.gt(pick, 1.5), chan, swap(q, q.gt(pick, 2.5), join(q, cap(1.), cap(-1.)), cover))); end(q, rubbed(q, geo, gi['Edge wear'])); return g
