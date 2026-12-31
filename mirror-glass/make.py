"""Makes the Mirror glass materials: silvered glass, its bare edge, and the paint on its back."""
import bpy
from shades import make

NAME = 'Mirror glass'
MATERIALS = [('Mirror glass', .5, .06), ('Old mirror glass', 1., 1.)]   # name, how dusty and smudged, how far the silver has gone dark at the edges


def silvered(name, dirt, age):
    k = make(name); M = k.math; mul = lambda a, *r: mul(M('MULTIPLY', a, r[0]), *r[1:]) if r else a; add = lambda a, *r: add(M('ADD', a, r[0]), *r[1:]) if r else a
    own = k.n('ObjectInfo').outputs['Random']; at = k.n('CombineXYZ'); k.put(mul(own, 41.), at.inputs[0]); k.put(mul(own, 23.), at.inputs[1]); v = k.n('VectorMath', operation='ADD'); k.put(k.uv, v.inputs[0]); k.put(at.outputs[0], v.inputs[1]); p = v.outputs[0]
    # how far this is from the edge. The pane says how big it is, and without that nothing goes dark
    half = k.n('Attribute', attribute_name='half size').outputs['Vector']; near = k.n('VectorMath', operation='ABSOLUTE'); k.put(k.uv, near.inputs[0]); gap = k.n('VectorMath', operation='SUBTRACT'); k.put(half, gap.inputs[0]); k.put(near.outputs[0], gap.inputs[1]); g = k.n('SeparateXYZ'); k.put(gap.outputs[0], g.inputs[0]); h = k.n('SeparateXYZ'); k.put(half, h.inputs[0])
    edge = M('MINIMUM', g.outputs[0], g.outputs[1]); known = M('GREATER_THAN', h.outputs[0], .001)
    creep = add(edge, mul(add(k.noise(p, 55, 5, .65), -.5), -.026 * age), mul(add(k.noise(p, 9, 3, .5), -.5), -.075 * age), .006 * age); dark = mul(known, k.rng(creep, .0005, .0005 + .0075 * age, 1., 0.), min(1., .25 + age))
    spots = mul(known, k.math('GREATER_THAN', add(k.noise(p, 420, 3, .6), mul(k.rng(edge, 0., .05, 0., -.22), 1.)), .70), age); gone = k.math('MINIMUM', add(dark, spots), 1.)
    # smudges and dust sit on the front of the glass
    wipe = mul(k.rng(k.noise(k.mp(p, .6, (3., 26., 1.)), 1, 5, .6), .48, .75, 0., 1.), dirt); print_ = mul(k.rng(k.noise(p, 9, 3, .5), .60, .72, 0., 1.), k.rng(k.noise(p, 900, 2, .5), .40, .60, 0., 1.), dirt); specks = mul(k.math('GREATER_THAN', k.noise(p, 2600, 1, .4), .735), dirt); film = k.math('MINIMUM', add(mul(wipe, .012), mul(print_, .035), mul(specks, .28), .004 * dirt), .5)
    k.b.inputs['Metallic'].default_value = 1.; k.put(k.mix(gone, (.875, .905, .885), (.035, .030, .024)), k.b.inputs['Base Color']); k.put(add(mul(gone, .22), .002), k.b.inputs['Roughness'])
    k.b.inputs['Coat Weight'].default_value = .5; k.b.inputs['Coat Roughness'].default_value = .002; k.b.inputs['Coat IOR'].default_value = 1.5
    haze = k.n('BsdfDiffuse'); haze.inputs['Color'].default_value = (.62, .61, .58, 1); m = k.n('MixShader'); k.put(film, m.inputs[0]); k.L(k.b.outputs[0], m.inputs[1]); k.L(haze.outputs[0], m.inputs[2]); k.L(m.outputs[0], k.N['Material Output'].inputs['Surface'])
    k.m.diffuse_color = (.75, .80, .80, 1); return k.m


def plain(name, colour, rough, view, **more):
    k = make(name); own = k.noise(k.uv, 260, 4, .6)
    k.put(k.mix(k.rng(own, .3, .7, 0., 1.), tuple(c * .85 for c in colour), colour), k.b.inputs['Base Color']); k.b.inputs['Roughness'].default_value = rough
    for n, v in more.items(): k.b.inputs[n.replace('_', ' ')].default_value = v
    k.m.diffuse_color = (*view, 1); return k.m


def build():
    for a in MATERIALS: silvered(*a)
    plain('Glass edge', (.10, .26, .19), .16, (.15, .35, .28), IOR=1.52, Coat_Weight=.6)   # the cut side of glass looks green, because light has come a long way through it
    plain('Mirror backing', (.17, .175, .18), .62, (.2, .2, .2))
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
