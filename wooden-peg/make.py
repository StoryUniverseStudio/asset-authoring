"""Builds the Wooden peg node group: a whittled peg with a notch."""
from shapes import group, new, PlainNodes

NAME = 'Wooden peg'
MATERIALS = {'Wood': ((.42, .29, .17), 0, .8), 'End grain': ((.36, .25, .15), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Wooden peg')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .30, .03, 3, 'DISTANCE'); S(p, 'Thickness', 'Float', .028, .005, .4, 'DISTANCE'); S(p, 'Above ground', 'Float', .10, 0, 3, 'DISTANCE', 'How much is above the origin'); S(p, 'Point', 'Float', .4, 0, 1, 'FACTOR', 'How much of the length is sharpened')
    p = I.new_panel('Shape'); S(p, 'Notch', 'Float', .42, 0, .7, 'FACTOR', 'How deep the notch is. It faces +X'); S(p, 'Notch height', 'Float', .035, .005, 1, 'DISTANCE', 'Down from the top'); S(p, 'Knife marks', 'Float', .7, 0, 1, 'FACTOR', '0 is a smooth, round stick'); S(p, 'Bend', 'Float', .3, 0, 1, 'FACTOR'); S(p, 'Hammered', 'Float', .4, 0, 1, 'FACTOR', 'How battered the top is'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different peg for each number')
    p = I.new_panel('Materials'); S(p, 'Wood', 'Material'); S(p, 'End grain', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); H, R = gi['Length'], mul(gi['Thickness'], .5); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); hero = q.lt(lvl, .5)
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (2., 2., 1.); [q.L(pick(lvl, 41., 7., 3.), cu.inputs[i]) for i in (1, 2)]; q.L(pick(lvl, mn(m('ROUND', mul(H, 900.)), 700.), 40., 9.), cu.inputs[3])
    ln = mx(m('SQRT', add(mul(pos[0], pos[0]), mul(pos[1], pos[1]))), 1e-6); k = div(mx(q.ab(pos[0]), q.ab(pos[1])), ln); geo, C = q.keep(cu.outputs[0], dict(u=mul(pos[0], k), v=mul(pos[1], k), h=add(pos[2], .5), top=q.gt(pos[2], .4999), out=q.gt(mx(q.ab(pos[0]), q.ab(pos[1])), .999)))
    u, v, h = C['u'], C['v'], C['h']; down = sub(1., h); z = mul(down, H); r = m('SQRT', add(mul(u, u), mul(v, v))); an = m('ARCTAN2', v, u); ca, sa = div(u, mx(r, 1e-5)), div(v, mx(r, 1e-5))
    # flat cuts, each a slice taken off the round
    mark = gi['Knife marks']; body = add(1., mul(noise((ca, sa, div(z, gi['Thickness'])), (.9, .9, .35), 2., 3.), .07)); tip = q.ease(h, 0., mx(gi['Point'], .001)); taper = add(.07, mul(.93, q.pw(tip, .72))); rad = mul(body, taper)
    for i in range(9):
        a = add(mul(6.2832 / 9 * i, 1.), mul(q.rnd(30 + i, -.35, .35), 1.)); lean = noise((div(z, mul(gi['Thickness'], 2.6)), float(i * 3.7), 0.), 1., 1., 9. + i); flat = mul(taper, add(q.rnd(50 + i, .86, .97), mul(lean, .06))); c = m('COSINE', sub(an, a)); lim = div(flat, mx(c, .05)); rad = q.sw(mul(mark, q.gt(c, .3)), rad, mn(rad, lim))
    batter = mul(gi['Hammered'], sub(1., ease(z, 0., mul(gi['Thickness'], .55)))); rad = mul(rad, add(1., mul(batter, add(.14, mul(noise((ca, sa, 0.), 3.4, 3., 25.), .13))))); x, y = mul(rad, r, ca), mul(rad, r, sa)
    # the notch: a square shoulder above, a slope below
    d = sub(z, gi['Notch height']); T = gi['Thickness']; deep = mul(gi['Notch'], 2., mul(ease(d, mul(T, -.05), mul(T, .07)), sub(1., cl(div(d, mul(T, 1.05)))))); x = mn(x, sub(add(1., mul(q.lt(deep, .001), 9.)), deep))
    fuzz = mul(hero, add(mul(noise((mul(x, 1.), y, div(z, T)), (9., 9., 1.6), 4., 33.), .010), mul(C['top'], noise((x, y, 0.), 4.2, 4., 37.), .02))); x, y = mul(x, add(1., fuzz)), mul(y, add(1., fuzz)); lift = mul(C['top'], add(mul(noise((x, y, 0.), 1.6, 3., 39.), .10), mul(gi['Hammered'], q.pw(r, 3.), -.16)), R); bow = mul(gi['Bend'], T, .55, m('SINE', mul(h, 3.14159)))
    geo = q.move(geo, q.xyz(add(mul(x, R), mul(bow, .5)), add(mul(y, R), bow), add(sub(gi['Above ground'], z), lift))); here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); end = q.gt(q.on_face(C['top']), .99) if False else q.on_face(C['top'])
    isend = q.gt(end, .999); geo, E = q.keep(geo, dict(e=isend), 'FACE'); sel = E['e']; uvx = q.sw(sel, here[2], add(here[0], .225)); uvy = q.sw(sel, mul(q.ab(an), R), add(here[1], .225)); geo = q.store(geo, 'UVMap', q.xyz(uvx, uvy, 0.), 'FLOAT2', 'CORNER')
    low = ease(mul(here[2], -1.), -.03, .0); vals = dict(grime=cl(add(mul(low, .55), mul(ease(noise((here[0], here[1], here[2]), 40., 4., 43.), .1, .7), .35))), wear=mul(batter, .25), cavity=mul(ease(deep, .25, .6), .35))
    for name, w in vals.items(): geo = q.store(geo, name, w)
    geo = q.paint(q.paint(geo, 'Wood'), 'End grain', sel); q.finish(geo, q.gt(H, 0.), .75); menu.default_value = 'Hero'; return g
