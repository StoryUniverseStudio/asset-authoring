"""Makes the Disc surface materials: the shiny side of compact discs, and plain labels. The rainbow comes from a real sum: the tracks are 1.6 micrometres apart, so each colour leaves at its own angle. No pictures are used."""
import bpy
from shades import Shade, family, lift, scratches

NAME = 'Disc surface'
TRACK = 1.6   # micrometres from one track to the next
COLOURS = ((.44, (.28, .04, .95)), (.475, (.02, .30, 1.)), (.51, (0., .75, .42)), (.545, (.18, 1., .02)), (.58, (.75, .72, 0.)), (.615, (1., .28, 0.)), (.655, (.85, .03, .01)))   # wavelength in micrometres, and its colour
#        name: colour of the mirror, how much the recorded part differs, scratches
DATA = {'Pressed disc': ((.86, .865, .87), 0., .35), 'Recordable disc': ((.52, .66, .60), .35, .35), 'Blue recordable disc': ((.30, .46, .78), .35, .35), 'Scratched disc': ((.86, .865, .87), 0., 1.)}
LABELS = {'Silver disc label': ((.74, .745, .75), .8, .32, 1.), 'White disc label': ((.80, .795, .78), 0., .42, 0.)}
SETTINGS = (('Colour', 'Color', (.8, .8, .8, 1)), ('Shows metal', 'Float', .8), ('Roughness', 'Float', .32), ('Writing lines', 'Float', 1.))


def data(name, colour, burned, scratch):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); q = Shade(t); m.diffuse_color = (*colour, 1)
    rad = q.N('ShaderNodeAttribute', attribute_name='radial').outputs['Vector']; w = q.N('ShaderNodeVectorTransform', vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD'); q.put(rad, w.inputs[0]); r = q.N('ShaderNodeVectorMath', operation='NORMALIZE'); q.put(w.outputs[0], r.inputs[0]); r = r.outputs[0]; across = q.N('ShaderNodeAttribute', attribute_name='across').outputs['Fac']
    uv = q.N('ShaderNodeUVMap', uv_map='UVMap').outputs[0]; p = q.at(uv, .12); mark = q.mul(q.cl(q.add(scratches(q, p, (((14., 2600.), .5, .71), ((2400., 18.), .2, .73), ((22., 2900.), -.8, .72))), q.mul(q.ramp(q.noise(p, 40., 4.), .60, .75), .12))), scratch); film = q.mul(q.ramp(q.noise(p, 28., 3.), .45, .75), scratch, .10)
    tint = q.mix(q.mul(q.m('GREATER_THAN', across, .74), burned), colour, tuple(min(1., c * 1.25) for c in colour)); geo = q.N('ShaderNodeNewGeometry').outputs['Normal']; b = q.N('ShaderNodeBump'); b.inputs['Strength'].default_value = 1.; b.inputs['Distance'].default_value = 1.; q.put(q.mul(mark, -.0000035), b.inputs['Height']); n0 = b.outputs[0]; rough = q.add(.06, q.mul(mark, .25), q.mul(film, 1.))
    def shine(col, normal, ro, kind='GGX'): g = q.N('ShaderNodeBsdfAnisotropic', distribution=kind); q.put(col, g.inputs['Color']); q.put(ro, g.inputs['Roughness']); q.put(normal, g.inputs['Normal']); return g.outputs[0]
    def plus(a, b_): s = q.N('ShaderNodeAddShader'); t.links.new(a, s.inputs[0]); t.links.new(b_, s.inputs[1]); return s.outputs[0]
    all_ = shine(q.mix(1., tint, (.33, .33, .33), 'MULTIPLY'), n0, rough)
    for order, power in ((1, .12), (2, .07)):
        some = COLOURS if order == 1 else COLOURS[1::2]; sums = [sum(c[i] for _, c in some) for i in range(3)]
        for lam, col in some:
            for side in (1., -1.):
                s = q.N('ShaderNodeVectorMath', operation='SCALE'); q.put(r, s.inputs[0]); s.inputs['Scale'].default_value = side * order * lam / TRACK / 2; a = q.N('ShaderNodeVectorMath', operation='ADD'); q.put(n0, a.inputs[0]); q.put(s.outputs[0], a.inputs[1]); d = q.N('ShaderNodeVectorMath', operation='NORMALIZE'); q.put(a.outputs[0], d.inputs[0]); k = power * (1. if order == 1 else 7 / 3); all_ = plus(all_, shine(q.mix(1., tint, tuple(c * k * len(some) * .44 / t_ for c, t_ in zip(col, sums)), 'MULTIPLY'), d.outputs[0], .10 if order == 1 else .15, 'BECKMANN'))
    top = q.N('ShaderNodeBsdfAnisotropic', distribution='GGX'); top.inputs['Color'].default_value = (1., 1., 1., 1); q.put(rough, top.inputs['Roughness']); q.put(n0, top.inputs['Normal']); f = q.N('ShaderNodeFresnel'); f.inputs['IOR'].default_value = 1.58; mx = q.N('ShaderNodeMixShader'); q.put(f.outputs[0], mx.inputs[0]); t.links.new(all_, mx.inputs[1]); t.links.new(top.outputs[0], mx.inputs[2])   # the clear plastic over it
    dust = q.N('ShaderNodeBsdfDiffuse'); dust.inputs['Color'].default_value = (.5, .5, .5, 1); m2 = q.N('ShaderNodeMixShader'); q.put(q.mul(q.add(mark, film), .12), m2.inputs[0]); t.links.new(mx.outputs[0], m2.inputs[1]); t.links.new(dust.outputs[0], m2.inputs[2]); t.links.new(m2.outputs[0], t.nodes['Material Output'].inputs['Surface']); m.asset_mark(); m.use_fake_user = True


def body(q, gi, at, p, uv):   # labels. The map runs from 0 to 1 across the disc
    x = q.N('ShaderNodeSeparateXYZ'); q.put(uv, x.inputs[0]); u, v = q.add(x.outputs[0], -.5), q.add(x.outputs[1], -.5); ab = lambda a: q.m('ABSOLUTE', a); line = 0.
    for h in (.20, .27, .34, -.24, -.31): line = q.add(line, q.mul(q.m('LESS_THAN', ab(q.add(v, -h)), .0016), q.m('LESS_THAN', ab(u), .30 if abs(h) < .33 else .24)))
    line = q.mul(q.cl(line), gi['Writing lines']); mid, fine = q.noise(p, 14., 3.), q.noise(p, 190., 2.); wear = q.mul(at['wear'], q.ramp(mid, .4, .8)); col = q.mix(q.mul(line, .85), gi['Colour'], (.05, .05, .055)); col = q.mix(q.mul(wear, .4), col, (.45, .45, .45)); return col, q.mul(gi['Shows metal'], q.add(1., q.mul(line, -1.))), q.cl(q.add(gi['Roughness'], q.mul(q.add(mid, -.5), .06), q.mul(line, .1), q.mul(wear, .15))), lift(q, q.mul(fine, .0000025))


def build():
    for n, v in DATA.items(): data(n, *v)
    family('Disc label', SETTINGS, LABELS, ('Base Color', 'Metallic', 'Roughness', 'Normal'), body, ('wear',), tile=.1)
