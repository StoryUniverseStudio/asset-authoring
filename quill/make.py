"""Builds the Quill node group: a feather cut to make a pen."""
import bpy
from shapes import group, join, new, Nodes

NAME = 'Quill'
MATERIALS = {'Shaft': 'Quill shaft', 'Feather': 'Feather'}   # socket: material, both made in quill.py   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group('Quill')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .235, .08, .5, 'DISTANCE'); S(p, 'Barrel', 'Float', .0056, .002, .015, 'DISTANCE', 'Width of the bare end'); S(p, 'Curve', 'Float', .5, 0, 1, 'FACTOR', 'How much the feather bends')
    p = I.new_panel('Nib'); S(p, 'Nib length', 'Float', .021, .005, .06, 'DISTANCE', 'The whole of the cut'); S(p, 'Nib width', 'Float', .0009, .0002, .005, 'DISTANCE', 'Of the writing tip'); S(p, 'Ink', 'Float', .6, 0, 1, 'FACTOR', 'How far up it is stained')
    p = I.new_panel('Feather'); S(p, 'Bare', 'Float', .50, .1, 1, 'FACTOR', 'How much of the shaft is stripped, so that it can be held'); S(p, 'Feather width', 'Float', .021, 0, .06, 'DISTANCE', 'From the shaft to the edge, on the wide side'); S(p, 'Splits', 'Float', .5, 0, 1, 'FACTOR', 'Gaps where the feather has come apart')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different feather for each number'); S(p, 'Handling', 'Float', .4, 0, 1, 'FACTOR', 'Scratches, and dirt from fingers')
    p = I.new_panel('Materials'); S(p, 'Shaft', 'Material'); S(p, 'Feather', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); zero = mul(lvl, 0.); L, R = gi['Length'], mul(gi['Barrel'], .5)
    def bend(x): f = div(x, L); return mul(gi['Curve'], L, add(mul(f, f, .16), mul(f, f, f, .05)))   # the shaft runs along X, and curves up towards Z
    def slope(x): f = div(x, L); return mul(gi['Curve'], add(mul(f, .32), mul(f, f, .15)))
    def thick(x): f = div(x, L); return mul(R, add(mul(sub(1., ease(f, .30, .97)), .86), .14), sub(1., mul(ease(f, .88, 1.), .4)))
    # the shaft is a hollow tube, cut away underneath to make the nib
    cy = q.N('GeometryNodeMeshCylinder', fill_type='TRIANGLE_FAN'); q.L(pick(lvl, 144., 40., 12.), cy.inputs['Vertices']); q.L(pick(lvl, 640., 90., 16.), cy.inputs['Side Segments']); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 2.; x, y, z = sep(q.here()); geo, C = q.keep(cy.outputs[0], dict(t=cl(mul(add(z, 1.), .5)), a=add(.5, div(m('ARCTAN2', y, x), 6.28319)), c=q.lt(add(mul(x, x), mul(y, y)), .25))); t, c = C['t'], C['c']; a = m('FRACT', add(C['a'], .0001))
    X = mul(L, add(mul(t, .30), mul(q.pw(t, 2.2), .70))); N = gi['Nib length']; r = thick(X); f = div(X, N); half = add(mul(gi['Nib width'], .5), mul(sub(mul(R, .80), mul(gi['Nib width'], .5)), q.pw(cl(div(f, .52)), 1.7))); narrow = m('ARCSINE', cl(div(half, R), 0., 1.)); span = q.sw(q.lt(f, .52), add(narrow, mul(sub(3.1405, narrow), q.pw(cl(div(sub(f, .52), .48)), .62))), narrow); hollow = mx(sub(r, .00042), mul(r, .25))
    out = q.lt(a, .5); w = q.sw(out, sub(3., mul(a, 4.)), sub(mul(a, 4.), 1.)); rr = q.sw(out, hollow, r); slit = mul(q.gauss(div(mul(w, span, R), .00007)), q.lt(f, .62), -.0002, hero, out); scr = mul(noise((mul(X, .1), mul(w, .004), 0.), 1500., 2., 5.), .00003, gi['Handling'], hero, out); th = mul(w, span); rr = mul(add(rr, slit, scr), 1.); py, pz = mul(rr, m('SINE', th)), mul(rr, m('COSINE', th)); centre = mul(add(r, hollow), .5); py, pz = mul(py, sub(1., c)), q.sw(c, pz, centre)
    edge_ = mul(gi['Ink'], N, .85); ink = mul(sub(1., ease(add(X, mul(noise((X, mul(py, 3.), 0.), 330., 2., 7.), .0035)), mul(edge_, .80), edge_)), q.gt(gi['Ink'], .001), add(.80, mul(noise((X, py, 0.), 600., 2., 8.), .30))); ink = cl(ink); geo, F = q.keep(geo, dict(x=X, a=a, ink=ink, slit=mul(q.gauss(div(mul(w, span, R), .00012)), q.lt(f, .62), out), grime=cl(mul(gi['Handling'], add(.25, mul(q.gauss(div(sub(X, .045), .03)), .5), mul(noise((X, py, pz), 60., 3., 9.), .4)))))); sl = slope(X); geo = q.move(geo, xyz(sub(X, mul(pz, sl)), py, add(pz, bend(X)))); geo = q.store(geo, 'UVMap', xyz(F['x'], mul(F['a'], .02), 0.), 'FLOAT2', 'CORNER')
    for n, v in (('soot', F['ink']), ('cavity', F['slit']), ('grime', F['grime'])): geo = q.store(geo, n, v)
    geo = q.flip(q.paint(geo, 'Shaft'))
    # each barb is its own thin strip
    count = m('ROUND', pick(lvl, mul(div(L, .00042), sub(1., gi['Bare'])), mul(div(L, .0021), sub(1., gi['Bare'])), 9.)); ln = q.N('GeometryNodeMeshLine'); q.L(mul(count, 2.), ln.inputs['Count']); box = q.N('GeometryNodeMeshCube'); box.inputs[0].default_value = (1, 1, 1); q.L(pick(lvl, 12., 7., 4.), box.inputs[1]); box.inputs[2].default_value = 2; box.inputs[3].default_value = 2; x, y, z = sep(q.here()); bx, B = q.keep(box.outputs[0], dict(v=add(x, .5), w=y, h=z)); ins = q.N('GeometryNodeInstanceOnPoints'); q.L(ln.outputs[0], ins.inputs['Points']); q.L(bx, ins.inputs['Instance']); st = q.store(ins.outputs[0], 'barb', q.index(), 'FLOAT', 'INSTANCE'); rz = q.N('GeometryNodeRealizeInstances'); q.L(st, rz.inputs[0]); vane = rz.outputs[0]; num = q.named('barb'); v, w, h = B['v'], B['w'], B['h']
    left = q.gt(num, sub(count, .5)); n = sub(num, mul(left, count)); sd = sub(mul(left, 2.), 1.); s = div(n, count); start = mul(L, gi['Bare']); X0 = add(start, mul(s, sub(mul(L, .985), start))); pitch = div(sub(L, start), count); wide = mul(gi['Feather width'], q.sw(left, .52, 1.)); size = mul(wide, q.pw(cl(div(add(s, .01), .10)), .7), sub(1., mul(ease(s, .55, 1.02), .62)), add(1., mul(noise((X0, sd, 0.), 420., 2., 21.), .10, mid)))
    gap = mul(noise((mul(X0, 1.), mul(sd, .7), 3.), 75., 1., 23.), gi['Splits'], .28, mid); fold = m('FLOORED_MODULO', add(X0, mul(sd, .003)), .021); tear = mul(q.gt(noise((m('FLOOR', div(X0, .021)), sd, 0.), 1.7, 0., 25.), -.1), gi['Splits'], sub(div(fold, .021), .5), .22, mid); ang = add(.62, mul(s, -.18), gap, tear, mul(v, -.30)); far = mul(size, v, 1.35); bw = mul(pitch, 1.25, sub(1., mul(q.pw(v, 3.), .75))); r0 = mul(thick(X0), .55); px = add(X0, mul(far, m('COSINE', ang)), mul(w, bw, 1.15)); py = mul(sd, add(r0, mul(far, m('SINE', ang)), mul(w, bw, -.35)))
    droop = add(mul(mul(v, v), size, -.20), mul(noise((mul(X0, 1.), py, 0.), 70., 2., 27.), .0011, v, mid)); under = mul(m('MODULO', n, 2.), .00003); pz = add(bend(X0), mul(slope(X0), sub(px, X0)), mul(thick(X0), .35), droop, mul(h, .00011), under); vane, F = q.keep(vane, dict(u=px, v=py, tone=cl(add(.5, mul(noise((X0, sd, 0.), 500., 2., 29.), .5))), grime=cl(mul(gi['Handling'], add(.2, mul(v, .3), mul(noise((X0, py, 0.), 90., 2., 31.), .5)))))); vane = q.move(vane, xyz(px, mul(py, q.sw(left, 1., 1.)), pz)); vane = q.store(vane, 'UVMap', xyz(F['u'], F['v'], 0.), 'FLOAT2', 'CORNER')
    for nm, val in (('soot', zero), ('cavity', zero), ('grime', F['grime']), ('tone', F['tone'])): vane = q.store(vane, nm, val)
    gone = q.N('GeometryNodeRemoveAttribute'); gone.inputs['Name'].default_value = 'barb'; fp = q.N('GeometryNodeFlipFaces'); q.L(vane, fp.inputs[0]); q.L(q.on_face(left), fp.inputs[1]); q.L(fp.outputs[0], gone.inputs[0]); vane = q.paint(gone.outputs[0], 'Feather'); q.finish(join(q, geo, vane), q.gt(L, 0.), .8); menu.default_value = 'Hero'; return g


