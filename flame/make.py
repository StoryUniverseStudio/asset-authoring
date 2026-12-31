"""Builds the Flame node group: a volume of rising flames, calculated for each frame. Nothing is simulated or saved."""
import bpy
from shapes import group, new, PlainNodes

NAME = 'Flame'


class Flow(PlainNodes):
    """Adds noise that rises with time, and repeats exactly if Loop is above 0."""
    def clock(self):
        gi = self.gi; t = self.add(self.mul(self.N('GeometryNodeInputSceneTime').outputs['Seconds'], gi['Speed']), gi['Start time']); L = self.mx(gi['Loop'], .001); on = self.on = self.gt(gi['Loop'], .001)
        r = self.m('FLOORED_MODULO', t, L); self.t1 = self.sw(on, t, r); self.t2 = self.sw(on, t, self.sub(r, L)); w = self.mul(on, self.div(r, L)); k = self.m('SQRT', self.add(self.mul(w, w), self.mul(self.sub(1., w), self.sub(1., w)))); self.w1, self.w2 = self.div(self.sub(1., w), k), self.div(w, k)
    def rise(self, p, f, v, det=2., o=0.):   # noise that travels up at v metres a second
        a, b = (self.noise((p[0], p[1], self.sub(p[2], self.mul(t, v))), f, det, o) for t in (self.t1, self.t2)); n = self.N('GeometryNodeSwitch', input_type='FLOAT'); self.L(self.on, n.inputs[0]); self.L(a, n.inputs[1]); self.L(self.add(self.mul(a, self.w1), self.mul(b, self.w2)), n.inputs[2]); return n.outputs[0]   # the second copy costs nothing unless it loops
    def fill(self, val, lo, hi, vox, material):
        """Turns the field into a volume. A rough pass finds the parts that aren't empty, and only those get full detail."""
        def topology(size):
            t = self.N('GeometryNodeCubeGridTopology'); self.L(self.xyz(*lo), t.inputs['Bounds Min']); self.L(self.xyz(*hi), t.inputs['Bounds Max'])
            for k, a, b in zip('XYZ', lo, hi): self.L(self.cl(self.div(self.sub(b, a), size), 8., 900.), t.inputs['Resolution ' + k])
            return t.outputs[0]
        def grid(top, v): n = self.N('GeometryNodeFieldToGrid', data_type='BOOLEAN'); n.grid_items.new('FLOAT', 'Value'); self.L(top, n.inputs[0]); self.L(v, n.inputs[1]); return n.outputs[0]
        rough = self.N('GeometryNodeGridMean', data_type='FLOAT'); self.L(grid(topology(self.mul(vox, 4.)), val), rough.inputs['Grid']); rough.inputs['Width'].default_value = 1; rough.inputs['Iterations'].default_value = 2
        near = self.N('GeometryNodeSampleGrid', data_type='FLOAT'); self.L(rough.outputs[0], near.inputs['Grid']); off = self.N('GeometryNodeGridDeactivateVoxels', data_type='BOOLEAN'); self.L(topology(vox), off.inputs['Grid']); self.L(self.lt(near.outputs[0], 1e-6), off.inputs['Selection'])
        s = self.N('GeometryNodeStoreNamedGrid', data_type='FLOAT'); s.inputs['Name'].default_value = 'density'; self.L(grid(off.outputs[0], val), s.inputs['Grid']); e = self.N('GeometryNodeSetMaterial'); self.L(s.outputs[0], e.inputs[0]); self.L(material, e.inputs['Material']); self.L(e.outputs[0], self.N('NodeGroupOutput').inputs[0])


