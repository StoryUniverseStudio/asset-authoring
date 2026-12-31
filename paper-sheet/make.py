"""Builds the Paper sheet node group: one sheet of paper that can be flat, curled, rolled or folded."""
import math
from shapes import group, new, Nodes

NAME = 'Paper sheet'
MATERIALS = {'Paper': ((.74, .67, .53), 0, .8)}   # socket: (base colour, metallic, roughness), plain placeholders only


FOLDS = 4   # the most folds in each direction


def build():
    g, I, S = group('Paper sheet')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .559, .02, 3, 'DISTANCE', 'Side to side'); S(p, 'Height', 'Float', .457, .02, 3, 'DISTANCE', 'Bottom to top'); S(p, 'Thickness', 'Float', .00022, .00005, .003, 'DISTANCE')
    p = I.new_panel('Roll'); S(p, 'Left roll', 'Float', 0., 0, 3, 'DISTANCE', 'How much of the left side is rolled up. Use the whole width for a complete roll'); S(p, 'Right roll', 'Float', 0., 0, 3, 'DISTANCE', 'How much of the right side is rolled up'); S(p, 'Roll radius', 'Float', .016, .003, 2, 'DISTANCE', 'Of the innermost turn. A large one makes a gentle curl'); S(p, 'Looseness', 'Float', .3, 0, 1, 'FACTOR', 'Space between the turns')
    p = I.new_panel('Folds'); S(p, 'Folds across', 'Int', 0, 0, FOLDS, tip='Fold lines that run up and down the sheet'); S(p, 'Folds up', 'Int', 0, 0, FOLDS, tip='Fold lines that run side to side. These are folded first'); S(p, 'Folded across', 'Float', 0., 0, 1, 'FACTOR', '0 is opened out flat, and 1 is folded up'); S(p, 'Folded up', 'Float', 0., 0, 1, 'FACTOR', '0 is opened out flat, and 1 is folded up'); S(p, 'Fold lines', 'Float', .5, 0, 1, 'FACTOR', 'How much the paper remembers its folds once it is opened')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different sheet for each number'); S(p, 'Rough edges', 'Float', .4, 0, 1, 'FACTOR', 'The thin, uneven edge of handmade paper. 0 is trimmed with a knife'); S(p, 'Waviness', 'Float', .4, 0, 1, 'FACTOR', 'From damp air'); S(p, 'Lifted corners', 'Float', .35, 0, 1, 'FACTOR'); S(p, 'Handling', 'Float', .4, 0, 1, 'FACTOR', 'Soft creases, and dirt near the edges')
    p = I.new_panel('Materials'); S(p, 'Paper', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5)
    W, H, T = gi['Width'], gi['Height'], gi['Thickness']; anyroll = mx(gi['Left roll'], gi['Right roll']); fine = mul(gi['Roll radius'], .45); coarse = q.sw(q.gt(anyroll, .001), .05, mn(.05, mul(fine, 1.4))); step = pick(lvl, mx(.0011, div(mx(W, H), 650.)), q.sw(q.gt(anyroll, .001), .009, mn(.009, fine)), coarse)
    cu = q.N('GeometryNodeMeshCube'); q.L(xyz(W, H, T), cu.inputs[0]); [q.L(cl(add(m('ROUND', div(d, v)), 1.), 5., 900.), cu.inputs[i + 1]) for i, (d, v) in enumerate(((W, step), (H, pick(lvl, step, .009, .05))))]; cu.inputs[3].default_value = 2
    x, y, z = sep(q.here()); geo, C = q.keep(cu.outputs[0], dict(x=x, y=y, top=q.gt(z, 0.))); x, y = C['x'], C['y']; at = (x, y, 0.); hw, hh = mul(W, .5), mul(H, .5); ex, ey = sub(hw, ab(x)), sub(hh, ab(y)); e = mn(ex, ey)
    # the deckle: the pulp ran thin under the frame of the mould
    d = gi['Rough edges']; ragged = add(mul(noise(at, 60., 3., 3.), .0011), mul(noise(at, 420., 3., 5.), .00055, hero)); near = lambda v: cl(sub(1., div(v, .007))); X = add(x, mul(m('SIGN', x), ragged, d, near(ex), mid)); Y = add(y, mul(m('SIGN', y), ragged, d, near(ey), mid)); thick = mul(T, sub(1., mul(d, .55, sub(1., ease(e, 0., .004)))))
    # lying on a table: never below it
    flat = mul(sub(1., gi['Folded across']), sub(1., gi['Folded up'])); wave = mul(gi['Waviness'], add(mul(mx(add(noise(at, 6.5, 2., 11.), .10), 0.), .0042), mul(mx(noise(at, 15., 2., 13.), 0.), .0009)))
    rise = 0.
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))): far = add(mul(sub(hw, mul(x, float(sx))), q.rnd(20 + i, .7, 1.4)), mul(sub(hh, mul(y, float(sy))), q.rnd(30 + i, .7, 1.4))); rise = add(rise, mul(q.pw(cl(sub(1., div(far, .11))), 2.2), q.rnd(40 + i, 0., 1.), .022))
    soft = 0.
    for i in range(5):   # soft creases from being picked up
        a, b, c = q.rnd(60 + i, 0., 3.14), q.rnd(70 + i, -.42, .42), q.rnd(80 + i, .02, .07); cs, sn = m('COSINE', a), m('SINE', a); u = sub(add(mul(x, cs), mul(y, sn)), mul(b, W)); v = sub(sub(mul(y, cs), mul(x, sn)), mul(b, H)); bent = add(u, mul(noise(at, 30., 1., 90. + i), .002)); soft = add(soft, mul(q.gauss(div(bent, .0016)), q.gauss(div(v, c)), q.gt(q.rnd(95 + i), .3)))
    line = 0.; swell = 0.
    for s, span, n, side in ((add(x, hw), W, gi['Folds across'], 100.), (add(y, hh), H, gi['Folds up'], 200.)):
        for k in range(1, FOLDS + 1):
            on = q.gt(add(n, .5), float(k)); off = ab(sub(s, div(mul(span, float(k)), add(n, 1.)))); rub = add(.75, mul(noise(at, 40., 3., side + k), .4)); line = mx(line, mul(on, q.gauss(div(off, .0011)), rub)); r = div(off, .03)
            swell = add(swell, mul(on, mul(m('EXPONENT', mul(r, -1.)), .0055) if k % 2 else mul(r, m('EXPONENT', sub(1., r)), .0028)))
    line = mul(line, gi['Fold lines'], add(1., 0.)); lift = mul(flat, add(wave, mul(rise, gi['Lifted corners']), mul(swell, gi['Fold lines']), mul(soft, gi['Handling'], .0010, mid))); z = add(lift, mul(C['top'], thick))
    geo, F = q.keep(geo, dict(top=C['top'], X=X, Y=Y, z=z, line=line, soft=soft, e=e, u=add(x, hw), v=add(y, hh)))
    def fold(s, off, span, n, much, tall):   # bends the sheet at each fold, first up, then down. `tall` is how thick it already is
        px, pz, head, now = 0., 0., 0., 0.; psi = mul(much, math.pi); r0 = .00045
        for k in range(1, FOLDS + 2):
            on = q.gt(add(n, .5), float(k)) if k <= FOLDS else 0.; up = k % 2 == 1; c = add(tall, r0) if up else r0; half = mul(c, psi, .5, on); turn = 0. if up else psi; edge = div(mul(span, float(k)), add(n, 1.))   # each piece starts at heading `turn`
            stop = q.sw(on, 100., sub(edge, half)) if k <= FOLDS else 100.; t = sub(mn(s, stop), now); t = mx(t, 0.) if k > 1 else t; px = add(px, mul(t, m('COSINE', turn))); pz = add(pz, mul(t, m('SINE', turn)))
            if k > FOLDS: break
            a = div(cl(sub(s, stop), 0., mul(half, 2.)), c); sg = 1. if up else -1.; h2 = add(turn, mul(a, sg)); px = add(px, mul(c, sg, sub(m('SINE', h2), m('SINE', turn)))); pz = add(pz, mul(c, sg, sub(m('COSINE', turn), m('COSINE', h2)))); head = add(head, mul(a, sg)); now = add(stop, mul(half, 2.))
        return sub(px, mul(m('SINE', head), off)), add(pz, mul(m('COSINE', head), off))
    one = add(T, .0006); Y2, z2 = fold(add(F['Y'], hh), F['z'], H, gi['Folds up'], gi['Folded up'], one); stack = add(one, mul(gi['Folds up'], add(mul(T, 2.), .0016), q.gt(gi['Folded up'], .5))); X3, z3 = fold(add(F['X'], hw), z2, W, gi['Folds across'], gi['Folded across'], stack)
    # rolled ends: a spiral that gets tighter towards the edge
    pitch = add(mul(T, 1.4), .0002, mul(gi['Looseness'], .0016)); ri = gi['Roll radius']
    def spiral(t, length, off):
        R2 = add(mul(ri, ri), div(mul(pitch, length), math.pi)); R0 = m('SQRT', R2); a = mul(sub(R0, m('SQRT', mx(sub(R2, div(mul(pitch, t), math.pi)), 1e-9))), div(math.tau, pitch)); r = sub(sub(R0, div(mul(pitch, a), math.tau)), off); return mul(r, m('SINE', a)), sub(R0, mul(r, m('COSINE', a)))
    Lr, Ll = mn(gi['Right roll'], W), mn(gi['Left roll'], sub(W, mn(gi['Right roll'], W))); tr, tl = mx(sub(X3, sub(W, Lr)), 0.), mx(sub(Ll, X3), 0.); (ar, zr), (al, zl) = spiral(tr, Lr, z3), spiral(tl, Ll, z3); fr, fw = mul(q.gt(tr, 0.), q.gt(Lr, 0.)), mul(q.gt(tl, 0.), q.gt(Ll, 0.))
    X4 = q.sw(fr, q.sw(fw, X3, sub(Ll, al)), add(sub(W, Lr), ar)); Z4 = q.sw(fr, q.sw(fw, z3, zl), zr); geo = q.move(geo, xyz(X4, Y2, Z4))
    st = q.N('GeometryNodeAttributeStatistic', data_type='FLOAT_VECTOR', domain='POINT'); q.L(geo, st.inputs[0]); q.L(q.here(), next(s for s in st.inputs if s.name == 'Attribute' and s.enabled)); low, high = (sep(next(o for o in st.outputs if o.name == k and o.enabled)) for k in ('Min', 'Max')); P = sep(q.here())
    geo = q.move(geo, xyz(sub(P[0], mul(add(low[0], high[0]), .5)), sub(P[1], mul(add(low[1], high[1]), .5)), sub(P[2], low[2])))
    geo = q.store(geo, 'UVMap', xyz(F['u'], F['v'], 0.), 'FLOAT2', 'CORNER'); hand = gi['Handling']; blot = add(.55, mul(noise(at, 18., 4., 51.), .7)); thumb = q.gauss(div(F['e'], .022))
    geo = q.store(geo, 'back', sub(1., F['top']))
    for name, val in (('crease', cl(add(F['line'], mul(F['soft'], hand, .45)))), ('edge', mul(q.gauss(div(F['e'], .0022)), add(.25, mul(d, .75)))), ('grime', cl(mul(hand, add(mul(thumb, blot, .9), mul(F['line'], .5)))))): geo = q.store(geo, name, val)
    q.finish(q.paint(geo, 'Paper'), q.gt(W, 0.), .9); menu.default_value = 'Hero'; return g
