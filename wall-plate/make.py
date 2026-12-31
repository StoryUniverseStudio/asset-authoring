"""Builds the Wall plate node group: a cover plate with sockets or a light switch."""
import math
from shapes import boxer, common, end, group, join, lathe, new, ready, spin, swap

NAME = 'Wall plate'
MATERIALS = {'Plate': ((0.75, 0.74, 0.71), 0, 0.5), 'Inside': ((0.75, 0.74, 0.71), 0, 0.5), 'Slots': ((0.02, 0.02, 0.02), 0, 0.6), 'Screw': ((0.75, 0.74, 0.71), 0, 0.5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Wall plate'); d = 'DISTANCE'
    kind = S(None, 'Type', 'Menu', tip='Two sockets, or a switch'); S(None, 'Width', 'Float', .070, .03, .2, d); S(None, 'Height', 'Float', .1145, .05, .2, d); S(None, 'Thickness', 'Float', .0052, .002, .015, d); S(None, 'On', 'Bool', False, tip='Flips the switch up')
    menu = common(I, S, ('Plate', 'Inside', 'Slots', 'Screw'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H, T = gi['Width'], gi['Height'], gi['Thickness']; which = q.choose('Type', ('Sockets', 'Switch')); kind.default_value = 'Sockets'; sides = fine(40., 20., 8.); hw, hh = mul(W, .5), mul(H, .5); plate = box((mul(hw, -1.), hw), (mul(T, -1.), 0.), (mul(hh, -1.), hh), .0024, 'Plate'); f = mul(T, -1.)
    def screw(z): X, Y, Z = q.sep(q.here()); m = lathe(q, [(0., .0010), (.55, .0009), (.95, .0002), (1., -.0006), (0., -.0006)], .0032, sides); return join(q, q.paint(q.move(m, q.xyz(X, sub(f, Z), add(Y, z))), 'Screw'), box((-.0026, .0026), (sub(f, .00115), sub(f, .0007)), (sub(z, .0004), add(z, .0004)), .0001, 'Slots'))
    def face(z):   # one socket: two upright slots, one a little longer, and a round hole under them
        X, Y, Z = q.sep(q.here()); m = lathe(q, [(0., .0014), (.94, .0014), (1., .0006), (1., -.001), (0., -.001)], .0172, sides); m = q.move(m, q.xyz(X, sub(f, Z), add(q.cl(Y, -.0143, .0143), z))); hole = lathe(q, [(0., .0001), (1., .0001), (1., -.0008), (0., -.0008)], .0024, sides); s = sub(f, .0014); hole = q.paint(q.move(hole, q.xyz(X, sub(s, Z), add(Y, z, -.0076))), 'Slots'); return join(q, q.paint(m, 'Inside'), hole, box((-.0072, -.0056), (sub(s, .0001), add(s, .0006)), (sub(z, .0008), add(z, .0076)), .0001, 'Slots'), box((.0056, .0070), (sub(s, .0001), add(s, .0006)), (sub(z, .0002), add(z, .0070)), .0001, 'Slots'))
    outlet = join(q, face(.0195), face(-.0195), screw(0.)); rim = box((-.0062, .0062), (sub(f, .0004), add(f, .001)), (-.0125, .0125), .0002, 'Slots'); lever = box((-.0050, .0050), (-.0125, .004), (-.0052, .0052), .0014, 'Inside'); lever = spin(q, lever, (1., 0., 0.), sw(gi['On'], .48, -.48), shift=(0., sub(f, -.001), 0.)); toggle = join(q, rim, lever, screw(.030), screw(-.030)); geo = join(q, plate, swap(q, q.gt(which, .5), outlet, toggle))
    end(q, geo); return g
