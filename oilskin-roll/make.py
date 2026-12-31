"""Builds the Oilskin roll node group: a long waxed coat, folded and rolled up."""
import bpy, math
from shapes import group, new, Nodes

NAME = 'Oilskin roll'


P1, L1, START, FAR, P2, DROP = 1.0472, .155, .175, .34, 1.36, .1248   # the same horse's back as the Western saddle model
BEND = (P2 - P1) / FAR


def build():
    g, I, S = group('Oilskin roll')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .78, .2, 1.6, 'DISTANCE'); S(p, 'Radius', 'Float', .058, .02, .15, 'DISTANCE'); S(p, 'Cloth thickness', 'Float', .0018, .0008, .006, 'DISTANCE'); S(p, 'Looseness', 'Float', .0062, .001, .03, 'DISTANCE', 'Air between the layers'); S(p, 'Flatness', 'Float', .45, 0, 1, 'FACTOR', '0 is round')
    p = I.new_panel('Ties'); S(p, 'Tie place', 'Float', .135, 0, .8, 'DISTANCE', 'From the middle to each tie'); S(p, 'Tie squeeze', 'Float', .24, 0, .6, 'FACTOR', 'How far the ties pull it in. The ties are not included')
    p = I.new_panel('Place'); S(p, 'Over a horse', 'Bool', True, tip="Hangs over the horse's back. Off leaves it straight, on the ground"); S(p, 'Off centre', 'Float', -.03, -.3, .3, 'DISTANCE', 'How far it has slipped to one side. Below 0 is the right'); S(p, 'Lift', 'Float', 0., 0, .1, 'DISTANCE', "Height above the horse's back"); S(p, 'Swept back', 'Float', .045, 0, .2, 'DISTANCE', 'How far the ends hang behind the middle')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different roll for each number'); S(p, 'Folds', 'Float', .6, 0, 1, 'FACTOR', 'How badly it was rolled'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Oilskin', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); here = sep(q.here())
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(here[0], 0.), v))
        return q.paint(geo, mat)
    LN, R, T, mess = gi['Length'], gi['Radius'], gi['Cloth thickness'], gi['Folds']; cell = pick(lvl, .0026, .011, .040); pi = math.pi; r0 = .010; step = add(T, gi['Looseness']); total = div(mul(pi, sub(mul(R, R), r0 * r0)), step)   # how much cloth is rolled up
    c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(add(1., mx(m('ROUND', div(total, cell)), 30.)), c.inputs[1]); q.L(add(1., mx(m('ROUND', div(LN, cell)), 16.)), c.inputs[2]); q.L(pick(lvl, 4., 2., 2.), c.inputs[3]); geo, C = q.keep(c.outputs[0], dict(s=mul(add(here[0], .5), total), v=here[1], t=here[2])); s, v, t = C['s'], C['v'], C['t']; f = div(s, total)
    rad = m('SQRT', add(r0 * r0, div(mul(step, s), pi))); th = div(mul(sub(rad, r0), 2. * pi), step); end = div(mul(sub(R, r0), 2. * pi), step); ang = sub(th, add(end, -.55)); out = div(rad, R); ca, sa = cos(ang), sin(ang)   # the loose edge ends up near the top
    a = add(mul(v, LN), mul(mess, add(noise((mul(f, 5.), m('SIGN', v), 0.), 1.4, 3., 3.), mul(sin(add(mul(th, .37), m('SIGN', v))), .5)), .036, ease(q.ab(v), .2, .5)))   # the ends don't line up
    near = add(*[q.gauss(div(sub(a, mul(gi['Tie place'], k)), .024)) for k in (-1., 1.)]); wide = add(*[q.gauss(div(sub(a, mul(gi['Tie place'], k)), .075)) for k in (-1., 1.)])
    big = noise((mul(ca, .055), mul(a, .5), mul(sa, .055)), 11., 1., 11.); drift = add(ang, mul(a, 1.6), mul(noise((a, 0., 0.), 4., 1., 5.), .9)); valley = lambda n, w: q.gauss(div(n, w))   # creases lie where the noise passes through nothing, so they are long lines that wander, split and meet
    cd, sd_ = cos(drift), sin(drift); long_ = valley(noise((mul(cd, .055), mul(a, .16), mul(sd_, .055)), 15., 1., 13.), .17); small = valley(noise((mul(cd, .055), mul(a, .42), mul(sd_, .055)), 21., 1., 17.), .10); fan = valley(sin(add(mul(ang, 5.), mul(noise((ca, sa, 0.), 1.7, 1., 19.), 2.6))), .55); part = lambda n: ease(noise((mul(ca, .04), a, mul(sa, .04)), 9., 1., n), -.35, .35)
    slack = sub(1., mul(near, .9)); fold = mul(mess, add(mul(big, .20, slack), mul(long_, -.20, slack), mul(small, part(23.), -.085, slack), mul(fan, wide, sub(1., mul(near, .4)), -.17)))
    belly = mul(.12, ease(q.ab(a), .16, .30), sub(1., mul(ease(q.ab(v), .44, .5), .7))); size = mul(sub(1., mul(gi['Tie squeeze'], near)), add(1., fold, belly)); own = mul(mess, gi['Looseness'], .35, noise((s, a, 0.), 8., 1., 29.), ease(out, .3, .8)); loose = mul(ease(s, sub(total, .07), total), sub(1., near), add(.005, mul(mess, .009, add(1., noise((a, 0., 0.), 8., 2., 31.)))))
    rr = add(mul(rad, size), own, loose, mul(t, T)); wide_, flat_ = add(1., mul(gi['Flatness'], .72)), sub(1., mul(gi['Flatness'], .52)); X, H = mul(rr, ca, wide_), mul(rr, sa, flat_); under = mul(R, flat_, -.80); below = mx(sub(under, H), 0.); room = mul(R, .16); H = q.sw(q.gt(below, 0.), H, sub(under, mul(room, sub(1., m('EXPONENT', mul(div(below, room), -1.)))))); H = add(H, mul(under, -1.), room); tight = mul(near, R, -.10); H = add(mx(add(H, mul(tight, ease(H, 0., .05))), .0004), gi['Lift'])
    ab, sd = q.ab(add(a, gi['Off centre'])), m('SIGN', add(a, gi['Off centre'], 1e-9)); X = sub(X, mul(gi['Swept back'], ease(ab, .1, .36))); r = L1 / P1; f1 = div(mn(ab, L1), r); st = cl(sub(ab, L1), 0., START - L1); s2 = cl(sub(ab, START), 0., FAR); g_ = add(P1, mul(BEND, s2)); s3 = mx(sub(ab, START + FAR), 0.); fc = q.sw(q.lt(ab, L1), g_, f1); y = add(mul(r, sin(f1)), mul(st, math.cos(P1)), div(sub(sin(g_), math.sin(P1)), BEND), mul(s3, math.cos(P2))); z = add(mul(-r, sub(1., cos(f1))), mul(st, -math.sin(P1)), div(sub(cos(g_), math.cos(P1)), BEND), mul(s3, -math.sin(P2)))
    def either(w, a, b): n = q.N('ShaderNodeMix', data_type='VECTOR'); q.L(w, n.inputs[0]); q.L(a, n.inputs[4]); q.L(b, n.inputs[5]); return n.outputs[1]
    geo = q.move(geo, either(gi['Over a horse'], xyz(X, a, H), xyz(X, mul(sd, add(y, mul(H, sin(fc)))), add(z, mul(H, cos(fc)), DROP)))); ridge = cl(mul(ease(big, -.1, .6), sub(1., long_), .8)); hem = sub(1., ease(mn(sub(total, s), mul(sub(.5, q.ab(v)), LN)), .001, .006))
    geo = dress(geo, 'Oilskin', s, a, wear=mul(mess, ridge, ease(out, .7, .95)), cavity=mul(cl(add(mul(long_, .7), mul(fan, wide, .6), mul(small, .4), mul(near, .4))), .8), edge=mul(hem, .6), grime=mul(gi['Dirt'], cl(add(.25, mul(noise((a, mul(ca, .06), mul(sa, .06)), 9., 5., 37.), .5)))), tone=q.rnd(41)); q.finish(q.flip(geo) if FLIP else geo, q.gt(T, 0.), 1.2); menu.default_value = 'Hero'; return g


