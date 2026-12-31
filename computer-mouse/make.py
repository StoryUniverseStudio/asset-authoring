"""Builds the Computer mouse node group: a two-button mouse with a wheel."""
import math
from shapes import along, boole, boxer, common, end, group, join, lathe, loft, new, ready, rubbed

NAME = 'Computer mouse'
MATERIALS = {'Top': ((0.03, 0.03, 0.035), 0, 0.4), 'Base': ((0.02, 0.02, 0.02), 0, 0.6), 'Wheel': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Computer mouse'); d = 'DISTANCE'
    S(None, 'Length', 'Float', .118, .08, .14, d); S(None, 'Width', 'Float', .062, .045, .08, d); S(None, 'Height', 'Float', .038, .026, .05, d)
    menu = common(I, S, ('Top', 'Base', 'Wheel'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, W, H = gi['Length'], gi['Width'], gi['Height']; sides = fine(80., 36., 16.); rows = [(mul(W, w), .0012, add(.0012, mul(sub(H, .0012), h)), mul(q.mn(mul(W, w), mul(sub(H, .0012), h * .5)), .86), mul(L_, y)) for y, w, h in [(-0.5, 0.3, 0.2), (-0.49707, 0.31282, 0.22755), (-0.48831, 0.35153, 0.31069), (-0.47383, 0.37696, 0.37204), (-0.45379, 0.40178, 0.43583), (-0.42843, 0.42435, 0.5009), (-0.39805, 0.44246, 0.56757), (-0.363, 0.45792, 0.63792), (-0.32369, 0.4699, 0.70595), (-0.28059, 0.47832, 0.76489), (-0.2342, 0.48397, 0.81964), (-0.18507, 0.48733, 0.8703), (-0.13376, 0.48914, 0.91508), (-0.08089, 0.49019, 0.95223), (-0.02707, 0.48838, 0.97822), (0.02707, 0.48558, 0.9935), (0.08089, 0.48503, 1.00005), (0.13376, 0.48946, 0.99894), (0.18507, 0.49596, 0.98881), (0.2342, 0.49989, 0.96885), (0.28059, 0.499, 0.93962), (0.32369, 0.49467, 0.90049), (0.363, 0.4858, 0.84864), (0.39805, 0.47189, 0.78155), (0.42843, 0.45171, 0.69398), (0.45379, 0.42722, 0.60386), (0.47383, 0.39435, 0.50468), (0.48831, 0.34879, 0.39755), (0.49707, 0.29112, 0.30342), (0.5, 0.27, 0.27)]]; shell = loft(q, rows, 'Top', sides); wy = mul(L_, -.29)
    cuts = [box((-.00035, .00035), (mul(L_, -.6), mul(L_, -.03)), (mul(H, .36), add(H, .01)), 0., 'Base'), box((-.05, .05), (sub(mul(L_, -.03), .00035), add(mul(L_, -.03), .00035)), (mul(H, .50), add(H, .01)), 0., 'Base'), box((-.0046, .0046), (sub(wy, .0125), add(wy, .0125)), (mul(H, .30), add(H, .01)), .0010, 'Base'), box((-.1, .1), (mul(L_, -.6), mul(L_, .6)), (mul(H, .285), mul(H, .300)), 0., 'Base')]
    core = loft(q, [(sub(a, .0010), .0010, mul(H, .34), .0040, mul(y, .985)) for a, _, _, _, y in rows[4:-4]], 'Base', sides); wheel = q.paint(along(q, lathe(q, [(0., .0035), (.86, .0035), (1., .0022), (1., -.0022), (.86, -.0035), (0., -.0035)], .0105, fine(48., 24., 10.)), 'x', 0., wy, sub(mul(H, .80), .0058)), 'Wheel'); pads = [box((-.010, .010), (sub(mul(L_, s), .003), add(mul(L_, s), .003)), (0., .003), .0004, 'Base') for s in (-.36, .36)]
    cuff = q.paint(along(q, lathe(q, [(0., .004), (1., .004), (1., -.0055), (.72, -.008), (0., -.008)], .0032, fine(28., 14., 8.)), 'y', 0., mul(L_, -.5), mul(H, .15)), 'Base'); geo = rubbed(q, join(q, boole(q, shell, cuts), core, wheel, *pads, cuff), gi['Edge wear'])
    end(q, geo); return g