def materials():
    """The feather's own materials: a clear, horn-like shaft and pale barbs. Both read the soot, cavity, grime and tone attributes."""
    out = []
    for name in ('Quill shaft', 'Feather'):
        m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes.new, T.links.new; b = T.nodes['Principled BSDF']; shaft = name != 'Feather'; b.inputs['Roughness'].default_value = .30 if shaft else .62; b.inputs['Subsurface Weight'].default_value = .28 if shaft else .25; b.inputs['Subsurface Radius'].default_value = (1., .7, .4); b.inputs['Subsurface Scale'].default_value = .0018; b.inputs['Specular IOR Level'].default_value = .5 if shaft else .25; m.diffuse_color = (.7, .62, .45, 1)
        def att(n): a = N('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Fac']
        def mix(f, a, c):
            x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs[0]); x.inputs[7].default_value = (*c, 1)
            if isinstance(a, tuple): x.inputs[6].default_value = (*a, 1)
            else: L(a, x.inputs[6])
            return x.outputs[2]
        co = N('ShaderNodeTexCoord'); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 70.; no.inputs['Detail'].default_value = 4.; L(co.outputs['Object'], no.inputs['Vector']); c = mix(no.outputs[0], (.56, .43, .235) if shaft else (.60, .57, .50), (.40, .27, .12) if shaft else (.44, .405, .345))
        if not shaft: c = mix(att('tone'), c, (.34, .305, .25))
        c = mix(att('grime'), c, (.20, .15, .10)); c = mix(att('cavity'), c, (.03, .02, .012)); dark = att('soot'); c = mix(dark, c, (.006, .005, .006)); clear = N('ShaderNodeMapRange'); L(dark, clear.inputs[0]); clear.inputs[2].default_value = .6; clear.inputs[3].default_value = .28 if shaft else .25; clear.inputs[4].default_value = 0.; L(clear.outputs[0], b.inputs['Subsurface Weight']); L(c, b.inputs['Base Color']); out.append(m)
    return out


def slots(): own = {m.name: m for m in materials()}; return {n: own[x] for n, x in MATERIALS.items()}
