"""Makes the Can print materials: made-up drink can designs, printed over bare metal. The materials use no pictures. Change the settings in LOOKS."""
from shades import family, lift, scratches

NAME = 'Can print'
SETTINGS = (('Main colour', 'Color', (.16, .008, .012, 1)), ('Second colour', 'Color', (.85, .72, .46, 1)), ('Third colour', 'Color', (.80, .32, .03, 1)), ('Design', 'Float', 0., 4.), ('Small print', 'Float', 1.), ('Shows metal', 'Float', .75), ('Scuffs', 'Float', .35))
#        name: main colour, second colour, third colour, design (0 waves, 1 fruit slice, 2 rays, 3 bands, 4 plain), small print
LOOKS = {'Cola can print': ((.150, .010, .018), (.840, .700, .440), (.760, .270, .030), 0., 1.),
         'Diet cola can print': ((.690, .700, .710), (.150, .010, .018), (.330, .335, .345), 0., 1.),
         'Orange can print': ((.880, .220, .010), (.960, .560, .060), (.930, .860, .640), 1., 1.),
         'Lemon-lime can print': ((.020, .250, .060), (.760, .820, .090), (.900, .930, .680), 1., 1.),
         'Grape can print': ((.120, .020, .230), (.330, .110, .520), (.780, .700, .860), 2., 1.),
         'Root beer can print': ((.105, .040, .014), (.780, .620, .360), (.420, .190, .050), 3., 1.),
         'White can lettering': ((.860, .855, .840), (.86, .86, .84), (.86, .86, .84), 4., 0., 0.),
         'Dark can lettering': ((.150, .010, .018), (.15, .01, .02), (.15, .01, .02), 4., 0., .3)}


