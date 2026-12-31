"""Builds the Paper clip node group: one piece of wire bent into the usual three loops."""
import math
from shapes import common, end, group, new, points, ready, rubbed, tube

NAME = 'Paper clip'
MATERIALS = {'Wire': ((.6, .6, .6), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; S(None, 'Length', 'Float', .032, .015, .12, d); S(None, 'Width', 'Float', .0078, .004, .03, d); S(None, 'Thickness', 'Float', .0009, .0004, .004, d, 'Of the wire'); S(None, 'Opened', 'Float', .06, 0., 1.2, 'ANGLE', 'How far the inner loop is bent up, as when it holds paper')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); L, t = gi['Length'], gi['Thickness']; r = mul(t, .5); a = sub(mul(gi['Width'], .5), r); gap = q.mx(mul(a, .36), mul(t, 1.25)); b, c = sub(a, gap), sub(a, mul(gap, 1.12)); top, low = sub(mul(L, .5), r), mul(sub(mul(L, .5), r), -1.)
    turn = lambda x0, x1, y, up, n=12: [(add(mul(add(x0, x1), .5), mul(sub(x0, x1), .5 * math.cos(math.pi * i / n))), add(y, mul(q.ab(sub(x0, x1)), .5 * up * math.sin(math.pi * i / n)))) for i in range(n + 1)]; m = lambda v: mul(v, -1.)
    r1, r2, r3 = a, mul(add(a, b), .5), mul(add(b, c), .5); inner = sub(top, mul(gap, 1.6)); P = [(a, mul(L, -.16)), (a, mul(L, .08))] + turn(a, m(a), sub(top, r1), 1.) + [(m(a), 0.)] + turn(m(a), b, add(low, r2), -1.); first = len(P) - 6; P += [(b, 0.)] + turn(b, m(c), sub(inner, r3), 1.) + [(m(c), mul(L, .02)), (m(c), mul(L, -.24))]
    curve = points(q, len(P), 0, 0, 0, lambda i: [q.pick(i, *[p[0] for p in P]), q.pick(i, *[p[1] for p in P]), 0.]); X, Y, Z = q.sep(q.here()); i = q.index(); far = mul(q.gt(i, first - .5), sub(Y, low)); an = gi['Opened']; hinge = lambda f: q.m(f, an)
    curve = q.move(curve, q.xyz(X, sw(q.gt(i, first - .5), Y, add(low, mul(far, hinge('COSINE')))), add(r, mul(far, hinge('SINE'))))); p = q.N('GeometryNodeResampleCurve'); q.L(curve, p.inputs[0]); q.L(fine(150., 60., 26.), p.inputs['Count']); end(q, rubbed(q, q.paint(tube(q, p.outputs[0], r, fine(16., 9., 5.)), 'Wire'), gi['Edge wear']), .9); return g
