"""Builds the Power strip node group: a row of American wall sockets on the floor, with a switch."""
import math
from shapes import along, boxer, common, end, group, join, lathe, new, place, ready, rubbed, shift, spin

NAME = 'Power strip'
MATERIALS = {'Case': ((0.75, 0.74, 0.71), 0, 0.5), 'Inside': ((0.75, 0.74, 0.71), 0, 0.5), 'Slots': ((0.02, 0.02, 0.02), 0, 0.6), 'Switch': ((0.6, 0.03, 0.02), 0, 0.35)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Power strip'); d = 'DISTANCE'
    S(None, 'Sockets', 'Int', 6, 2, 10); S(None, 'Width', 'Float', .052, .045, .08, d); S(None, 'Height', 'Float', .034, .026, .05, d); S(None, 'Spacing', 'Float', .042, .036, .07, d, 'Between the sockets'); S(None, 'On', 'Bool', True)
    menu = common(I, S, ('Case', 'Inside', 'Slots', 'Switch'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    n = q.m('ROUND', gi['Sockets']); W, H, gap = gi['Width'], gi['Height'], gi['Spacing']; L_ = add(mul(n, gap), .055); hl, hw = mul(L_, .5), mul(W, .5); sides = fine(48., 24., 10.); case = join(q, box((mul(hl, -1.), hl), (mul(hw, -1.), hw), (.0015, mul(H, .5)), .0030, 'Case'), box((mul(hl, -1.), hl), (mul(hw, -1.), hw), (add(mul(H, .5), .0003), H), .0045, 'Case'), box((sub(.001, hl), sub(hl, .001)), (sub(.001, hw), sub(hw, .001)), (mul(H, .4), mul(H, .6)), .0010, 'Case')); feet = [box((sub(mul(hl, s), .006), add(mul(hl, s), .006)), (sub(.004, hw), sub(hw, .004)), (0., .003), .0006, 'Slots') for s in (-.85, .85)]
    face = q.paint(lathe(q, [(0., .0012), (.94, .0012), (1., .0005), (1., -.001), (0., -.001)], .0165, sides), 'Inside'); X, Y, Z = q.sep(q.here()); face = q.move(face, q.xyz(X, q.cl(Y, -.0143, .0143), Z)); hole = q.paint(shift(q, lathe(q, [(0., .0013), (1., .0013), (1., .0004), (0., .0004)], .0024, sides), 0., -.0087, 0.), 'Slots'); one = join(q, face, hole, box((-.0072, -.0056), (-.0011, .0073), (.0004, .0013), .0001, 'Slots'), box((.0056, .0070), (-.0005, .0067), (.0004, .0013), .0001, 'Slots'))
    ln = q.N('GeometryNodeMeshLine'); q.L(n, ln.inputs['Count']); q.L(q.xyz(gap, 0., 0.), ln.inputs['Offset']); q.L(q.xyz(add(mul(hl, -1.), .012, mul(gap, .5)), 0., H), ln.inputs['Start Location']); row = place(q, ln.outputs[0], one)
    sx = sub(hl, .024); rim = box((sub(sx, .0085), add(sx, .0085)), (-.0130, .0130), (sub(H, .003), add(H, .0008)), .0006, 'Slots'); rock = spin(q, box((-.0068, .0068), (-.0112, .0112), (-.003, .0030), .0010, 'Switch'), (1., 0., 0.), sw(gi['On'], -.12, .12), shift=(0., 0., 0.)); rock = shift(q, rock, sx, 0., add(H, .0005)); relief = q.paint(along(q, lathe(q, [(0., .020), (1.25, .020), (1.4, .0185), (2.1, .001), (2.1, -.003), (0., -.003)], .0034, sides), 'x', hl, 0., mul(H, .45)), 'Case')
    geo = rubbed(q, join(q, case, *feet, row, rim, rock, relief), gi['Edge wear'])
    end(q, geo); return g
