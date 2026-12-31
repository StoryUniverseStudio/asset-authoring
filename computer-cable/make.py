"""Builds the Computer cable node group: a thin cable with computer plugs, that can follow a curve."""
import math
from shapes import boole, boxer, common, end, end_on, group, join, lathe, new, ready, rubbed, shift, smooth, swap, tube

NAME = 'Computer cable'
MATERIALS = {'Cover': ((0.02, 0.02, 0.02), 0, 0.6), 'Metal': ((0.6, 0.6, 0.6), 1, 0.3), 'Insert': ((0.05, 0.12, 0.3), 0, 0.2)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Computer cable'); d = 'DISTANCE'
    first = S(None, 'Start', 'Menu', tip='What is on the near end'); last = S(None, 'End', 'Menu', tip='What is on the far end'); path_ = S(None, 'Route', 'Menu', tip='Straight, or along the curve of its own object'); S(None, 'Length', 'Float', 1., .1, 10., d, 'For a straight cable'); S(None, 'Thickness', 'Float', .0036, .0015, .010, d)
    menu = common(I, S, ('Cover', 'Metal', 'Insert'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    names = ('Plain', 'USB', 'Monitor', 'Round', 'USB square', 'Audio'); a = q.choose('Start', names); b = q.choose('End', names); way = q.choose('Route', ('Straight', 'Curve')); first.default_value = 'Plain'; last.default_value = 'USB'; path_.default_value = 'Straight'; r = mul(gi['Thickness'], .5); sides = fine(36., 18., 8.)
    straight = smooth(q, [(0., 0., 0.), (mul(gi['Length'], .33), 0., 0.), (mul(gi['Length'], .67), 0., 0.), (gi['Length'], 0., 0.)], fine(120., 40., 12.)); dom = q.N('GeometryNodeAttributeDomainSize', component='CURVE'); q.L(gi['Geometry'], dom.inputs[0]); own = q.N('GeometryNodeResampleCurve'); own.inputs['Mode'].default_value = 'Length'; q.L(gi['Geometry'], own.inputs[0]); q.L(fine(.0035, .007, .025), own.inputs['Length']); curve = swap(q, mul(q.gt(way, .5), q.gt(dom.outputs['Point Count'], 1.)), straight, own.outputs[0]); wire = q.paint(tube(q, curve, r, fine(16., 9., 5.)), 'Cover')
    neck = q.paint(lathe(q, [(0., .004), (1.5, .004), (1.5, -.002)] + [v for k in range(4) for v in ((1.42 - .06 * k, -.0025 - .0030 * k), (1.15, -.0032 - .0030 * k), (1.15, -.0044 - .0030 * k))] + [(1.05, -.0155), (0., -.0155)], r, sides), 'Cover')
    usb = join(q, neck, box((-.0080, .0080), (-.0042, .0042), (0., .0260), .0020, 'Cover'), boole(q, box((-.0060, .0060), (-.00225, .00225), (.0250, .0445), .0004, 'Metal'), [box((-.0055, .0055), (-.0018, .0018), (.0300, .06), 0., 'Metal')]), box((-.0052, .0052), (.0002, .0016), (.0290, .0438), .0001, 'Insert'))
    screw = lambda x: join(q, q.paint(shift(q, lathe(q, [(0., .0350), (.90, .0350), (1., .0342), (1., .0120), (.90, .0112), (0., .0112)], .0033, sides), x, 0., 0.), 'Cover'), q.paint(shift(q, lathe(q, [(0., .0410), (.8, .0410), (1., .0400), (1., .0340), (0., .0340)], .0014, sides), x, 0., 0.), 'Metal'))
    vga = join(q, neck, box((-.0110, .0110), (-.0070, .0070), (0., .0330), .0030, 'Cover'), box((-.0158, .0158), (-.0062, .0062), (.0320, .0340), .0006, 'Metal'), boole(q, box((-.0082, .0082), (-.0040, .0040), (.0330, .0398), .0016, 'Metal'), [box((-.0077, .0077), (-.0035, .0035), (.0345, .05), .0012, 'Metal')]), box((-.0076, .0076), (-.0034, .0034), (.0340, .0362), .0010, 'Insert'), screw(-.0135), screw(.0135))
    din = join(q, neck, q.paint(lathe(q, [(0., .0200), (.96, .0200), (1., .0190), (1., .0030), (.90, 0.), (0., 0.)], .0062, sides), 'Cover'), q.paint(lathe(q, [(0., .0215), (.86, .0215), (.86, .0275), (1., .0275), (1., .0190), (0., .0190)], .0045, sides), 'Metal'))
    square = join(q, neck, box((-.0056, .0056), (-.0052, .0052), (0., .0265), .0018, 'Cover'), boole(q, box((-.0040, .0040), (-.00365, .00365), (.0255, .0385), .0008, 'Metal'), [box((-.0036, .0036), (-.00325, .00325), (.0285, .05), .0005, 'Metal')]), box((-.0027, .0027), (-.0014, .0014), (.0280, .0375), .0003, 'Insert'))
    plug = join(q, neck, q.paint(lathe(q, [(0., .0190), (.60, .0190), (.66, .0184), (.70, .0168), (.96, .0160), (1., .0150), (1., .0022), (.90, 0.), (0., 0.)], .0042, sides), 'Cover'), q.paint(lathe(q, [(0., .0332), (.45, .0329), (.80, .0315), (.96, .0299), (.70, .0286), (.72, .0279), (.98, .0274), (.98, .0186), (0., .0186)], .00175, sides), 'Metal'), *[q.paint(lathe(q, [(0., z + .0006), (1.01, z + .0006), (1.01, z), (0., z)], .00175, sides), 'Cover') for z in (.0236, .0262)])
    def fit(which): return swap(q, q.gt(which, .5), None, swap(q, q.gt(which, 1.5), usb, swap(q, q.gt(which, 2.5), vga, swap(q, q.gt(which, 3.5), din, swap(q, q.gt(which, 4.5), square, plug)))))
    geo = rubbed(q, join(q, wire, end_on(q, fit(a), curve, 0), end_on(q, fit(b), curve, 1)), gi['Edge wear'])
    end(q, geo); return g
