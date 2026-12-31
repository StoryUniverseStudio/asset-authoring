"""Makes the Zinc-plated steel materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Zinc-plated steel'
#        name: colour, tint of the thin film on top, how strong that film is, roughness
LOOKS = {'Zinc-plated steel': ((.600, .615, .640), (.52, .60, .74), .18, .27),
         'Yellow zinc-plated steel': ((.640, .500, .230), (.62, .30, .34), .42, .27),
         'Black zinc-plated steel': ((.036, .036, .038), (.050, .058, .046), .30, .34)}


ATTRIBUTES = ('wear', 'cavity', 'grime', 'damp')
SETTINGS = (('Colour', 'Color', (.6, .615, .64, 1)), ('Film', 'Color', (.52, .6, .74, 1)), ('Film strength', 'Float', .18), ('Roughness', 'Float', .27), ('Rolling lines', 'Float', .5), ('Scuffs', 'Float', .4), ('White bloom', 'Float', .15))
SIZES = ()


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float': s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
    for n, t in (('Colour', 'Color'), ('Metal', 'Float'), ('Roughness', 'Float'), ('Normal', 'Vector')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 110., 4., .6), q.noise(p, 900., 3.), q.noise(p, 17., 3.)
    # the steel is rolled before it is plated, which leaves fine lines along its length
    lines = q.add(q.mul(q.noise(p, (9., 2600., 1.), 3.), .6), q.mul(q.noise(p, (22., 900., 1.), 2.), .4)); roll = q.mul(part(lines, 2.), gi['Rolling lines'])
    # scuffs: thin bright scratches
    scuff = 0.
    for size, turn in (((16., 1500., 1.), .06), ((30., 1300., 1.), -.35), ((1100., 26., 1.), .25)): t = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(p, t.inputs['Vector']); t.inputs['Angle'].default_value = turn; scuff = q.m('MAXIMUM', scuff, q.mul(q.ramp(q.noise(t.outputs[0], size, 2.), .70, .78), q.ramp(q.noise(t.outputs[0], 14., 2.), .52, .68)))
    scuff = q.mul(q.cl(q.add(scuff, q.mul(q.ramp(at['wear'], .2, .8), q.ramp(q.add(lines, part(fine, .5)), .42, .62), .7))), gi['Scuffs']); bare = q.mul(q.ramp(q.add(at['wear'], part(mid, .7), part(fine, .3)), .72, .92), .8)
    # the coating's thin clear film, which shifts in colour from place to place
    film = q.mul(gi['Film strength'], q.ramp(q.add(wide, part(mid, .35)), .30, .72)); col = q.mix(film, gi['Colour'], gi['Film']); col = q.mix(q.cl(q.mul(q.add(part(mid, .5), part(wide, .5), .06), .8)), col, (.0, .0, .0))
    col = q.mix(q.mul(scuff, .5), col, q.mix(.5, col, (.72, .72, .72))); col = q.mix(bare, col, (.40, .395, .385))
    bloom = q.mul(q.cl(q.add(q.mul(gi['White bloom'], .55), q.mul(at['damp'], .9))), q.ramp(q.add(mid, part(fine, .5), part(wide, .5)), .56, .86)); col = q.mix(q.mul(bloom, .7), col, (.52, .53, .53))
    dirt = q.cl(q.add(q.mul(at['cavity'], .6), q.mul(at['grime'], q.add(.25, q.mul(mid, .9))))); col = q.mix(dirt, col, (.030, .026, .021))
    rough = q.add(gi['Roughness'], part(wide, .12), part(mid, .10), q.mul(roll, .10), q.mul(scuff, .10), q.mul(bare, .10), q.mul(bloom, .30), q.mul(dirt, .30)); metal = q.cl(q.add(1., q.mul(bloom, -.75), q.mul(dirt, -.8)))
    high = q.add(q.mul(roll, .0000016), q.mul(scuff, -.0000022), q.mul(part(mid, 1.), .0000060), q.mul(bloom, fine, .0000140), q.mul(bare, -.0000040)); b = q.N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; q.put(high, b.inputs['Height'])
    for i, s in enumerate((col, metal, q.cl(rough), b.outputs[0])): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Metallic', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
