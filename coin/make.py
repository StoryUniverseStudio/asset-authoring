"""Builds the Coin node group: a struck coin or medal, from two height pictures."""
import math
import library
from shapes import group, new, Nodes

NAME = 'Coin'
MATERIALS = {'Metal': ((.72, .70, .66), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only
COINS = {   # name: height pictures, settings
    'Spanish dollar': ('Spanish dollar', dict(Width=.039, Thickness=.00204, Relief=.0005, Edge_pattern='Circles and bars', Edge_repeats=40, Edge_depth=.00016)),
    'Gold eagle': ('Liberty', dict(Width=.033, Thickness=.001037, Relief=.0004, Edge_pattern='Reeds', Edge_repeats=126, Edge_depth=.00012)),
    'Half eagle': ('Liberty', dict(Width=.025, Thickness=.000918, Relief=.0003, Edge_pattern='Reeds', Edge_repeats=110, Edge_depth=.0001)),
}


# Outlines are curves drawn as (distance from the middle, height), from the bottom to the top. A pot goes up the outside, over the rim and down the inside.


def shape(front, back):
    g, I, S = group('Coin')
    p = I.new_panel('Design'); S(p, 'Front', 'Image', front, tip='A square height picture. White is high'); S(p, 'Back', 'Image', back); S(p, 'Relief', 'Float', .00050, 0, .01, 'DISTANCE', 'How high white is')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .039, .005, .2, 'DISTANCE'); S(p, 'Thickness', 'Float', .00204, .0003, .02, 'DISTANCE', 'Between the flat parts of the two sides')
    p = I.new_panel('Edge'); S(p, 'Edge pattern', 'Menu'); S(p, 'Edge repeats', 'Int', 40, 0, 400, tip='How many times the pattern goes round'); S(p, 'Edge depth', 'Float', .00016, 0, .002, 'DISTANCE')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different coin for each number'); S(p, 'Wear', 'Float', .4, 0, 1, 'FACTOR', 'Flattens the high parts and softens the detail'); S(p, 'Knocks', 'Float', .3, 0, 1, 'FACTOR', 'Dents round the rim and small nicks'); S(p, 'Bend', 'Float', .2, 0, 1, 'FACTOR'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR', 'Round the letters and in the hollows')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene'); edge = next(s for s in I.items_tree if s.item_type == 'SOCKET' and s.name == 'Edge pattern')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); R = mul(gi['Width'], .5); T = gi['Thickness']; W = gi['Wear']; D = gi['Relief']
    kind = q.choose('Edge pattern', ('Circles and bars', 'Reeds', 'Plain'))
    side_n = pick(lvl, 640., 160., 12.); up_n = pick(lvl, 16., 5., 2.); cu = q.N('GeometryNodeMeshCube'); cu.inputs['Size'].default_value = (2., 2., 2.); q.L(side_n, cu.inputs['Vertices X']); q.L(side_n, cu.inputs['Vertices Y']); q.L(up_n, cu.inputs['Vertices Z'])
    # a square grid bent into a disc, so the faces stay about the same size everywhere
    a, b, c = sep(q.here()); more = q.gt(ab(a), ab(b)); big = q.sw(more, b, a); small = q.sw(more, a, b); r0 = ab(big); ang = mul(div(small, q.sw(q.lt(r0, 1e-6), r0, 1.)), math.pi / 4); f1, f2 = mul(big, m('COSINE', ang)), mul(r0, m('SINE', ang))
    X, Y = q.sw(more, f2, f1), q.sw(more, f1, f2); top = q.gt(c, .9999); bot = q.lt(c, -.9999); face = mx(top, bot)
    geo, C = q.keep(cu.outputs[0], dict(x=X, y=Y, r=r0, c=c, top=top, bot=bot, face=face)); X, Y, r, c, top, bot, face = (C[k] for k in ('x', 'y', 'r', 'c', 'top', 'bot', 'face')); at = (mul(X, R), mul(Y, R), mul(c, T, .5))
    def read(sock, flip): n = q.N('GeometryNodeImageTexture', interpolation='Cubic', extension='EXTEND'); q.L(gi[sock], n.inputs['Image']); q.L(xyz(add(mul(X, .4975), .5), add(mul(Y, .4975 * flip), .5), 0.), n.inputs['Vector']); return sep(n.outputs['Color'])[0]
    raw = q.sw(top, read('Back', -1.), read('Front', 1.)); raw = mul(q.sw(face, .34, raw), q.sw(q.gt(lvl, 1.5), 1., 0.))
    geo, H = q.keep(geo, dict(raw=raw))
    def soft(v, n): f = q.N('GeometryNodeBlurAttribute', data_type='FLOAT'); q.L(v, next(s for s in f.inputs if s.name == 'Value' and s.enabled)); q.put(n, f.inputs['Iterations']); return next(o for o in f.outputs if o.enabled)
    geo, H1 = q.keep(geo, dict(raw=H['raw'], near=soft(H['raw'], pick(lvl, 60., 5., 0.)))); raw = H1['raw']; proud = mx(sub(raw, H1['near']), 0.); over = mx(sub(raw, sub(1.05, mul(W, .45))), 0.); worn = sub(raw, add(mul(proud, W, .75), mul(over, .5, face)))   # rubbing takes the places that stick out most
    geo, H3 = q.keep(geo, dict(worn=worn)); h = soft(H3['worn'], mul(m('ROUND', mul(W, W, 7.)), hero)); low = soft(H3['worn'], pick(lvl, 22., 2., 0.)); geo, H2 = q.keep(geo, dict(h=h, low=low, proud=proud, over=over)); h = H2['h']; over = H2['over']; dip = cl(mul(sub(H2['low'], h), 13.)); high = cl(mul(H2['proud'], 6.))
    # the edge
    turn = m('FRACT', add(div(m('ARCTAN2', Y, X), math.tau), 1.00001)); u = m('FRACT', mul(turn, gi['Edge repeats'])); pitch = div(mul(R, math.tau), mx(gi['Edge repeats'], 1.)); v = mul(c, T, .62); su = mul(sub(u, .25), pitch); half = mul(T, .30); disc = sub(1., ease(m('SQRT', add(mul(su, su), mul(v, v))), mul(half, .72), half)); bu = ab(mul(sub(u, .75), pitch)); bar = mul(sub(1., ease(bu, mul(pitch, .17), mul(pitch, .225))), sub(1., ease(ab(v), mul(half, .72), half)))
    reeds = add(.5, mul(m('COSINE', mul(u, math.tau)), .5)); pat = mul(pick(kind, mx(disc, bar), reeds, 0.), gi['Edge depth'], sub(1., mul(W, .5)), mid)
    knock = mul(cl(mul(sub(noise(at, 210., 2., 11.), .55), 2.4)), gi['Knocks'], cl(mul(sub(r, .90), 10.)), R, .030, mid); nick = mul(cl(mul(sub(noise(at, 900., 2., 21.), .80), 3.)), gi['Knocks'], .00006, hero)
    zf = sub(add(mul(T, .5), mul(h, D)), add(nick, mul(knock, .35), mul(q.pw(r, 60.), T, .035))); zr = add(mul(T, .5), mul(h, D)); z = add(mul(face, s2 := q.sw(q.gt(c, 0.), -1., 1.), zf), mul(sub(1., face), c, zr))
    rr = sub(add(mul(r, R), mul(sub(1., face), sub(pat, mul(q.pw(ab(c), 6.), T, .05)))), add(mul(face, q.gt(r, .9999), T, .06), knock)); k = div(rr, mx(mul(r, R), 1e-7)); k = q.sw(q.lt(r, 1e-5), k, 1.); px, py = mul(X, R, k), mul(Y, R, k)
    dirn = q.rnd(31, 0., 6.283); along = add(mul(px, m('COSINE', dirn)), mul(py, m('SINE', dirn))); bend = mul(gi['Bend'], .030, div(mul(along, along), R)); pos = xyz(px, py, add(z, bend, mul(T, .5), mul(D, .34)))
    grime = cl(mul(gi['Dirt'], add(.06, mul(dip, .9), mul(cl(add(noise(at, 130., 4., 17.), .1)), .42)))); wear = cl(mul(add(mul(high, 1.2), mul(cl(sub(over, .02)), 3.), mul(q.gt(r, .985), .5)), add(.35, mul(W, .8))))
    geo, F = q.keep(geo, dict(wear=wear, cav=cl(mul(dip, add(.35, gi['Dirt']), cl(add(.75, mul(noise(at, 300., 3., 23.), .7))))), grime=grime, u=q.sw(face, mul(turn, R, math.tau), px), v=q.sw(face, z, mul(py, s2)))); geo = q.move(geo, pos); geo = q.store(geo, 'UVMap', xyz(F['u'], F['v'], 0.), 'FLOAT2', 'CORNER')
    for name, val in (('wear', F['wear']), ('cavity', F['cav']), ('grime', F['grime'])): geo = q.store(geo, name, val)
    q.finish(q.paint(geo, 'Metal'), q.gt(R, 0.), .9); menu.default_value = 'Hero'; edge.default_value = 'Circles and bars'; return g


def build(): return shape(picture('Spanish dollar', 'front'), picture('Spanish dollar', 'back'))


def picture(design, side): p = library.picture('coin/relief', f'{design} {side}.png'); p.colorspace_settings.name = 'Non-Color'; return p


def lay_out(s, g, slots):   # one of each coin
    for i, (n, (d, k)) in enumerate(COINS.items()): o = new(n, g, s.collection, Detail='Standard', Seed=i + 1, Front=picture(d, 'front'), Back=picture(d, 'back'), **slots, **k); o.location = (i * .05, 0, 0); o.asset_mark()
