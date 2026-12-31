"""Makes the Powder coat materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade, vec

NAME = 'Powder coat'
#        name: colour, shine, sandy texture, and for silver also chips, scuffs, rust and how metallic it is
LOOKS = {'Black powder coat': ((.012, .012, .013), .55, 0.),
         'Black textured powder coat': ((.014, .014, .015), .22, 1.),
         'Grey powder coat': ((.155, .160, .165), .55, 0.),
         'Beige powder coat': ((.470, .400, .290), .55, 0.),
         'Brown powder coat': ((.050, .030, .020), .50, 0.),
         'White powder coat': ((.740, .735, .710), .62, 0.),
         'Silver powder coat': ((.560, .560, .555), .58, 0., .5, .4, .15, .8)}


ATTRIBUTES = ('wear', 'cavity', 'grime', 'damp')
SIZES = ()
SETTINGS = (('Colour', 'Color', (.012, .012, .013, 1)), ('Shine', 'Float', .55), ('Sandy texture', 'Float', 0.), ('Chips', 'Float', .5), ('Scuffs', 'Float', .4), ('Rust', 'Float', .15), ('Metallic', 'Float', 0.))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Metal', 'Float'), ('Roughness', 'Float'), ('Normal', 'Vector')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 90., 4., .6), q.noise(p, 700., 3.), q.noise(p, 12., 3.)
    # chips: the coating breaks off in flakes with sharp edges, mostly where the shape says it is rubbed
    flake = q.cells(p, 420.); f = q.N('ShaderNodeSeparateColor'); q.put(flake.outputs['Color'], f.inputs[0]); hit = q.add(q.mul(at['wear'], 1.05), part(mid, 1.3), part(f.outputs[0], .30), part(fine, .16), q.mul(q.add(gi['Chips'], -1.), .55)); chip = q.mul(q.ramp(hit, .50, .53), q.m('CEIL', q.mul(gi['Chips'], .999)))
    dot = q.cells(p, 34.); d = q.N('ShaderNodeSeparateColor'); q.put(dot.outputs['Color'], d.inputs[0]); size = q.mul(q.ramp(d.outputs[0], q.add(1., q.mul(gi['Chips'], -.30)), 1.02), .085); stray = q.ramp(q.add(dot.outputs['Distance'], part(fine, .05), part(mid, .06)), size, q.add(size, -.008)); stray = q.mul(stray, q.m('GREATER_THAN', size, .012)); chip = q.m('MAXIMUM', chip, stray)   # and a few knocks anywhere
    lip = q.mul(q.ramp(hit, .44, .50), q.add(1., q.mul(chip, -1.)), q.m('CEIL', q.mul(gi['Chips'], .999)))
    rust = q.mul(chip, q.ramp(q.add(mid, part(fine, .8), q.mul(at['damp'], .5), q.mul(gi['Rust'], .9)), .62, .95), q.m('CEIL', q.mul(gi['Rust'], .999)))
    # scuffs: pale streaks where things have scraped past
    scuff = 0.
    for size, turn in (((14., 700., 1.), .05), ((900., 24., 1.), .2), ((500., 20., 1.), -.6)): t = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(p, t.inputs['Vector']); t.inputs['Angle'].default_value = turn; scuff = q.m('MAXIMUM', scuff, q.mul(q.ramp(q.noise(t.outputs[0], size, 2.), .69, .77), q.ramp(q.noise(t.outputs[0], 11., 2.), .52, .68)))
    scuff = q.mul(q.cl(q.add(scuff, q.mul(q.ramp(at['wear'], .2, .8), q.ramp(fine, .45, .7), .5))), gi['Scuffs'])
    pale = q.mix(.35, gi['Colour'], (.42, .41, .39)); col = q.mix(q.mul(scuff, .40), gi['Colour'], pale); col = q.mix(q.mul(part(wide, .16), 1.), col, (0., 0., 0.)); col = q.mix(q.cl(q.mul(at['cavity'], .55)), col, (.030, .026, .022)); dust = q.cl(q.mul(at['grime'], q.add(.3, q.mul(mid, .8)))); col = q.mix(dust, col, (.115, .098, .080))
    steel = q.mix(q.cl(q.add(.15, q.mul(fine, .6))), (.50, .49, .47), (.27, .26, .25)); col = q.mix(chip, col, steel); col = q.mix(rust, col, q.mix(fine, (.060, .020, .008), (.200, .070, .020)))
    paint = q.add(.62, q.mul(gi['Shine'], -.52), part(wide, .06), q.mul(gi['Sandy texture'], .10), q.mul(scuff, .24), q.mul(dust, .3)); dull = q.mix(chip, vec(q, paint), vec(q, q.add(.30, q.mul(fine, .25)))); dull = q.mix(rust, dull, (.85, .85, .85)); w = q.N('ShaderNodeSeparateColor'); q.put(dull, w.inputs[0])
    # powder melts into a skin with a faint orange-peel ripple. Textured powder is sandy instead
    peel = q.mul(q.cells(p, 330., 'SMOOTH_F1').outputs['Distance'], q.add(.0000165, q.mul(gi['Sandy texture'], -.0000165))); sand = q.mul(q.add(q.noise(p, 2100., 2.), q.mul(q.cells(p, 1500., 'SMOOTH_F1').outputs['Distance'], -.6)), gi['Sandy texture'], .000085)
    high = q.add(q.mul(q.add(peel, sand, q.mul(mid, .000025)), q.add(1., q.mul(chip, -1.))), q.mul(chip, -.00009), q.mul(lip, .000012), q.mul(scuff, -.000006), q.mul(rust, fine, .00008), q.mul(chip, fine, .00002)); b = q.N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; q.put(high, b.inputs['Height'])
    for i, s in enumerate((col, q.cl(q.add(chip, q.mul(rust, -1.), q.mul(gi['Metallic'], q.add(1., q.mul(chip, -1.))))), w.outputs[0], b.outputs[0])): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Metallic', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
