"""Makes the Glazed ceramic materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Glazed ceramic'
#        name: colour, how much the colour thins at the edges
LOOKS = {'White glazed ceramic': ((.780, .770, .740), .15),
         'Cream glazed ceramic': ((.720, .640, .490), .35),
         'Navy glazed ceramic': ((.016, .032, .100), .5),
         'Red glazed ceramic': ((.360, .020, .014), .45),
         'Green glazed ceramic': ((.030, .130, .065), .5),
         'Black glazed ceramic': ((.012, .012, .013), .5),
         'Unglazed ceramic': ((.640, .600, .530), 0.)}


ATTRIBUTES = ('wear', 'grime')
SIZES = ()
SETTINGS = (('Colour', 'Color', (.78, .77, .74, 1)), ('Thin edges', 'Float', .2), ('Ripple', 'Float', .5), ('Speckles', 'Float', .15), ('Stains', 'Float', .15))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 90., 4., .6), q.noise(p, 700., 3.), q.noise(p, 12., 3.)
    # a coat of glass over fired clay: smooth, but never perfectly flat
    big, mid, fine = q.noise(p, 28., 2.), q.noise(p, 160., 3.), q.noise(p, 900., 3.); spot = q.mul(q.ramp(q.cells(p, 420.).outputs['Distance'], .16, .08), q.ramp(q.noise(p, 210., 1.), .60, .68), gi['Speckles']); col = q.mix(q.cl(q.mul(at['wear'], gi['Thin edges'], 1.6)), gi['Colour'], (.62, .52, .38)); col = q.mix(spot, col, (.10, .07, .04)); stain = q.cl(q.mul(gi['Stains'], q.add(at['grime'], q.mul(q.ramp(big, .62, .80), .30)))); col = q.mix(stain, col, (.26, .15, .07)); rough = q.cl(q.add(.07, part(mid, .05), q.mul(stain, .3)))
    high = q.add(q.mul(big, gi['Ripple'], .00016), q.mul(mid, gi['Ripple'], .000012)); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((col, rough, n.outputs[0])): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
