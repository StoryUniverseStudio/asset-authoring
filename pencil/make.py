"""Builds the Pencil node group: a six-sided wooden pencil with a rubber on the end."""
import math
from shapes import boxer, common, end, group, join, lathe, lie, new, ready, rubbed, shift, spin

NAME = 'Pencil'
MATERIALS = {'Paint': ((0.03, 0.03, 0.035), 0, 0.4), 'Wood': ((0.75, 0.74, 0.71), 0, 0.5), 'Lead': ((0.02, 0.02, 0.02), 0, 0.6), 'Metal': ((0.6, 0.6, 0.6), 1, 0.3), 'Rubber': ((0.75, 0.74, 0.71), 0, 0.5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Pencil'); d = 'DISTANCE'
    S(None, 'Length', 'Float', .19, .05, .25, d, 'It gets shorter as it is used'); S(None, 'Width', 'Float', .0072, .004, .015, d); S(None, 'Sharp', 'Float', .9, .1, 1., 'FACTOR', 'Lower for a blunt point'); S(None, 'Rubber left', 'Float', .8, .05, 1., 'FACTOR')
    menu = common(I, S, ('Paint', 'Wood', 'Lead', 'Metal', 'Rubber'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, r, sh = gi['Length'], mul(gi['Width'], .5), gi['Sharp']; sides = fine(48., 24., 8.); cone, tip = .021, mul(sub(1., sh), .006); top = sub(L_, .017)
    hexa = lathe(q, [(0., 1.), (.93, 1.), (1.09, .9985), (1.09, 0.), (.93, 0.), (0., 0.)], r, 6.); X, Y, Z = q.sep(q.here()); body = q.move(hexa, q.xyz(X, Y, add(cone, -.0022, mul(Z, sub(top, cone - .0022))))); body = q.paint(body, 'Paint')
    wood = q.paint(lathe(q, [(0., cone), (1.0, cone), (.985, cone - .0008), (.30, .0062), (0., .0062)], r, sides), 'Wood'); lead = lathe(q, [(0., .0075), (.30, .0075), (.298, .0062), (.05, .0004), (0., 0.)], r, sides); X, Y, Z = q.sep(q.here()); lead = q.paint(q.move(lead, q.xyz(X, Y, q.mx(Z, tip))), 'Lead')
    fer = q.paint(shift(q, lathe(q, [(0., .0165), (.97, .0165), (1.0, .0160), (1.0, .0125), (.93, .0120), (.93, .0112), (1.0, .0107), (1.0, .0062), (.93, .0057), (.93, .0049), (1.0, .0044), (1.0, .0004), (.97, -.0012), (0., -.0012)], mul(r, 1.06), sides), 0., 0., top), 'Metal'); rub = lathe(q, [(0., 1.), (.60, .995), (.86, .93), (.94, .80), (.94, 0.), (0., 0.)], r, sides); X, Y, Z = q.sep(q.here()); rub = q.paint(q.move(rub, q.xyz(X, Y, add(top, .0155, mul(Z, .008, gi['Rubber left'])))), 'Rubber')
    geo = rubbed(q, lie(q, spin(q, join(q, body, wood, lead, fer, rub), (0., 0., 1.), 0.), mul(r, .944)), gi['Edge wear']); geo = shift(q, geo, mul(L_, -.5), 0., 0.)
    end(q, geo); return g
