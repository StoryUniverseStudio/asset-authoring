"""Makes the Plastic materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Plastic'
#        name: colour, shine, moulded texture, soft and rubbery
LOOKS = {'White plastic': ((.760, .755, .730), .62, 0., 0.),
         'White textured plastic': ((.760, .755, .730), .40, 1., 0.),
         'Grey plastic': ((.300, .300, .295), .50, .4, 0.),
         'Black plastic': ((.013, .013, .014), .55, 0., 0.),
         'Black textured plastic': ((.016, .016, .017), .28, 1., 0.),
         'White soft plastic': ((.700, .695, .670), .30, 0., 1.),
         'Grey soft plastic': ((.260, .260, .255), .28, 0., 1.),
         'Black soft plastic': ((.015, .015, .016), .22, 0., 1.),
         'Silver plastic': ((.420, .425, .430), .55, 0., 0.),
         'Red plastic': ((.480, .016, .012), .62, 0., 0.),
         'Blue plastic': ((.012, .050, .300), .62, 0., 0.),
         'Green plastic': ((.012, .160, .060), .62, 0., 0.),
         'Yellow plastic': ((.780, .480, .015), .62, 0., 0.),
         'Bright yellow plastic': ((.850, .900, .020), .62, 0., 0.),
         'Bright pink plastic': ((.900, .070, .330), .62, 0., 0.),
         'Bright green plastic': ((.180, .820, .060), .62, 0., 0.),
         'Pink rubber': ((.640, .220, .200), .12, .3, 1.)}


ATTRIBUTES = ('wear', 'cavity', 'grime')
SIZES = ()
SETTINGS = (('Colour', 'Color', (.76, .755, .73, 1)), ('Shine', 'Float', .6), ('Moulded texture', 'Float', 0.), ('Softness', 'Float', 0.), ('Yellowing', 'Float', .12), ('Scuffs', 'Float', .35), ('Dust', 'Float', .15))


def group():
    g = bpy.data.node_groups.new(NAME, 'ShaderNodeTree'); I = g.interface
    for n, t, d in SETTINGS:
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t); s.default_value = d
        if t == 'Float' and isinstance(d, float) and d <= 1 and n not in SIZES: s.min_value, s.max_value, s.subtype = 0., 1., 'FACTOR'
        if n in SIZES: s.subtype = 'DISTANCE'; s.min_value = .0001
    for n, t in (('Colour', 'Color'), ('Roughness', 'Float'), ('Normal', 'Vector'), ('Glow', 'Float')): I.new_socket(n, in_out='OUTPUT', socket_type='NodeSocket' + t)
    q = Shade(g); gi = q.N('NodeGroupInput').outputs; out = q.N('NodeGroupOutput'); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ATTRIBUTES}
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; ob = q.N('ShaderNodeObjectInfo').outputs['Random']; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(ob, off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 90., 4., .6), q.noise(p, 700., 3.), q.noise(p, 12., 3.)
    # age: pale plastic turns yellow in uneven patches. Dark plastic hardly shows it
    bright = q.N('ShaderNodeRGBToBW'); q.put(gi['Colour'], bright.inputs[0]); old = q.cl(q.mul(gi['Yellowing'], q.ramp(bright.outputs[0], .15, .6), q.add(.7, q.mul(wide, .6)))); aged = q.mix(1., gi['Colour'], (1., .86, .55), 'MULTIPLY'); col = q.mix(old, gi['Colour'], aged)
    # scuffs: short, thin scratches in every direction, and rubbed edges
    scuff = 0.
    for size, turn in (((22., 900., 1.), .3), ((800., 26., 1.), .15), ((700., 18., 1.), -.7)): t = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(p, t.inputs['Vector']); t.inputs['Angle'].default_value = turn; scuff = q.m('MAXIMUM', scuff, q.mul(q.ramp(q.noise(t.outputs[0], size, 2.), .70, .78), q.ramp(q.noise(t.outputs[0], 9., 2.), .54, .70)))
    scuff = q.mul(q.cl(q.add(scuff, q.mul(q.ramp(at['wear'], .2, .9), q.ramp(fine, .42, .7), .6))), gi['Scuffs']); col = q.mix(q.mul(scuff, .30), col, (.45, .44, .42)); col = q.mix(q.cl(q.mul(part(wide, .10), 1.)), col, (0., 0., 0.))
    dirt = q.cl(q.add(q.mul(at['cavity'], q.add(.35, q.mul(mid, .5))), q.mul(at['grime'], q.ramp(mid, .35, .7), .8))); col = q.mix(q.mul(dirt, .75), col, (.120, .090, .055)); dust = q.mul(gi['Dust'], q.ramp(q.add(wide, part(fine, .5)), .35, .85)); col = q.mix(q.mul(dust, .22), col, (.33, .31, .28))
    rough = q.cl(q.add(.60, q.mul(gi['Shine'], -.50), part(wide, .07), q.mul(gi['Moulded texture'], .08), q.mul(gi['Softness'], .10), q.mul(scuff, .22), q.mul(dust, .22), q.mul(dirt, .15)))
    # moulded texture: a fine pebbled grain. Smooth plastic only has a faint ripple
    grain = q.mul(q.add(q.mul(q.cells(p, 1100., 'SMOOTH_F1').outputs['Distance'], -.8), q.mul(q.noise(p, 1500., 2.), .5)), gi['Moulded texture'], .00006); high = q.add(grain, q.mul(q.noise(p, 38., 2.), .00004), q.mul(scuff, -.000008)); bump = q.N('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.; bump.inputs['Distance'].default_value = 1.; q.put(high, bump.inputs['Height'])
    glow = q.mul(q.ramp(bright.outputs[0], .1, .6), q.add(.10, q.mul(gi['Softness'], .10)))   # a little light goes into pale plastic
    for i, s in enumerate((col, rough, bump.outputs[0], glow)): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal', 'Subsurface Weight')): t.links.new(s, bs.inputs[d])
        bs.inputs['Subsurface Scale'].default_value = .002; bs.inputs['Subsurface Radius'].default_value = (1., .95, .85)
        m.asset_mark(); m.use_fake_user = True
