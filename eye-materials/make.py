"""Builds the materials of the Human eye and the Tear line."""
from human.files import offer
from human.shading import colour, start, value
from human.sums import X

NAME = 'Eye materials'


def sclera():
    m, q, b = start('Eye white'); at = q.node('ShaderNodeTexCoord', (), 'Object'); at = q.node('ShaderNodeVectorMath', {0: at, 'Scale': 1000.}, operation='SCALE'); x, y, z = q.split(at); r = q.sqrt(x * x + z * z); far = q.ramp(r, 6.5, 12.)
    bend = q.node('ShaderNodeVectorMath', (at, q.node('ShaderNodeVectorMath', {0: q.node('ShaderNodeTexNoise', {'Vector': at, 'Scale': .7}, 'Color'), 'Scale': 2.2}, operation='SCALE')), operation='ADD')
    vein = q.ramp(q.cells(bend, .28, 'DISTANCE_TO_EDGE'), .035, .0) * q.ramp(q.noise(at, .35), .42, .62) * far + .5 * q.ramp(q.cells(bend, .7, 'DISTANCE_TO_EDGE'), .04, .0) * far * q.ramp(q.noise(at, .5), .45, .65); red = q.least(value(q, 'Veins') * (1.6 * vein + .45 * far), 1.); edge = q.ramp(r, 7.0, 5.75) * q.ramp(y, 0., -1.)
    q.put(colour(q, (.60 - .05 * red) * (1. - .82 * edge), (.53 - .26 * red) * (1. - .84 * edge), (.46 - .27 * red) * (1. - .84 * edge)), b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = .6; b.inputs['Subsurface Radius'].default_value = (1., .5, .35); b.inputs['Subsurface Scale'].default_value = .001; b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .03
    q.put(q.node('ShaderNodeBump', {'Strength': 1., 'Distance': .001, 'Height': .05 * q.noise(at, .5, 2.)}), b.inputs['Coat Normal']); return m


def iris():
    m, q, b = start('Iris'); at = q.node('ShaderNodeTexCoord', (), 'Object'); at = q.node('ShaderNodeVectorMath', {0: at, 'Scale': 1000.}, operation='SCALE'); x, y, z = q.split(at); r = q.sqrt(x * x + z * z); u = r / 5.85; c, s = x / r, z / r
    ray = lambda f, d, k: q.noise(q.xyz(c * f, s * f, r * d + k), 1., 3., .6); fibre = q.ramp(ray(9., .35, 0.) * .6 + ray(24., .5, 7.) * .4, .36, .64); collar = q.bell(u - .46 - .05 * ray(4., 0., 3.), .09); near = q.ramp(u, .62, .34); rim = q.ramp(u, .84, .99); crypt = q.ramp(ray(5., .8, 11.), .58, .70) * q.ramp(u, .4, .55)
    dark = value(q, 'Eye tone'); green = value(q, 'Eye green'); fade = q.math('EXPONENT', -2.6 * dark); base = [(a * (1. - green) + c * green) * fade for a, c in zip((.42, .22, .09), (.20, .30, .30))]; inner = [(a * (1. - green * .5) + c * green * .5) * fade for a, c in zip((.62, .34, .12), (.45, .38, .16))]
    mix = lambda i: ((base[i] * (1. - near) + inner[i] * near) * (.35 + 1.15 * fibre) + inner[i] * .5 * collar) * (1. - .85 * rim) * (1. - .55 * crypt); q.put(colour(q, *(mix(i) for i in range(3))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; b.inputs['Specular IOR Level'].default_value = .08   # it sits in fluid, so it hardly shines
    q.put(q.node('ShaderNodeBump', {'Strength': .8, 'Distance': .001, 'Height': .12 * fibre + .10 * collar - .1 * crypt}), b.inputs['Normal']); return m


def cornea():
    m, q, b = start('Cornea'); g = m.node_tree; b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Transmission Weight'].default_value = 1.; b.inputs['Roughness'].default_value = 0.; b.inputs['IOR'].default_value = 1.376
    clear = g.nodes.new('ShaderNodeBsdfTransparent'); mix = g.nodes.new('ShaderNodeMixShader'); path = g.nodes.new('ShaderNodeLightPath'); any_ = q.math('MAXIMUM', X(q, path.outputs['Is Shadow Ray']), X(q, path.outputs['Is Diffuse Ray'])); q.put(any_, mix.inputs[0]); g.links.new(b.outputs[0], mix.inputs[1]); g.links.new(clear.outputs[0], mix.inputs[2]); g.links.new(mix.outputs[0], g.nodes['Material Output'].inputs['Surface']); return m


def black():
    m, q, b = start('Pupil'); b.inputs['Base Color'].default_value = (.002, .002, .002, 1); b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.; return m


def water():
    m, q, b = start('Tear film'); g = m.node_tree; b.inputs['Base Color'].default_value = (0, 0, 0, 1); g.nodes.remove(b); clear, shine, mix, f = (g.nodes.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfGlossy', 'MixShader', 'Fresnel')); f.inputs['IOR'].default_value = 1.336; shine.inputs['Roughness'].default_value = .02
    for a, b_ in ((f.outputs[0], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (shine.outputs[0], mix.inputs[2]), (mix.outputs[0], g.nodes['Material Output'].inputs['Surface'])): g.links.new(a, b_)
    return m


def build(): offer('For the Human eye and Tear line', sclera(), iris(), cornea(), black(), water())
