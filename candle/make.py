"""Builds the Candle node group: a tallow or wax candle, new or part burnt, with its wick."""
from shapes import group, join, new, Nodes

NAME = 'Candle'
MATERIALS = {'Tallow': ((.72, .60, .36), 0, .45), 'Wick': ((.10, .085, .07), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only


DRIPS = 9   # the most runs of tallow


def build():
    g, I, S = group('Candle')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .15, .01, 1, 'DISTANCE', 'Of the tallow, without the wick'); S(p, 'Width', 'Float', .021, .005, .1, 'DISTANCE', 'At the bottom'); S(p, 'Taper', 'Float', .12, 0, .8, 'FACTOR', 'Dipped candles are thinner at the top')
    p = I.new_panel('Burning'); S(p, 'Burnt', 'Float', .6, 0, 1, 'FACTOR', '0 is new. Above 0 the top is melted and the wick is black'); S(p, 'Drips', 'Float', .5, 0, 1, 'FACTOR', 'How many runs of tallow there are down the sides'); S(p, 'Drip length', 'Float', .045, .002, .5, 'DISTANCE', 'The longest one')
    p = I.new_panel('Wick'); S(p, 'Wick length', 'Float', .011, .001, .1, 'DISTANCE'); S(p, 'Wick width', 'Float', .0026, .0005, .02, 'DISTANCE'); S(p, 'Wick bend', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different candle for each number'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', '0 comes from a mould, and 1 is dipped by hand'); S(p, 'Handling', 'Float', .3, 0, 1, 'FACTOR', 'Dents, and dirt')
    p = I.new_panel('Materials'); S(p, 'Tallow', 'Material'); S(p, 'Wick', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); zero = mul(lvl, 0.); H, R, B = gi['Length'], mul(gi['Width'], .5), gi['Burnt']; lit = q.gt(B, .001)
    def tube(around, up):
        cy = q.N('GeometryNodeMeshCylinder', fill_type='TRIANGLE_FAN'); q.L(around, cy.inputs['Vertices']); q.L(up, cy.inputs['Side Segments']); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 2.; x, y, z = sep(q.here()); geo, C = q.keep(cy.outputs[0], dict(t=cl(mul(add(z, 1.), .5)), a=m('ARCTAN2', y, x), c=q.lt(add(mul(x, x), mul(y, y)), .25))); return geo, C['t'], C['a'], C['c']
    # the tallow: up the side for the first three quarters, then over the rim and into the hollow round the wick
    geo, t, a, c = tube(pick(lvl, 220., 40., 10.), pick(lvl, cl(m('ROUND', div(H, .00045)), 60., 900.), cl(m('ROUND', div(H, .004)), 24., 120.), 10.)); cs, sn = m('COSINE', a), m('SINE', a); s = cl(div(t, .8)); f = cl(div(sub(t, .8), .2)); f = q.sw(q.lt(t, .5), mx(f, c), 0.); foot = mul(q.lt(t, .5), c)
    ring = lambda k, sc, o: noise((mul(cs, k), mul(sn, k), 0.), sc, 2., o); melt = mul(B, noise((mul(cs, 1.), mul(sn, 1.), 0.), .8, 0., 3.), mul(R, .34), mid); h = mul(s, H); out = mul(R, sub(1., mul(gi['Taper'], q.pw(s, 1.4))))
    lumps = mul(gi['Unevenness'], add(mul(noise((0., 0., h), 26., 2., 5.), R, .055), mul(noise((mul(cs, R), mul(sn, R), h), 90., 2., 7.), .00035), mul(noise((mul(cs, R), mul(sn, R), h), 420., 2., 9.), .00005, hero)))
    drips = 0.
    for i in range(DRIPS):   # each run starts at the rim, thins out, and ends in a bead
        ang = q.rnd(20 + i, -3.14, 3.14); on = q.lt(q.rnd(40 + i), mul(gi['Drips'], lit)); far = mul(gi['Drip length'], q.rnd(60 + i, .15, 1.)); wide = q.rnd(80 + i, .0011, .0021); d = sub(H, h); wob = add(ang, mul(noise((0., 0., h), 60., 1., 30. + i), .10)); off = mul(m('ARCTAN2', m('SINE', sub(a, wob)), m('COSINE', sub(a, wob))), R); u = div(d, far)
        run = mul(q.gauss(div(off, wide)), mul(wide, .85), cl(mul(sub(1.04, u), 14.)), add(.55, mul(q.gauss(div(sub(u, .93), .09)), .75), mul(q.gauss(div(u, .2)), .3))); drips = mx(drips, mul(run, on, mid))
    rounded = q.pw(sub(1., q.pw(f, 2.6)), .5); new_r, new_z = mul(out, sub(1., f)), add(h, mul(R, .55, sub(1., m('SQRT', mx(sub(1., mul(sub(1., f), sub(1., f))), 0.))), -1.), mul(R, .55, f, 0.))   # a new candle has a rounded shoulder
    cup = mul(B, R, .50); lip = q.gauss(div(sub(f, .20), .17)); old_r = mul(out, sub(1., f)); old_z = add(h, mul(melt, q.pw(s, 14.)), mul(lip, R, .10), mul(ease(f, .10, .80), cup, -1.), mul(ease(f, .74, 1.), R, .20)); rad = mul(q.sw(lit, new_r, old_r), sub(1., foot)); z = q.sw(lit, new_z, old_z); side = mul(q.lt(f, .0001), sub(1., foot)); rad = add(rad, mul(add(lumps, drips), sub(1., f), sub(1., foot))); dent = mul(cl(mul(sub(noise((mul(cs, R), mul(sn, R), h), 60., 2., 11.), .62), 2.6)), gi['Handling'], -.0007, side, mid); rad = add(rad, dent)
    pos = xyz(mul(rad, cs), mul(rad, sn), z); geo, F = q.keep(geo, dict(u=add(s, mul(f, .1)), v=div(a, 6.2832), soot=mul(lit, ease(f, .70, 1.), .8), grime=cl(mul(gi['Handling'], add(.3, mul(noise((mul(cs, R), mul(sn, R), h), 40., 3., 13.), .6)))), thin=cl(add(mul(s, s, .5), mul(drips, 350.))))); geo = q.move(geo, pos); geo = q.store(geo, 'UVMap', xyz(mul(F['u'], H), mul(F['v'], R, 6.2832), 0.), 'FLOAT2', 'CORNER'); geo = q.store(q.store(q.store(geo, 'soot', F['soot']), 'grime', F['grime']), 'cavity', zero); geo = q.paint(geo, 'Tallow')
    # the wick: loosely twisted cotton
    wk, t, a, c = tube(pick(lvl, 48., 10., 5.), pick(lvl, 90., 10., 3.)); W, r = add(gi['Wick length'], mul(R, .6)), mul(gi['Wick width'], .5); base = sub(H, mul(lit, cup)); base = sub(base, mul(R, .5)); cs, sn = m('COSINE', a), m('SINE', a); bare = cl(div(sub(mul(t, W), mul(R, .6)), gi['Wick length'])); strand = mul(m('COSINE', add(mul(a, 3.), mul(t, W, 2600.))), .13, mid); fuzz = mul(noise((mul(cs, r), mul(sn, r), mul(t, W)), 2600., 2., 15.), .16, hero); knob = mul(q.gauss(div(sub(t, .93), .07)), B, .35); rr = mul(r, add(1., strand, fuzz, knob), sub(1., c), sub(1., mul(ease(t, .94, 1.), .5)))
    lean = mul(gi['Wick bend'], gi['Wick length'], .75, bare, bare); way = q.rnd(12, -3.14, 3.14); wob = mul(noise((0., 0., mul(t, W)), 230., 1., 17.), r, .7, bare); up = sub(add(base, mul(t, W)), mul(gi['Wick bend'], gi['Wick length'], .28, bare, bare)); wk, F = q.keep(wk, dict(t=t, v=div(a, 6.2832), soot=mul(lit, cl(add(.45, mul(bare, 1.4)))))); wk = q.move(wk, xyz(add(mul(rr, cs), mul(lean, m('COSINE', way)), wob), add(mul(rr, sn), mul(lean, m('SINE', way))), up)); wk = q.store(wk, 'UVMap', xyz(mul(F['t'], W), mul(F['v'], .008), 0.), 'FLOAT2', 'CORNER'); wk = q.store(q.store(q.store(wk, 'soot', F['soot']), 'grime', zero), 'cavity', zero); wk = q.paint(wk, 'Wick')
    q.finish(q.join(geo, wk) if hasattr(q, 'join') else join(q, geo, wk), q.gt(H, 0.), .75); menu.default_value = 'Hero'; return g
