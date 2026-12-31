"""Makes the Fluorescent glass materials: white-coated glass tubes, lit, unlit and worn out. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Fluorescent glass'
#        name: colour of the light, how brightly it shines, how dark the ends are
LOOKS = {'Lit cool white tube': ((.880, .965, 1.00), 24., .10), 'Lit warm white tube': ((1.00, .800, .560), 24., .10), 'Lit daylight tube': ((.740, .880, 1.00), 24., .10),
         'Lit worn cool white tube': ((.860, .960, .960), 16., .85), 'Lit worn warm white tube': ((1.00, .780, .520), 16., .85), 'Lit worn daylight tube': ((.740, .880, .980), 16., .85),
         'Unlit tube': ((.880, .965, 1.00), 0., .10), 'Unlit worn tube': ((.880, .965, 1.00), 0., 1.)}
SETTINGS = (('Colour', 'Color', (.88, .965, 1., 1)), ('Brightness', 'Float', 24.), ('Dark ends', 'Float', .1), ('Dust', 'Float', .15))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if n == 'Brightness': s.min_value = 0.
        elif t == 'Float': s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Glow colour', 'Color'), ('Glow', 'Float')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); tip = q.N('ShaderNodeAttribute', attribute_name='end').outputs['Fac']; grime = q.N('ShaderNodeAttribute', attribute_name='grime').outputs['Fac']
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    # an old tube goes grey and then nearly black at its ends. Even a new one is dimmer just by the caps
    soot = q.cl(q.mul(gi['Dark ends'], q.add(q.mul(q.ramp(q.add(tip, q.mul(q.add(q.noise(p, 60., 3.), -.5), .10)), .62, .97), .92), q.mul(q.ramp(tip, .25, .85), .22)))); dim = q.mul(q.ramp(tip, .80, 1.), .55); dust = q.cl(q.mul(gi['Dust'], q.add(grime, q.mul(q.ramp(q.noise(p, 45., 4., .6), .40, .75), .5))))
    base = q.mix(q.mul(dust, .5), q.mix(soot, (.84, .845, .82), (.045, .038, .034)), (.40, .36, .28)); rough = q.add(.10, q.mul(dust, .5)); glow = q.mul(gi['Brightness'], q.add(1., q.mul(-1., soot)), q.add(1., q.mul(-1., dim)), q.add(1., q.mul(-.35, dust))); warm = q.mix(q.cl(q.mul(tip, tip, .35)), gi['Colour'], (1., .70, .42), 'MULTIPLY')
    for i, s in enumerate((base, rough, warm, glow)): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Emission Color', 'Emission Strength')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
