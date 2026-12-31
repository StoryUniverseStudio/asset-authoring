"""Builds the Concho node group: a round silver disc with a scalloped edge."""
import bpy, math
from shapes import group, new, Nodes

NAME = 'Concho'


def build():
    g, I, S = group('Concho')
    p = I.new_panel('Size'); S(p, 'Diameter', 'Float', .048, .008, .2, 'DISTANCE'); S(p, 'Dome', 'Float', .30, 0, .8, 'FACTOR', 'How far the middle stands up, compared with the radius'); S(p, 'Scallops', 'Int', 16, 0, 60, tip='Round the edge'); S(p, 'Scallop depth', 'Float', .045, 0, .2, 'FACTOR')
    p = I.new_panel('Engraving'); S(p, 'Petals', 'Int', 12, 0, 40, tip='Engraved round the dome. 0 leaves it plain'); S(p, 'Engraving depth', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Beads', 'Int', 48, 0, 120, tip='The ring of small beads')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different disc for each number'); S(p, 'Dents', 'Float', .4, 0, 1, 'FACTOR'); S(p, 'Tarnish', 'Float', .5, 0, 1, 'FACTOR', 'Dark in the engraving'); S(p, 'Edge wear', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); here = sep(q.here())
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(here[0], 0.), v))
        return q.paint(geo, mat)
    n = q.N('GeometryNodeMeshUVSphere'); q.L(pick(lvl, 288., 64., 16.), n.inputs[0]); q.L(pick(lvl, 110., 26., 8.), n.inputs[1]); n.inputs[2].default_value = 1.
    geo, C = q.keep(n.outputs[0], dict(d=div(m('ARCCOSINE', cl(here[2], -1., 1.)), math.pi), a=m('ARCTAN2', here[1], here[0]))); d, a = C['d'], C['a']; R = mul(gi['Diameter'], .5)
    out = curve(d, (0., .16, .32, .48, .62, .74, .84, .93, .99, 1., .86, .45, 0.)); high = curve(d, (1., .985, .93, .82, .64, .47, .44, .47, .30, .05, 0., 0., 0.)); top = sub(1., ease(d, .72, .76))
    edge = mul(ease(out, .74, .95), gi['Scallop depth'], cos(mul(a, gi['Scallops']))); r = mul(R, out, add(1., edge)); hill = mul(R, gi['Dome'], high)
    petal = q.ab(cos(mul(a, gi['Petals'], .5))); line = add(.30, mul(.38, q.pw(petal, .7))); some = q.gt(gi['Petals'], .5); on = mul(top, some, gi['Engraving depth'], close); cut = add(q.gauss(div(sub(out, line), .022)), mul(q.gauss(div(sub(out, .22), .018)), .8), mul(q.gauss(div(sin(mul(a, gi['Petals'], .5)), .10)), ease(out, .24, .28), sub(1., ease(out, .56, .66)), .7)); cut = mul(on, mn(cut, 1.))
    bead = mul(q.gauss(div(sub(out, .80), .035)), top, q.gt(gi['Beads'], .5), pick(lvl, 1., .4, 0.), add(.15, mul(.85, q.pw(q.ab(cos(mul(a, gi['Beads'], .5))), .8)))); dents = mul(gi['Dents'], top, noise((mul(cos(a), out), mul(sin(a), out), 0.), 2.6, 2., 3.), .018)
    z = add(hill, mul(R, add(mul(cut, -.020), mul(bead, .045), dents))); geo = q.move(geo, xyz(mul(r, cos(a)), mul(r, sin(a)), z)); p = sep(q.here())
    geo = dress(geo, 'Metal', p[0], add(p[1], mul(q.gt(d, .75), .5)), cavity=mul(gi['Tarnish'], cl(add(cut, mul(q.gauss(div(sub(out, .72), .03)), top), mul(q.gauss(div(sub(out, .88), .025)), top, .8)))), wear=mul(gi['Edge wear'], cl(add(mul(bead, .8), ease(out, .93, 1.)))), grime=mul(gi['Tarnish'], cl(add(.2, mul(noise((p[0], p[1], 0.), 60., 4., 7.), .4)))), tone=q.rnd(31))
    q.finish(geo, q.gt(R, 0.), 1.2); menu.default_value = 'Hero'; return g


def silver():
    m = bpy.data.materials.new('Silver'); t = m.node_tree; N, L = t.nodes, t.links.new; b = N['Principled BSDF']; x = [0]
    def n(k, **v):
        q = N.new('ShaderNode' + k); x[0] += 1; q.location = (-1700 + (x[0] % 7) * 230, 400 - (x[0] // 7) * 300); [setattr(q, a, w) for a, w in v.items()]; return q
    def noise(scale, detail): q = n('TexNoise'); L(uv.outputs[0], q.inputs['Vector']); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; return q.outputs[0]
    def rng(v, a, c, d, e): q = n('MapRange'); L(v, q.inputs[0]); [setattr(q.inputs[i + 1], 'default_value', w) for i, w in enumerate((a, c, d, e))]; return q.outputs[0]
    def mix(f, a, c): q = n('Mix', data_type='RGBA'); L(f, q.inputs[0]); [L(v, q.inputs[i]) if not isinstance(v, tuple) else setattr(q.inputs[i], 'default_value', (*v, 1)) for i, v in ((6, a), (7, c))]; return q.outputs[2]
    def mul(a, c): q = n('Math', operation='MULTIPLY'); [L(v, q.inputs[i]) if not isinstance(v, float) else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, c))]; return q.outputs[0]
    att = lambda a: n('Attribute', attribute_name=a).outputs[2]; uv = n('UVMap', uv_map='UVMap'); c = n('RGB', label='Silver colour', name='Silver colour'); c.outputs[0].default_value = (.83, .81, .77, 1)
    film = mul(att('grime'), rng(noise(130, 6), .35, .7, .1, 1.)); c = mix(mul(film, .6), c.outputs[0], (.42, .36, .27)); c = mix(mul(att('cavity'), .92), c, (.030, .026, .023)); r = rng(noise(420, 5), .3, .7, .17, .34); r = mix(att('cavity'), r, (.62, .62, .62)); r = mix(mul(att('wear'), .7), r, (.14, .14, .14))
    L(c, b.inputs['Base Color']); L(r, b.inputs['Roughness']); b.inputs['Metallic'].default_value = 1.; s = n('Mapping'); L(uv.outputs[0], s.inputs[0]); s.inputs['Scale'].default_value = (40, 1500, 1); s.inputs['Rotation'].default_value = (0, 0, .6); f = n('TexNoise'); L(s.outputs[0], f.inputs['Vector']); f.inputs['Detail'].default_value = 4; h = n('Bump'); h.inputs['Distance'].default_value = .00003; h.inputs['Strength'].default_value = .6; L(f.outputs[0], h.inputs['Height']); L(h.outputs[0], b.inputs['Normal']); m.diffuse_color = (.83, .81, .77, 1); return m


def slots(): return {'Metal': silver()}
