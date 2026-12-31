"""Builds the Lever handle node group: a round-plated door lever, with a keyhole or a thumb turn."""
import math
from shapes import boxer, common, end, group, join, lathe, new, ready, rubbed, shift, smooth, spin, swap, tube

NAME = 'Lever handle'
MATERIALS = {'Metal': ((0.6, 0.6, 0.6), 1, 0.3), 'Keyhole': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Lever handle'); d = 'DISTANCE'
    S(None, 'Length', 'Float', .115, .06, .25, d); S(None, 'Thickness', 'Float', .018, .008, .04, d); S(None, 'Stand off', 'Float', .052, .03, .12, d, 'From the door to the lever'); S(None, 'Plate width', 'Float', .078, .03, .15, d); S(None, 'Pushed down', 'Float', 0., 0., .9, 'ANGLE'); S(None, 'Right', 'Bool', False, tip='Points the other way'); S(None, 'Thumb turn', 'Bool', False, tip='A thumb turn for inside, in place of a keyhole')
    menu = common(I, S, ('Metal', 'Keyhole'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    L_, t, so, pr = gi['Length'], gi['Thickness'], gi['Stand off'], mul(gi['Plate width'], .5); sides = fine(80., 32., 12.); way = sub(1., mul(gi['Right'], 2.))
    def out(geo): X, Y, Z = q.sep(q.here()); return q.move(geo, q.xyz(X, mul(Z, -1.), Y))   # from standing on Z to standing out from the door
    plate = lathe(q, [(0., .0095), (.55, .0095), (.62, .0090), (.90, .0070), (.98, .0052), (1., .003), (1., 0.), (0., 0.)], pr, sides); neck = lathe(q, [(0., .030), (.86, .030), (.98, .026), (1., .022), (1., .008), (0., .008)], .0115, sides); fixed = q.paint(out(join(q, plate)), 'Metal')
    hr = mul(t, .5); pts = [(0., -.012, 0.), (0., mul(so, -.55), 0.), (mul(way, .006), mul(so, -.88), 0.), (mul(way, .028), mul(so, -1.), 0.), (mul(way, L_, .6), mul(so, -1.01), 0.), (mul(way, L_), mul(so, -.96), 0.)]; s = q.N('GeometryNodeSplineParameter').outputs['Factor']; fat = mul(hr, sub(1.04, mul(s, .22)), q.pw(q.cl(mul(sub(1.0004, s), 28.)), .5)); lever = tube(q, smooth(q, pts, fine(120., 40., 14.)), fat, fine(28., 14., 8.)); X, Y, Z = q.sep(q.here()); lever = q.move(lever, q.xyz(X, Y, mul(Z, 1.12)))
    core = join(q, box((-.0014, .0014), (-.0012, .002), (-.0045, .0045), .0003, 'Keyhole')); face = add(mul(so, -1.), mul(hr, -1.)); barrel = q.paint(shift(q, out(lathe(q, [(0., .0015), (.9, .0015), (1., .0005), (1., -.004), (0., -.004)], .0068, sides)), 0., face, 0.), 'Metal'); turn_ = box((-.0024, .0024), (-.010, 0.), (-.0075, .0075), .0012, 'Metal'); lock = join(q, barrel, shift(q, swap(q, gi['Thumb turn'], core, turn_), 0., sub(face, .0014), 0.))
    moving = join(q, q.paint(out(neck), 'Metal'), q.paint(lever, 'Metal'), lock); moving = spin(q, moving, (0., 1., 0.), mul(gi['Pushed down'], way)); geo = rubbed(q, join(q, fixed, moving), gi['Edge wear'])
    end(q, geo); return g
