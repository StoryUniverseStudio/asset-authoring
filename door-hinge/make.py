"""Builds the Door hinge node group: a five-knuckle steel door hinge that opens."""
import math
from shapes import boole, boxer, common, end, group, join, lathe, new, ready, rubbed, shift, spin, swap

NAME = 'Door hinge'
MATERIALS = {'Metal': ((0.6, 0.6, 0.6), 1, 0.3), 'Screws': ((0.6, 0.6, 0.6), 1, 0.3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Door hinge'); d = 'DISTANCE'
    part = S(None, 'Part', 'Menu', tip='The whole hinge, or one side of it, so that the door can carry its own'); S(None, 'Open', 'Float', 0., 0., math.pi, 'ANGLE', '0 is shut, with the leaves face to face'); S(None, 'Height', 'Float', .1143, .05, .25, d); S(None, 'Width', 'Float', .1143, .06, .25, d, 'Of both leaves, when it lies flat'); S(None, 'Thickness', 'Float', .0034, .0015, .006, d, 'Of each leaf'); S(None, 'Barrel width', 'Float', .0149, .010, .025, d); S(None, 'Gap', 'Float', .0026, .0008, .004, d, 'Between the leaves when it is shut')
    menu = common(I, S, ('Metal', 'Screws'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    way = q.choose('Part', ('Whole', 'Frame side', 'Door side')); part.default_value = 'Whole'; H, t, R, g2, reach = gi['Height'], gi['Thickness'], mul(gi['Barrel width'], .5), mul(gi['Gap'], .5), mul(gi['Width'], .5); sides = fine(64., 28., 10.); hh = mul(H, .5); k5 = lambda i: sub(mul(H, i / 5), hh); play = .0004; c = .0005
    def knuckle(i): a, b = add(k5(i), play / 2), sub(k5(i + 1), play / 2); return lathe(q, [(0., b), (.90, b), (.97, sub(b, c * .4)), (1., sub(b, c)), (1., add(a, c)), (.97, add(a, c * .4)), (.90, a), (0., a)], R, sides)
    tip = lambda s: shift(q, lathe(q, [(0., .0030), (.45, .0029), (.75, .0022), (.92, .0010), (.95, 0.), (.95, -.0006), (0., -.0006)], R, sides) if s > 0 else lathe(q, [(0., .0006), (.95, .0006), (.95, 0.), (.92, -.0010), (.75, -.0022), (.45, -.0029), (0., -.0030)], R, sides), 0., 0., mul(hh, s)); head = mul(q.mn(H, .1143), .049); first, span = add(R, .0085), sub(reach, add(R, .0165))
    spots = [(add(first, mul(span, f)), mul(H, z)) for f, z in ((.72, -.365), (.10, -.150), (.10, .150), (.72, .365))]
    def leaf(s, mine):   # s is the side. It stands from the pin towards +Y
        a, b = (g2, add(g2, t)) if s > 0 else (sub(0., add(g2, t)), mul(g2, -1.)); body = box((a, b), (0., reach), (mul(hh, -1.), hh), .0004, 'Metal'); big = add(R, .0007); cuts = [box((-.02, .02), (-.02, big), (sub(k5(i), .02 if i == 0 else play / 2), add(k5(i + 1), .02 if i == 4 else play / 2)), 0., 'Metal') for i in range(5) if i not in mine]
        def screw(y, z):   # flat head, level with the face that shows, which looks towards the other leaf
            flat = [(0., 0.), (.93, 0.), (1., -.0002), (.62, sub(.0004, t)), (0., sub(.0004, t))]; one = lathe(q, flat, head, fine(40., 18., 8.)); cross = [box((-.0004, .0004), (mul(head, -.52), mul(head, .52)), (-.0010, .002), 0., 'Screws'), box((mul(head, -.52), mul(head, .52)), (-.0004, .0004), (-.0010, .002), 0., 'Screws')]; one = q.paint(swap(q, q.gt(q.lvl, .5), boole(q, one, cross), one), 'Screws'); X, Y, Z = q.sep(q.here())
            return q.move(one, q.xyz(sub(g2 if s > 0 else mul(g2, -1.), mul(Z, s)), add(y, mul(X, -s)), add(z, Y)))
        def sink(y, z): one = lathe(q, [(0., .001), (1.03, .001), (1.03, 0.), (1.03, -.0003), (.65, sub(.0002, t)), (0., sub(.0002, t))], head, fine(40., 18., 8.)); X, Y, Z = q.sep(q.here()); return q.move(q.paint(one, 'Metal'), q.xyz(sub(g2 if s > 0 else mul(g2, -1.), mul(Z, s)), add(y, mul(X, -s)), add(z, Y)))
        body = boole(q, body, cuts + [sink(*p) for p in spots]); return join(q, body, *[screw(*p) for p in spots], *[q.paint(knuckle(i), 'Metal') for i in mine])
    frame_side = join(q, leaf(-1, (0, 2, 4)), q.paint(tip(1), 'Metal'), q.paint(tip(-1), 'Metal')); door_side = spin(q, leaf(1, (1, 3)), (0., 0., 1.), mul(gi['Open'], -1.))
    geo = rubbed(q, join(q, swap(q, q.gt(way, 1.5), frame_side, None), swap(q, q.lt(q.ab(sub(way, 1.)), .5), door_side, None)), gi['Edge wear'])
    end(q, geo); return g
