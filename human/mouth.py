"""What Teeth and Tongue share: MakeHuman's CC0 meshes, fitted to the body, and the nodes that carry them with the skull and the jaw."""
import bpy, os, sys, zipfile, numpy as np
from human import mh
from human.on_body import body, carried, rnd, scaled, start, store
from human.sums import X
NAMES = {'teeth': 'teeth/teeth_base/teeth_base', 'tongue': 'tongue/tongue01/tongue01'}


def mouth_part(name, own=()):
    t, q = start(name); S = t.setting; [S(*o) for o in own]; S('Smoothness', 'Int', 2, 0, 4, tip='At most 1 at Standard and 0 at Background'); mats = ('Enamel', 'Gum') if name == 'Teeth' else ('Tongue',); [S(m, 'Material') for m in mats]
    skull, jaw = carried(t, q); w = X(q, t.attr('with jaw', 'FLOAT')); geo = t['Geometry']
    if name == 'Teeth':
        num = X(q, t.attr('tooth', 'INT')); k = X(q, t['Crooked']) * q.math('GREATER_THAN', num, .5); r = lambda s: rnd(q, s, -.00035, .00035, t.attr('tooth', 'INT')); geo0 = q.xyz(r(1) * k, r(2) * k, r(3) * k * .7).s
    if name == 'Tongue':   # shaped before it is carried. The tip belongs to the roof of the mouth when it is up, and lies between the rows of teeth when it is out
        up, out = X(q, t['Tongue up']), X(q, t['Tongue out']); x, y, z = q.split(t.node('GeometryNodeInputPosition')); x, y, z = x * 1000., y * 1000., z * 1000.; tip = q.ramp(y, 14., -10.); far = q.ramp(y, 30., -12.)
        geo = t.move(geo, t.add(t.node('GeometryNodeInputPosition'), q.xyz(x * (out * tip * .22 + .07) * -.001, (out * far * -11.5 + up * tip * -.6 + tip * 1.6 * (1. - up) * (1. - out)) * .001, (up * tip * 5.4 - (z + 63.) * tip * (.5 * out + .15 * up) + out * tip * .9) * .001).s)); geo = store(t, geo, 'with jaw', w * (1. - .95 * up * tip) * (1. - .5 * out * tip * (1. - up)), 'FLOAT')
        small = q.ramp(X(q, t['Age']), 17.5, 6.); x, y, z = q.split(t.node('GeometryNodeInputPosition')); geo = t.move(geo, q.xyz(x * (1. - .07 * small), y + small * .0024, z + small * (z * 1000. + 63.) * -.0001 - small * .0003).s)
        skull, jaw = carried(t, q); w = X(q, t.attr('with jaw', 'FLOAT'))
    if name == 'Teeth':   # each tooth rises out of the gum at its own age, and a milk tooth is gone when the next one is due
        age, comes, goes = X(q, t['Age']), X(q, t.attr('comes', 'FLOAT')), X(q, t.attr('goes', 'FLOAT')); there = q.ramp(age, comes, comes + .9); deep = (1. - there) * 7.5 * .001; geo0 = t.add(geo0, q.xyz(0., .0018 * q.ramp(age, 17.5, 6.), deep * (1. - 2. * q.math('GREATER_THAN', w, .5)) + .35 * q.ramp(age, 1., 0.) * w * q.most(q.split(t.node('GeometryNodeInputPosition'))[2] * -1. - .066, 0.)).s)   # a newborn's lower gum is shallower, to stay inside the chin
    pos = t.add(scaled(t, skull, 1. - w), scaled(t, jaw, w)); pos = t.add(pos, geo0) if name == 'Teeth' else pos; geo = t.move(geo, pos)
    if name == 'Teeth': geo = t.node('GeometryNodeDeleteGeometry', {'Geometry': geo, 'Selection': q.math('GREATER_THAN', q.math('GREATER_THAN', num, .5) * (q.math('LESS_THAN', age, comes) + q.math('GREATER_THAN', age, goes)), .5).s})
    geo = t.node('GeometryNodeSetShadeSmooth', (t.node('GeometryNodeSubdivisionSurface', {'Mesh': geo, 'Level': t.m('MINIMUM', t['Smoothness'], t.per(4, 1, 0))}),)); geo = t.node('GeometryNodeSetMaterial', {'Geometry': geo, 'Material': t[mats[-1]]})
    if name == 'Teeth': geo = t.node('GeometryNodeSetMaterial', {'Geometry': geo, 'Selection': q.math('GREATER_THAN', X(q, t.attr('tooth', 'INT')), .5).s, 'Material': t['Enamel']})
    return t.done(geo)