def build():
    g, I, S = group('Flame'); LV = ('Hero', 'Standard', 'Background')
    p = I.new_panel('Shape'); S(p, 'Height', 'Float', .7, .03, 5., 'DISTANCE', 'Roughly how high the flames reach'); S(p, 'Width', 'Float', .42, .01, 4., 'DISTANCE', 'Across the bottom'); S(p, 'Tongue size', 'Float', .11, .005, 1., 'DISTANCE', 'Thickness of each tongue of flame'); S(p, 'Taper', 'Float', .65, 0., 1., 'FACTOR', 'How much the fire narrows towards the top'); S(p, 'Fullness', 'Float', .6, 0., 1., 'FACTOR', 'From a few scattered tongues to a solid fire')
    p = I.new_panel('Movement'); S(p, 'Speed', 'Float', 1., 0., 5., None, '1 is natural. Lower is slow motion'); S(p, 'Turbulence', 'Float', .5, 0., 1., 'FACTOR', 'How much the flames twist and break up'); S(p, 'Wind', 'Float', 0., 0., 2., None, 'Leans the flames towards +X. 1 is about 45 degrees'); S(p, 'Loop', 'Float', 0., 0., 600., None, 'Repeats exactly after this many seconds, divided by Speed. 0 never repeats'); S(p, 'Start time', 'Float', 0., -1000., 1000., None, 'Seconds. Shows a different moment'); S(p, 'Seed', 'Int', 0, 0, 100000, None, 'A different fire for each number')
    p = I.new_panel('Look'); S(p, 'Strength', 'Float', 1., 0., 10., None, 'How bright and thick the flames are'); mat = S(p, 'Flame', 'Material', tip='The flame material'); det = S(p, 'Detail', 'Menu', tip='Size of the smallest details')
    q = Flow(g); q.clock(); gi, add, sub, mul, div, mn, mx, m, cl = q.gi, q.add, q.sub, q.mul, q.div, q.mn, q.mx, q.m, q.cl
    lv = q.choose('Detail', LV); det.default_value = 'Standard'
    H, W, T, tb = gi['Height'], gi['Width'], gi['Tongue size'], gi['Turbulence']; R = mul(W, .5)
    x, y, z = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); h = cl(div(z, H), 0., 2.); lean = mul(gi['Wind'], H); X = sub(x, mul(lean, q.pw(h, 1.4)))
    v = mul(m('SQRT', div(H, .7)), 1.25); up = cl(mul(h, 1.6)); P = (X, y, z)
    # twist: a slow sway, then smaller curls that grow with height
    f1, f2 = div(.55, T), div(1.25, T); a1, a2 = mul(T, up, add(.3, mul(tb, .9))), mul(T, up, tb, .42); sz = .5
    dx = add(mul(q.rise(P, (f1, f1, mul(f1, sz)), v, 1., 11.), a1), mul(q.rise(P, (f2, f2, mul(f2, .7)), mul(v, 1.25), 1., 13.), a2)); dy = add(mul(q.rise(P, (f1, f1, mul(f1, sz)), v, 1., 17.), a1), mul(q.rise(P, (f2, f2, mul(f2, .7)), mul(v, 1.25), 1., 19.), a2))
    X2, Y2 = add(X, dx), add(y, dy); Q = (X2, Y2, z)
    # where there is fire: tongues that thin out upwards and sideways
    prof = mx(sub(1., mul(gi['Taper'], q.pw(h, .8))), .06); r = div(m('SQRT', add(mul(X2, X2), mul(Y2, Y2))), mul(R, prof)); ft = div(.8, T)
    n1 = q.rise(Q, (ft, ft, mul(ft, .20)), v, 1., 23.); n2 = q.rise(Q, (mul(ft, 2.3), mul(ft, 2.3), mul(ft, .75)), mul(v, 1.3), 2., 29.)
    gust = q.rise((0., 0., mul(z, .4)), (div(1.6, H),) * 3, mul(v, .55), 1., 31.)
    F = add(mul(n1, 2.1), mul(n2, add(.35, mul(tb, .7)), add(.35, up)), add(-.22, mul(gi['Fullness'], .9)), mul(gust, .5, up), mul(q.pw(r, 2.4), -.6), mul(q.pw(h, 1.15), -.95))
    # flames burn in thin sheets, brightest at their edge
    skin = q.ease(F, 0., .16); inside = add(.10, mul(.90, m('EXPONENT', mul(mx(F, 0.), -4.2)))); foot = q.ease(z, 0., mul(H, .09)); old = mul(sub(1., mul(q.ease(h, .5, 1.25), .7)), sub(1., q.ease(h, 1.1, 1.45)))
    val = mul(skin, inside, foot, old, gi['Strength'])
    vox = q.pick(lv, .0022, .005, .012); vox = mul(vox, m('POWER', div(mx(H, W), .7), .8)); wide = add(mul(R, 1.2), mul(T, 1.7)); top = mul(H, 1.5); far = mul(lean, 1.75)
    lo = (mul(wide, -1.), mul(wide, -1.), 0.); hi = (add(wide, far), wide, top)
    # nothing may touch the box, or it would be cut off flat
    for v0, b0, b1 in ((x, lo[0], hi[0]), (y, lo[1], hi[1])): gap = mul(sub(b1, b0), .06); val = mul(val, q.ease(sub(v0, b0), 0., gap), q.ease(sub(b1, v0), 0., gap))
    q.fill(val, lo, hi, vox, gi['Flame']); return g


def material():
    """Glowing gas. The light on other surfaces is boosted, because a camera set for flames would otherwise see dark surroundings."""
    m = bpy.data.materials.new('Flame'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new; x = 0
    def N(kind, label='', **k):
        nonlocal x; n = t.nodes.new('ShaderNode' + kind); n.location = (x, 0); x += 200
        if label: n.label = n.name = label
        [setattr(n, a, b) for a, b in k.items()]; return n
    d = N('Attribute', attribute_name='density').outputs['Fac']; ramp = N('ValToRGB', 'Flame colours'); e = ramp.color_ramp.elements; e[0].color = (1, .075, .002, 1); e[1].color = (1, .60, .085, 1); e.new(.45).color = (1, .29, .010, 1); L(d, ramp.inputs[0])
    p = N('Math', operation='POWER'); L(d, p.inputs[0]); p.inputs[1].default_value = 1.8; b = N('Value', 'Brightness'); b.outputs[0].default_value = 62.; s = N('Math', operation='MULTIPLY'); L(p.outputs[0], s.inputs[0]); L(b.outputs[0], s.inputs[1])
    ray = N('LightPath'); w = N('Math', operation='MAXIMUM'); L(ray.outputs['Is Diffuse Ray'], w.inputs[0]); L(ray.outputs['Is Volume Scatter Ray'], w.inputs[1]); boost = N('Value', 'Light on surroundings'); boost.outputs[0].default_value = 30.
    mix = N('Mix'); L(w.outputs[0], mix.inputs[0]); mix.inputs[2].default_value = 1.; L(boost.outputs[0], mix.inputs[3]); f = N('Math', operation='MULTIPLY'); L(s.outputs[0], f.inputs[0]); L(mix.outputs[0], f.inputs[1])
    glow = N('Emission'); L(ramp.outputs[0], glow.inputs['Color']); L(f.outputs[0], glow.inputs['Strength']); L(glow.outputs[0], N('OutputMaterial').inputs['Volume']); return m


def slots(): return {'Flame': material()}
