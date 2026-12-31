"""Makes the Screen materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Screen'
#        name: top colour, bottom colour, brightness
LOOKS = {'Screen off': ((.10, .20, .40), (.02, .05, .16), 0.),
         'Blue screen on': ((.12, .30, .62), (.015, .06, .24), .8),
         'White screen on': ((.80, .84, .90), (.76, .80, .86), .7),
         'Dark screen on': ((.030, .034, .042), (.012, .014, .020), 1.4)}


ATTRIBUTES = ('grime',)
SIZES = ()
SETTINGS = (('Top colour', 'Color', (.12, .3, .62, 1)), ('Bottom colour', 'Color', (.015, .06, .24, 1)), ('Brightness', 'Float', 1.6), ('Fade height', 'Float', .2), ('Smudges', 'Float', .35), ('Dust', 'Float', .3), ('Matt', 'Float', .5))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector'), ('Glow colour', 'Color'), ('Glow', 'Float')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 90., 4., .6), q.noise(p, 700., 3.), q.noise(p, 12., 3.)
    # a flat screen. When it is on it shows a plain fade, with nothing written on it. Put your own picture into the two colours
    mid, fine = q.noise(p, 38., 4.), q.noise(p, 2400., 2.); smear = q.mul(q.ramp(q.noise(p, (22., 60., 1.), 3.), .55, .75), gi['Smudges']); specks = q.mul(q.ramp(q.cells(p, 900.).outputs['Distance'], .16, .06), q.ramp(q.noise(p, 300., 1.), .56, .66), gi['Dust']); sxy = q.N('ShaderNodeSeparateXYZ'); q.put(uv, sxy.inputs[0]); up = q.cl(q.m('DIVIDE', sxy.outputs[1], gi['Fade height'])); glow = q.mix(up, gi['Bottom colour'], gi['Top colour']); base = q.mix(q.mul(specks, .6), (.010, .011, .013), (.40, .39, .36)); rough = q.cl(q.add(.06, q.mul(gi['Matt'], .34), q.mul(smear, .22), q.mul(specks, .3))); high = q.mul(fine, gi['Matt'], .0000012); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((base, rough, n.outputs[0], glow, q.mul(gi['Brightness'], q.add(1., q.mul(-1., specks))))): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal', 'Emission Color', 'Emission Strength')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
