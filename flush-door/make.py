"""Builds the Flush door node group: a flat, hollow door with a hole for a handle."""
import math
from shapes import boxer, common, end, group, join, new, ready, swap

NAME = 'Flush door'
MATERIALS = {'Face': ((0.75, 0.74, 0.71), 0, 0.5), 'Edge': ((0.75, 0.74, 0.71), 0, 0.5), 'Plate': ((0.6, 0.6, 0.6), 1, 0.3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Flush door'); d = 'DISTANCE'
    S(None, 'Width', 'Float', .914, .4, 1.5, d); S(None, 'Height', 'Float', 2.134, 1., 3., d); S(None, 'Thickness', 'Float', .0445, .02, .08, d); S(None, 'Edging', 'Float', .008, .002, .04, d, 'Strips of solid wood along both sides'); S(None, 'Kick plate', 'Float', 0., 0., .5, d, 'The height of a metal plate at the bottom. 0 leaves it off')
    menu = common(I, S, ('Face', 'Edge', 'Plate'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H, T, e = gi['Width'], gi['Height'], gi['Thickness'], gi['Edging']; slab_ = box((e, sub(W, e)), (0., T), (0., H), .0008, 'Face'); sides = [box((a, b), (.0001, sub(T, .0001)), (.0001, sub(H, .0001)), .0012, 'Edge') for a, b in ((0., add(e, .0002)), (sub(sub(W, e), .0002), W))]; kp = gi['Kick plate']; plate = swap(q, q.gt(kp, .01), None, box((.025, sub(W, .025)), (-.0011, .0005), (.012, add(.012, kp)), .0004, 'Plate'))
    latch = box((sub(W, .001), add(W, .0010)), (sub(mul(T, .5), .0125), add(mul(T, .5), .0125)), (sub(1.0, .028), add(1.0, .028)), .0004, 'Plate'); geo = join(q, slab_, *sides, plate, latch)
    end(q, geo); return g
