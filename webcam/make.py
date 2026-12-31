"""Builds the Webcam node group: a round webcam of about 2005, on a clip or stand."""
import math
from shapes import boxer, common, end, group, join, lathe, new, ready, rubbed, shift, smooth, spin, swap, tube

NAME = 'Webcam'
MATERIALS = {'Body': ((0.75, 0.74, 0.71), 0, 0.5), 'Ring': ((0.03, 0.03, 0.035), 0, 0.4), 'Lens': ((0.02, 0.02, 0.02), 0, 0.6), 'Stand': ((0.02, 0.02, 0.02), 0, 0.6), 'Cable colour': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Webcam'); d = 'DISTANCE'
    S(None, 'Size', 'Float', .052, .02, .1, d, 'Across the ball'); S(None, 'Tilt', 'Float', .1, -.7, .9, 'ANGLE', 'Up or down'); S(None, 'Turned', 'Float', 0., -1.2, 1.2, 'ANGLE'); S(None, 'Cable', 'Float', .25, 0., 2., d, 'Along the surface behind it. 0 leaves it off')
    menu = common(I, S, ('Body', 'Ring', 'Lens', 'Stand', 'Cable colour'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    R = mul(gi['Size'], .5); sides = fine(96., 40., 14.); f = [(math.sin(a), math.cos(a)) for a in [pi * k / 24 for k in range(25)]]; front = 5; cap = f[front]
    ball = lathe(q, [(0., cap[1] - .12), (cap[0] * .72, cap[1] - .12), (cap[0] * .80, cap[1])] + f[front:-1] + [(0., -1.)], 1., sides); grow = lambda g_: q.move(g_, q.vm('SCALE', q.here(), scale=R)); ball = q.paint(grow(ball), 'Body'); ring = q.paint(grow(lathe(q, [(0., .80), (.30, .80), (.34, .93), (.40, .975), (.50, .965), (.58, .91), (.58, .70), (0., .70)], 1., sides)), 'Ring'); lens = q.paint(grow(lathe(q, [(0., .905), (.12, .895), (.22, .865), (.31, .81), (.31, .75), (0., .75)], 1., sides)), 'Lens'); band = q.paint(grow(lathe(q, [(0., .035), (1.012, .035), (1.018, .025), (1.018, -.025), (1.012, -.035), (0., -.035)], 1., sides)), 'Ring')
    lit = q.paint(grow(shift(q, lathe(q, [(0., .012), (.028, .010), (.034, 0.), (0., -.01)], 1., fine(20., 12., 6.)), 0., .66, .745)), 'Lens'); head = join(q, ball, ring, lens, band, lit); up = add(mul(R, 1.), .022); head = spin(q, head, (1., 0., 0.), add(pi / 2, mul(gi['Tilt'], -1.))); head = spin(q, head, (0., 0., 1.), gi['Turned'], shift=(0., 0., up))
    cup = q.paint(lathe(q, [(0., .0245), (.52, .0245), (.62, .0270), (.68, .0270), (.70, .0235), (.42, .0120), (.40, .0095), (.95, .0070), (1.06, .0050), (1.08, .0012), (1.05, 0.), (0., 0.)], R, sides), 'Stand'); cl = gi['Cable']; pts = [(0., mul(R, .55), .006), (0., mul(R, 1.4), .0042), (mul(cl, .10), add(R, mul(cl, .35)), .0021), (mul(cl, -.06), add(R, mul(cl, .7)), .0021), (mul(cl, .08), add(R, mul(cl, 1.)), .0021)]; cable = q.paint(tube(q, smooth(q, pts, fine(120., 40., 12.)), .0019, fine(12., 8., 5.)), 'Cable colour'); geo = rubbed(q, join(q, head, cup, swap(q, q.gt(cl, .02), None, cable)), gi['Edge wear'])
    end(q, geo); return g
