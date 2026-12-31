"""Builds the Speaker driver node group: the round working part of a loudspeaker, with a cone that moves."""
import math
from shapes import boole, boxer, common, end, group, join, lathe, new, ready, rubbed, shift, swap

NAME = 'Speaker driver'
MATERIALS = {'Frame': ((.02, .02, .02), 0, .5), 'Surround': ((.02, .02, .02), 0, .8), 'Cone': ((.05, .05, .05), 0, .85), 'Cap': ((.03, .03, .03), 0, .6), 'Magnet': ((.05, .05, .05), 0, .7)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); S(None, 'Size', 'Float', .064, .02, .40, 'DISTANCE', 'Across the frame'); S(None, 'Cone moved', 'Float', 0., -1., 1., 'NONE', '1 is all the way out, and -1 is all the way in')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); R = mul(gi['Size'], .5); sides = fine(128., 56., 20.); loop = lambda rows, mat: q.paint(lathe(q, rows, 1., sides), mat)   # made at a radius of 1, facing +Z, then sized and turned
    frame = loop([(.868, .040), (.880, .060), (.900, .070), (.965, .070), (.990, .060), (1., .042), (1., 0.), (.868, 0.), (.868, .040)], 'Frame'); arc = lambda r, n=10: [(.785 + r * math.cos(math.pi * k / n), .012 + r * 1.15 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    roll = loop([(.895, .010)] + arc(.085) + [(.660, .006), (.660, -.004), (.705, .000)] + arc(.072)[::-1] + [(.895, -.002), (.895, .010)], 'Surround'); up = [(.700, .004), (.690, -.006), (.60, -.080), (.48, -.165), (.36, -.240), (.225, -.310)]; cone = loop(up + [(r - .004, z - .022) for r, z in up[::-1]] + [up[0]], 'Cone'); cap = loop([(0., -.170), (.07, -.173), (.13, -.186), (.19, -.212), (.235, -.250), (.262, -.292), (.262, -.310), (.240, -.312), (0., -.312)], 'Cap')
    moving = join(q, roll, cone, cap); X, Y, Z = q.sep(q.here()); r = q.m('SQRT', add(mul(X, X), mul(Y, Y))); moving = q.move(moving, q.xyz(X, Y, add(Z, mul(gi['Cone moved'], .055, q.ease(r, .895, .690)))))
    basket = loop([(0., -.440), (.50, -.440), (.665, -.320), (.845, -.115), (.900, -.030), (.900, .004), (.94, .004), (.94, -.030), (.88, -.120), (.70, -.330), (.52, -.470), (0., -.470)], 'Frame'); holes = [q.paint(shift(q, lathe(q, [(0., .30), (1., .30), (1., -.30), (0., -.30)], .125, fine(28., 14., 6.)), .80 * math.cos((k + .5) * math.tau / 6), .80 * math.sin((k + .5) * math.tau / 6), -.21), 'Frame') for k in range(6)]; basket = swap(q, q.gt(q.lvl, 1.5), boole(q, basket, holes), basket)
    magnet = loop([(0., -.462), (.56, -.462), (.58, -.480), (.58, -.690), (.56, -.710), (.40, -.710), (.40, -.730), (0., -.730)], 'Magnet'); geo = join(q, frame, moving, basket, magnet); X, Y, Z = q.sep(q.here()); uv = q.N('GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); uv.inputs['Name'].default_value = 'UVMap'; geo = q.store(geo, 'UVMap', q.vm('SCALE', uv.outputs['Attribute'], scale=R), 'FLOAT2', 'CORNER')
    end(q, rubbed(q, q.move(geo, q.xyz(mul(X, R), mul(Z, R, -1.), mul(Y, R))), gi['Edge wear']), .8); return g