def body(q, gi, at, p, uv):
    M = q.m; x = q.N('ShaderNodeSeparateXYZ'); q.put(uv, x.inputs[0]); u, v = x.outputs[0], x.outputs[1]; less, more = (lambda a, b: M('LESS_THAN', a, b)), (lambda a, b: M('GREATER_THAN', a, b)); ab = lambda a: M('ABSOLUTE', a); E = .00006
    step = lambda a, b: q.ramp(a, q.add(b, -E), q.add(b, E)); band = lambda t, lo, hi: q.mul(step(t, lo), q.add(1., q.mul(step(t, hi), -1.))); part = lambda a, b: q.mul(q.add(a, -.5), b); one, two, three = gi['Main colour'], gi['Second colour'], gi['Third colour']; dist = lambda cu, cv: M('SQRT', q.add(M('POWER', ab(q.add(u, -cu)), 2.), M('POWER', ab(q.add(v, -cv)), 2.)))
    # waves: three ribbons that wind once round the can. The map is in metres, with the middle of the front at 0
    w = q.add(v, q.mul(M('SINE', q.add(q.mul(u, 30.2), .6)), -.013)); a = q.mix(band(w, .0300, .0425), one, two); a = q.mix(band(w, .0450, .0480), a, three); a = q.mix(band(w, .0262, .0276), a, two); a = q.mix(band(v, .0985, .0997), a, two)
    # a slice of fruit on each side
    b = one
    for side in (0., .104, -.104):
        d = dist(side, .046); ang = M('ARCTAN2', q.add(v, -.046), q.add(u, -side)); seg = ab(q.add(M('FRACT', q.mul(ang, 10. / 6.28318)), -.5)); gap = q.mul(q.add(.5, q.mul(seg, -1.)), d, .628); juice = q.add(.92, q.mul(q.noise(uv, (900., 900., 1.), 2.), .16)); flesh = q.mul(band(d, .0035, .0245), step(gap, .00065)); c = q.mix(step(d, .0300), three, two); c = q.mix(q.mul(step(d, .0278), less(d, .0300)), three, two); c = q.mix(flesh, c, q.mix(q.mul(q.noise(uv, (420., 420., 1.), 3.), .35), two, three)); b = q.mix(q.add(1., q.mul(step(d, .0300), -1.)), b, c)
    # rays
    ang = M('ARCTAN2', q.add(v, -.056), M('SINE', q.mul(u, 30.2))); r_ = q.ramp(M('SINE', q.mul(M('ARCTAN2', q.add(v, -.056), q.mul(M('SINE', q.mul(u, 30.2)), .033)), 18.)), -.03, .03); c = q.mix(q.mul(r_, q.ramp(dist(0., .056), .008, .05)), one, two); c = q.mix(band(v, .0140, .0152), c, three); c = q.mix(band(v, .0985, .0997), c, three)
    # bands, with an oval badge
    oval = M('SQRT', q.add(M('POWER', q.mul(ab(M('SINE', q.mul(u, 15.1))), 1. / .0335 * .0331 * 2.), 2.), M('POWER', q.mul(ab(q.add(v, -.060)), 1. / .021), 2.))); e = one
    for lo, hi, col in ((.0170, .0215, two), (.0232, .0242, three), (.0940, .0985, two), (.0913, .0923, three)): e = q.mix(band(v, lo, hi), e, col)
    e = q.mix(q.mul(less(oval, 1.), more(oval, .93)), e, two); e = q.mix(less(oval, .93), e, three)
    pic = gi['Design']; col = q.mix(more(pic, .5), a, b); col = q.mix(more(pic, 1.5), col, c); col = q.mix(more(pic, 2.5), col, e); col = q.mix(more(pic, 3.5), col, one)
    # small print on the back: a table of facts, rows of tiny words and a bar code
    U = q.add(M('FLOORED_MODULO', q.add(u, -.030), .208), 0.)   # runs from the right of the front round the back
    def words(u0, u1, v0, v1, row, size):
        k = M('FLOOR', q.mul(q.add(v, -v0), 1. / row)); f = M('FRACT', q.mul(q.add(v, -v0), 1. / row)); c = q.N('ShaderNodeCombineXYZ'); q.put(q.mul(U, 1. / size), c.inputs[0]); q.put(k, c.inputs[1]); wn = q.N('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); fl = q.N('ShaderNodeVectorMath', operation='FLOOR'); q.put(c.outputs[0], fl.inputs[0]); q.put(fl.outputs[0], wn.inputs['Vector']); letter = q.mul(more(wn.outputs['Value'], .12), less(M('FRACT', q.mul(U, 1. / size)), .74), more(q.noise(c.outputs[0], (.16, 9., 1.), 1.), .47)); return q.mul(band(U, u0, u1), band(v, v0, v1), more(f, .38), letter)
    ink = q.mix(more(pic, .5), two, three); box = q.mul(band(U, .1100, .1340), band(v, .0300, .0820)); inner = q.mul(band(U, .1106, .1334), band(v, .0306, .0814)); rule = q.mul(inner, less(M('FRACT', q.mul(v, 1. / .0052)), .06)); tiny = words(.1114, .1326, .0310, .0810, .00130, .00052); small = q.cl(q.add(q.mul(box, q.add(1., q.mul(inner, -1.))), rule, q.mul(inner, tiny), words(.0105, .0335, .0420, .0700, .00170, .00065)))
    code = q.mul(band(U, .0060, .0380), band(v, .0160, .0320)); c = q.N('ShaderNodeCombineXYZ'); q.put(M('FLOOR', q.mul(U, 1. / .00033)), c.inputs[0]); wn = q.N('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); q.put(c.outputs[0], wn.inputs['Vector']); bars = q.mul(less(wn.outputs['Value'], .47), band(U, .0090, .0350), band(v, .0180, .0320)); sp = gi['Small print']; col = q.mix(q.mul(small, sp), col, ink); col = q.mix(q.mul(code, sp), col, q.mix(bars, (.82, .82, .80), (.010, .010, .011)))
    # printing, varnish and rubbed places
    mid, fine = q.noise(p, 120., 4., .6), q.noise(p, 1500., 2.); scuff = q.mul(q.cl(q.add(q.mul(scratches(q, p, (((20., 1500.), .1, .72), ((1200., 22.), .3, .72))), .7), q.mul(q.ramp(q.add(at['wear'], part(mid, .6)), .55, .85), 1.))), gi['Scuffs']); col = q.mix(q.mul(scuff, .8), col, (.80, .80, .80)); dirt = q.cl(q.add(q.mul(at['cavity'], .5), q.mul(at['grime'], mid))); col = q.mix(dirt, col, (.03, .026, .021))
    metal = q.cl(q.add(q.mul(gi['Shows metal'], q.add(1., q.mul(code, sp, -1.))), q.mul(scuff, .4), q.mul(dirt, -.8))); rough = q.cl(q.add(.26, part(mid, .06), q.mul(scuff, .10), q.mul(dirt, .3)))
    return col, metal, rough, lift(q, q.add(q.mul(fine, .0000006), q.mul(scuff, -.000003))), q.cl(q.add(.8, q.mul(scuff, -.7), q.mul(dirt, -.6)))


def finish(m, b): b.inputs['Coat Roughness'].default_value = .06


def build(): family(NAME, SETTINGS, LOOKS, ('Base Color', 'Metallic', 'Roughness', 'Normal', 'Coat Weight'), body, ('wear', 'cavity', 'grime'), finish=finish)
