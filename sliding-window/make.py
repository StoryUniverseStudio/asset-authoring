"""Builds the Sliding window node group: an aluminium window with one pane that slides."""
import math
from shapes import boxer, common, end, group, join, new, ready

NAME = 'Sliding window'
MATERIALS = {'Frame': ((0.6, 0.6, 0.6), 1, 0.3), 'Glass': ((0.8, 0.85, 0.85), 0, 0.05), 'Seal': ((0.02, 0.02, 0.02), 0, 0.6), 'Latch': ((0.02, 0.02, 0.02), 0, 0.6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Sliding window'); d = 'DISTANCE'
    S(None, 'Width', 'Float', 1.46, .4, 4., d); S(None, 'Height', 'Float', 1.22, .3, 3., d); S(None, 'Depth', 'Float', .075, .05, .2, d); S(None, 'Bar width', 'Float', .042, .02, .1, d, 'Of the frame and the panes'); S(None, 'Open', 'Float', 0., 0., 1., 'FACTOR', 'How far the right pane has slid')
    menu = common(I, S, ('Frame', 'Glass', 'Seal', 'Latch'))
    q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); pi = math.pi
    W, H, D, b = gi['Width'], gi['Height'], gi['Depth'], gi['Bar width']; hw, lip = mul(W, .5), mul(b, .55); r = .0012
    frame = [box((mul(hw, -1.), hw), (0., D), (0., lip), r, 'Frame'), box((mul(hw, -1.), hw), (0., D), (sub(H, lip), H), r, 'Frame'), box((mul(hw, -1.), sub(lip, hw)), (0.0004, sub(D, .0004)), (sub(lip, .001), add(sub(H, lip), .001)), r, 'Frame'), box((sub(hw, lip), hw), (.0004, sub(D, .0004)), (sub(lip, .001), add(sub(H, lip), .001)), r, 'Frame'), box((sub(lip, hw), sub(hw, lip)), (sub(mul(D, .5), .0015), add(mul(D, .5), .0015)), (sub(lip, .001), add(lip, .007)), .0005, 'Frame')]
    def pane(x0, x1, y0, y1):   # four bars, a black seal and a sheet of glass
        z0, z1 = add(lip, .002), sub(sub(H, lip), .002); i0, i1, j0, j1 = add(x0, b), sub(x1, b), add(z0, b), sub(z1, b); ym = mul(add(y0, y1), .5); e = .005
        return [box((x0, x1), (y0, y1), (z0, j0), r, 'Frame'), box((x0, x1), (y0, y1), (j1, z1), r, 'Frame'), box((x0, i0), (add(y0, .0003), sub(y1, .0003)), (sub(j0, .001), add(j1, .001)), r, 'Frame'), box((i1, x1), (add(y0, .0003), sub(y1, .0003)), (sub(j0, .001), add(j1, .001)), r, 'Frame'), box((sub(i0, .008), add(i1, .008)), (sub(ym, .003), add(ym, .003)), (sub(j0, .008), add(j1, .008)), .0002, 'Glass'), box((sub(i0, .001), add(i0, e)), (sub(ym, .006), add(ym, .006)), (j0, j1), .001, 'Seal'), box((sub(i1, e), add(i1, .001)), (sub(ym, .006), add(ym, .006)), (j0, j1), .001, 'Seal'), box((i0, i1), (sub(ym, .0062), add(ym, .0062)), (sub(j0, .001), add(j0, e)), .001, 'Seal'), box((i0, i1), (sub(ym, .0062), add(ym, .0062)), (sub(j1, e), add(j1, .001)), .001, 'Seal')]
    left, right = add(sub(lip, hw), .002), sub(sub(hw, lip), .002); go = mul(gi['Open'], sub(right, mul(b, .6)), -1., .92); fixed = pane(left, mul(b, .5), add(mul(D, .5), .003), sub(D, .006)); slide = pane(add(mul(b, -.5), go), add(right, go), .006, sub(mul(D, .5), .003)); lx = add(go, 0.); latch = [box((sub(lx, .009), add(lx, .009)), (-.004, .008), (sub(mul(H, .5), .045), add(mul(H, .5), .045)), .002, 'Latch'), box((sub(lx, .005), add(lx, .005)), (-.018, -.002), (sub(mul(H, .5), .022), add(mul(H, .5), .006)), .002, 'Latch')]; geo = join(q, *frame, *fixed, *slide, *latch)
    end(q, geo); return g
