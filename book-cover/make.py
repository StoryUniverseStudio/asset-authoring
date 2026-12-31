"""Makes the Book cover materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Book cover'
#        name: main colour, second colour, third colour, size of the shapes, how much of the cover is shapes
LOOKS = {'Blue book cover': ((.020, .070, .230), (.080, .300, .520), (.780, .770, .740), 7., .55),
         'Red book cover': ((.340, .024, .020), (.620, .200, .050), (.780, .760, .700), 6., .50),
         'Green book cover': ((.022, .130, .070), (.180, .360, .110), (.760, .770, .700), 9., .55),
         'Orange book cover': ((.640, .210, .020), (.780, .520, .080), (.100, .040, .030), 5., .45),
         'Grey book cover': ((.180, .190, .210), (.430, .440, .460), (.760, .300, .040), 8., .50),
         'Plain black book cover': ((.014, .014, .015), (.014, .014, .015), (.014, .014, .015), 6., 0.),
         'Plain navy book cover': ((.014, .024, .080), (.014, .024, .080), (.014, .024, .080), 6., 0.),
         'Plain maroon book cover': ((.130, .012, .018), (.130, .012, .018), (.130, .012, .018), 6., 0.)}


ATTRIBUTES = ('wear', 'grime')
SIZES = ()
SETTINGS = (('Colour', 'Color', (.02, .07, .23, 1)), ('Second colour', 'Color', (.08, .3, .52, 1)), ('Third colour', 'Color', (.78, .77, .74, 1)), ('Pattern size', 'Float', 7.), ('Pattern', 'Float', .55), ('Gloss', 'Float', .6), ('Worn edges', 'Float', .4), ('Scratches', 'Float', .3))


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
    # printed shapes under a clear film. There are no words on it
    sv = q.N('ShaderNodeVectorMath', operation='SCALE'); q.put(p, sv.inputs[0]); q.put(gi['Pattern size'], sv.inputs['Scale']); ps = sv.outputs[0]; warp = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(ps, warp.inputs['Vector']); warp.inputs['Angle'].default_value = .52; xy = q.N('ShaderNodeSeparateXYZ'); q.put(warp.outputs[0], xy.inputs[0]); a, b = xy.outputs[0], xy.outputs[1]; hard = lambda v, t: q.ramp(v, t - .004, t + .004); cell = q.N('ShaderNodeCombineXYZ'); q.put(q.m('FLOOR', q.mul(a, 2.2)), cell.inputs[0]); q.put(q.m('FLOOR', q.mul(b, 1.1)), cell.inputs[1]); wn = q.N('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); q.put(cell.outputs[0], wn.inputs['Vector']); r = wn.outputs['Value']
    first = q.m('LESS_THAN', r, q.mul(gi['Pattern'], .75)); second = q.m('GREATER_THAN', r, q.add(1., q.mul(-1., q.mul(gi['Pattern'], .16)))); col = q.mix(q.mul(first, q.add(.35, q.mul(r, .9))), gi['Colour'], gi['Second colour']); col = q.mix(q.mul(second, .92), col, gi['Third colour'])
    mid, fine = q.noise(p, 70., 4.), q.noise(p, 1200., 2.); scr = q.mul(q.ramp(q.noise(p, (24., 1500., 1.), 1.), .69, .76), q.ramp(q.noise(p, 14., 2.), .5, .66), gi['Scratches']); bare = q.cl(q.mul(at['wear'], q.ramp(mid, .30, .62), gi['Worn edges'], 1.7)); col = q.mix(bare, col, (.66, .62, .54)); col = q.mix(q.mul(scr, .25), col, (.7, .7, .7)); rough = q.cl(q.add(.62, q.mul(gi['Gloss'], -.55), part(mid, .05), q.mul(scr, .25), q.mul(bare, .45)))
    high = q.add(q.mul(mid, .00002), q.mul(scr, -.000006), q.mul(bare, -.00006)); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((col, rough, n.outputs[0])): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
