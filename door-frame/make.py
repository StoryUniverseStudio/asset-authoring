"""Builds the Door frame node group: a pressed steel door frame that wraps round a wall."""
import math
from shapes import boxer, common, end, group, join, new, ready

NAME = 'Door frame'
MATERIALS = {'Paint': ((0.03, 0.03, 0.035), 0, 0.4)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Door frame'); d = 'DISTANCE'
    S(None, 'Door width', 'Float', .914, .4, 2.5, d); S(None, 'Door height', 'Float', 2.134, 1., 4., d); S(None, 'Wall thickness', 'Float', .0925, .06, .5, d); S(None, 'Face width', 'Float', .051, .02, .15, d); S(None, 'Stop depth', 'Float', .047, .02, .1, d, 'From the front of the frame to the stop the door shuts against'); S(None, 'Gap', 'Float', .003, 0., .02, d, 'Round the door')
    menu = common(I, S, ('Paint',))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H, T, F, st, gap = add(gi['Door width'], mul(gi['Gap'], 2.)), add(gi['Door height'], gi['Gap'], .010), gi['Wall thickness'], gi['Face width'], q.mn(gi['Stop depth'], sub(gi['Wall thickness'], .012)), gi['Gap']; hw = mul(W, .5); out = .016; y0, y1 = -out, add(T, out); t = .0016; r = .0009; parts = []
    for s in (-1., 1.):
        def bx(a, b, y, z, rr=r, s=s): return box((mul(b, -1.), mul(a, -1.)) if s < 0 else (a, b), y, z, rr, 'Paint')
        parts += [bx(hw, add(hw, F), (y0, 0.), (0., add(H, F))), bx(hw, add(hw, F), (T, y1), (0., add(H, F))), bx(hw, add(hw, .012), (add(y0, .001), sub(y1, .001)), (0., add(H, .012))), bx(sub(hw, .016), add(hw, .002), (add(y0, st), sub(y1, .035)), (0., H))]
    span = (mul(hw, -1.), hw); parts += [box(span, (y0, 0.), (H, add(H, F)), r, 'Paint'), box(span, (T, y1), (H, add(H, F)), r, 'Paint'), box(span, (add(y0, .001), sub(y1, .001)), (H, add(H, .012)), r, 'Paint'), box(span, (add(y0, st), sub(y1, .035)), (sub(H, .016), add(H, .002)), r, 'Paint')]; geo = join(q, *parts)
    end(q, geo); return g
