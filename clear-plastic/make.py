"""Makes the Clear plastic materials: hard, see-through plastic, as in disc cases and boxes. No pictures are used."""
import bpy
from shades import Shade, scratches

NAME = 'Clear plastic'
#        name: colour, how scratched, how dusty
LOOKS = {'Clear plastic': ((.985, .990, .988), .30, .10), 'Scratched clear plastic': ((.975, .980, .975), 1., .35), 'Smoky clear plastic': ((.330, .335, .350), .35, .12)}


def build():
    for name, (colour, scratch, dust) in LOOKS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; q = Shade(t); m.diffuse_color = (*colour, .35); at = {a: q.N('ShaderNodeAttribute', attribute_name=a).outputs['Fac'] for a in ('wear', 'grime')}
        uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; off = q.N('ShaderNodeVectorMath', operation='SCALE'); off.inputs[0].default_value = (13.7, 5.9, 3.1); q.put(q.N('ShaderNodeObjectInfo').outputs['Random'], off.inputs['Scale']); j = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(uv, j.inputs[0]); q.put(off.outputs[0], j.inputs[1]); p = j.outputs[0]
        mark = q.mul(q.cl(q.add(scratches(q, p, (((10., 2300.), .35, .72), ((2100., 13.), .15, .73), ((16., 2600.), -.7, .73), ((1900., 20.), .9, .74))), q.mul(q.ramp(q.add(at['wear'], q.mul(q.add(q.noise(p, 130., 4.), -.5), .8)), .5, .9), .6))), scratch); film = q.mul(q.cl(q.add(dust, at['grime'])), q.ramp(q.noise(p, 34., 5., .65), .40, .80), .35)
        bump = q.N('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.; bump.inputs['Distance'].default_value = 1.; q.put(q.add(q.mul(mark, -.000004), q.mul(q.noise(p, 26., 2.), .0000040)), bump.inputs['Height']); q.put(bump.outputs[0], b.inputs['Normal']); b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['IOR'].default_value = 1.58; b.inputs['Transmission Weight'].default_value = 1.; q.put(q.cl(q.add(.015, q.mul(mark, .22), q.mul(film, .25))), b.inputs['Roughness'])
        haze = q.N('ShaderNodeBsdfDiffuse'); haze.inputs['Color'].default_value = (.55, .55, .54, 1); m1 = q.N('ShaderNodeMixShader'); q.put(q.cl(q.add(q.mul(mark, .30), q.mul(film, .22))), m1.inputs[0]); t.links.new(b.outputs[0], m1.inputs[1]); t.links.new(haze.outputs[0], m1.inputs[2])
        clear = q.N('ShaderNodeBsdfTransparent'); clear.inputs['Color'].default_value = (*[c * .96 for c in colour], 1); lp = q.N('ShaderNodeLightPath'); m2 = q.N('ShaderNodeMixShader'); q.put(q.m('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), m2.inputs[0]); t.links.new(m1.outputs[0], m2.inputs[1]); t.links.new(clear.outputs[0], m2.inputs[2]); t.links.new(m2.outputs[0], t.nodes['Material Output'].inputs['Surface'])   # light goes straight through, so that things inside are lit
        m.asset_mark(); m.use_fake_user = True
