"""Makes the Vinyl tile materials. The materials use no pictures. Change the settings in LOOKS."""
import bpy
from shades import Shade

NAME = 'Vinyl tile'
#        name: colour, dark flecks, pale flecks
LOOKS = {'Beige vinyl tile': ((.480, .420, .320), (.230, .180, .120), (.680, .630, .530)),
         'Grey vinyl tile': ((.360, .360, .350), (.150, .150, .155), (.620, .620, .600)),
         'White vinyl tile': ((.660, .650, .610), (.360, .350, .330), (.780, .775, .750)),
         'Blue vinyl tile': ((.060, .110, .200), (.020, .040, .080), (.300, .360, .440)),
         'Black vinyl tile': ((.022, .022, .023), (.008, .008, .008), (.200, .200, .195)),
         'Red vinyl tile': ((.260, .040, .030), (.110, .016, .012), (.480, .260, .210))}


ATTRIBUTES = ('wear', 'cavity', 'grime', 'tone')
SIZES = ()
SETTINGS = (('Colour', 'Color', (.48, .42, .32, 1)), ('Dark flecks', 'Color', (.23, .18, .12, 1)), ('Pale flecks', 'Color', (.68, .63, .53, 1)), ('Flecks', 'Float', .5), ('Wax', 'Float', .6), ('Scuffs', 'Float', .35), ('Dirt', 'Float', .3))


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
    # flecks: chips of other colours, pulled out sideways by the rollers in the factory
    wide, mid, fine = q.noise(p, 1.7, 3.), q.noise(p, 30., 3.), q.noise(p, 700., 2.); warp = q.N('ShaderNodeVectorMath', operation='ADD'); w = q.N('ShaderNodeTexNoise'); q.put(q.at(p, 26.), w.inputs['Vector']); w.inputs['Scale'].default_value = 1.; sc = q.N('ShaderNodeVectorMath', operation='SCALE'); q.put(w.outputs['Color'], sc.inputs[0]); sc.inputs['Scale'].default_value = .012; q.put(p, warp.inputs[0]); q.put(sc.outputs[0], warp.inputs[1]); pw = warp.outputs[0]
    chip = lambda s, lo, hi: q.ramp(q.noise(pw, s, 3., .62), lo, hi); f = gi['Flecks']; dark = q.cl(q.add(chip((55., 150., 1.), .60, .64), q.mul(chip((150., 330., 1.), .63, .67), .8))); pale = q.cl(q.add(chip((48., 135., 2.), .61, .655), q.mul(chip((170., 380., 3.), .63, .67), .8))); lowd = q.add(.35, q.mul(f, 1.1))
    col = q.mix(q.cl(q.mul(dark, lowd)), gi['Colour'], gi['Dark flecks']); col = q.mix(q.cl(q.mul(pale, lowd)), col, gi['Pale flecks']); hs = q.N('ShaderNodeHueSaturation'); q.put(q.add(.94, q.mul(at['tone'], .12)), hs.inputs['Value']); q.put(col, hs.inputs['Color']); col = hs.outputs[0]
    # wear: black heel marks, fine scratches, dull paths through the wax and dirt in the joints
    path = q.ramp(q.noise(p, .9, 3.), .42, .66); heel = q.mul(q.ramp(q.noise(p, (9., 130., 1.), 1.), .72, .76), q.ramp(q.noise(p, 4.2, 2.), .56, .66), gi['Scuffs']); col = q.mix(q.mul(heel, .65), col, (.03, .028, .026)); scr = 0.
    for size, turn in (((14., 1100., 1.), .4), ((900., 16., 1.), .2), ((800., 12., 1.), -.8)): t = q.N('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(p, t.inputs['Vector']); t.inputs['Angle'].default_value = turn; scr = q.m('MAXIMUM', scr, q.mul(q.ramp(q.noise(t.outputs[0], size, 1.), .70, .76), q.ramp(q.noise(t.outputs[0], 6., 2.), .50, .66)))
    dirt = q.cl(q.mul(gi['Dirt'], q.add(q.mul(at['cavity'], 1.6), q.mul(at['grime'], q.add(.4, q.mul(mid, 1.))), q.mul(q.ramp(wide, .55, .75), .30)))); col = q.mix(q.mul(dirt, .8), col, (.055, .045, .033)); rough = q.cl(q.add(.62, q.mul(gi['Wax'], -.52), q.mul(path, .13), part(mid, .05), q.mul(scr, gi['Scuffs'], .25), q.mul(dirt, .35)))
    high = q.add(q.mul(mid, .00006), q.mul(wide, .0010), q.mul(scr, gi['Scuffs'], -.000012), q.mul(fine, .000003)); n = q.N('ShaderNodeBump'); n.inputs['Strength'].default_value = 1.; n.inputs['Distance'].default_value = 1.; q.put(high, n.inputs['Height'])
    for i, s in enumerate((col, rough, n.outputs[0])): q.put(s, out.inputs[i])
    return g


def build():
    g = group()
    for name, vals in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; bs = t.nodes['Principled BSDF']; n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; n.name = n.label = NAME; n.location = (-320, 200); m.diffuse_color = (*vals[0], 1)
        for s, w in zip(n.inputs, vals): s.default_value = (*w, 1) if isinstance(w, tuple) else w
        for s, d in zip(n.outputs, ('Base Color', 'Roughness', 'Normal')): t.links.new(s, bs.inputs[d])
        m.asset_mark(); m.use_fake_user = True
