"""Makes the Cotton fabric materials. The materials use no pictures. The weave and the patterns are worked out from sizes in metres. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Cotton fabric'
#        name: colour, second colour, third colour, plaid, stripes, knit, wrinkles, stains
LOOKS = {'White cotton': ((.780, .775, .760), (.6, .6, .6), (.3, .3, .3)),
         'Cream cotton': ((.700, .620, .480), (.5, .4, .3), (.3, .2, .1)),
         'Light blue cotton': ((.250, .390, .610), (.6, .6, .6), (.1, .1, .3)),
         'Navy cotton': ((.010, .016, .052), (.2, .2, .3), (.3, .3, .3)),
         'Burgundy cotton': ((.120, .012, .024), (.3, .2, .1), (.3, .3, .3)),
         'Green cotton': ((.080, .160, .090), (.3, .3, .2), (.1, .1, .1)),
         'Grey jersey': ((.300, .300, .305), (.5, .5, .5), (.1, .1, .1), 0., 0., 1.),
         'Navy jersey': ((.020, .030, .075), (.2, .2, .3), (.3, .3, .3), 0., 0., 1.),
         'Navy plaid cotton': ((.010, .017, .055), (.560, .550, .510), (.160, .012, .018), 1.),
         'Green plaid cotton': ((.020, .070, .040), (.480, .430, .280), (.012, .020, .040), 1.),
         'Blue striped cotton': ((.680, .680, .670), (.030, .075, .230), (.300, .400, .560), 0., 1.),
         # for clothes, which have real folds and so need no drawn wrinkles
         'Grey clothing jersey': ((.300, .300, .305), (.5, .5, .5), (.1, .1, .1), 0., 0., 1., 0.),
         'White clothing jersey': ((.780, .775, .760), (.6, .6, .6), (.3, .3, .3), 0., 0., 1., 0.),
         'Black clothing jersey': ((.014, .014, .015), (.2, .2, .2), (.3, .3, .3), 0., 0., 1., 0.),
         'Navy clothing cotton': ((.010, .016, .052), (.2, .2, .3), (.3, .3, .3), 0., 0., 0., 0.),
         'Khaki clothing cotton': ((.300, .225, .130), (.3, .2, .1), (.3, .3, .3), 0., 0., 0., 0.)}


ATTRIBUTES = ('wear', 'cavity', 'grime', 'damp')
SETTINGS = (('Colour', 'Color', (.78, .775, .76, 1)), ('Second colour', 'Color', (.6, .6, .6, 1)), ('Third colour', 'Color', (.3, .3, .3, 1)), ('Plaid', 'Float', 0.), ('Stripes', 'Float', 0.), ('Knit', 'Float', 0.), ('Wrinkles', 'Float', .5), ('Stains', 'Float', .05), ('Fading', 'Float', .2), ('Pilling', 'Float', .15), ('Pattern size', 'Float', .5))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float': s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; pick = lambda k: q.m('FRACT', q.mul(ob, k)); part = lambda a, b: q.mul(q.add(a, -.5), b)
    x = q.N('ShaderNodeSeparateXYZ'); q.put(uv, x.inputs[0]); u, v = x.outputs[0], x.outputs[1]
    def vec(*a): n = q.N('ShaderNodeCombineXYZ'); [q.put(w, n.inputs[i]) for i, w in enumerate(a)]; return n.outputs[0]
    p = vec(q.add(u, q.mul(ob, 37.)), q.add(v, q.mul(ob, 13.)), q.mul(ob, 11.))
    sm = lambda w, a, b: q.ramp(w, a, b); band = lambda t, mid, half: q.mul(sm(t, q.add(mid, -half - .004), q.add(mid, -half + .004)), sm(t, q.add(mid, half + .004), q.add(mid, half - .004)))
    wide, mid, fine = q.noise(p, 3.2, 3.), q.noise(p, 40., 4., .6), q.noise(p, 1700., 2.); size = q.add(.06, q.mul(gi['Pattern size'], .24)); uu, vv = q.m('FRACT', q.m('DIVIDE', u, size)), q.m('FRACT', q.m('DIVIDE', v, size))
    # the weave: fine crossed threads, or little rows of loops for a knit. Far away it fades out by itself
    K = 1 / .00042; hump = lambda w: q.m('ABSOLUTE', q.m('SINE', q.mul(w, 3.14159))); a, b = q.mul(u, K), q.mul(v, K); over = q.m('GREATER_THAN', q.m('FLOORED_MODULO', q.add(q.m('FLOOR', a), q.m('FLOOR', b)), 2.), .5); weave = q.add(q.mul(over, hump(a)), q.mul(q.add(1., q.mul(over, -1.)), hump(b)))
    k = 1 / .0011; ku, kv = q.mul(u, k), q.mul(v, k * 1.3); loop = q.mul(hump(ku), hump(q.add(kv, q.mul(hump(ku), .55)))); knit = gi['Knit']; high = q.add(q.mul(weave, q.add(1., q.mul(knit, -1.)), .000045), q.mul(loop, knit, .00008)); slub = q.add(q.noise(vec(q.mul(u, 1500.), q.mul(v, 26.), 1.), 1., 2.), q.noise(vec(q.mul(u, 26.), q.mul(v, 1500.), 5.), 1., 2.), -1.)
    # plaid: bands dyed into both sets of threads, so they mix where they cross. The twill shows as fine slanting lines
    def bands(t): return q.add(band(t, .25, .115), 0.), q.add(band(t, .72, .012), band(t, .80, .012), band(t, .25, .012))
    (w1, w2), (f1, f2) = bands(uu), bands(vv); twill = q.m('GREATER_THAN', q.m('FRACT', q.mul(q.add(u, v), 1 / .0021)), .5); pick2 = lambda x, y: q.add(q.mul(twill, x), q.mul(q.add(1., q.mul(twill, -1.)), y)); second, third = pick2(w1, f1), pick2(w2, f2); plaid = q.mix(third, q.mix(second, gi['Colour'], gi['Second colour']), gi['Third colour'])
    stripe = q.mix(q.add(band(uu, .62, .03), band(uu, .88, .03)), q.mix(band(uu, .25, .14), gi['Colour'], gi['Second colour']), gi['Third colour']); col = q.mix(gi['Plaid'], q.mix(gi['Stripes'], gi['Colour'], stripe), plaid)
    col = q.mix(q.cl(q.mul(q.add(part(slub, .5), part(fine, .25), q.mul(knit, part(mid, .4))), .22)), col, (.9, .9, .9)); col = q.mix(q.cl(q.mul(part(fine, 1.), knit, .8)), col, (.02, .02, .02))
    fade = q.N('ShaderNodeHueSaturation'); fade.inputs['Hue'].default_value = .5; q.put(q.add(1., q.mul(gi['Fading'], q.ramp(wide, .35, .7), -.35)), fade.inputs['Saturation']); q.put(q.add(1., q.mul(gi['Fading'], q.ramp(wide, .35, .7), .25), q.mul(at['wear'], .15)), fade.inputs['Value']); q.put(col, fade.inputs['Color']); col = fade.outputs[0]
    pool = q.mul(q.ramp(q.noise(p, 7., 5., .55), .60, .64), q.ramp(q.noise(p, 2.1, 1.), .48, .60), gi['Stains']); col = q.mix(q.mul(pool, .35), col, (.34, .25, .13)); dirt = q.cl(q.add(q.mul(at['cavity'], .35), q.mul(at['grime'], q.add(.3, q.mul(mid, .8))))); col = q.mix(q.mul(dirt, .6), col, (.10, .085, .065)); col = q.mix(q.mul(at['damp'], .5), col, (0., 0., 0.)); pill = q.mul(q.ramp(q.cells(p, 260.).outputs['Distance'], .16, .05), q.ramp(q.add(q.noise(p, 14., 2.), q.mul(at['wear'], .25)), .54, .68), gi['Pilling'])
    # small creases that the shape is too coarse to show
    warp = vec(q.add(u, part(q.noise(p, 9., 2.), .05)), q.add(v, part(q.noise(p, 11., 2.), .05)), q.mul(ob, 7.)); ridge = lambda s, o: q.m('POWER', q.cl(q.add(1., q.mul(q.m('ABSOLUTE', part(q.noise(warp, s, 1.), 1.)), -7.))), 2.); crease = q.mul(q.add(ridge((17., 31., 1.), 0.), q.mul(ridge((44., 26., 1.), 3.), .6)), q.ramp(q.noise(p, 5., 2.), .40, .62), gi['Wrinkles'])
    high = q.add(high, q.mul(crease, .0011), q.mul(mid, gi['Wrinkles'], .0010), q.mul(slub, .00004), q.mul(pill, .00025)); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = .9; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i_, w in enumerate((col, q.cl(q.add(.88, q.mul(at['damp'], -.3))), n.outputs[0])): q.put(w, out.inputs[i_])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        bs.inputs['Sheen Weight'].default_value = .06; bs.inputs['Sheen Roughness'].default_value = .45; bs.inputs['Specular IOR Level'].default_value = .25
        m.asset_mark(); m.use_fake_user = True
