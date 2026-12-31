"""Builds the Microwave body node group: the inside, front and back of a microwave oven, its folded metal case, or its door."""
import math
from shapes import boole, boxer, common, end, group, join, lathe, new, ready, rubbed, shift, swap

NAME = 'Microwave body'
MATERIALS = {'Case': ((.75, .75, .73), 0, .4), 'Front': ((.75, .75, .73), 0, .4), 'Inside': ((.72, .72, .70), 0, .35), 'Trim': ((.02, .02, .02), 0, .6), 'Back': ((.55, .56, .57), 1, .4), 'Fittings': ((.75, .75, .73), 0, .45), 'Wave cover': ((.45, .40, .33), 0, .6), 'Lamp': ((.9, .85, .7), 0, .4), 'Glass': ((.3, .32, .32), 0, .05), 'Mesh': ((.02, .02, .02), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; part = S(None, 'Part', 'Menu', tip='Three separate pieces, which fit together')
    S(None, 'Width', 'Float', .44, .38, .70, d); S(None, 'Depth', 'Float', .33, .28, .60, d, 'With the door'); S(None, 'Height', 'Float', .258, .22, .45, d, 'With the feet'); S(None, 'Panel width', 'Float', .105, .08, .2, d, 'The space for the buttons, at the right'); S(None, 'Door thickness', 'Float', .030, .02, .06, d)
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); real = q.gt(1.5, q.lvl); pick = q.choose('Part', ('Cabinet', 'Case', 'Door')); part.default_value = 'Cabinet'; neg = lambda v: mul(v, -1.); sides = fine(48., 24., 10.)
    W, D, H, T = gi['Width'], gi['Depth'], gi['Height'], gi['Door thickness']; hw, hd = mul(W, .5), mul(D, .5); yf = sub(T, hd); dw = sub(W, gi['Panel width']); cut = lambda a, *b: boole(q, a, b); hooks = [mul(H, .30), mul(H, .74)]
    # the cabinet. The cooking space is cut out of a solid block, which the metal case goes round
    x0, x1, y1, z0, z1 = add(neg(hw), .018), sub(add(neg(hw), dw), .022), sub(hd, .022), .030, sub(H, .024); space = box((x0, x1), (sub(yf, .03), y1), (z0, z1), .010, 'Inside'); keep = add(neg(hw), sub(dw, .011))
    slots = [box((sub(keep, .0035), add(keep, .0035)), (sub(yf, .01), add(yf, .02)), (sub(z, .011), add(z, .008)), .0008, 'Trim') for z in hooks]
    front = cut(box((neg(hw), hw), (yf, add(yf, .006)), (.012, sub(H, .0012)), .0012, 'Front'), space, *slots); block = cut(box((add(neg(hw), .0016), sub(hw, .0016)), (add(yf, .005), sub(hd, .0012)), (.0125, sub(H, .0032)), .0008, 'Trim'), space, *slots)
    back = box((add(neg(hw), .0016), sub(hw, .0016)), (sub(hd, .0014), hd), (.0125, sub(H, .0020)), .0003, 'Back'); holes = [box((sub(add(hw, -.112 + .0075 * i), .0019), add(hw, -.112 + .0075 * i, .0019)), (sub(hd, .01), add(hd, .01)), (mul(H, a), mul(H, b)), .0015, 'Trim') for i in range(12) for a, b in ((.55, .70), (.74, .89))]; back = swap(q, real, back, cut(back, *holes))
    feet = [shift(q, q.paint(lathe(q, [(0., .013), (.9, .013), (1., .0115), (.92, .0008), (.85, 0.), (0., 0.)], .010, sides), 'Trim'), mul(hw, a * .84), sub(mul(hd, b * .80), mul(T, (b - 1) * .4)), 0.) for a in (-1, 1) for b in (-1, 1)]
    tx, ty = mul(add(x0, x1), .5), mul(add(yf, y1), .5); hub = shift(q, q.paint(lathe(q, [(0., .0138), (.75, .0138), (.82, .0130), (.85, .004), (1., .003), (1., -.001), (0., -.001)], .013, sides), 'Fittings'), tx, ty, z0)
    cover = box((sub(x1, .0010), add(x1, .0010)), (sub(ty, .055), add(ty, .045)), (add(z0, .060), add(z0, .120)), .0004, 'Wave cover'); lamp = box((sub(x1, .0016), add(x1, .0010)), (sub(y1, .070), sub(y1, .030)), (sub(z1, .055), sub(z1, .022)), .0008, 'Lamp'); cabinet = join(q, front, block, back, *feet, hub, cover, lamp)
    # the case is one sheet, folded down both sides. It has slots on the right, where the electrics are
    n = fine(10., 5., 1.); m = add(mul(n, 2.), 4.); c = q.N('GeometryNodeMeshCube'); q.L(m, c.inputs['Vertices X']); r = .0030; X, Y, Z = q.sep(q.here()); j = sub(mul(q.ab(X), sub(m, 1.)), .5); turn = mul(q.mn(q.m('ROUND', j), n), div(math.pi / 2, n)); thin = sub(r, mul(q.lt(Z, 0.), .0008)); side = q.m('SIGN', X)
    sheet = q.move(c.outputs[0], q.xyz(mul(side, add(sub(hw, r), mul(thin, q.m('SINE', turn)))), sw(q.gt(Y, 0.), add(yf, .0062), hd), sw(q.gt(j, add(n, .5)), add(sub(H, r), mul(thin, q.m('COSINE', turn))), .0125))); X, Y, Z = q.sep(q.here()); sheet = q.paint(q.store(sheet, 'UVMap', q.xyz(add(X, mul(q.m('SIGN', X), sub(H, Z))), Y, 0.), 'FLOAT2', 'CORNER'), 'Case')
    slits = [box((sub(hw, .01), add(hw, .01)), (sub(add(hd, -.125 + .0075 * i), .0019), add(hd, -.125 + .0075 * i, .0019)), (mul(H, a), mul(H, b)), .0015, 'Case') for i in range(12) for a, b in ((.55, .70), (.74, .89))]; case = swap(q, real, sheet, boole(q, sheet, slits))
    # the door, hung from its own origin, which is the hinge: the back left corner
    lo, hi = .014, sub(H, .0003); a, b, c, e = .040, sub(dw, .040), add(lo, .040), sub(hi, .042); hole = box((a, b), (sub(neg(T), .01), .01), (c, e), .005, 'Trim'); deep = lambda v: add(neg(T), v)
    face = cut(box((.0004, sub(dw, .0008)), (neg(T), -.0016), (lo, hi), .0045, 'Front'), hole); inner = cut(box((.010, sub(dw, .006)), (-.0024, -.0006), (add(lo, .010), sub(hi, .010)), .0006, 'Inside'), hole); more = lambda y0, y1_: box((sub(a, .003), add(b, .003)), (y0, y1_), (sub(c, .003), add(e, .003)), .0003, 'Glass')
    n = q.N('GeometryNodeMeshGrid'); n.inputs['Vertices X'].default_value = n.inputs['Vertices Y'].default_value = 2; q.put(add(sub(b, a), .004), n.inputs['Size X']); q.put(add(sub(e, c), .004), n.inputs['Size Y']); X, Y, Z = q.sep(q.here()); mesh = q.move(n.outputs[0], q.xyz(add(X, mul(add(a, b), .5)), -.0095, add(Y, mul(add(c, e), .5)))); mesh = q.paint(q.store(mesh, 'UVMap', q.xyz(X, Z, 0.), 'FLOAT2', 'CORNER'), 'Mesh')
    hx = sub(dw, .011); catch = [box((sub(hx, .0016), add(hx, .0016)), (-.004, .0125), (sub(z, .003), add(z, .003)), .0006, 'Fittings') for z in hooks] + [box((sub(hx, .0016), add(hx, .0016)), (.0075, .0125), (sub(z, .0075), add(z, .003)), .0006, 'Fittings') for z in hooks]
    door = join(q, face, inner, more(deep(.0010), deep(.0032)), mesh, more(-.0050, -.0032), *catch); end(q, rubbed(q, swap(q, q.gt(pick, 1.5), swap(q, pick, cabinet, case), door), gi['Edge wear'])); return g
