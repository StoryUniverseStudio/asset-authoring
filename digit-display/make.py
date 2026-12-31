"""Builds the Digit display node group: four seven-bar digits with two dots between them, as on clocks and ovens."""
import shapes
from shapes import Nodes, group, join

NAME = 'Digit display'
MATERIALS = {'Digits': ((1., .03, .01), 0, .3), 'Unlit': ((.02, .015, .015), 0, .1)}   # socket: (base colour, metallic, roughness), plain placeholders only
BARS = (63, 6, 91, 79, 102, 109, 125, 7, 127, 111, 0)   # which of the seven bars are lit for 0 to 9, and for nothing


def many(q, corners, count):   # flat shapes, and the number of each one
    c = q.N('GeometryNodeMeshCircle', fill_type='NGON'); c.inputs['Vertices'].default_value = corners; c.inputs['Radius'].default_value = 1.; d = q.N('GeometryNodeDuplicateElements', domain='FACE'); q.L(c.outputs[0], d.inputs['Geometry']); d.inputs['Amount'].default_value = count; return d.outputs['Geometry'], d.outputs['Duplicate Index']


def new(name, g, col, Detail, **k): return shapes.new(name, g, col, **k)   # so simple that it has no detail levels


def build():
    g, I, S = group(NAME); S(None, 'Left number', 'Int', 12, 0, 99); S(None, 'Right number', 'Int', 0, 0, 99); S(None, 'First zero', 'Bool', False, tip='Shows 07:00 instead of 7:00'); S(None, 'Dots', 'Bool', True, tip='The two between the numbers'); S(None, 'On', 'Bool', True)
    S(None, 'Digit height', 'Float', .014, .002, 1., 'DISTANCE'); S(None, 'Slant', 'Float', .13, 0., .4, tip='How far the top leans over, as a share of the height'); [S(None, m, 'Material') for m in MATERIALS]
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; neg = lambda v: mul(v, -1.); dh, on, slant = gi['Digit height'], gi['On'], gi['Slant']; tall, wide, thick, gap = mul(dh, .88), mul(dh, .44), mul(dh, .125), mul(dh, .028)
    def pair(n): t = q.m('FLOOR', div(add(n, .01), 10.)); return t, sub(n, mul(t, 10.))
    a, b = pair(gi['Left number']); c, d = pair(gi['Right number']); nums = [sw(mul(sub(1., gi['First zero']), q.lt(a, .5)), a, 10.), b, c, d]
    def lit(geo, v): k = q.N('GeometryNodeCaptureAttribute', domain='FACE'); k.capture_items.new('FLOAT', 'lit'); q.L(geo, k.inputs[0]); q.put(v, k.inputs['lit']); return k.outputs[0], q.gt(k.outputs['lit'], .5)
    # the bars
    geo, i = many(q, 6, 28); at = q.m('FLOOR', div(add(i, .01), 7.)); bar = q.m('ROUND', sub(i, mul(at, 7.))); lies = q.pick(bar, 1, 0, 0, 1, 0, 0, 1); bx = mul(q.pick(bar, 0, .5, .5, 0, -.5, -.5, 0), wide); bz = mul(q.pick(bar, .5, .25, -.25, -.5, -.25, .25, 0), tall); long = sub(sw(lies, mul(tall, .5), wide), gap)
    X, Y, Z = q.sep(q.here()); u = mul(q.m('SIGN', X), sub(mul(long, .5), mul(q.lt(q.ab(X), .75), thick, .5))); v = mul(q.m('SIGN', Y), q.gt(q.ab(Y), .1), thick, .5); lx, lz = add(bx, sw(lies, neg(v), u)), add(bz, sw(lies, u, v))
    geo, bright = lit(geo, mul(q.m('FLOORED_MODULO', q.m('FLOOR', div(add(q.pick(q.pick(at, *nums), *BARS), .01), q.pw(2., bar))), 2.), on)); bars = q.paint(q.paint(q.move(geo, q.xyz(add(lx, mul(lz, slant), mul(q.pick(at, -1.375, -.575, .575, 1.375), dh)), 0., lz)), 'Unlit'), 'Digits', bright)
    # the dots
    geo, i = many(q, 20, 2); geo, bright = lit(geo, mul(gi['Dots'], on)); X, Y, Z = q.sep(q.here()); s = q.pick(i, 1, -1); r = mul(dh, .06); dots = q.paint(q.paint(q.move(geo, q.xyz(add(mul(X, r), mul(dh, s, .2154, slant)), 0., add(mul(Y, r), mul(dh, s, .21)))), 'Unlit'), 'Digits', bright)
    geo = join(q, bars, dots); X, Y, Z = q.sep(q.here()); q.L(q.store(geo, 'UVMap', q.xyz(X, Z, 0.), 'FLOAT2', 'CORNER'), q.N('NodeGroupOutput').inputs[0]); return g
