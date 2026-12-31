"""Builds the Desk lamp node group: a small lamp with a bending neck and a cone shade."""
import math
from shapes import boxer, common, end, group, join, lathe, new, ready, shift, smooth, spin, tube

NAME = 'Desk lamp'
MATERIALS = {'Paint': ((0.03, 0.03, 0.035), 0, 0.4), 'Neck': ((0.6, 0.6, 0.6), 1, 0.3), 'Inside': ((0.75, 0.74, 0.71), 0, 0.5), 'Bulb': ((0.9, 0.87, 0.8), 0, 0.4), 'Switch': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Desk lamp'); d = 'DISTANCE'
    S(None, 'Height', 'Float', .36, .15, .8, d, 'To the top of the neck'); S(None, 'Reach', 'Float', .15, .02, .5, d, 'How far the neck leans forward'); S(None, 'Head tilt', 'Float', .45, -1.5, 1.8, 'ANGLE', '0 points straight down'); S(None, 'Shade width', 'Float', .13, .06, .3, d); S(None, 'Shade length', 'Float', .125, .05, .3, d); S(None, 'Base width', 'Float', .15, .06, .3, d)
    menu = common(I, S, ('Paint', 'Neck', 'Inside', 'Bulb', 'Switch'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    H, Rch, bw, sw_, sl = gi['Height'], gi['Reach'], mul(gi['Base width'], .5), mul(gi['Shade width'], .5), gi['Shade length']; sides = fine(96., 40., 14.)
    base = q.paint(shift(q, lathe(q, [(0., .026), (.14, .026), (.17, .0245), (.20, .022), (.55, .020), (.85, .0155), (.96, .011), (1., .006), (1., .0015), (.985, 0.), (0., 0.)], bw, sides), 0., 0., 0.), 'Paint'); switch = join(q, box((-.007, .007), (mul(bw, -.70), mul(bw, -.42)), (.012, .0235), .002, 'Switch'))
    pts = [(0., 0., .022), (0., 0., mul(H, .45)), (0., mul(Rch, -.10), mul(H, .78)), (0., mul(Rch, -.50), mul(H, .99)), (0., mul(Rch, -1.), mul(H, .96))]; s = q.N('GeometryNodeSplineParameter').outputs['Length']; neck = q.paint(tube(q, smooth(q, pts, fine(420., 60., 14.)), mul(.0052, add(1., mul(q.m('SINE', mul(s, 2 * math.pi / .0042)), .07, q.gt(q.sub(1.5, q.lvl), 1.)))), fine(18., 10., 6.)), 'Neck')
    collar = q.paint(lathe(q, [(0., .040), (1., .040), (1.08, .038), (1.08, .024), (0., .024)], .0085, sides), 'Paint'); t = sl
    outer = [(0., 0.), (.16, 0.), (.21, -.02), (.23, -.06), (.235, -.24), (.27, -.29), (.62, -.66), (1., -.995), (1.006, -1.), (.99, -1.003), (.972, -1.), (.60, -.665), (.25, -.295), (.20, -.285), (0., -.285)]; X, Y, Z = q.sep(q.here()); shade = lathe(q, outer, sw_, sides); shade = q.move(shade, q.xyz(X, Y, mul(Z, t))); r2 = q.m('SQRT', add(mul(X, X), mul(Y, Y))); n = q.sep(q.normal()); inner = q.on_face(mul(q.lt(n[2], -.02), q.lt(div(Z, t), -.28))); shade = q.paint(q.paint(shade, 'Paint'), 'Inside', inner)
    bulb = q.move(q.paint(lathe(q, [(0., -.26), (.42, -.26), (.44, -.38), (.62, -.48), (.92, -.62), (1., -.72), (.94, -.82), (.72, -.91), (.40, -.96), (0., -.975)], mul(sw_, .42), sides), 'Bulb'), q.xyz(X, Y, mul(Z, t, .93))); top = q.paint(shift(q, lathe(q, [(0., .012), (.6, .012), (1., .008), (1., -.004), (0., -.004)], .010, sides), 0., 0., 0.), 'Paint')
    head = spin(q, join(q, shade, bulb, top), (1., 0., 0.), mul(gi['Head tilt'], -1.), shift=(0., mul(Rch, -1.), mul(H, .96))); geo = join(q, base, switch, collar, neck, head)
    end(q, geo); return g
