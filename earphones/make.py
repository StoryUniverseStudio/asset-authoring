"""Builds the Earphones node group: a pair of wired earphones lying loose, with a small round plug."""
import math
from shapes import along, boxer, common, end, group, join, lathe, new, ready, rubbed, shift, smooth, swap, tube

NAME = 'Earphones'
MATERIALS = {'Cable': ((0.75, 0.74, 0.71), 0, 0.5), 'Ear piece': ((0.75, 0.74, 0.71), 0, 0.5), 'Pad': ((0.02, 0.02, 0.02), 0, 0.6), 'Metal': ((0.75, 0.6, 0.3), 1, 0.25)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Earphones'); d = 'DISTANCE'
    S(None, 'Reach', 'Float', .26, .16, .60, d, 'From the plug to the ear pieces'); S(None, 'Spread', 'Float', .042, .0, .12, d, 'How far the cable wanders from side to side'); S(None, 'Drop', 'Float', .0050, .0042, .10, d, 'From the plug down to the table'); S(None, 'Apart', 'Float', .07, .03, .15, d, 'Between the ear pieces'); S(None, 'Pads', 'Bool', True, tip='Foam covers')
    menu = common(I, S, ('Cable', 'Ear piece', 'Pad', 'Metal'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    R_, w, D, ap = gi['Reach'], gi['Spread'], gi['Drop'], mul(gi['Apart'], .5); sides = fine(56., 24., 10.); r = .0011; floor = sub(r + .0001, D); body = q.paint(along(q, lathe(q, [(0., .0275), (.34, .0275), (.40, .0260), (.50, .0180), (.90, .0165), (1., .0150), (1., .0008), (.92, 0.), (0., 0.)], .0038, sides), 'y'), 'Cable'); pin = q.paint(along(q, lathe(q, [(0., .001), (1., .001), (1., -.0050), (.86, -.0052), (.86, -.0056), (1., -.0058), (1., -.0088), (.86, -.0090), (.86, -.0094), (1., -.0096), (1., -.0112), (.72, -.0122), (.95, -.0130), (.60, -.0142), (0., -.0145)], .00175, sides), 'y'), 'Metal')
    a, b = .050, mul(R_, .70); step = lambda k: add(a, mul(sub(b, a), k / 6)); wire = [(0., .0255, 0.), (0., .0330, mul(D, -.25)), (0., .0420, floor)] + [(mul(w, s), step(k), floor) for k, s in ((.7, .35), (1.9, -.80), (3.5, .95), (4.9, -.40))] + [(0., b, floor), (0., add(b, .006), floor)]; cable = q.paint(tube(q, smooth(q, wire, fine(520., 160., 44.)), r, fine(12., 8., 5.)), 'Cable')
    fork = box((-.0030, .0030), (add(b, .001), add(b, .014)), (sub(floor, .0009), add(floor, .0017)), .0008, 'Cable'); parts = [body, pin, cable, fork]; foam = gi['Pads']
    for s in (-1., 1.):
        x = mul(ap, s); bed = add(mul(D, -1.), .0078); end_ = sub(R_, .031); pts = [(.0016 * s, add(b, .011), floor), (mul(x, .30), add(b, mul(sub(end_, b), .40)), floor), (mul(x, .95), add(b, mul(sub(end_, b), .70)), floor), (x, end_, add(floor, .0012)), (x, add(end_, .006), add(floor, .0014))]; thin = q.paint(tube(q, smooth(q, pts, fine(140., 50., 16.)), .0009, fine(12., 8., 5.)), 'Cable')
        stem = q.paint(tube(q, smooth(q, [(x, add(end_, .002), add(floor, .0013)), (x, add(end_, .014), add(floor, .0020)), (x, add(end_, .024), add(floor, .0034)), (x, sub(R_, .002), add(floor, .0045))], fine(30., 14., 5.)), .0023, fine(24., 12., 6.)), 'Ear piece'); shell = q.paint(shift(q, lathe(q, [(0., .0046), (.80, .0046), (.93, .0040), (1., .0026), (1., .0010), (.94, -.0008), (.80, -.0032), (.62, -.0056), (.42, -.0072), (0., -.0076)], .0083, sides), x, R_, bed), 'Ear piece')
        grille = q.paint(shift(q, lathe(q, [(0., .0068), (.25, .0067), (.48, .0062), (.66, .0053), (.76, .0040), (0., .0040)], .0083, sides), x, R_, bed), 'Metal'); foamy = q.paint(shift(q, lathe(q, [(0., .0090), (.30, .0088), (.60, .0080), (.86, .0064), (1.03, .0042), (1.10, .0016), (1.08, -.0002), (1.04, -.0008), (.90, -.0006), (0., -.0006)], .0083, sides), x, R_, bed), 'Pad'); parts += [thin, stem, shell, swap(q, foam, grille, foamy)]
    geo = rubbed(q, join(q, *parts), gi['Edge wear'])
    end(q, geo); return g
