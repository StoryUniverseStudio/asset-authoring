"""Builds the Tube holder node group: a plastic socket that grips the two pins at the end of a fluorescent tube."""
import math
from shapes import along, boole, boxer, common, end, group, join, lathe, new, ready, rubbed, swap

NAME = 'Tube holder'
MATERIALS = {'Body': ((.76, .755, .73), 0, .4), 'Turning part': ((.76, .755, .73), 0, .4), 'Contacts': ((.70, .55, .28), 1, .35)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'
    S(None, 'Height', 'Float', .0207, .012, .08, d, 'From the surface it stands on to the middle of the tube'); S(None, 'Width', 'Float', .0220, .010, .05, d); S(None, 'Thickness', 'Float', .0110, .008, .03, d); S(None, 'Pin spacing', 'Float', .0127, .003, .03, d, 'The same as on the tube'); S(None, 'Pin width', 'Float', .0024, .001, .005, d, 'The same as on the tube'); S(None, 'Turned', 'Float', 0., -1.5708, 1.5708, 'ANGLE', '0 holds the tube. 90 degrees lines the slot up, so that the tube can come out')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); real = q.gt(1.5, q.lvl); neg = lambda v: mul(v, -1.); sides = fine(72., 32., 12.)
    H, w, T = gi['Height'], mul(gi['Width'], .5), gi['Thickness']; gap = mul(gi['Pin spacing'], .5); slot = add(mul(gi['Pin width'], .5), .0004); rr = q.mn(add(gap, slot, .0014), sub(w, .0014)); front = .0008
    def cube(x, y, z, mat):   # a plain box, for cutting with and for tiny pieces
        c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (1., 1., 1.); at = [add(mul(add(v, .5), sub(e[1], e[0])), e[0]) for v, e in zip(q.sep(q.here()), (x, y, z))]; m = q.move(c.outputs[0], q.xyz(*at)); X, Y, Z = q.sep(q.here()); return q.paint(q.store(m, 'UVMap', q.xyz(add(X, Y), add(Z, X), 0.), 'FLOAT2', 'CORNER'), mat)
    disc = lambda r, rows: along(q, lathe(q, [(0., rows[0][1])] + [(sub(1., div(i, r)), x) for i, x in rows] + [(0., rows[-1][1])], r, sides), 'x')
    body = disc(w, [(.0010, T), (.0003, sub(T, .0003)), (0., sub(T, .0010)), (0., front + .0010), (.0003, front + .0003), (.0010, front)]); X, Y, Z = q.sep(q.here())   # round at the top, and square below
    c, s = q.mx(q.ab(Y), 1e-7), q.mx(neg(Z), 1e-7); r = q.m('SQRT', add(mul(Y, Y), mul(Z, Z))); k = mul(q.mn(div(w, c), div(H, s)), r, div(r, w)); long = q.mx(r, 1e-7); down = q.lt(Z, 0.); body = q.move(body, q.xyz(X, sw(down, Y, mul(div(Y, long), k)), add(H, sw(down, Z, mul(div(Z, long), k))))); X, Y, Z = q.sep(q.here()); body = q.paint(q.store(body, 'UVMap', q.xyz(add(X, Y), add(Z, X), 0.), 'FLOAT2', 'CORNER'), 'Body')
    foot = box((add(front, .0008), add(T, .0024)), (sub(neg(w), .0012), add(w, .0012)), (0., .0022), .0006, 'Body'); well = q.paint(q.move(disc(add(rr, .0003), [(0., .0082), (0., -.002)]), q.vm('ADD', q.here(), q.xyz(0., 0., H))), 'Body'); cut = boole(q, body, [well, cube((-.002, .0081), (neg(slot), slot), (H, add(H, w, .004)), 'Body')])
    turner = q.paint(disc(rr, [(0., .0080), (0., .0005), (.0005, 0.)]), 'Turning part'); turner = boole(q, turner, [cube((-.002, .0076), (neg(w), w), (neg(slot), slot), 'Turning part')])
    metal = [cube((.0012, .0075), (sub(mul(s, gap), .0011), add(mul(s, gap), .0011)), (add(mul(k, slot), -.00022), add(mul(k, slot), .00022)), 'Contacts') for s in (-1., 1.) for k in (-1., 1.)]
    piece = join(q, turner, *metal); X, Y, Z = q.sep(q.here()); a = gi['Turned']; c, s = q.m('COSINE', a), q.m('SINE', a); piece = q.move(piece, q.xyz(X, sub(mul(Y, c), mul(Z, s)), add(mul(Y, s), mul(Z, c), H)))
    end(q, rubbed(q, join(q, foot, swap(q, real, body, join(q, cut, piece))), gi['Edge wear'])); return g