# years, from the front tooth to the last, upper then lower. Rounded from general knowledge
COMES = (7.4, 8.4, 11.4, 10.4, 11., 6.4, 12.3, 16.9), (6.4, 7.4, 10.4, 10.8, 11.4, 6.2, 11.9, 16.9)
MILK_COMES = (.8, .9, 1.4, 1.2, 2.1), (.6, 1., 1.5, 1.3, 2.)
MILK = (.86, .86, .92, .84, .94), (.88, .86, .86, .88, 1.)   # their size against the grown-up tooth. The back two are small molars


def stored(which, W, eye, milk=False):   # the CC0 mesh, fitted to the average young woman, in the same rest position as the body
    path = os.environ.get('MAKEHUMAN_ASSETS', ''); z = zipfile.ZipFile(path) if os.path.isfile(path) else sys.exit('Set MAKEHUMAN_ASSETS to the MakeHuman system assets. See human/README.md'); n = NAMES[which]; faces = []; count = 0
    for l in z.read(n + '.obj').decode().splitlines():
        a = l.split(); count += a[:1] == ['v']
        if a[:1] == ['f']: faces.append([int(x.split('/')[0]) - 1 for x in a[1:]])
    raw = W[:, [0, 2, 1]] * [1, 1, -1] * 10; sc = np.ones(3); P = []; on = False
    for l in z.read(n + '.mhclo').decode().splitlines():
        a = l.split()
        if not a: continue
        if a[0] in ('x_scale', 'y_scale', 'z_scale'): k = 'xyz'.index(a[0][0]); sc[k] = abs(raw[int(a[1])][k] - raw[int(a[2])][k]) / float(a[3])
        elif a[0] == 'verts': on = True
        elif on and len(a) == 9: P.append(sum(raw[int(i)] * float(b) for i, b in zip(a[:3], a[3:6])) + np.array(a[6:], float) * sc)
        elif on and len(a) == 1 and a[0].isdigit(): P.append(raw[int(a[0])])
        elif on and not a[0][0].isdigit(): on = False
    P = np.array(P)[:, [0, 2, 1]] * [1, -1, 1] * .1 - eye; assert len(P) == count; step = lambda v, a, b: (lambda s: s * s * (3 - 2 * s))(np.clip((v - a) / (b - a), 0, 1)); mm = P * 1000
    if which == 'tongue': jaw = step(mm[:, 1], 45, 8)
    else:
        par = np.arange(count)
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for f in faces:
            for i in f[1:]: par[find(i)] = find(f[0])
        part = np.array([find(i) for i in range(count)]); ids, size = np.unique(part, return_counts=True); num = np.zeros(count, 'i'); tip = np.zeros(count); bite = mm[:, 2] - .12 * (mm[:, 1] + 16); jaw = step(bite, -57., -61.); k = 0
        for i, s in zip(ids, size):
            if s > 500: continue
            k += 1; m = part == i; num[m] = k; low = bite[m].mean() < -59.; jaw[m] = low; h = mm[m, 2]; tip[m] = (h - h.min()) / np.ptp(h) if low else (h.max() - h) / np.ptp(h)
        lows = len(set(num[(jaw == 1) & (num > 0)])); print('teeth', k, 'lower', lows); assert (k, lows) == (32, 16)
    if which == 'teeth': P = P + np.outer(1 - jaw, (0, -.0015, -.002)) + np.outer(jaw, (0, .0009, -.0022))   # the upper row overlaps the lower, as in a normal bite
    come, go = np.zeros(count), np.full(count, 999.)
    if which == 'teeth':   # numbered from the front to the back on each side
        slot = {}
        for low in (0, 1):
            for side in (-1, 1): k = [i for i in range(1, 33) if (jaw[num == i].mean() > .5) == bool(low) and P[num == i, 0].mean() * side > 0]; k.sort(key=lambda i: np.arctan2(abs(P[num == i, 0].mean()), -(P[num == i, 1].mean() - .03))); assert len(k) == 8; slot.update({(low, side, n_): i for n_, i in enumerate(k)})
        for (low, side, n_), i in slot.items(): come[num == i] = COMES[low][n_] + .1 * side
        if milk:
            Q, FQ, extra = [], [], {k: [] for k in ('num', 'tip', 'jaw', 'come', 'go')}; total = 0
            for (low, side, n_), i in slot.items():
                if n_ > 4: continue
                src = slot[low, side, n_ if n_ < 3 else 5]; m = num == src; ids = np.where(m)[0]; at = {int(j): x for x, j in enumerate(ids)}; p = P[m]; here = P[num == i]; mid = (p.max(0) + p.min(0)) / 2; to = (here.max(0) + here.min(0)) / 2; a = here - to
                turn_ = lambda j: (lambda c: np.arctan2(abs(c[0]), -(c[1] - .03)) * side)((P[num == j].max(0) + P[num == j].min(0)) / 2); d = turn_(i) - turn_(src); R_ = np.array([[np.cos(d), -np.sin(d), 0], [np.sin(d), np.cos(d), 0], [0, 0, 1]])
                k = MILK[low][n_]; r = ((p - mid) * [k, k, .78]) @ R_.T; edge = here[:, 2].max() if low else here[:, 2].min(); r[:, 2] += edge - (r[:, 2].max() if low else r[:, 2].min()) + (-.0006 if low else .0006); r[:, :2] += to[:2]
                Q.append(r); FQ += [[at[j] + total for j in f] for f in faces if f[0] in at]; total += len(ids); n__ = len(ids); extra['num'].append(np.full(n__, len(Q))); extra['tip'].append(tip[m]); extra['jaw'].append(np.full(n__, float(low))); extra['come'].append(np.full(n__, MILK_COMES[low][n_])); extra['go'].append(np.full(n__, COMES[low][n_] - .45 + .1 * side))
            P, faces = np.concatenate(Q), FQ; num, tip, jaw, come, go = (np.concatenate(extra[k]) for k in ('num', 'tip', 'jaw', 'come', 'go')); num = num.astype('i'); print('milk teeth', len(Q))
    me = bpy.data.meshes.new('Milk teeth' if milk else which.capitalize()); me.from_pydata(P.tolist(), [], faces)
    if which == 'teeth': me.attributes.new('tooth', 'INT', 'POINT').data.foreach_set('value', num); me.attributes.new('tip', 'FLOAT', 'POINT').data.foreach_set('value', tip.astype('f')); me.attributes.new('comes', 'FLOAT', 'POINT').data.foreach_set('value', come.astype('f')); me.attributes.new('goes', 'FLOAT', 'POINT').data.foreach_set('value', go.astype('f'))
    me.attributes.new('with jaw', 'FLOAT', 'POINT').data.foreach_set('value', jaw.astype('f')); me.shade_smooth(); return me


def rest():   # the average young woman that the meshes are fitted to, and the middle between her eyes
    V, _, F = mh.obj('3dobjs/base.obj'); W = V + mh.macro('female', 'young'); W[:, 2] -= W[:13380, 2].min(); return W, W[sorted({i for f in F if f[0] == 'helper-l-eye' for i in f[1]})].mean(0) * [0, 1, 1]
