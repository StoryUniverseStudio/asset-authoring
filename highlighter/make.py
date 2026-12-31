"""Builds the Highlighter node group: a chunky marker pen with a slanted tip."""
import math
from shapes import boxer, common, end, group, join, lathe, lie, new, ready, rubbed, shift, spin, swap

NAME = 'Highlighter'
MATERIALS = {'Body': ((0.75, 0.74, 0.71), 0, 0.5), 'Cap colour': ((0.03, 0.03, 0.035), 0, 0.4), 'Tip': ((0.9, 0.87, 0.8), 0, 0.4)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Highlighter'); d = 'DISTANCE'
    cap = S(None, 'Cap', 'Menu', tip='Over the tip, pushed on the other end, or missing'); S(None, 'Length', 'Float', .125, .07, .2, d); S(None, 'Width', 'Float', .0165, .008, .03, d)
    menu = common(I, S, ('Body', 'Cap colour', 'Tip'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, r = gi['Length'], mul(gi['Width'], .5); sides = fine(64., 28., 10.); on = q.choose('Cap', ('On', 'Posted', 'Off')); cap.default_value = 'On'; tip = .026
    body = lathe(q, [(0., 1.), (.62, 1.), (.72, .993), (.76, .97), (.76, .80), (.98, .785), (1., .77), (1., .012), (.97, 0.), (0., 0.)], r, sides); X, Y, Z = q.sep(q.here()); body = q.paint(q.move(body, q.xyz(X, Y, add(tip, mul(Z, sub(L_, tip))))), 'Body'); nose = q.paint(lathe(q, [(0., .0265), (.80, .0265), (.80, .0175), (.52, .0080), (.44, .0070), (0., .0070)], r, sides), 'Body')
    felt = box((mul(r, -.36), mul(r, .36)), (mul(r, -.24), mul(r, .24)), (0., .0090), .0005, 'Tip'); X, Y, Z = q.sep(q.here()); felt = q.move(felt, q.xyz(X, Y, add(Z, mul(X, .62, q.lt(Z, .004)))))
    shell = lathe(q, [(0., -.002), (.70, -.002), (.90, -.0008), (.98, .002), (1.08, .036), (1.08, .0375), (.97, .0375), (.86, .003), (.6, .0015), (0., .0015)], r, sides); shell = q.flip(shell); clip = join(q, box((mul(r, -.26), mul(r, .26)), (mul(r, 1.12), mul(r, 1.32)), (.000, .034), .0008), box((mul(r, -.26), mul(r, .26)), (mul(r, .80), mul(r, 1.32)), (-.0012, .0045), .0008)); lid = q.paint(join(q, shell, clip), 'Cap colour'); shut = shift(q, lid, 0., 0., -.0048); posted = spin(q, lid, (1., 0., 0.), pi, shift=(0., 0., add(L_, .0025))); lid = swap(q, q.gt(on, .5), shut, swap(q, q.gt(on, 1.5), posted, None))
    geo = rubbed(q, lie(q, join(q, body, nose, felt, lid), mul(r, sw(q.gt(on, 1.5), 1.08, 1.))), gi['Edge wear']); geo = shift(q, geo, mul(L_, -.5), 0., 0.)
    end(q, geo); return g
