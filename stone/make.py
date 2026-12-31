"""Builds the Stone node group: a solid cut by random planes, then roughened."""
import math
from shapes import group, new, PlainNodes

NAME = 'Stone'
MATERIALS = {'Stone': ((.33, .32, .30), 0, .85)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Stone')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .22, .01, 5, 'DISTANCE'); S(p, 'Width', 'Float', .17, .01, 5, 'DISTANCE'); S(p, 'Height', 'Float', .13, .005, 5, 'DISTANCE')
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different stone for each number'); S(p, 'Roundness', 'Float', .45, 0, 1, 'FACTOR', '0 is freshly broken, 1 is worn smooth by a river'); S(p, 'Flat faces', 'Float', .15, 0, 1, 'FACTOR', 'Flattens the top and the underside')
    p = I.new_panel('Surface')
    for n, d, tip in (('Lumps', .5, 'Broad, uneven swellings'), ('Roughness', .5, 'Small, gritty bumps'), ('Chips', .4, 'Pieces knocked off the edges'), ('Cracks', .25, 'Hero and Standard only')): S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    S(p, 'Soot', 'Float', 0., 0, 1, 'FACTOR', 'Smoke black on the +X side, which should face the fire')
    p = I.new_panel('Materials'); S(p, 'Stone', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, pick = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.pick
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = pick(lvl, 1., 0., 0.); mid = pick(lvl, 1., 1., 0.); dims = [gi['Length'], gi['Width'], gi['Height']]; size = div(add(*dims), 3.)
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (1., 1., 1.); n = pick(lvl, cl(m('ROUND', mul(size, 1050.)), 70., 260.), 20., 6.); [q.L(n, cu.inputs[i]) for i in (1, 2, 3)]
    d = [m('TANGENT', mul(c, math.pi / 2)) for c in q.sep(q.N('GeometryNodeInputPosition').outputs[0])]; ln = m('SQRT', add(*(mul(c, c) for c in d))); d = [div(c, ln) for c in d]   # spread evenly over a ball
    # each plane cuts a flat face. Adding powers instead of taking the nearest plane rounds the edges between them
    power = mul(2.6, q.m('POWER', 20., sub(1., gi['Roundness']))); K = 13; terms = []
    for i in range(K):
        z = 1 - 2 * (i + .5) / K; r = math.sqrt(1 - z * z); a = i * 2.399963; f = (r * math.cos(a), r * math.sin(a), z)
        v = [add(f[k], q.rnd(100 + i * 4 + k, -.38, .38)) for k in range(3)]; l = m('SQRT', add(*(mul(c, c) for c in v))); terms.append(q.pw(div(add(*(mul(c, e) for c, e in zip(v, d))), mul(l, q.rnd(103 + i * 4, .74, 1.02))), power))
    near = q.sw(gi['Flat faces'], 1.25, .42); terms += [q.pw(div(d[2], near), power), q.pw(div(mul(d[2], -1.), near), power)]
    total = add(*terms); top = terms[0]
    for t in terms[1:]: top = mx(top, t)
    rad = m('POWER', total, div(-1., power)); edge = cl(mul(sub(1., div(top, total)), 2.))   # 1 on an edge, 0 in the middle of a face
    geo, C = q.keep(cu.outputs[0], dict(edge=edge)); geo = q.move(geo, q.xyz(*(mul(c, rad) for c in d)))
    st = q.N('GeometryNodeAttributeStatistic', data_type='FLOAT_VECTOR', domain='POINT'); q.L(geo, st.inputs[0]); q.L(q.N('GeometryNodeInputPosition').outputs[0], next(s for s in st.inputs if s.name == 'Attribute' and s.enabled)); lo, hi = (q.sep(next(o for o in st.outputs if o.name == k and o.enabled)) for k in ('Min', 'Max'))
    P = [mul(sub(div(sub(c, a), sub(b, a)), .5), e) for c, a, b, e in zip(q.sep(q.N('GeometryNodeInputPosition').outputs[0]), lo, hi, dims)]; geo = q.move(geo, q.xyz(*P))   # exactly the size asked for
    nr = q.sep(q.N('GeometryNodeInputNormal').outputs[0]); at = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); geo, F = q.keep(geo, dict(nx=nr[0], ny=nr[1], nz=nr[2], x=at[0], y=at[1], z=at[2])); at = (F['x'], F['y'], F['z']); rel = tuple(div(c, size) for c in at)
    sharp = sub(1.15, gi['Roundness']); lump = mul(q.noise(rel, 2.3, 3., 3.), size, .045, gi['Lumps'])
    h = q.cells(rel, .22, .05); chip = mul(cl(sub(.62, h)), C['edge'], size, -.075, gi['Chips'], mx(q.noise(rel, 2.7, 1., 21.), 0.), sharp, mid)
    layer = mul(q.noise((mul(rel[0], .5), mul(rel[1], .5), mul(rel[2], 3.)), 3., 4., 13.), size, .012, sharp, mid)
    grit = mul(add(mul(q.noise(at, 90., 4., 5.), .0016), mul(q.noise(at, 420., 3., 9.), .0005)), gi['Roughness'], mid)
    warp = [add(c, mul(q.noise(rel, 3.2, 3., 31. + i * 7), .10)) for i, c in enumerate(rel)]; vo = q.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = 1.15; q.L(q.xyz(*(add(c, q.rnd(61 + i, 0., 50.)) for i, c in enumerate(warp))), vo.inputs['Vector'])
    where = cl(mul(add(q.noise(rel, 1.7, 1., 41.), sub(mul(gi['Cracks'], 1.6), .8)), 3.)); crack = mul(cl(sub(1., div(vo.outputs[0], pick(lvl, .012, .03, .03)))), where, mid, q.gt(gi['Cracks'], .001))
    push = add(lump, chip, layer, grit, mul(crack, size, -.014)); geo = q.move(geo, q.xyz(*(add(c, mul(push, F[k])) for c, k in zip(at, ('nx', 'ny', 'nz')))))
    # box-mapped UVs, one unit to the metre. The stone material doesn't need them
    ax = [ab(q.on_face(F[k])) for k in ('nx', 'ny', 'nz')]; isx = mul(q.gt(ax[0], ax[1]), q.gt(ax[0], ax[2])); isz = mul(q.gt(ax[2], ax[0]), q.gt(ax[2], ax[1])); shift = q.rnd(71, 0., 3.); U = add(q.sw(isx, at[0], at[1]), shift); V = add(q.sw(isz, at[2], at[1]), shift, 1.); V = add(V, 0.)
    wear = cl(mul(C['edge'], add(.8, mul(q.noise(rel, 9., 2., 51.), .5)), mid)); cav = cl(add(crack, mul(cl(mul(chip, div(-60., size))), .25)))
    soot = cl(mul(gi['Soot'], add(.35, div(at[0], gi['Length']), mul(F['nx'], .55), mul(F['nz'], .15), mul(q.noise(rel, 3., 3., 57.), .45)), 1.9))
    for n, val, ty, dom in (('UVMap', q.xyz(U, V, 0.), 'FLOAT2', 'CORNER'), ('wear', wear, 'FLOAT', 'POINT'), ('cavity', cav, 'FLOAT', 'POINT'), ('soot', soot, 'FLOAT', 'POINT')): geo = q.store(geo, n, val, ty, dom)
    q.finish(q.paint(geo, 'Stone'), q.gt(mid, -1.), 1.1); menu.default_value = 'Hero'; return g
