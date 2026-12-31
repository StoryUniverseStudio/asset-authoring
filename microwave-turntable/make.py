"""Builds the Microwave turntable node group: the glass plate, or the ring on wheels that it turns on."""
import math
from shapes import along, common, end, group, join, lathe, new, ready, rubbed, spin, swap

NAME = 'Microwave turntable'
MATERIALS = {'Glass': ((.75, .85, .82), 0, .05), 'Ring': ((.7, .7, .68), 0, .4)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; part = S(None, 'Part', 'Menu', tip='The plate and its ring are separate pieces'); S(None, 'Diameter', 'Float', .255, .15, .45, d, 'Of the plate. The ring goes with it'); S(None, 'Wheel height', 'Float', .014, .008, .03, d, 'From the floor to the bottom of the plate')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); pick = q.choose('Part', ('Plate', 'Ring')); part.default_value = 'Plate'; r, h = mul(gi['Diameter'], .5), gi['Wheel height']; n = fine(160., 64., 24.)
    plate = q.paint(lathe(q, [(0., .0046), (.55, .0046), (.80, .0047), (.86, .0052), (.92, .0074), (.965, .0106), (.982, .0119), (.992, .0123), (.999, .0120), (1., .0113), (.996, .0104), (.972, .0068), (.930, .0026), (.900, .0009), (.870, .0002), (.84, 0.), (0., 0.)], r, n), 'Glass')
    rr = mul(r, .70); z = mul(h, .5); t = mul(h, .20); ring = q.paint(lathe(q, [(.975, sub(z, t)), (.965, sub(z, mul(t, .7))), (.965, add(z, mul(t, .7))), (.975, add(z, t)), (1.025, add(z, t)), (1.035, add(z, mul(t, .7))), (1.035, sub(z, mul(t, .7))), (1.025, sub(z, t)), (.975, sub(z, t))], rr, n), 'Ring'); wheels = []
    for k in range(3): w = q.paint(along(q, lathe(q, [(0., .0045), (.80, .0045), (.95, .0038), (1., .0028), (1., -.0028), (.95, -.0038), (.80, -.0045), (0., -.0045)], z, fine(48., 24., 10.)), 'x', add(mul(rr, 1.035), .0052), 0., z), 'Ring'); wheels.append(spin(q, w, (0., 0., 1.), k * 2 * math.pi / 3 + .3))
    end(q, rubbed(q, swap(q, pick, plate, join(q, ring, *wheels)), gi['Edge wear'])); return g