FLIP = True


def oilskin():
    m = bpy.data.materials.new('Oilskin'); t = m.node_tree; N, L = t.nodes, t.links.new; b = N['Principled BSDF']; x = [0]
    def n(k, **v):
        q = N.new('ShaderNode' + k); x[0] += 1; q.location = (-1700 + (x[0] % 7) * 230, 400 - (x[0] // 7) * 300); [setattr(q, a, w) for a, w in v.items()]; return q
    def noise(scale, detail): q = n('TexNoise'); L(uv.outputs[0], q.inputs['Vector']); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; return q.outputs[0]
    def rng(v, a, c, d, e): q = n('MapRange'); L(v, q.inputs[0]); [setattr(q.inputs[i + 1], 'default_value', w) for i, w in enumerate((a, c, d, e))]; return q.outputs[0]
    def mix(f, a, c, how='MIX'): q = n('Mix', data_type='RGBA', blend_type=how); L(f, q.inputs[0]) if not isinstance(f, float) else setattr(q.inputs[0], 'default_value', f); [L(v, q.inputs[i]) if not isinstance(v, tuple) else setattr(q.inputs[i], 'default_value', (*v, 1)) for i, v in ((6, a), (7, c))]; return q.outputs[2]
    def math(op, a, c): q = n('Math', operation=op); [L(v, q.inputs[i]) if not isinstance(v, float) else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, c))]; return q.outputs[0]
    mul = lambda a, c: math('MULTIPLY', a, c); att = lambda a: n('Attribute', attribute_name=a).outputs[2]; uv = n('UVMap', uv_map='UVMap'); d = n('RGB', label='Oilskin colour', name='Oilskin colour'); d.outputs[0].default_value = (.058, .037, .022, 1); d = d.outputs[0]
    c = mix(rng(noise(4, 6), .35, .68, 0, .55), d, mix(1., d, (.55, .52, .50), 'MULTIPLY')); c = mix(rng(noise(24, 7), .52, .72, 0, .45), c, mix(1., d, (1.7, 1.6, 1.45), 'MULTIPLY')); c = mix(mul(att('wear'), .75), c, mix(1., d, (2.1, 2.0, 1.85), 'MULTIPLY')); c = mix(mul(att('cavity'), .7), c, mix(1., d, (.28, .27, .26), 'MULTIPLY'))   # dry and pale on the creases, dark where the wax gathers
    dust = mul(att('grime'), rng(noise(9, 8), .38, .7, .1, 1.)); c = mix(mul(dust, .38), c, (.19, .14, .09)); r = rng(noise(13, 6), .3, .7, .34, .58); r = mix(mul(att('wear'), .7), r, (.72, .72, .72)); r = mix(mul(dust, .7), r, (.85, .85, .85)); L(c, b.inputs['Base Color']); L(r, b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .42
    w = []
    for turn in (0., 1.570796): q = n('Mapping'); L(uv.outputs[0], q.inputs[0]); q.inputs['Rotation'].default_value = (0, 0, turn); v = n('TexWave', bands_direction='X'); L(q.outputs[0], v.inputs['Vector']); v.inputs['Scale'].default_value = 520; v.inputs['Distortion'].default_value = .6; w.append(v.outputs['Fac'])
    weave = n('Bump'); weave.inputs['Distance'].default_value = .00012; weave.inputs['Strength'].default_value = .5; L(math('MULTIPLY', *w), weave.inputs['Height']); soft = n('Bump'); soft.inputs['Distance'].default_value = .0009; soft.inputs['Strength'].default_value = .55; L(noise(38, 6), soft.inputs['Height']); L(weave.outputs[0], soft.inputs['Normal']); L(soft.outputs[0], b.inputs['Normal']); m.diffuse_color = (.058, .037, .022, 1); return m


def slots(): return {'Oilskin': oilskin()}
