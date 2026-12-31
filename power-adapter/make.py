"""Builds the Power adapter node group: a laptop power adapter, with a socket for its mains cord and a lead with a round plug."""
import math
from shapes import along, boole, boxer, common, end, group, join, lathe, new, ready, rubbed, shift, smooth, swap, tube

NAME = 'Power adapter'
MATERIALS = {'Case': ((0.02, 0.02, 0.02), 0, 0.6), 'Socket': ((0.03, 0.03, 0.035), 0, 0.4), 'Light': ((0.1, 0.5, 0.15), 0, 0.4), 'Metal': ((0.6, 0.6, 0.6), 1, 0.3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Power adapter'); d = 'DISTANCE'
    S(None, 'Length', 'Float', .108, .07, .18, d); S(None, 'Width', 'Float', .047, .035, .09, d); S(None, 'Height', 'Float', .030, .022, .05, d); S(None, 'Lead', 'Float', .45, 0., 1.5, d, 'How far the loose lead reaches along the floor. 0 leaves it off')
    menu = common(I, S, ('Case', 'Socket', 'Light', 'Metal'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, W, H, cl = gi['Length'], gi['Width'], gi['Height'], gi['Lead']; hl, hw, zc = mul(L_, .5), mul(W, .5), mul(H, .5); sides = fine(48., 24., 10.); r = .0021
    lower = box((mul(hl, -1.), hl), (mul(hw, -1.), hw), (.0008, sub(zc, .0002)), .0035, 'Case'); upper = box((mul(hl, -1.), hl), (mul(hw, -1.), hw), (add(zc, .0002), H), .0035, 'Case'); seam = box((sub(.0006, hl), sub(hl, .0006)), (sub(.0006, hw), sub(hw, .0006)), (sub(zc, .004), add(zc, .004)), .001, 'Case'); inlet = boole(q, box((sub(mul(hl, -1.), .0012), sub(.006, hl)), (-.0125, .0125), (sub(zc, .0085), add(zc, .0085)), .0012, 'Socket'), [box((sub(mul(hl, -1.), .01), sub(.004, hl)), (-.0105, .0105), (sub(zc, .0065), add(zc, .0065)), .0010, 'Socket')]); pins = [q.paint(along(q, lathe(q, [(0., .006), (1., .006), (1., .0005), (.8, 0.), (0., 0.)], .0011, fine(20., 12., 6.)), 'x', mul(hl, -1.), y, add(zc, z)), 'Metal') for y, z in ((-.005, -.0015), (.005, -.0015), (0., .0025))]
    feet = [box((sub(mul(hl, .78 * a), .006), add(mul(hl, .78 * a), .006)), (sub(mul(hw, .70 * b), .003), add(mul(hw, .70 * b), .003)), (0., .0014), .0004, 'Socket') for a in (-1, 1) for b in (-1, 1)]; label = box((mul(hl, -.62), mul(hl, .40)), (mul(hw, -.62), mul(hw, .62)), (sub(H, .001), add(H, .0001)), .0001, 'Socket'); lit = q.paint(shift(q, lathe(q, [(0., .0005), (.7, .0004), (1., 0.), (1., -.001), (0., -.001)], .0016, fine(24., 14., 6.)), mul(hl, .78), 0., H), 'Light')
    ribs = [(0., .020), (1.35, .020)] + [v for k in range(4) for v in ((1.45 + .16 * k, .0188 - .0044 * k), (1.45 + .16 * k, .0166 - .0044 * k), (1.20 + .12 * k, .0160 - .0044 * k), (1.20 + .12 * k, .0148 - .0044 * k))] + [(2.3, .001), (2.3, -.002), (0., -.002)]; relief = q.paint(along(q, lathe(q, ribs, r, sides), 'x', hl, 0., zc), 'Case')
    x0 = add(hl, .018); f_ = r + .0001; pts = [(x0, 0., zc), (add(hl, .034), .002, mul(zc, .62)), (add(hl, .062), .006, f_), (add(x0, mul(cl, .30), .02), mul(cl, .13), f_), (add(x0, mul(cl, .55), .02), mul(cl, -.10), f_), (add(x0, mul(cl, .80), .02), mul(cl, .03), f_), (add(x0, cl, .02), 0., .0049), (add(x0, cl, .026), 0., .0050)]; lead = q.paint(tube(q, smooth(q, pts, fine(260., 90., 26.)), r, fine(14., 9., 5.)), 'Case')
    grip = q.paint(along(q, lathe(q, [(0., .029), (.95, .029), (1., .0282), (1., .0080), (.86, .0072), (.58, 0.), (0., 0.)], .0048, sides), 'x', add(x0, cl, .022), 0., .0050), 'Case'); tip = q.paint(along(q, lathe(q, [(0., .029), (.40, .029), (.40, .0385), (.92, .0390), (1., .0384), (1., .027), (0., .027)], .00275, sides), 'x', add(x0, cl, .022), 0., .0050), 'Metal'); loose = join(q, lead, grip, tip); geo = rubbed(q, join(q, lower, upper, seam, inlet, *pins, *feet, label, lit, relief, swap(q, q.gt(cl, .04), None, loose)), gi['Edge wear'])
    end(q, geo); return g
