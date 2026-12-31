"""Makes the Nylon webbing materials: the flat woven strap used on bags. The materials use no pictures. Change the settings in LOOKS."""
from shades import family, lift

NAME = 'Nylon webbing'
SETTINGS = (('Colour', 'Color', (.014, .014, .015, 1)), ('Yarn size', 'Float', .0011, .01), ('Fuzz', 'Float', .3), ('Fading', 'Float', .2))
LOOKS = {n + ' webbing': (c,) for n, c in {'Black': (.014, .014, .015), 'Navy': (.012, .020, .058), 'Grey': (.130, .134, .140), 'Red': (.300, .016, .016), 'Green': (.030, .070, .036)}.items()} | {'Black zip tape': ((.014, .014, .015), .00055), 'Grey zip tape': ((.130, .134, .140), .00055)}


def body(q, gi, at, p, uv):
    M = q.m; x = q.N('ShaderNodeSeparateXYZ'); q.put(uv, x.inputs[0]); K = M('DIVIDE', 1., gi['Yarn size']); u, v = q.mul(x.outputs[0], K, .5), q.mul(x.outputs[1], K); hump = lambda w: M('ABSOLUTE', M('SINE', q.mul(w, 3.14159))); part = lambda a, b: q.mul(q.add(a, -.5), b)
    col_ = M('FLOOR', v); shift = q.mul(M('FLOORED_MODULO', col_, 2.), .5); along = M('FRACT', q.add(u, shift)); yarn = q.mul(hump(v), M('POWER', M('SINE', q.mul(along, 3.14159)), .45)); fibre = q.noise(p, (900., 9000., 1.), 2.); wide, mid, fuzz = q.noise(p, 9., 3.), q.noise(p, 160., 3.), q.noise(p, 2600., 2.)   # each yarn floats over two others, in rows that take turns
    dirt = q.cl(q.add(q.mul(at['cavity'], .5), q.mul(at['grime'], q.add(.3, q.mul(mid, .8))))); col = q.mix(q.mul(q.add(1., q.mul(yarn, -1.)), .75), gi['Colour'], (0., 0., 0.)); col = q.mix(q.cl(q.mul(gi['Fading'], q.add(q.mul(wide, .5), q.mul(at['wear'], .9), .05), .55)), col, (.30, .295, .29)); col = q.mix(q.mul(gi['Fuzz'], q.ramp(fuzz, .55, .8), .10), col, (.5, .5, .5)); col = q.mix(dirt, col, (.075, .066, .056))
    return col, q.cl(q.add(.46, part(mid, .15), q.mul(at['wear'], .2), q.mul(dirt, .3))), lift(q, q.add(q.mul(yarn, gi['Yarn size'], .22), q.mul(fibre, .000012), q.mul(fuzz, gi['Fuzz'], .00001))), q.add(.15, q.mul(gi['Fuzz'], .4))


def build(): family(NAME, SETTINGS, LOOKS, ('Base Color', 'Roughness', 'Normal', 'Sheen Weight'), body)
