"""Makes the Calfskin materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Calfskin'
#        name: leather, second shade, rubbed colour, sprinkling, shine, cracks, suede
LOOKS = {'Calf': ((.150, .062, .022), (.088, .034, .013), (.36, .19, .085), .0, .62, .15, 0.),
         'Sprinkled calf': ((.180, .078, .028), (.115, .047, .017), (.38, .21, .10), 1., .62, .2, 0.),
         'Dark calf': ((.052, .021, .010), (.028, .012, .007), (.25, .115, .050), .0, .66, .25, 0.),
         'Old calf': ((.165, .072, .028), (.070, .030, .014), (.42, .25, .13), .35, .35, 1., 0.),
         'Reverse calf': ((.270, .165, .088), (.195, .115, .060), (.17, .105, .058), .0, .0, 0., 1.)}


ATTRIBUTES = ('wear', 'cavity', 'grime', 'edge', 'damp', 'tone')


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in (('Leather colour', 'Color', (.15, .06, .02, 1)), ('Second shade', 'Color', (.09, .035, .013, 1)), ('Rubbed colour', 'Color', (.36, .19, .085, 1)), ('Sprinkling', 'Float', 0.), ('Shine', 'Float', .6), ('Cracks', 'Float', .2), ('Suede', 'Float', 0.)):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float': s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
    I.new_socket('Colour', in_out='OUTPUT', socket_type='NodeSocketColor'); I.new_socket('Roughness', in_out='OUTPUT', socket_type='NodeSocketFloat'); I.new_socket('Normal', in_out='OUTPUT', socket_type='NodeSocketVector')
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (7.3, 4.1, 0.); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]   # every object gets its own piece of skin
    wide, mid, fine = q.noise(p, 14., 3.), q.noise(p, 75., 4.), q.noise(p, 900., 3.)
    smooth = q.add(1., q.mul(gi['Suede'], -1.))
    # the skin: tiny pores in loose clusters, and faint creases
    pore = q.cells(p, 2300.); pores = q.mul(q.ramp(pore.outputs['Distance'], .34, .10), q.ramp(q.noise(p, 40., 2.), .40, .62), smooth); vein = q.mul(q.ramp(q.cells(p, (210., 150., 1.), 'DISTANCE_TO_EDGE').outputs[0], .055, .0), q.ramp(q.noise(p, 22., 2.), .52, .70), .35, smooth)
    # sprinkled with acid, which leaves dark specks of many sizes
    specks = 0.
    for size, most in ((330., .30), (620., .36), (1100., .36)): c = q.cells(p, size); r = q.N('ShaderNodeSeparateColor'); q.put(c.outputs['Color'], r.inputs[0]); specks = q.add(specks, q.mul(q.ramp(c.outputs['Distance'], q.mul(r.outputs[0], r.outputs[1], most * 1.5), q.mul(r.outputs[0], r.outputs[1], most * .7)), q.ramp(r.outputs[2], .35, .45)))
    specks = q.mul(q.cl(specks), gi['Sprinkling'])
    # rubbed places lose the smooth top of the skin
    rough_edge = q.add(at['wear'], q.mul(q.add(mid, -.5), 1.0), q.mul(q.add(fine, -.5), .55)); bare = q.mul(q.ramp(rough_edge, .36, .72), smooth); scuffs = q.mul(q.ramp(q.noise(p, (900., 55., 1.), 2.), .69, .77), q.ramp(q.noise(p, 18., 2.), .52, .66), .5, smooth)
    scuffs = q.m('MAXIMUM', scuffs, q.mul(q.ramp(q.noise(p, (45., 1100., 1.), 2.), .71, .79), q.ramp(q.noise(p, 11., 2.), .55, .68), .45, smooth)); bare = q.m('MAXIMUM', bare, scuffs)
    net = q.mul(q.ramp(q.cells(p, (430., 300., 1.), 'DISTANCE_TO_EDGE').outputs[0], .10, .01), gi['Cracks'], q.cl(q.add(q.ramp(wide, .46, .66, 0., .55), q.mul(at['wear'], .8), q.mul(at['cavity'], .5))), smooth)
    col = q.mix(q.cl(q.add(q.ramp(q.noise(p, 11., 5., .65), .30, .75), q.mul(q.add(mid, -.5), .5), q.mul(q.add(at['tone'], -.5), .5))), gi['Leather colour'], gi['Second shade']); col = q.mix(q.mul(specks, .86), col, (.012, .007, .005)); nap = q.mul(q.add(fine, -.5), gi['Suede']); col = q.mix(q.cl(q.mul(nap, 1.5)), col, (.40, .27, .16)); col = q.mix(q.cl(bare), col, gi['Rubbed colour']); col = q.mix(q.mul(net, .55), col, (.045, .022, .012))
    col = q.mix(q.cl(q.mul(at['cavity'], .72)), col, (.020, .010, .006)); col = q.mix(q.cl(q.mul(q.add(at['grime'], q.mul(at['edge'], .6)), q.add(.45, q.mul(wide, .75)), .8)), col, (.030, .017, .010)); col = q.mix(q.mul(at['damp'], .6), col, (.018, .009, .005))
    dull = q.add(.70, q.mul(gi['Shine'], -.30), q.mul(q.add(mid, -.5), .22), q.mul(bare, .30), q.mul(net, .25), q.mul(at['cavity'], .15), q.mul(at['grime'], -.05), q.mul(gi['Suede'], .32), q.mul(at['damp'], -.2))
    high = q.add(q.mul(pores, -.000035), q.mul(vein, -.00004), q.mul(bare, -.00005), q.mul(bare, fine, .00006), q.mul(net, -.00010), q.mul(q.noise(p, 260., 3.), .00005, smooth), q.mul(fine, gi['Suede'], .00020), q.mul(mid, .00022)); b = q.N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; q.put(high, b.inputs['Height'])
    q.put(col, out.inputs[0]); q.put(q.cl(dull), out.inputs[1]); q.put(b.outputs[0], out.inputs[2]); return g


def build():
    g = group(); made = []
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, v in zip(n.inputs, vals): s.default_value = (*v, 1) if isinstance(v, tuple) else v
        t.links.new(n.outputs[0], bs.inputs['Base Color']); t.links.new(n.outputs[1], bs.inputs['Roughness']); t.links.new(n.outputs[2], bs.inputs['Normal'])
        if vals[6]: bs.inputs['Sheen Weight'].default_value = .10; bs.inputs['Sheen Roughness'].default_value = .5; bs.inputs['Specular IOR Level'].default_value = .12
        m.asset_mark(); m.use_fake_user = True; made.append(m)
    return made
