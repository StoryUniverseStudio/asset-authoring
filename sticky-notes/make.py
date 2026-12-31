"""Builds the Sticky notes node group: a pad of square notes, every sheet real, that gets used up and curls at the free edge."""
from shapes import common, end, group, join, new, place, ready

NAME = 'Sticky notes'
MATERIALS = {'Paper': ((.80, .68, .16), 0, .8)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; S(None, 'Width', 'Float', .076, .02, .20, d); S(None, 'Depth', 'Float', .076, .02, .20, d, 'From the free edge at the front to the sticky edge at the back'); S(None, 'Sheets', 'Int', 90, 1, 400, tip='1 is a single note'); S(None, 'Curl', 'Float', .30, 0., 1., 'FACTOR', 'The top sheets lift at the front'); S(None, 'Untidy', 'Float', .3, 0., 1., 'FACTOR', 'Sheets a little out of line')
    menu = common(I, S, MATERIALS, .2); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); W, D, n = gi['Width'], gi['Depth'], mul(gi['Sheets'], 1.); t = .0001
    each = q.pick(q.lvl, 1., 4., n); count = q.m('CEIL', sub(div(n, each), .001)); top = mul(n, t); line = q.N('GeometryNodeMeshLine'); line.inputs['Offset'].default_value = (0., 0., 0.); q.L(count, line.inputs['Count']); pts, C = q.keep(line.outputs[0], dict(k=q.index()))
    c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(fine(5., 3., 2.), c.inputs[1]); q.L(fine(28., 14., 7.), c.inputs[2]); c.inputs[3].default_value = 2; geo = place(q, pts, c.outputs[0]); X, Y, Z = q.sep(q.here()); geo, K = q.keep(geo, dict(x=X, y=Y, z=Z, k=C['k'])); k = K['k']
    loose = lambda a: mul(sub(q.m('FRACT', mul(add(k, 1.), a)), .5), .0009, gi['Untidy'], mid); z1 = sub(top, mul(k, each, t)); z0 = q.mx(add(sub(z1, mul(each, t)), mul(t, .12)), 0.); s = q.cl(div(sub(.22, K['y']), .72)); deep = mul(k, each); fall = q.m('EXPONENT', mul(deep, -.10)); side = add(1., mul(K['x'], sub(q.rnd(4), .5), .9))
    a = mul(gi['Curl'], fall, side, 1.15); run = mul(s, D, .72); lift = mul(run, s, .5, a); back = mul(run, s, s, a, a, .1667)   # the free part bends in an arc and keeps its length
    x, y = add(mul(K['x'], W), loose(.618034)), add(mul(K['y'], D), back, loose(.381966)); geo = q.move(geo, q.xyz(x, y, add(sw(q.gt(K['z'], 0.), z0, z1), lift))); geo = q.store(geo, 'UVMap', q.xyz(add(mul(K['x'], W), mul(k, .0137)), add(mul(K['y'], D), mul(K['z'], t)), 0.), 'FLOAT2', 'CORNER'); geo = q.store(geo, 'wear', mul(gi['Edge wear'], .5, q.gt(q.mx(q.ab(K['x']), q.ab(K['y'])), .49), mid)); end(q, q.paint(geo, 'Paper')); return g
