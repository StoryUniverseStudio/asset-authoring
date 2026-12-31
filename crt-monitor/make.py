"""Builds the CRT monitor node group: a deep glass computer monitor on a tilting stand."""
import math
from shapes import along, boole, boxer, common, end, group, join, lathe, loft, new, ready, rubbed, shift, spin

NAME = 'CRT monitor'
MATERIALS = {'Case': ((0.02, 0.02, 0.02), 0, 0.6), 'Back': ((0.02, 0.02, 0.02), 0, 0.6), 'Screen': ((0.05, 0.12, 0.3), 0, 0.2), 'Buttons': ((0.55, 0.56, 0.58), 0, 0.35), 'Light': ((0.1, 0.5, 0.15), 0, 0.4)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('CRT monitor'); d = 'DISTANCE'
    S(None, 'Width', 'Float', .405, .33, .52, d); S(None, 'Height', 'Float', .390, .32, .50, d, 'With its stand'); S(None, 'Depth', 'Float', .420, .34, .52, d); S(None, 'Tilt', 'Float', .05, -.08, .22, 'ANGLE', 'More than 0 looks up'); S(None, 'Turned', 'Float', 0., -.8, .8, 'ANGLE', 'On its stand')
    menu = common(I, S, ('Case', 'Back', 'Screen', 'Buttons', 'Light'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H, D = gi['Width'], gi['Height'], gi['Depth']; hw, y0, y1, z0, hh = mul(W, .5), mul(D, -.5), mul(D, .5), .052, sub(H, .052); sides = fine(96., 40., 16.); top = H
    row = lambda i, y, c: (sub(hw, i), add(z0, i), sub(top, i), c, add(y0, y)); front = loft(q, [row(.0085, 0., .012), row(.0045, .0008, .015), row(.0018, .0028, .018), row(.0004, .0058, .020), row(0., .010, .020), row(0., .052, .020), row(.0010, .0535, .019)], 'Case', sides)
    sw2, s0, s1 = sub(hw, .036), add(z0, .044), sub(top, .026); grow = lambda i, y, c: (add(sw2, i), sub(s0, i), add(s1, i), c, add(y0, y)); front = boole(q, front, [loft(q, [grow(.0095, -.004, .017), grow(.0065, .0010, .014), grow(.0045, .0060, .012), grow(.0010, .0180, .009), grow(.0010, .0330, .009)], 'Case', sides)])
    c = q.N('GeometryNodeMeshCube'); c.inputs['Size'].default_value = (2., 2., 2.); c.inputs['Vertices Y'].default_value = 2; [q.L(fine(48., 20., 8.), c.inputs['Vertices ' + a]) for a in 'XZ']; X, Y, Z = q.sep(q.here()); geo, K = q.keep(c.outputs[0], dict(x=X, y=Y, z=Z)); bend = add(mul(K['x'], K['x'], .0070), mul(K['z'], K['z'], .0040)); gx = mul(K['x'], add(sw2, .003)); gz = add(mul(add(s0, s1), .5), mul(K['z'], add(mul(sub(s1, s0), .5), .003))); glass = q.move(geo, q.xyz(gx, add(y0, sw(q.lt(K['y'], 0.), .036, add(.0085, bend))), gz)); glass = q.paint(q.store(glass, 'UVMap', q.xyz(gx, sub(gz, mul(add(s0, s1), .5)), 0.), 'FLOAT2', 'CORNER'), 'Screen')
    far = sub(y1, y0); back = lambda t, i, w, lo, hi, c: (mul(sub(hw, i), w), add(z0, i, mul(hh, lo)), sub(sub(top, i), mul(hh, hi)), c, add(y0, .050, mul(sub(far, .050), t))); shell = loft(q, [back(0., .005, 1., 0., 0., .020), back(.10, .0055, 1., 0., 0., .022), back(.20, .007, .985, .004, .006, .025), back(.32, .008, .94, .020, .030, .028), back(.90, .010, .64, .105, .190, .030), back(.96, .010, .60, .115, .205, .028), back(.99, .012, .57, .125, .215, .024), back(1., .017, .54, .135, .225, .018)], 'Back', sides)
    slope = q.m('ARCTAN2', mul(hh, .160), mul(sub(far, .050), .58)); slots = []   # vents, cut along the sloping top
    for k in range(9): t = .37 + .055 * k; f = (t - .32) / .58; y = add(y0, .050, mul(sub(far, .050), t)); z = sub(sub(top, add(.008, .002 * f)), mul(hh, .030 + .160 * f)); slots.append(spin(q, box((mul(hw, -.46), mul(hw, .46)), (-.0022, .0022), (-.004, .004), .0004, 'Back'), (1., 0., 0.), mul(slope, -1.), shift=(0., y, z)))
    shell = boole(q, shell, slots); z = add(z0, .0195); knobs = [box((x - .0065, x + .0065), (sub(y0, .0012), add(y0, .006)), (sub(z, .0035), add(z, .0035)), .0010, 'Buttons') for x in (-.045, -.027, -.009, .009, .027)]; disc = lambda r, a, b, x, m: q.paint(along(q, lathe(q, [(0., b), (.88, b), (1., sub(b, .0006)), (1., a), (0., a)], r, fine(40., 20., 8.)), 'y', x, 0., z), m)
    face = lambda g_: spin(q, g_, (0., 0., 1.), pi); power = shift(q, face(disc(.0068, -.006, .0016, mul(hw, -.72), 'Buttons')), 0., y0, 0.); lit = shift(q, face(disc(.0016, -.006, .0004, add(mul(hw, -.72), .016), 'Light')), 0., y0, 0.); cuffs = [q.paint(along(q, lathe(q, [(0., .007), (.80, .007), (1., .0055), (1., -.012), (0., -.012)], .0075, fine(32., 16., 8.)), 'y', x, y1, add(z0, mul(hh, .30))), 'Back') for x in (-.04, .04)]
    head = spin(q, join(q, front, glass, shell, *knobs, power, lit, *cuffs), (1., 0., 0.), mul(gi['Tilt'], -1.), pivot=(0., 0., z0)); ball = q.paint(lathe(q, [(0., .068), (.040, .067), (.070, .062), (.088, .054), (.096, .044), (.098, .034), (.098, .022), (0., .022)], 1., sides), 'Back'); head = spin(q, join(q, head, ball), (0., 0., 1.), gi['Turned'])
    foot = q.paint(lathe(q, [(0., .026), (.104, .026), (.110, .0245), (.116, .020), (.122, .0145), (.127, .009), (.128, .005), (.1275, .002), (.126, 0.), (0., 0.)], 1., sides), 'Case'); geo = rubbed(q, join(q, foot, head), gi['Edge wear'])
    end(q, geo); return g
