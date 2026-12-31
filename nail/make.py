"""Builds the Nail material for fingernails and toenails. It reads the values that Hand detail and Foot detail store."""
from human.files import offer
from human.shading import attr, colour, start, value
from human.sums import X

NAME = 'Nail'


NAIL = {'Tone': .22, 'Shine': .5}   # settings the object must have
def nail(name='Nail'):
    m, q, b = start(name); V = {k: value(q, k) for k in NAIL}; end, moon, across, old = (X(q, attr(q, k)) for k in ('nail end', 'nail moon', 'nail across', 'old')); at = X(q, attr(q, 'rest', 'Vector'))
    cloud = (q.noise(at, .35, 2.) - .5) * 2.; bed = 1. - .55 * end; pink = bed * (.44 - .12 * moon + .08 * cloud) * (1. - .25 * old); dark = V['Tone'] * (.22 + .38 * bed) + .05 * old
    e = lambda c, km, kb: c * q.math('EXPONENT', -(dark * km + pink * kb)); q.put(colour(q, e(.86, 1.5, .18), e(.70, 2.0, .78), e(.56 - .04 * old, 2.4, .72)), b.inputs['Base Color'])
    b.subsurface_method = 'RANDOM_WALK'; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (1., .4, .25); b.inputs['Subsurface Scale'].default_value = .0005; b.inputs['IOR'].default_value = 1.5
    q.put(.52 - .30 * V['Shine'] + .10 * old + .03 * cloud, b.inputs['Roughness']); ridge = q.math('SINE', across * 34. + cloud * 1.5) * (.004 + .010 * old)
    q.put(q.node('ShaderNodeBump', {'Strength': 1., 'Distance': .001, 'Height': ridge}), b.inputs['Normal']); return m


def build(): offer('Fingernails and toenails for the Human body', nail())
