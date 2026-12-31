"""Builds the Microwave keypad node group: the control panel of a microwave oven, with a dark window for the digits, flat buttons and a big one that opens the door."""
from shapes import boxer, common, end, group, join, new, plate, ready, rubbed, shift, swap

NAME = 'Microwave keypad'
MATERIALS = {'Panel': ((.75, .75, .73), 0, .4), 'Keys': ((.62, .63, .63), 0, .45), 'Open button': ((.70, .70, .68), 0, .4), 'Window': ((.012, .010, .010), 0, .08), 'Print': ((.05, .05, .055), 0, .5), 'Trim': ((.02, .02, .02), 0, .6)}   # socket: (base colour, metallic, roughness), plain placeholders only
ROWS = ('POPCORN', 'POTATO', 'PIZZA'), ('BEVERAGE', 'DINNER', 'REHEAT'), ('COOK', 'POWER', 'DEFROST'), '123', '456', '789', ('CLOCK', '0', 'TIMER'), ('STOP', 'START')


def text(q, words, size, mat):   # flat letters, facing up, with their middle at the origin
    s = q.N('GeometryNodeStringToCurves'); s.inputs['String'].default_value = words; q.put(size, s.inputs['Size'])
    for n, v in (('Align X', 'Center'), ('Align Y', 'Middle')): s.inputs[n].default_value = v
    r = q.N('GeometryNodeRealizeInstances'); q.L(s.outputs[0], r.inputs[0]); f = q.N('GeometryNodeFillCurve'); q.L(r.outputs[0], f.inputs['Curve']); return q.paint(f.outputs[0], mat)


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; S(None, 'Width', 'Float', .105, .08, .2, d); S(None, 'Height', 'Float', .244, .18, .45, d); S(None, 'Depth', 'Float', .030, .008, .08, d); S(None, 'Button pushed', 'Float', 0., 0., 1., 'FACTOR', 'The one that opens the door'); S(None, 'Labels', 'Bool', True)
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); real = q.gt(1.5, q.lvl); W, H, D = gi['Width'], gi['Height'], gi['Depth']; hw = mul(W, .5); sx = div(W, .105); sides = fine(40., 24., 8.); both = lambda c, w: (sub(c, mul(w, .5)), add(c, mul(w, .5)))
    def flat(cx, w, cz, h, up, r, mat, e=.0002): return plate(q, both(cx, w), both(cz, h), (-.0012, up), r, .0001, e, mat, sides)   # faces up for now, and is stood up at the end
    body = box((mul(hw, -1.), hw), (mul(D, -1.), 0.), (0., H), .0035, 'Panel'); wide = sub(W, .016); top = sub(H, .028); bits = [flat(0., add(wide, .0012), top, .0292, .00015, .0032, 'Trim', .0001), flat(0., wide, top, .028, .0007, .0028, 'Window')]
    first, last = sub(H, .0585), .0555; step = div(sub(first, last), 7.); tall = mul(step, .80); words = []
    for j, row in enumerate(ROWS):
        z = sub(first, mul(step, float(j))); n = len(row); each = div(wide, float(n))
        for i, w in enumerate(row):
            x = mul(each, i - (n - 1) / 2); bits.append(flat(x, sub(each, .0028), z, tall, .00045, .0024, 'Keys', .0003)); words.append(shift(q, text(q, w, mul(sx, .0085 if len(w) == 1 else .0056 if n == 2 else .0043), 'Print'), x, z, .00052))
    out = mul(.0026, sub(1., mul(gi['Button pushed'], .75))); bits += [flat(0., add(wide, .0014), .0245, .0324, .00015, .0037, 'Trim', .0001), flat(0., wide, .0245, .031, out, .0032, 'Open button', .0009)]
    lay = join(q, *bits, swap(q, mul(gi['Labels'], real), None, join(q, *words, shift(q, text(q, 'OPEN', mul(sx, .0062), 'Print'), 0., .0245, add(out, .00006))))); X, Y, Z = q.sep(q.here())
    end(q, rubbed(q, join(q, body, q.move(lay, q.xyz(X, sub(mul(D, -1.), Z), Y))), gi['Edge wear'])); return g
