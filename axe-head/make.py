"""Builds the Axe head node group: a forged head with an eye for the handle and a ground steel edge."""
from shapes import group, new, PlainNodes

NAME = 'Axe head'
MATERIALS = {'Metal': ((.10, .10, .105), 1, .55), 'Edge metal': ((.55, .56, .58), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Axe head')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .195, .05, .5, 'DISTANCE', 'From the back to the cutting edge'); S(p, 'Edge width', 'Float', .118, .02, .5, 'DISTANCE', 'Along the cutting edge'); S(p, 'Body height', 'Float', .075, .015, .3, 'DISTANCE', 'At the eye and the back'); S(p, 'Beard', 'Float', .15, -1, 1, 'FACTOR', '0 widens the blade evenly, 1 only towards the hand'); S(p, 'Edge curve', 'Float', .016, 0, .2, 'DISTANCE', 'How far the middle of the edge stands forward of its corners'); S(p, 'Flare', 'Float', 1.7, .6, 5, tip='Low widens from the eye onwards, high only near the edge'); S(p, 'Cheeks', 'Float', 1.15, .4, 5, tip='Low stays thick, for splitting. High thins quickly behind the eye'); S(p, 'Flat side', 'Float', 0., -1, 1, 'FACTOR', '0 is the same on both sides. 1 is flat on the left with the bevel on the right, for a right-handed broad axe, and -1 is the other way round')
    p = I.new_panel('Back'); S(p, 'Poll length', 'Float', .030, .002, .15, 'DISTANCE', 'Behind the eye'); S(p, 'Poll thickness', 'Float', .030, .005, .1, 'DISTANCE'); S(p, 'Corner radius', 'Float', .0028, .0003, .02, 'DISTANCE')
    p = I.new_panel('Eye'); S(p, 'Eye length', 'Float', .046, .008, .2, 'DISTANCE', 'Front to back'); S(p, 'Eye width', 'Float', .019, .005, .1, 'DISTANCE', 'Side to side'); S(p, 'Eye point', 'Float', .3, 0, .8, 'FACTOR', 'How much the front of the hole narrows'); S(p, 'Eye flare', 'Float', .05, 0, .3, 'FACTOR', 'Wider at the top, so a wedge can hold the handle'); S(p, 'Wall', 'Float', .0065, .0015, .03, 'DISTANCE', 'Metal on each side of the eye')
    p = I.new_panel('Edge'); S(p, 'Bevel', 'Float', .021, .002, .1, 'DISTANCE', 'How far back the bright, sharpened part goes'); S(p, 'Bevel thickness', 'Float', .0075, .001, .03, 'DISTANCE', 'Where the sharpened part starts'); S(p, 'Nicks', 'Float', .15, 0, 1, 'FACTOR', 'Small chips in the edge. Hero only')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different head for each number')
    for n, d, tip in (('Unevenness', .5, 'Slightly wavy, from being forged by hand'), ('Hammer marks', .5, 'Shallow, overlapping dents'), ('Edge wear', .5, 'Rubbed, softened corners'), ('Pitting', .3, 'Small rust pits. Hero only')): S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material', tip='The forged body'); S(p, 'Edge metal', 'Material', tip='The sharpened part')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    p = I.new_panel('Corners'); S(p, 'Corner bevel', 'Float', 0., 0, 1, 'FACTOR', '0 rounds the corners, 1 cuts them flat, as if filed'); S(p, 'Back rounding', 'Float', 0., 0, .03, 'DISTANCE', 'Domes the back, by pulling in its corners this far'); S(p, 'Blade corners', 'Float', 0., 0, .05, 'DISTANCE', 'Rounds the two ends of the cutting edge'); S(p, 'Crown', 'Float', 0., 0, 1, 'FACTOR', 'Makes the flat faces bulge slightly')
    I.move_to_parent(next(i for i in I.items_tree if i.name == 'Corner radius'), p, 0)   # made earlier, so older files keep their settings
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, sw, pick, ease, gauss, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.sw, q.pick, q.ease, q.gauss, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = pick(lvl, 1., 0., 0.); mid = pick(lvl, 1., 1., 0.); Ln = gi['Length']; el, ew, r = gi['Eye length'], gi['Eye width'], gi['Corner radius']
    back = mul(add(mul(el, .5), gi['Poll length']), -1.); front = add(back, Ln); eye0 = mul(el, .5)   # the middle of the eye is at 0
    # ---- body: a cube with a grid on each side, bent into shape
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (1., 1., 1.); nx = pick(lvl, add(m('ROUND', div(Ln, .00085)), 1.), 34., 12.); q.L(nx, cu.inputs[1]); q.L(pick(lvl, 40., 9., 3.), cu.inputs[2]); q.L(pick(lvl, add(m('ROUND', div(gi['Edge width'], .00085)), 1.), 21., 5.), cu.inputs[3])
    px, py, pz = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); v = mul(pz, 2.); w = mul(py, 2.); u = add(px, .5)
    vv = mul(v, v); tip = sub(front, mul(gi['Edge curve'], vv)); nick = mul(cl(sub(noise((mul(pz, gi['Edge width']), 0., 0.), 260., 2., 41.), .62)), gi['Nicks'], hero, .0065); tip = sub(tip, nick)
    rows = sub(nx, 1.); line = mul(gi['Bevel'], add(1., mul(noise((0., mul(pz, gi['Edge width']), 0.), 26., 2., 19.), .16, mid))); start = sub(tip, line)
    split = div(sub(rows, mx(m('ROUND', mul(rows, div(gi['Bevel'], Ln))), 2.)), rows)   # a row of points sits exactly where the steel starts
    x = sw(q.gt(u, split), add(back, mul(div(u, split), sub(start, back))), add(start, mul(div(sub(u, split), sub(1., split)), line))); s = cl(div(sub(x, eye0), sub(tip, eye0)))   # 0 in front of the eye, 1 at the edge
    wide = q.pw(s, gi['Flare']); more = sub(gi['Edge width'], gi['Body height']); bd = gi['Beard']; top = add(mul(gi['Body height'], .5), mul(more, wide, .5, sub(1., bd))); low = add(mul(gi['Body height'], .5), mul(more, wide, .5, add(1., bd)))
    z = add(mul(add(top, low), .5, v), mul(sub(top, low), .5)); half = mul(add(top, low), .5)
    # thickness: the poll, the walls round the eye, a wedge, then the sharpened bevel
    te = add(mul(ew, .5), gi['Wall']); tb = mul(gi['Bevel thickness'], .5); far = sub(tip, x); sb = cl(div(far, line)); sB = div(line, sub(tip, eye0))
    poll = mul(gi['Poll thickness'], .5); tk = sw(ease(x, back, mul(el, -.35)), poll, te); run = cl(div(s, sub(1., sB))); wedge = add(tb, mul(sub(te, tb), q.pw(sub(1., run), gi['Cheeks']))); tk = sw(q.gt(x, eye0), tk, wedge); edge = .00012
    ground = add(edge, mul(sub(tb, edge), sub(mul(sb, 1.35), mul(sb, sb, .35)))); tk = sw(q.lt(far, line), tk, ground); tk = mul(tk, sub(1., mul(vv, .07, cl(mul(far, 60.)))))
    # round off every corner except the cutting edge
    rr = mn(r, mul(tk, .8)); Y = mul(w, tk); Zc = mul(v, half); iy = cl(Y, sub(rr, tk), sub(tk, rr)); iz = cl(Zc, sub(rr, half), sub(half, rr)); ix = mx(x, add(back, rr)); dx, dy, dz = sub(x, ix), sub(Y, iy), sub(Zc, iz)
    pn_ = sub(2., mul(gi['Corner bevel'], .75)); long = mx(mul(rr, q.pw(add(*(q.pw(div(ab(d), mx(rr, 1e-9)), pn_) for d in (dx, dy, dz))), div(1., pn_))), 1e-9); near = q.gt(mx(mx(ab(dx), ab(dy)), ab(dz)), 1e-8); X = add(ix, mul(div(dx, long), rr, near)); Y = add(iy, mul(div(dy, long), rr, near)); Z = add(iz, mul(div(dz, long), rr, near))
    # bend the rounded shape as a whole, so no seam opens along the corners
    yn, zn, crown = div(Y, mx(tk, 1e-6)), div(Z, half), gi['Crown']; bc = mn(gi['Blade corners'], mul(gi['Edge width'], .35)); dome = mn(gi['Back rounding'], mul(gi['Poll length'], .5)); solid = cl(mul(far, 40.))
    end = cl(div(sub(ab(zn), sub(1., div(bc, half))), mx(div(bc, half), 1e-6))); pull = mul(bc, end, end, sub(1., q.ease(far, 0., add(mul(bc, 3.), line)))); z2 = mul(zn, zn)
    X = add(X, mul(dome, add(mul(z2, z2), mul(yn, yn, .3)), sub(1., q.ease(X, back, mul(el, -.4)))), mul(pull, -1.)); Y = mul(Y, sub(1., mul(crown, z2, .2, solid))); Z = add(mul(Z, sub(1., mul(crown, yn, yn, .06, solid))), mul(sub(top, low), .5))
    Y = add(Y, mul(gi['Flat side'], sub(te, tk)))   # slides each slice sideways until one face is level
    corner = cl(sub(div(add(ab(dx), ab(dy), ab(dz)), rr), 1.05), 0., .45); corner = mul(corner, 2.2)
    geo, C = q.keep(cu.outputs[0], dict(x=X, y=Y, z=Z, corner=corner, far=far, px=px, py=py, pz=pz, tk=tk, nk=nick, u=u, line=line, split=split)); X, Y, Z, far = C['x'], C['y'], C['z'], C['far']; at = (X, Y, Z); un = gi['Unevenness']
    line = C['line']; body = q.ease(far, mul(line, .97), mul(line, 1.6))   # the bevel is ground smooth, so dents stop there
    up = q.gt(ab(C['pz']), .4999); sy = m('SIGN', C['py'])
    h = q.cells(at, .0135); dents = mul(sub(mul(h, h), .33), .0036, gi['Hammer marks'], add(.65, mul(noise(at, 18., 1., 7.), .5)), mid, body)
    lump = mul(add(mul(noise(at, 22., 2., 3.), .0011), mul(noise(at, 150., 2., 5.), .00010)), un, mid, body)
    pn = q.N('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 1.; pn.inputs['Detail'].default_value = 2.; q.L(q.xyz(*(add(mul(c, 520.), 7. * k) for k, c in enumerate(at))), pn.inputs['Vector']); pit = mul(cl(mul(sub(pn.outputs[0], sub(.67, mul(cl(add(.3, noise(at, 24., 2., 31.))), .12))), 9.)), gi['Pitting'], hero, body)
    # softened lip round the eye
    def oval(X, Y, wide=1.):   # below 1 inside the eye
        a = div(X, mul(el, .5, wide)); n = sub(1., mul(gi['Eye point'], cl(mul(add(a, 1.), .5)))); b = div(Y, mul(ew, .5, wide, n)); return m('SQRT', add(mul(a, a), mul(b, b)))
    lip = mul(gauss(div(mx(sub(oval(X, Y, 1.03), 1.), 0.), .09)), up, .0011, mid); worn = mul(C['corner'], gi['Edge wear'], mx(add(.65, mul(noise(at, 45., 2., 9.), .7)), 0.)); push = add(dents, lump, mul(pit, -.00025), mul(worn, -.0003, mid, body, sub(1., gi['Corner bevel'])))   # a flat bevel would get a groove down its middle
    # push along the rounded surface, so corners stay smooth
    geo = q.move(geo, q.xyz(X, Y, Z)); nx, ny, nz = q.sep(q.N('GeometryNodeInputNormal').outputs[0]); geo, F = q.keep(geo, dict(x=nx, y=ny, z=nz)); push = mul(push, sub(1., mul(ab(gi['Flat side']), cl(mul(F['y'], m('SIGN', gi['Flat side']))), .8))); push = sub(push, lip)   # the flat face is ground, so its dents are shallow
    geo = q.move(geo, q.xyz(add(X, mul(push, F['x'])), add(Y, mul(push, F['y'])), add(Z, mul(push, F['z']))))
    fs, fu = q.gt(ab(q.on_face(C['py'])), .4999), q.gt(ab(q.on_face(C['pz'])), .4999); shift = q.rnd(21, 0., 3.); U = add(sw(add(fs, fu), Y, X), shift); V = add(sw(fu, Z, add(Y, .3)), shift, mul(sy, fs, .2))
    wear = cl(mul(mx(worn, mul(lip, 350.)), body, mid)); cav = cl(pit)
    for n, val, ty, dom in (('UVMap', q.xyz(U, V, 0.), 'FLOAT2', 'CORNER'), ('wear', wear, 'FLOAT', 'POINT'), ('cavity', cav, 'FLOAT', 'POINT')): geo = q.store(geo, n, val, ty, dom)
    n = q.N('GeometryNodeMergeByDistance'); q.L(geo, n.inputs[0]); n.inputs['Distance'].default_value = 2e-6; geo = n.outputs[0]
    geo = q.paint(q.paint(geo, 'Metal'), 'Edge metal', q.gt(q.on_face(C['u']), q.on_face(C['split'])))
    # ---- the eye: an oval peg, cut out of the body
    cy = q.N('GeometryNodeMeshCylinder', fill_type='NGON'); q.L(pick(lvl, 128., 32., 12.), cy.inputs['Vertices']); q.L(pick(lvl, 90., 6., 1.), cy.inputs['Side Segments']); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 1.
    ax, ay, az = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); tall = add(gi['Body height'], .02); peg, D = q.keep(cy.outputs[0], dict(x=ax, y=ay, z=az)); fl = add(1., mul(gi['Eye flare'], mul(D['z'], 2.)))
    X = mul(D['x'], el, .5, fl); Y = mul(D['y'], ew, .5, fl, sub(1., mul(gi['Eye point'], mul(add(D['x'], 1.), .5)))); Z = mul(D['z'], tall); rough = add(1., mul(noise((X, Y, Z), 160., 2., 51.), .012, mid)); peg = q.move(peg, q.xyz(mul(X, rough), mul(Y, rough), Z))
    ang = mul(m('ARCTAN2', D['y'], D['x']), mul(add(el, ew), .25)); peg = q.store(peg, 'UVMap', q.xyz(add(Z, 1.), add(ang, 1.), 0.), 'FLOAT2', 'CORNER'); zero = q.N('ShaderNodeValue'); zero.outputs[0].default_value = 0.; half_ = q.N('ShaderNodeValue'); half_.outputs[0].default_value = .35
    peg = q.store(q.store(peg, 'wear', zero.outputs[0]), 'cavity', half_.outputs[0]); peg = q.paint(peg, 'Metal')
    b = q.N('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='MANIFOLD'); q.L(geo, b.inputs[0]); q.L(peg, b.inputs[1]); q.finish(b.outputs[0], q.gt(mid, .5), .75); menu.default_value = 'Hero'; return g
