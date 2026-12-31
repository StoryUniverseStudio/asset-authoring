"""Builds the Alarm clock node group: a plug-in clock radio with glowing digits, of the kind sold from the 1980s to the 2000s."""
import math
from shapes import boole, boxer, common, end, group, join, lathe, new, plate, ready, rubbed, shift, swap

NAME = 'Alarm clock'
MATERIALS = {'Case': ((.03, .03, .032), 0, .45), 'Buttons': ((.16, .16, .165), 0, .45), 'Trim': ((.008, .008, .008), 0, .6), 'Window': ((.012, .006, .006), 0, .08), 'Digits': ((1., .03, .01), 0, .3), 'Unlit': ((.02, .015, .015), 0, .1), 'Print': ((.75, .75, .72), 0, .5), 'Button print': ((.02, .02, .02), 0, .5), 'Window print': ((.75, .75, .72), 0, .5)}   # socket: (base colour, metallic, roughness), plain placeholders only
BARS = (63, 6, 91, 79, 102, 109, 125, 7, 127, 111, 0)   # which of the seven bars are lit for 0 to 9, and for nothing


def text(q, words, size, mat):   # flat letters, facing up, with their middle at the origin
    s = q.N('GeometryNodeStringToCurves'); s.inputs['String'].default_value = words; q.put(size, s.inputs['Size'])
    for n, v in (('Align X', 'Center'), ('Align Y', 'Middle')): s.inputs[n].default_value = v
    r = q.N('GeometryNodeRealizeInstances'); q.L(s.outputs[0], r.inputs[0]); f = q.N('GeometryNodeFillCurve'); q.L(r.outputs[0], f.inputs['Curve']); return q.paint(f.outputs[0], mat)


def many(q, corners, count):   # flat shapes, and the number of each one
    c = q.N('GeometryNodeMeshCircle', fill_type='NGON'); c.inputs['Vertices'].default_value = corners; c.inputs['Radius'].default_value = 1.; d = q.N('GeometryNodeDuplicateElements', domain='FACE'); q.L(c.outputs[0], d.inputs['Geometry']); d.inputs['Amount'].default_value = count; return d.outputs['Geometry'], d.outputs['Duplicate Index']


