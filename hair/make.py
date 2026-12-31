"""Builds the Hair material, which goes from pale to black, red or grey."""
from human.files import offer
from human.shading import start, value
from human.sums import X

NAME = 'Hair'


def hair():
    m, q, b = start('Hair'); g = m.node_tree; g.nodes.remove(b); h = g.nodes.new('ShaderNodeBsdfHairPrincipled'); h.model = 'CHIANG'; h.parametrization = 'MELANIN'; info = g.nodes.new('ShaderNodeHairInfo'); each = X(q, info.outputs['Random']); grey = q.math('LESS_THAN', each, value(q, 'Grey hair'))
    q.put(value(q, 'Hair tone') * (1. - .97 * grey) * (.88 + .24 * q.math('FRACT', each * 7.3)), h.inputs['Melanin']); q.put(value(q, 'Hair redness'), h.inputs['Melanin Redness']); h.inputs['Roughness'].default_value = .38; h.inputs['Radial Roughness'].default_value = .4; g.links.new(h.outputs[0], g.nodes['Material Output'].inputs['Surface']); return m


def build(): offer('Hair, from pale to black, red or grey', hair())
