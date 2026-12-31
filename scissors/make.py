"""Builds the Scissors node group: two steel blades on a pivot, with moulded plastic handles."""
import math
from shapes import common, end, group, join, lathe, new, ready, rubbed, smooth, spin, swap, tube

NAME = 'Scissors'
MATERIALS = {'Blades': ((.6, .6, .6), 1, .25), 'Handles': ((.02, .02, .02), 0, .5), 'Pivot': ((.6, .6, .6), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); S(None, 'Length', 'Float', .203, .10, .35, 'DISTANCE', 'Closed, from end to end'); S(None, 'Open', 'Float', 0., 0., 1.6, 'ANGLE', 'Between the blades'); S(None, 'Lying down', 'Bool', True, tip='Rests on its handles and the tips, as on a table. Turn it off to stand them in a pot')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); sides = fine(24., 14., 7.); tall = 1.25; tip = .0985
    def half(cx, cy, rx, ry, seed):   # the one with its handle on the left and its blade on the right
        c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); c.inputs[1].default_value = 5; q.L(fine(60., 24., 9.), c.inputs[2]); c.inputs[3].default_value = 2; X, Y, Z = q.sep(q.here()); s = add(Y, .5); i = q.m('ROUND', mul(add(X, .5), 4.)); y = add(-.030, mul(s, tip + .030)); lo = q.curve(s, (-.0060, -.0058, -.0050, -.0038, -.0025, -.0004)); hi = q.curve(s, (.0010, .0074, .0092, .0078, .0052, .0007)); w = sub(hi, lo)
        x = add(lo, mul(w, q.pick(i, 0., .30, .34, .93, 1.))); thick = q.pick(i, .00022, .00150, .00160, .00160, .00125); ground = q.ease(y, .002, .012); thick = sw(ground, .0016, mul(thick, sub(1., mul(q.ease(s, .55, 1.), .45)))); blade, K = q.keep(c.outputs[0], dict(x=x, y=y, z=mul(q.gt(Z, 0.), thick))); blade = q.move(blade, q.xyz(K['x'], K['y'], K['z'])); blade = q.paint(q.store(blade, 'UVMap', q.xyz(add(K['x'], seed), add(K['y'], K['z']), 0.), 'FLOAT2', 'CORNER'), 'Blades')
        ring = q.N('GeometryNodeCurvePrimitiveCircle'); q.L(fine(88., 36., 14.), ring.inputs['Resolution']); ring.inputs['Radius'].default_value = 1.; X, Y, Z = q.sep(q.here()); bow = tube(q, q.move(ring.outputs[0], q.xyz(add(cx, mul(X, rx)), add(cy, mul(Y, ry)), 0.)), .0041, sides, False); f = q.N('GeometryNodeSplineParameter').outputs['Factor']
        arm = tube(q, smooth(q, [(-.0005, -.0125, 0.), (-.0030, -.026, 0.), (-.0068, -.042, 0.), (cx + rx * .92, cy + ry * .40, 0.), (cx + rx, cy - ry * .05, 0.)], fine(48., 20., 7.)), q.curve(f, (.0048, .0062, .0060, .0052, .0043, .0040)), sides); hand = join(q, bow, arm); X, Y, Z = q.sep(q.here()); hand = q.paint(q.move(hand, q.xyz(X, Y, mul(Z, tall))), 'Handles'); return join(q, blade, hand)
    over = lambda geo: (lambda P: q.move(geo, q.xyz(mul(P[0], -1.), P[1], mul(P[2], -1.))))(q.sep(q.here())); a = half(-.0215, -.0755, .0140, .0195, .3); b = over(half(-.0235, -.0733, .0160, .0250, .7)); an = mul(gi['Open'], .5); a, b = spin(q, a, (0., 0., 1.), mul(an, -1.)), spin(q, b, (0., 0., 1.), an)
    head = lambda s: [(0., .0031), (.35, .0030), (.65, .0027), (.88, .0022), (1., .0016), (1., .0012), (0., .0012)]; pin = q.paint(lathe(q, head(1), .0046, sides), 'Pivot'); pins = join(q, pin, over(pin)); geo = join(q, a, b, pins)
    base = -.0062 * tall; slope = math.asin((-.0016 - base) / (tip + .060)); lie = spin(q, geo, (1., 0., 0.), -slope, (0., -.060, base), (0., 0., -base)); geo = swap(q, gi['Lying down'], geo, lie); geo = rubbed(q, geo, gi['Edge wear']); end(q, q.move(geo, q.vm('SCALE', q.here(), scale=div(gi['Length'], .203))), .5); return g
