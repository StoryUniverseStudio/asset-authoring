"""Makes the Light cover materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Light cover'
#        name: colour, how brightly it shines, how clear it is
LOOKS = {'Lit light cover': ((.930, .955, 1.00), 5.5, 0.),
         'Unlit light cover': ((.780, .790, .780), 0., .25),
         'Lit warm bulb': ((1.00, .640, .310), 45., 0.),
         'Unlit warm bulb': ((.820, .810, .790), 0., .15)}


ATTRIBUTES = ('grime',)
SIZES = ()
SETTINGS = (('Colour', 'Color', (.93, .955, 1., 1)), ('Brightness', 'Float', 5.5), ('Clear', 'Float', 0.), ('Dust', 'Float', .25), ('Yellowing', 'Float', .15))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector'), ('Clear', 'Float'), ('Glow colour', 'Color'), ('Glow', 'Float')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 90., 4., .6), q.noise(p, 700., 3.), q.noise(p, 12., 3.)
    # milky plastic or frosted glass, that glows evenly when it is lit
    wide, mid = q.noise(p, 5., 3.), q.noise(p, 90., 3.); dust = q.cl(q.mul(gi['Dust'], q.add(at['grime'], q.mul(q.ramp(wide, .40, .75), .55), q.mul(q.ramp(mid, .55, .7), .25)))); col = q.mix(gi['Yellowing'], gi['Colour'], q.mix(.5, gi['Colour'], (.80, .62, .30))); lit = q.mul(gi['Brightness'], q.add(1., q.mul(-1., q.mul(dust, .55)))); base = q.mix(q.mul(dust, .6), col, (.40, .36, .28)); rough = q.add(.38, q.mul(dust, .4)); high = q.mul(mid, .00001); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((base, rough, n.outputs[0], gi['Clear'], col, lit)): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal', 'Transmission Weight', 'Emission Color', 'Emission Strength')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
