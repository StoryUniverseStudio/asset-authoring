"""Makes the Foam rubber materials: fine, springy foam with tiny closed bubbles, as under mouse mats and in seals, bare or faced with thin knitted cloth. No pictures are used."""
import math
from shades import family, lift

NAME = 'Foam rubber'
#        name: colour, how open the bubbles look, dust, cloth
LOOKS = {'Black foam rubber': ((.018, .018, .019), .55, .25), 'Grey foam rubber': ((.115, .117, .120), .50, .20), 'Blue foam rubber': ((.025, .070, .200), .50, .20),
         'Navy cloth on foam': ((.012, .022, .070), .30, .15, 1.), 'Black cloth on foam': ((.014, .014, .015), .30, .15, 1.), 'Grey cloth on foam': ((.140, .142, .148), .30, .15, 1.)}


def build():
    def body(q, gi, at, p, uv):
        cell = q.noise(p, 1500., 2., .5); coarse = q.noise(p, 420., 3., .55); pit = q.mul(q.ramp(cell, .52, .70), q.add(.45, q.mul(coarse, .9)), gi['Bubbles']); rub = q.mul(at['wear'], q.ramp(q.noise(p, 160., 4.), .30, .65)); dust = q.cl(q.mul(q.add(gi['Dust'], at['cavity'], at['grime']), q.ramp(q.noise(p, 70., 5., .65), .38, .78), .55))
        # the cloth: rows of stitches 0.45 mm apart, each a pair of slanted threads
        s = q.N('ShaderNodeSeparateXYZ'); q.put(uv, s.inputs[0]); x, y = q.mul(s.outputs[0], math.tau / .00045), q.mul(s.outputs[1], math.tau / .00034); wale = q.m('ABSOLUTE', q.m('SINE', q.mul(x, .5))); loop = q.add(.5, q.mul(.5, q.m('SINE', q.add(y, q.mul(wale, 2.4))))); knit = q.mul(q.add(.35, q.mul(wale, .65)), q.add(.55, q.mul(loop, .45))); C = gi['Cloth']
        bare = q.mix(q.mul(pit, .55), gi['Colour'], (0., 0., 0.)); cloth = q.mix(q.mul(q.add(1., q.mul(knit, -1.)), .55), gi['Colour'], (0., 0., 0.)); col = q.mix(C, bare, cloth); col = q.mix(q.mul(rub, .20), col, (.30, .29, .27)); col = q.mix(q.mul(dust, .14), col, (.42, .39, .34))
        high = q.add(q.mul(q.add(q.mul(pit, -.00006), q.mul(coarse, .00003)), q.add(1., q.mul(C, -1.))), q.mul(C, knit, .00005)); return col, q.cl(q.add(.80, q.mul(dust, .12), q.mul(rub, -.10), q.mul(C, .10))), lift(q, high), q.add(.06, q.mul(dust, .2), q.mul(C, -.02))
    family(NAME, [('Colour', 'Color', (.018, .018, .019, 1)), ('Bubbles', 'Float', .55), ('Dust', 'Float', .25), ('Cloth', 'Float', 0.)], LOOKS, ('Base Color', 'Roughness', 'Normal', 'Sheen Weight'), body)
