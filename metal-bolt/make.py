"""Builds the Metal bolt node group: a threaded bolt with a choice of heads, washers and a nut."""
import math
from shapes import group, join, new, Nodes, swap

NAME = 'Metal bolt'
MATERIALS = {'Metal': ((.45, .45, .46), 1, .35)}   # socket: (base colour, metallic, roughness), plain placeholders only


HEADS = ('Hex', 'Socket cap', 'Button', 'Domed', 'None')


def build():
    g, I, S = group('Metal bolt')
    p = I.new_panel('Bolt'); S(p, 'Length', 'Float', .040, .002, 1., 'DISTANCE', 'From under the head to the tip'); S(p, 'Shaft width', 'Float', .008, .0015, .1, 'DISTANCE', 'Measured over the thread'); S(p, 'Thread length', 'Float', .022, 0., 1., 'DISTANCE', 'From the tip. The rest of the shaft is smooth'); S(p, 'Thread spacing', 'Float', .00125, .0002, .02, 'DISTANCE', 'From one ridge to the next')
    p = I.new_panel('Head'); head = S(p, 'Head', 'Menu'); S(p, 'Head size', 'Float', .013, .002, .3, 'DISTANCE', 'Across the flats of a hex head, or across a round one'); S(p, 'Head height', 'Float', .0053, .0005, .2, 'DISTANCE'); S(p, 'Key size', 'Float', .006, .0005, .1, 'DISTANCE', 'The six-sided hole in Socket cap and Button heads'); S(p, 'Key depth', 'Float', .003, 0., .1, 'DISTANCE')
    p = I.new_panel('Nut and washers'); S(p, 'Grip', 'Float', .025, 0., 1., 'DISTANCE', 'How thick the things it holds are. The nut goes on the far side'); S(p, 'Washer under head', 'Bool', False); S(p, 'Washer under nut', 'Bool', False); S(p, 'Washer size', 'Float', .016, .002, .3, 'DISTANCE'); S(p, 'Washer thickness', 'Float', .0016, .0002, .02, 'DISTANCE'); S(p, 'Nut', 'Bool', False); S(p, 'Nut size', 'Float', .013, .002, .3, 'DISTANCE', 'Across the flats'); S(p, 'Nut height', 'Float', .0065, .0005, .2, 'DISTANCE')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000); S(p, 'Edge wear', 'Float', .3, 0., 1., 'FACTOR', 'Rubbed corners and edges'); S(p, 'Turn', 'Float', 0., -100., 100., 'ANGLE', 'Turns the bolt, but not the nut')
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi = q.gi; add, mul, sub, div, sw = q.add, q.mul, q.sub, q.div, q.sw; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); menu.default_value = 'Hero'; kind = q.choose('Head', HEADS); head.default_value = 'Hex'
    pi = math.pi; cos, sin = (lambda v: q.m('COSINE', v)), (lambda v: q.m('SINE', v)); ncol = q.pick(lvl, 72., 24., 6.); fine = lambda *v: q.pick(lvl, *v); mid = fine(1., 1., 0.)

    def skin(points, thread=None, turn=0.):   # a surface made of rings. Each point: across, along, how six-sided, chamfer, edge, rows before it
        total = add(*[p[5] for p in points[1:]]); gr = q.N('GeometryNodeMeshGrid'); gr.inputs[0].default_value = gr.inputs[1].default_value = 1.; q.L(q.mx(add(total, 1.), 2.), gr.inputs[2]); q.L(add(ncol, 1.), gr.inputs[3])
        x, y, _ = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); i = q.m('ROUND', mul(add(x, .5), total)); j = q.m('ROUND', mul(add(y, .5), ncol)); ph = add(mul(div(q.m('MODULO', j, ncol), ncol), 2 * pi), 0.)
        left = i; val = list(points[0][:5]); edge = points[0][4]
        for k, pt in enumerate(points[1:]):
            f = q.cl(div(left, pt[5])); before = points[k]; val = [add(a, mul(f, sub(b, c))) if not (isinstance(b, (int, float)) and isinstance(c, (int, float)) and b == c) else a for a, b, c in zip(val, pt[:5], before[:5])]; left = sub(left, pt[5])
        r, z, six, cham, edge = val; way = sub(q.m('FLOORED_MODULO', ph, pi / 3), pi / 6); hexed = q.mn(div(1., cos(way)), 1.138); r2 = mul(r, sw(six, 1., hexed)); z = sub(z, mul(cham, q.mx(sub(r2, mul(r, .985)), 0.), .5))
        if thread: r2 = thread(r2, z, ph, i)
        a = add(ph, turn); pos = q.xyz(mul(r2, cos(a)), mul(r2, sin(a)), z); geo, C = q.keep(gr.outputs[0], dict(r=r, z=z, e=edge, x=mul(r2, cos(ph)), y=mul(r2, sin(ph)), v=mul(div(j, ncol), 2 * pi, div(gi['Shaft width'], 1.6)), l=add(r, z)))
        geo = q.move(geo, pos); md = q.N('GeometryNodeMergeByDistance'); md.inputs['Distance'].default_value = 1e-6; fn = q.N('GeometryNodeCaptureAttribute', domain='FACE'); fn.capture_items.new('FLOAT', 'up'); q.L(geo, fn.inputs[0]); q.L(q.gt(q.ab(q.sep(q.normal())[2]), .8), fn.inputs['up']); geo = fn.outputs[0]; up = q.gt(fn.outputs['up'], .5)
        geo = q.store(geo, 'UVMap', q.xyz(add(sw(up, sub(C['z'], C['r']), C['x']), q.rnd(21, 0., 3.)), add(sw(up, C['v'], C['y']), q.rnd(22, 0., 3.)), 0.), 'FLOAT2', 'CORNER')
        geo = q.store(geo, 'wear', q.cl(mul(q.pw(C['e'], 5.), gi['Edge wear'], 1.6, mid)))
        q.L(geo, md.inputs[0]); return md.outputs[0]

    # the bolt, from the middle of the head round to the tip
    W, Ln, H = gi['Shaft width'], gi['Length'], gi['Head height']; rs = mul(W, .5); is_ = lambda n: q.m('COMPARE', kind, float(HEADS.index(n)), .1); hexh, sock, butt, dome, none = (is_(n) for n in HEADS); some = sub(1., none)
    H = mul(H, some); R = sw(none, mul(gi['Head size'], .5), mul(rs, .86)); keyed = q.mx(sock, butt); rk = sw(keyed, mul(R, .3), q.mn(mul(gi['Key size'], .5), mul(R, .62))); deep = mul(q.mn(gi['Key depth'], mul(H, .85)), keyed); round_ = q.mx(butt, dome); b = mul(q.mn(H, R), .07)
    lip = mul(R, .94); side = sw(round_, sub(H, mul(b, sub(1., hexh))), mul(H, .16)); crown = sw(round_, sw(hexh, sub(R, b), lip), R)
    T = q.mn(gi['Thread length'], sub(Ln, mul(rs, .1))); P = gi['Thread spacing']; cut = mul(q.mn(P, mul(rs, .5)), .61); core = sub(rs, cut); start = sub(T, Ln); nth = q.mx(q.m('ROUND', mul(div(T, P), fine(12., 4., 0.))), 1.); fil = mul(rs, add(.002, mul(some, .078))); tip = q.mn(mul(cut, 1.2), mul(T, .5))
    nb = fine(3., 1., 1.); pts = [(0., sub(H, deep), 0., 0., 0., 1.), (rk, sub(H, deep), 1., 0., 0., fine(4., 1., 1.)), (rk, sub(H, mul(b, .3, keyed)), 1., 0., 1., fine(5., 1., 1.)), (add(rk, mul(rk, .16)), H, 0., 0., .8, nb), (crown, sw(round_, H, side), 0., 0., 1., fine(16., 5., 2.)),
        (R, side, hexh, hexh, 1., fine(4., 2., 1.)), (R, mul(b, .6, some), hexh, 0., .8, fine(6., 1., 1.)), (sub(R, mul(b, .6)), 0., hexh, 0., .3, nb), (add(rs, fil), 0., 0., 0., 0., fine(4., 1., 1.)), (rs, mul(fil, -1.), 0., 0., 0., nb), (rs, q.mn(start, mul(fil, -1.01)), 0., 0., 0., fine(6., 1., 1.)), (rs, add(mul(Ln, -1.), tip), 0., 0., 0., nth), (sub(rs, tip), mul(Ln, -1.), 0., 0., .6, nb), (0., mul(Ln, -1.), 0., 0., 0., fine(4., 1., 1.))]
    n0 = add(*[p[5] for p in pts[1:4]]); n1 = add(n0, pts[4][5])   # the rows across the top, which a round head lifts into a dome
    def thread(r, z, ph, i):
        s = q.ab(sub(mul(q.m('FLOORED_MODULO', add(div(z, P), div(ph, -2 * pi)), 1.), 2.), 1.)); ridge = q.cl(sub(mul(s, 1.45), .15)); fade = mul(q.cl(div(sub(start, z), P)), q.gt(add(z, Ln), -1.)); on = mul(q.gt(mul(z, -1.), mul(fil, 1.02)), q.gt(r, mul(core, .98)), fade, mid, q.gt(T, .0001)); return sub(r, mul(cut, sub(1., ridge), on))
    made = skin(pts, thread=thread, turn=gi['Turn'])
    # lift the top of round heads
    x, y, z = q.sep(q.here()); far = q.m('SQRT', add(mul(x, x), mul(y, y))); f = q.cl(div(sub(far, mul(rk, 1.16)), sub(R, mul(rk, 1.16)))); arc = add(side, mul(sub(H, side), q.m('SQRT', q.mx(sub(1., mul(f, f)), 0.)))); sp = q.N('GeometryNodeSetPosition'); q.L(made, sp.inputs['Geometry']); q.L(mul(round_, q.gt(z, sub(side, 1e-6)), q.gt(far, mul(rk, 1.155))), sp.inputs['Selection']); q.L(q.xyz(x, y, arc), sp.inputs['Position']); made = sp.outputs[0]

    def ring(inner, outer, low, high, six):   # a nut or a washer
        b = mul(sub(high, low), .10); e = fine(2., 1., 1.); mid_ = mul(add(low, high), .5); c = mul(six, sub(rs, core)); return skin([(add(inner, c), low, 0., 0., .5, 1.), (inner, add(low, q.mx(c, b)), 0., 0., 0., e), (inner, sub(high, q.mx(c, b)), 0., 0., 0., fine(4., 1., 1.)), (add(inner, c, mul(b, sub(1., six))), high, 0., 0., .5, e), (sw(six, sub(outer, b), mul(outer, .94)), high, 0., 0., 1., fine(4., 1., 1.)), (outer, sub(high, mul(b, sub(1., six))), six, six, 1., fine(4., 1., 1.)), (outer, add(low, mul(b, sub(1., six))), six, mul(six, -1.), 1., fine(6., 1., 1.)), (sw(six, sub(outer, b), mul(outer, .94)), low, 0., 0., 1., fine(4., 1., 1.)), (add(inner, c), low, 0., 0., .5, fine(4., 1., 1.))])
    wt, wr, hole = gi['Washer thickness'], mul(gi['Washer size'], .5), mul(rs, 1.07); under = mul(gi['Grip'], -1.)
    parts = [made]; bottom = sw(q.m('MULTIPLY', gi['Washer under nut'], 1.), under, sub(under, wt))
    for on, low, high, inner, outer, six in (('Washer under head', mul(wt, -1.), 0., hole, wr, 0.), ('Washer under nut', sub(under, wt), under, hole, wr, 0.), ('Nut', sub(bottom, gi['Nut height']), bottom, mul(rs, .985), mul(gi['Nut size'], .5), 1.)): parts.append(swap(q, gi[on], None, ring(inner, outer, low, high, six)))
    geo = q.paint(join(q, *parts), 'Metal'); q.finish(geo, q.gt(mid, .5), .6); return g
