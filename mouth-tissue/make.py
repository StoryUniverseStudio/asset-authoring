"""Builds the materials of the Teeth and Tongue."""
from human.files import offer
from human.shading import attr, colour, start, value, wet
from human.sums import X

NAME = 'Mouth tissue'


def enamel():   # yellower at the root, clearer at the biting edge
    m, q, b = start('Enamel'); at = q.node('ShaderNodeVectorMath', {0: q.node('ShaderNodeTexCoord', (), 'Object'), 'Scale': 1000.}, operation='SCALE'); tip = X(q, attr(q, 'tip')); white = value(q, 'Whiteness'); root = q.ramp(tip, .5, .05); edge = q.ramp(tip, .80, 1.); mottle = (q.noise(at, .45, 3.) - .5) * .10; stain = 1. - white
    q.put(colour(q, .78 + .08 * white - .07 * root - .10 * edge + mottle, .68 + .13 * white - .13 * root * (.4 + stain) - .07 * edge + mottle, .50 + .26 * white - .20 * root * (.4 + stain) + .01 * edge + mottle), b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value = .55; b.inputs['Subsurface Radius'].default_value = (1., .75, .5); b.inputs['Subsurface Scale'].default_value = .0009; b.inputs['Roughness'].default_value = .3; x, y, z = q.split(at); wet(b, q, .05 * q.noise(q.xyz(x * .5, y * .5, z * 1.6), 1., 2.)); return m
def tissue(name, r, g_, b_, bumps):
    m, q, b = start(name); at = q.node('ShaderNodeVectorMath', {0: q.node('ShaderNodeTexCoord', (), 'Object'), 'Scale': 1000.}, operation='SCALE'); n = (q.noise(at, .22, 3.) - .5) * .5 + 1.; q.put(colour(q, r * n, g_ * n * n, b_ * n * n), b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value = .8; b.inputs['Subsurface Radius'].default_value = (1., .3, .2); b.inputs['Subsurface Scale'].default_value = .0016; b.inputs['Roughness'].default_value = .42; h = .05 * q.noise(at, .5, 2.); wet(b, q, h + .16 * q.ramp(q.cells(at, 1.15), .55, .15) if bumps else h); return m
gum = lambda: tissue('Gum', .56, .21, .19, False)
tongue = lambda: tissue('Tongue', .56, .24, .22, True)


def build(): offer('For the teeth and tongue', enamel(), gum(), tongue())
