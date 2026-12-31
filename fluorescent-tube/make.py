"""Builds the Fluorescent tube node group: a straight glass tube with a metal cap and two pins at each end."""
import math
from shapes import common, end, group, join, lathe, new, ready, rubbed

NAME = 'Fluorescent tube'
MATERIALS = {'Glass': ((.87, .87, .85), 0, .3), 'Caps': ((.62, .63, .64), 1, .35), 'Insulator': ((.60, .50, .36), 0, .6), 'Pins': ((.70, .62, .42), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'
    S(None, 'Length', 'Float', 1.1994, .1, 2.5, d, 'Between the flat faces of the two caps, without the pins'); S(None, 'Diameter', 'Float', .0254, .012, .06, d); S(None, 'Pin spacing', 'Float', .0127, .003, .03, d, 'Between the middles of the two pins'); S(None, 'Pin width', 'Float', .0024, .001, .005, d); S(None, 'Turned', 'Float', 0., -6.2832, 6.2832, 'ANGLE', 'Turns the tube and its pins. 0 has the pins level')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); half = mul(gi['Length'], .5); R = mul(gi['Diameter'], .5); sides = fine(96., 40., 12.); neg = lambda v: mul(v, -1.); cap = .0095
    def on_x(m, y=0.):   # lays a turned piece along X, turned with the tube. Its map runs along it and round it, and meets itself at the back
        X, Y, Z = q.sep(q.here()); way = q.m('ARCTAN2', Y, X); m = q.store(m, 'UVMap', q.xyz(Z, mul(q.ab(way), R), 0.), 'FLOAT2', 'CORNER'); a = gi['Turned']; c, s = q.m('COSINE', a), q.m('SINE', a); X = add(X, y); return q.move(m, q.xyz(Z, sub(mul(X, c), mul(Y, s)), add(mul(X, s), mul(Y, c))))
    g1 = sub(half, sub(cap, .0010)); near = q.mn(.12, mul(half, .5)); r = sub(1., div(.0004, R)); neck = sub(1., div(.0022, R))   # the glass gets narrower where it goes into the cap
    glass = lathe(q, [(0., g1), (neck, g1), (neck, sub(g1, .0014)), (sub(1., div(.0012, R)), sub(g1, .0030)), (sub(1., div(.0006, R)), sub(g1, .0052)), (r, sub(g1, .0080)), (r, sub(g1, mul(near, .33))), (r, sub(g1, near)), (r, 0.), (r, neg(sub(g1, near))), (r, neg(sub(g1, mul(near, .33)))), (r, neg(sub(g1, .0080))), (sub(1., div(.0006, R)), neg(sub(g1, .0052))), (sub(1., div(.0012, R)), neg(sub(g1, .0030))), (neck, neg(sub(g1, .0014))), (neck, neg(g1)), (0., neg(g1))], R, sides)
    Z = q.sep(q.here())[2]; glass = q.store(glass, 'end', q.cl(sub(1., div(sub(g1, q.ab(Z)), near)))); pieces = [q.paint(on_x(glass), 'Glass')]
    gap = mul(gi['Pin spacing'], .5); pin = mul(gi['Pin width'], .5); ps = fine(24., 12., 6.); disc = q.mn(add(gap, pin, .0022), sub(R, .0016))
    for s in (1., -1.):
        at = lambda v: mul(s, sub(half, v)); turn = (lambda p: p) if s > 0 else (lambda p: p[::-1])   # the far end lists its rows backwards, so its faces still point out
        k = lambda v: sub(1., div(v, R)); body = turn([(0., at(.0008)), (k(.0032), at(.0008)), (k(.0022), at(.0002)), (k(.0012), at(0.)), (k(.0004), at(.0005)), (1., at(.0014)), (1., at(.0070)), (k(-.0003), at(.0076)), (k(-.0003), at(.0088)), (1., at(cap)), (k(.0011), at(cap)), (k(.0011), at(cap + .0004)), (0., at(cap + .0004))])
        pieces.append(q.paint(on_x(lathe(q, body, R, sides)), 'Caps')); pieces.append(q.paint(on_x(lathe(q, turn([(0., at(.0003)), (.94, at(.0003)), (1., at(.0006)), (1., at(.0012)), (0., at(.0012))]), disc, sides)), 'Insulator'))
        for side in (gap, neg(gap)): pieces.append(q.paint(on_x(lathe(q, turn([(0., at(-.0071)), (.55, at(-.0071)), (.85, at(-.0068)), (1., at(-.0062)), (1., at(.0010)), (0., at(.0010))]), pin, ps), side), 'Pins'))
    end(q, rubbed(q, join(q, *pieces), gi['Edge wear'])); return g
