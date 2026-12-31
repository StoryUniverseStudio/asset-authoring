"""Builds the Skin material. It reads only surface values, such as rest, lips and cavity."""
from human.files import offer
from human.shading import attr, colour, start, value
from human.sums import X

NAME = 'Skin'


SKIN = {'Tone': .22, 'Warmth': .5, 'Shine': .5, 'Pores': 1., 'Redness': .5, 'Blemishes': .5}   # settings the object must have
def skin(name='Skin'):
    m, q, b = start(name); V = {k: value(q, k) for k in SKIN}
    at = X(q, attr(q, 'rest', 'Vector')); lips, flush, oil, cavity, shade, old, thin = (X(q, attr(q, k)) for k in ('lips', 'flush', 'oil', 'cavity', 'shade', 'old', 'thin')); inside = X(q, attr(q, 'inside')); pale = X(q, attr(q, 'pale')); wob = lambda size, d=2., k=0.: (q.noise(q.node('ShaderNodeVectorMath', (at, (k, k, k)), operation='ADD'), 1. / size, d) - .5) * 2.
    # colour: melanin and blood each hold back some of the light
    spots = q.ramp(q.cells(at, 1. / 5.5, out=0, Randomness=1.), .16, .07) * q.ramp(wob(16., 1., 40.), .0, .5); freckle = q.ramp(q.cells(at, 1. / 2.6), .2, .08) * q.ramp(wob(20., 1., 80.), .1, .6) * (1. - lips)
    liver = q.ramp(q.cells(at, 1. / 7.), .42, .22) * q.ramp(wob(26., 2., 120.), -.05, .35) * (.6 + .5 * wob(2., 2., 130.)); mel = (1. - .62 * pale) * (old * (1. - lips) * (.16 * liver + .08 * wob(9., 3., 140.)) + V['Tone'] * (1. + .16 * wob(22.) + .16 * wob(2.2, 3., 9.)) + .13 * shade + V['Blemishes'] * (.13 * freckle + .05 * spots)) + (.05 + .22 * V['Tone'] * pale) * cavity
    blood = V['Redness'] * (.25 + .5 * old * q.most(wob(5., 4., 150.), 0.) + 1.2 * flush + .5 * wob(7., 3., 20.) + .3 * wob(1.6, 2., 30.)) + .12 * shade + .22 * cavity + V['Blemishes'] * .7 * spots; blood = q.most(blood, 0.) * (1. - lips) + lips * (1.7 + .3 * wob(2.5, 2., 50.)) + inside * 1.6
    e = lambda c, km, kb: c * q.math('EXPONENT', -(mel * km + blood * kb)); col = colour(q, e(.92, 2.1, .10), e(.69 - .02 * V['Warmth'], 2.5, .46), e(.58 - .10 * V['Warmth'], 2.75, .40)); q.put(col, b.inputs['Base Color'])
    b.subsurface_method = 'RANDOM_WALK_SKIN'; b.inputs['Subsurface Weight'].default_value = 1.; b.inputs['Subsurface Radius'].default_value = (1., .36, .2); b.inputs['Subsurface Scale'].default_value = .0016; b.inputs['IOR'].default_value = 1.4
    # shine: uneven, as oil and the fine relief are
    q.put(.64 - .20 * V['Shine'] - .42 * inside - .13 * oil * V['Shine'] - .10 * lips + .07 * cavity + .09 * wob(1.3, 3., 60.) + .04 * wob(9., 2., 70.), b.inputs['Roughness'])
    q.put(q.least(.01 + .24 * oil * V['Shine'] * 2. + .30 * lips, 1.), b.inputs['Coat Weight']); q.put(.36 - .05 * lips, b.inputs['Coat Roughness']); b.inputs['Coat IOR'].default_value = 1.4
    # relief in millimetres: pores, the net of fine lines between them, and grain
    warp = q.node('ShaderNodeVectorMath', (at, q.node('ShaderNodeVectorMath', {0: q.node('ShaderNodeTexNoise', {'Vector': at, 'Scale': 1.1}, 'Color'), 'Scale': .5}, operation='SCALE')), operation='ADD')
    size = q.node('ShaderNodeTexVoronoi', {'Vector': warp, 'Scale': .95}, 'Color'); pit = q.ramp(q.cells(warp, .95), .30, .02) * (.35 + .9 * q.split(size)[0]); net = q.ramp(q.cells(warp, 1.9, 'DISTANCE_TO_EDGE'), .0, .16); fine = q.ramp(q.cells(warp, 4.2, 'DISTANCE_TO_EDGE'), .0, .2)
    face = (1. - lips) * (1. - inside) * (1. - .82 * thin) * (1. - .6 * q.ramp(q.abs(q.split(at)[0]), 42., 62.)); h = V['Pores'] * face * ((.022 + .026 * oil) * net + (.010 + .010 * oil) * fine - (.075 + .15 * oil + .07 * flush) * pit) + .006 * wob(.35, 2.) + lips * .012 * q.ramp(q.cells(at, 1.5, 'DISTANCE_TO_EDGE'), .0, .2)
    q.put(q.node('ShaderNodeBump', {'Strength': 1., 'Distance': .001, 'Height': h}), b.inputs['Normal']); return m


def build(): offer('Skin for the Human body', skin())
