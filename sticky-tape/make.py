"""Makes the Sticky tape materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Sticky tape'
#        name: colour, how clear it is
LOOKS = {'Clear tape': ((.830, .790, .660), .75),
         'Masking tape': ((.660, .530, .310), 0.)}


ATTRIBUTES = ('wear',)
SIZES = ()
SETTINGS = (('Colour', 'Color', (.83, .79, .66, 1)), ('Clear', 'Float', .75), ('Creases', 'Float', .5))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector'), ('Cover', 'Float')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 90., 4., .6), q.noise(p, 700., 3.), q.noise(p, 12., 3.)
    # crinkled across its width
    cr, mid = q.noise(p, (90., 620., 1.), 3.), q.noise(p, 130., 3.); col = q.mix(q.mul(part(mid, 1.), .3), gi['Colour'], q.mix(.4, gi['Colour'], (.3, .22, .1))); rough = q.add(.42, q.mul(gi['Clear'], -.22), part(mid, .12)); high = q.mul(cr, gi['Creases'], .00010); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((col, rough, n.outputs[0], q.add(1., q.mul(gi['Clear'], -.72)))): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal', 'Alpha')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
