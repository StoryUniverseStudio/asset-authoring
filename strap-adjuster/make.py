"""Builds the Strap adjuster node group: the moulded plastic buckle that lets webbing slide and then grips it."""
from shapes import boxer, common, end, group, join, new, ready, rubbed

NAME = 'Strap adjuster'
MATERIALS = {'Plastic': ((.015, .015, .016), 0, .4)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; S(None, 'Strap width', 'Float', .025, .01, .08, d); S(None, 'Length', 'Float', .031, .02, .08, d, 'Along the strap'); S(None, 'Thickness', 'Float', .0042, .002, .01, d); S(None, 'Bar', 'Float', .0044, .002, .01, d, 'The width of each crossbar')
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); neg = lambda v: mul(v, -1.); w = mul(add(gi['Strap width'], .0014), .5); W = add(w, .0036); L, T, B = mul(gi['Length'], .5), gi['Thickness'], gi['Bar']; r = .0011
    parts = [box((neg(L), L), (w, W), (0., T), r), box((neg(L), L), (neg(W), neg(w)), (0., T), r)]; over = add(w, .0008)   # the side rails, then the bars across
    parts += [box((neg(L), add(neg(L), B)), (neg(over), over), (.0001, sub(T, .0001)), r), box((sub(L, mul(B, 1.5)), L), (neg(over), over), (.0003, add(T, .0016)), .0014), box((mul(B, -.75), mul(B, .45)), (neg(over), over), (mul(T, .22), add(T, .0002)), .0009)]
    parts += [box((add(sub(L, mul(B, 1.5)), add(.0009, .0016 * k)), add(sub(L, mul(B, 1.5)), add(.0017, .0016 * k))), (add(neg(w), .002), sub(w, .002)), (add(T, .0010), add(T, .0020)), .0003) for k in range(3)]   # ridges for a thumb
    end(q, rubbed(q, q.paint(join(q, *parts), 'Plastic'), gi['Edge wear'])); return g
