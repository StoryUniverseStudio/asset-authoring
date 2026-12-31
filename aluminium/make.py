"""Makes the Aluminium materials. The materials use no pictures. Change the settings in LOOKS."""
from shades import family, lift, scratches

NAME = 'Aluminium'
SETTINGS = (('Colour', 'Color', (.90, .905, .91, 1)), ('Roughness', 'Float', .20), ('Rolling lines', 'Float', .5), ('Scuffs', 'Float', .4), ('Dulling', 'Float', .1))
#        name: colour, roughness, rolling lines, scuffs, dulling
LOOKS = {'Bright aluminium': ((.900, .905, .910), .17, .45, .35, .05),
         'Brushed aluminium': ((.860, .865, .870), .27, 1., .30, .10),
         'Dull aluminium': ((.700, .705, .710), .38, .50, .60, .60)}


def body(q, gi, at, p, uv):
    part = lambda a, b: q.mul(q.add(a, -.5), b); mid, fine, wide = q.noise(p, 110., 4., .6), q.noise(p, 1100., 3.), q.noise(p, 17., 3.); lines = q.add(q.mul(q.noise(p, (9., 2600., 1.), 3.), .6), q.mul(q.noise(p, (22., 900., 1.), 2.), .4)); roll = q.mul(part(lines, 2.), gi['Rolling lines'])
    scuff = q.mul(q.cl(q.add(scratches(q, p, (((16., 1500.), .06, .70), ((30., 1300.), -.35, .70), ((1100., 26.), .25, .70))), q.mul(q.ramp(at['wear'], .2, .8), q.ramp(q.add(lines, part(fine, .5)), .42, .62), .7))), gi['Scuffs']); dull = q.mul(gi['Dulling'], q.ramp(q.add(wide, part(mid, .5)), .25, .75))   # a thin grey skin of oxide
    dirt = q.cl(q.add(q.mul(at['cavity'], .6), q.mul(at['grime'], q.add(.25, q.mul(mid, .9))))); col = q.mix(q.mul(dull, .45), gi['Colour'], (.46, .465, .47)); col = q.mix(q.mul(scuff, .35), col, (.95, .95, .95)); col = q.mix(q.cl(q.mul(q.add(part(mid, .4), part(wide, .4), .04), .6)), col, (0., 0., 0.)); col = q.mix(dirt, col, (.030, .026, .021))
    rough = q.cl(q.add(gi['Roughness'], part(wide, .08), part(mid, .06), q.mul(roll, .10), q.mul(scuff, .12), q.mul(dull, .22), q.mul(dirt, .30), q.mul(at['damp'], -.08)))
    return col, q.cl(q.add(1., q.mul(dull, -.25), q.mul(dirt, -.8))), rough, lift(q, q.add(q.mul(roll, .0000016), q.mul(scuff, -.0000022), q.mul(part(mid, 1.), .0000035)))


def build(): family(NAME, SETTINGS, LOOKS, ('Base Color', 'Metallic', 'Roughness', 'Normal'), body)
