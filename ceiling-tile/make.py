"""Makes the Ceiling tile materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade, vec

NAME = 'Ceiling tile'
#        name: colour, long cracks, pinholes
LOOKS = {'Fissured ceiling tile': ((.740, .730, .700), 1., .6),
         'Pinhole ceiling tile': ((.740, .730, .700), 0., 1.),
         'Smooth ceiling tile': ((.750, .745, .720), 0., 0.)}


ATTRIBUTES = ('grime', 'tone')
SIZES = ()
SETTINGS = (('Colour', 'Color', (.74, .73, .7, 1)), ('Fissures', 'Float', 1.), ('Pinholes', 'Float', .6), ('Yellowing', 'Float', .2), ('Water stains', 'Float', .15))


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
    # short, wandering cracks and lots of small holes, punched through a coat of flat white paint
    wide, mid, fine = q.noise(p, 1.4, 3.), q.noise(p, 45., 4., .65), q.noise(p, 900., 3., .7); bend = vec(q.add(u, part(q.noise(p, 34., 3.), .022)), q.add(v, part(q.noise(p, 41., 3.), .022)), q.mul(ob, 5.)) if 'vec' in dir() else p
    worm = q.mul(q.ramp(q.noise(bend, (75., 210., 1.), 2., .6), .605, .665), q.ramp(q.noise(p, 60., 2.), .40, .52), gi['Fissures']); hole = q.mul(q.ramp(q.cells(p, 200.).outputs['Distance'], .25, .17), q.ramp(q.noise(p, 130., 1.), .38, .50), gi['Pinholes']); deep = q.cl(q.m('MAXIMUM', worm, hole))
    aged = q.mix(q.mul(gi['Yellowing'], q.add(.5, q.mul(at['tone'], .7))), gi['Colour'], (.62, .52, .33)); col = q.mix(q.mul(deep, .82), aged, (.09, .08, .065)); edge = q.noise(p, 3.4, 4., .5); ring = q.mul(q.ramp(edge, .635, .66), q.ramp(edge, .72, .665)); pool = q.mul(q.ramp(edge, .635, .66), .35); spot = q.m('GREATER_THAN', at['tone'], .80); col = q.mix(q.mul(q.cl(q.add(ring, pool)), spot, gi['Water stains'], 1.), col, (.30, .19, .08)); col = q.mix(q.mul(at['grime'], .4), col, (.2, .17, .13))
    high = q.add(q.mul(deep, -.0022), q.mul(mid, .0005), q.mul(fine, .0003)); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((col, .92, n.outputs[0])): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
