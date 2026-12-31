"""Builds the Ballpoint pen node group: a plain stick pen with a cap."""
import math
from shapes import boxer, common, end, group, join, lathe, lie, new, ready, rubbed, shift, spin, swap

NAME = 'Ballpoint pen'
MATERIALS = {'Barrel': ((0.75, 0.74, 0.71), 0, 0.5), 'Colour': ((0.03, 0.03, 0.035), 0, 0.4), 'Metal': ((0.6, 0.6, 0.6), 1, 0.3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Ballpoint pen'); d = 'DISTANCE'
    cap = S(None, 'Cap', 'Menu', tip='Over the point, pushed on the other end, or missing'); S(None, 'Length', 'Float', .149, .08, .2, d); S(None, 'Width', 'Float', .0083, .005, .016, d); S(None, 'Sides', 'Int', 6, 3, 64, tip='Of the barrel. Use 48 for a round one')
    menu = common(I, S, ('Barrel', 'Colour', 'Metal'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, r = gi['Length'], mul(gi['Width'], .5); sides = fine(48., 24., 8.); on = q.choose('Cap', ('On', 'Posted', 'Off')); cap.default_value = 'On'; tip = .0225
    barrel = lathe(q, [(0., 1.), (.90, 1.), (1.0, .998), (1.0, .002), (.90, 0.), (0., 0.)], r, mul(gi['Sides'], 1.)); X, Y, Z = q.sep(q.here()); barrel = q.paint(q.move(barrel, q.xyz(X, Y, add(tip, mul(Z, sub(L_, tip))))), 'Barrel'); plug = q.paint(shift(q, lathe(q, [(0., .0022), (.55, .0022), (.70, .0012), (.70, -.004), (0., -.004)], r, sides), 0., 0., L_), 'Colour')
    nose = q.paint(lathe(q, [(0., .0235), (.80, .0235), (.80, .0195), (.72, .0170), (.40, .0085), (.33, .0065), (0., .0065)], r, sides), 'Colour'); point = q.paint(lathe(q, [(0., .0085), (.30, .0085), (.29, .0060), (.17, .0016), (.085, .0007), (.06, .0001), (0., 0.)], r, sides), 'Metal')
    shell = lathe(q, [(0., -.0030), (.50, -.0030), (.95, -.0012), (1.22, .004), (1.34, .040), (1.34, .0415), (1.16, .0415), (1.12, .004), (.6, .0010), (0., .0010)], r, sides); shell = q.flip(shell); clip = join(q, box((mul(r, -.36), mul(r, .36)), (mul(r, 1.30), mul(r, 1.75)), (-.001, .038), .0006), box((mul(r, -.36), mul(r, .36)), (mul(r, .75), mul(r, 1.75)), (-.0024, .0012), .0006), box((mul(r, -.36), mul(r, .36)), (mul(r, 1.22), mul(r, 1.55)), (.0345, .038), .0006)); lid = q.paint(join(q, shell, clip), 'Colour'); X, Y, Z = q.sep(q.here()); shut = shift(q, lid, 0., 0., -.0045); posted = spin(q, lid, (1., 0., 0.), pi, shift=(0., 0., add(L_, .006))); off = swap(q, q.gt(on, 1.5), posted, None); lid = swap(q, q.gt(on, .5), shut, off)
    geo = rubbed(q, lie(q, join(q, barrel, plug, nose, point, lid), mul(r, sw(q.gt(on, 1.5), 1.34, 1.))), gi['Edge wear']); geo = shift(q, geo, mul(L_, -.5), 0., 0.)
    end(q, geo); return g