def build():
    g, I, S = group(NAME); d = 'DISTANCE'
    S(None, 'Hour', 'Int', 7, 0, 23, tip='From 0 to 23, so 13 shows 1 with the PM light on'); S(None, 'Minute', 'Int', 0, 0, 59); S(None, '24 hour', 'Bool', False, tip='Shows 13:00 instead of 1:00 with the PM light'); S(None, 'Alarm light', 'Bool', True); S(None, 'Display on', 'Bool', True)
    S(None, 'Width', 'Float', .2, .13, .3, d); S(None, 'Depth', 'Float', .13, .08, .2, d); S(None, 'Height', 'Float', .07, .045, .12, d); S(None, 'Digit height', 'Float', .023, .01, .06, d, 'Made smaller if the window is too small for it'); S(None, 'Lean', 'Float', .17, 0., .5, 'ANGLE', 'How far the front tilts back')
    S(None, 'Radio', 'Bool', True, tip='Tuning knob, volume wheel and speaker slots'); S(None, 'Dial', 'Float', .45, 0., 1., 'FACTOR', 'Where the tuning knob is turned to'); S(None, 'Labels', 'Bool', True)
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); sides = fine(96., 40., 16.); P = lambda *a: plate(q, *a, sides); neg = lambda v: mul(v, -1.); real = q.gt(1.5, q.lvl)
    hw, hd, H, radio = mul(gi['Width'], .5), mul(gi['Depth'], .5), gi['Height'], gi['Radio']; sx, sy = div(hw, .1), div(hd, .065); seam = mul(H, .15); over = lambda cx, w, cy, l: ((mul(sx, cx - w / 2), mul(sx, cx + w / 2)), (mul(sy, cy - l / 2), mul(sy, cy + l / 2)))
    # the case is a pan and a cover, with a dark gap between them. Nothing in front of the middle is made with `box`, because the front leans back at the end
    full = lambda e: ((add(neg(hw), e), sub(hw, e)), (add(neg(hd), e), sub(hd, e))); pan = P(*full(0.), (.002, sub(seam, .0003)), .009, .0025, .0004, 'Case'); core = P(*full(.0010), (.004, add(seam, .003)), .008, .0002, .0002, 'Trim'); cover = P(*full(0.), (add(seam, .0003), H), .009, .0004, .0055, 'Case')
    count = 17; slots = [box((mul(sx, -.064 + .0072 * i - .0013), mul(sx, -.064 + .0072 * i + .0013)), (mul(sy, .016), mul(sy, .050)), (sub(H, .0045), add(H, .004)), .0009, 'Trim') for i in range(count)]; cover = swap(q, mul(radio, real), cover, boole(q, cover, slots))
    feet = [shift(q, q.paint(lathe(q, [(0., .003), (1., .003), (1., .0005), (.92, 0.), (0., 0.)], .006, sides), 'Trim'), mul(hw, a * .8), mul(hd, b * .78), 0.) for a in (-1, 1) for b in (-1, 1)]
    top = lambda cx, w, cy, l, up, r, mat, e=.0006: P(*over(cx, w, cy, l), (sub(H, .001), add(H, up)), r, .0002, e, mat); rim = lambda cx, w, cy, l, r: top(cx, w + .0010, cy, l + .0010, .00012, r + .0005, 'Trim', .0001)
    keys = [rim(0., .094, -.0250, .019, .0045), top(0., .094, -.0250, .019, .0030, .0045, 'Buttons', .0012)]
    for x in (-.0375, -.0125, .0125, .0375): keys += [rim(x, .015, .0045, .0085, .0025), top(x, .015, .0045, .0085, .0018, .0025, 'Buttons', .0008)]
    keys += [rim(.0790, .0075, .0290, .0230, .0012), top(.0790, .0065, .0290 + .0072, .0075, .0024, .0010, 'Buttons')]
    # the window, and the four digits behind it
    front = lambda geo, x, z, out=0.: q.move(geo, q.xyz(add(q.sep(q.here())[0], x), sub(add(neg(hd), 0.), add(q.sep(q.here())[2], out)), add(q.sep(q.here())[1], z)))
    x0, x1 = add(neg(hw), .0085), sub(hw, add(.0085, mul(radio, .041))); z0, z1 = mul(H, .235), sub(H, mul(H, .125)); cx, cz, ww, wh = mul(add(x0, x1), .5), mul(add(z0, z1), .5), sub(x1, x0), sub(z1, z0); half = lambda v: (mul(v, -.5), mul(v, .5))
    window = [front(P(half(add(ww, .0012)), half(add(wh, .0012)), (-.001, .00015), .0036, .0001, .0001, 'Trim'), cx, cz), front(P(half(ww), half(wh), (-.001, .0009), .003, .0001, .0005, 'Window'), cx, cz)]
    dh = q.mn(gi['Digit height'], q.mn(mul(wh, .74), div(sub(ww, .034), 3.35))); tall = mul(dh, .88); wide = mul(dh, .44); thick = mul(dh, .125); gap = mul(dh, .028); mx_ = add(cx, .006)
    on, full24 = gi['Display on'], gi['24 hour']; hour = gi['Hour']; h12 = add(q.m('FLOORED_MODULO', add(hour, 11.), 12.), 1.); shown = sw(full24, h12, hour); tens = q.m('FLOOR', div(add(shown, .01), 10.)); first = sw(mul(sub(1., full24), q.lt(tens, .5)), tens, 10.); minute = gi['Minute']; m10 = q.m('FLOOR', div(add(minute, .01), 10.)); nums = [first, sub(shown, mul(tens, 10.)), m10, sub(minute, mul(m10, 10.))]
    geo, i = many(q, 6, 28); at = q.m('FLOOR', div(add(i, .01), 7.)); bar = q.m('ROUND', sub(i, mul(at, 7.))); lies = q.pick(bar, 1, 0, 0, 1, 0, 0, 1); bx = mul(q.pick(bar, 0, .5, .5, 0, -.5, -.5, 0), wide); bz = mul(q.pick(bar, .5, .25, -.25, -.5, -.25, .25, 0), tall); long = sub(sw(lies, mul(tall, .5), wide), gap)
    X, Y, Z = q.sep(q.here()); u = mul(q.m('SIGN', X), sub(mul(long, .5), mul(q.lt(q.ab(X), .75), thick, .5))); v = mul(q.m('SIGN', Y), q.gt(q.ab(Y), .1), thick, .5); lx, lz = add(bx, sw(lies, neg(v), u)), add(bz, sw(lies, u, v)); slant = .13
    number = q.pick(at, *nums); lit = q.m('FLOORED_MODULO', q.m('FLOOR', div(add(q.pick(number, *BARS), .01), q.pw(2., bar))), 2.); pos = q.xyz(add(lx, mul(lz, slant), mul(q.pick(at, -1.375, -.575, .575, 1.375), dh)), lz, 0.)
    kept = q.N('GeometryNodeCaptureAttribute', domain='FACE'); kept.capture_items.new('FLOAT', 'lit'); q.L(geo, kept.inputs[0]); q.put(mul(lit, on), kept.inputs['lit']); geo = q.move(kept.outputs[0], pos); X, Y, Z = q.sep(q.here()); geo = q.store(geo, 'UVMap', q.xyz(X, Y, 0.), 'FLOAT2', 'CORNER'); geo = q.paint(q.paint(geo, 'Unlit'), 'Digits', q.gt(kept.outputs['lit'], .5)); digits = front(geo, mx_, cz, .00094)
    # round lights: two between the hours and minutes, then PM and the alarm
    geo, i = many(q, 20, 4); lx0 = sub(add(x0, .0115), mx_); high = mul(wh, .24); on4 = mul(q.pick(i, 1, 1, mul(sub(1., full24), q.gt(hour, 11.5)), gi['Alarm light']), on); kept = q.N('GeometryNodeCaptureAttribute', domain='FACE'); kept.capture_items.new('FLOAT', 'lit'); q.L(geo, kept.inputs[0]); q.put(on4, kept.inputs['lit'])
    size = q.pick(i, mul(dh, .06), mul(dh, .06), .0011, .0011); X, Y, Z = q.sep(q.here()); geo = q.move(kept.outputs[0], q.xyz(add(mul(X, size), q.pick(i, mul(dh, .028), mul(dh, -.028), lx0, lx0)), add(mul(Y, size), q.pick(i, mul(dh, .21), mul(dh, -.21), high, neg(high))), 0.)); lights = front(q.paint(q.paint(geo, 'Unlit'), 'Digits', q.gt(kept.outputs['lit'], .5)), mx_, cz, .00094)
    # tuning knob on the front, with its scale, and the volume wheel on the side
    kx, kz, kr = sub(hw, .0262), cz, q.mn(.0135, mul(wh, .30)); turn = mul(sub(gi['Dial'], .5), -4.7); knob = q.paint(lathe(q, [(0., .0098), (.80, .0098), (.90, .0094), (.96, .0084), (1., .0018), (1., -.001), (0., -.001)], kr, fine(216., 72., 16.)), 'Buttons')
    X, Y, Z = q.sep(q.here()); ang = q.m('ARCTAN2', Y, X); r = q.m('SQRT', add(mul(X, X), mul(Y, Y))); rib = add(1., mul(q.gt(r, mul(kr, .93)), real, -.018, q.gt(q.m('SINE', add(mul(ang, 54.), .785)), 0.))); knob = q.move(knob, q.xyz(mul(X, rib), mul(Y, rib), Z)); mark = P(half(.0011), (mul(kr, .42), mul(kr, .84)), (.0095, .0099), .0004, .0001, .0001, 'Button print'); knob = join(q, knob, mark); X, Y, Z = q.sep(q.here()); c, s = q.m('COSINE', turn), q.m('SINE', turn); knob = q.move(knob, q.xyz(sub(mul(X, c), mul(Y, s)), add(mul(X, s), mul(Y, c)), Z))
    ticks, i = many(q, 4, 21); X, Y, Z = q.sep(q.here()); a = add(mul(sub(div(i, 20.), .5), -4.7), math.pi / 2); big = q.lt(q.m('FLOORED_MODULO', add(i, .1), 4.), .5); across, out = mul(sub(X, Y), .00013), add(mul(kr, 1.13), mul(add(X, Y, 1.), sw(big, .00045, .0008))); c, s = q.m('COSINE', a), q.m('SINE', a); ticks = q.paint(q.move(ticks, q.xyz(sub(mul(out, c), mul(across, s)), add(mul(out, s), mul(across, c)), .00006)), 'Print'); round_ = [ticks]
    for n in range(6): a = (n / 5 - .5) * -4.7 + math.pi / 2; round_.append(shift(q, text(q, str(88 + 4 * n), .0031, 'Print'), mul(kr, 1.13 + .30, math.cos(a)), mul(kr, 1.13 + .27, math.sin(a)), .00006))
    round_.append(shift(q, text(q, 'FM', .0030, 'Print'), 0., mul(kr, -1.36), .00006)); round_ = join(q, *round_)
    wheel = q.paint(lathe(q, [(0., .0021), (.90, .0021), (1., .0014), (1., -.0014), (.90, -.0021), (0., -.0021)], .0115, fine(192., 64., 16.)), 'Buttons'); X, Y, Z = q.sep(q.here()); r = q.m('SQRT', add(mul(X, X), mul(Y, Y))); rib = add(1., mul(q.gt(r, .0110), real, -.022, q.gt(q.m('SINE', add(mul(q.m('ARCTAN2', Y, X), 48.), .785)), 0.))); wz = mul(H, .60); wheel = shift(q, q.move(wheel, q.xyz(mul(X, rib), mul(Y, rib), Z)), sub(hw, .0072), mul(sy, .022), wz); slot = box((sub(hw, .001), add(hw, .00012)), (add(mul(sy, .022), -.0100), add(mul(sy, .022), .0100)), (sub(wz, .0030), add(wz, .0030)), .0001, 'Trim')
    tune = swap(q, radio, None, join(q, front(knob, kx, kz), wheel, slot))
    # printed words
    say = lambda w, x, y, s, up=0., mat='Print': shift(q, text(q, w, s, mat), mul(sx, x), mul(sy, y), add(H, up, .00006)); words = [say('SNOOZE', 0., -.0250, .0062, .0030, 'Button print')] + [say(w, x, -.0055, .0034) for w, x in (('HOUR', -.0375), ('MIN', -.0125), ('TIME', .0125), ('ALARM', .0375))] + [say('ON', .0885, .0362, .0030), say('OFF', .0890, .0218, .0030)]
    words += [front(text(q, w, .0030, 'Window print'), add(x0, .0115), add(cz, s, -.0036), .00094) for w, s in (('PM', high), ('ALARM', neg(high)))]; words = swap(q, mul(gi['Labels'], real), None, join(q, *words, swap(q, radio, None, front(round_, kx, kz))))
    outlet = q.paint(lathe(q, [(0., .003), (.75, .003), (1., .0022), (1., -.001), (0., -.001)], .0052, sides), 'Trim'); X, Y, Z = q.sep(q.here()); outlet = q.move(outlet, q.xyz(add(X, mul(hw, -.6)), add(hd, Z), sub(add(seam, .010), Y)))
    geo = join(q, pan, core, cover, *feet, *keys, *window, digits, lights, tune, words, outlet); X, Y, Z = q.sep(q.here()); geo = q.move(geo, q.xyz(X, add(Y, mul(Z, q.m('TANGENT', gi['Lean']), q.cl(div(neg(Y), hd)))), Z)); end(q, rubbed(q, geo, gi['Edge wear'])); return g
