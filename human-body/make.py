"""Builds the Human body: its mesh, which keeps MakeHuman's 19,158 vertices in their original order, and its node group."""
import bpy, numpy as np, collections, functools
from human import figure, growth, mh, nodes
from human.face import FACE
from human.files import offer, plain
from human.on_body import carried
from human.sums import Sums, X

NAME = 'Human body'
CORNERS = [(s, a) for s in ('female', 'male') for a in ('young', 'old')]   # 25 and 90 years
R, CORNEA, BULGE, GAP = .012, .0117, .0011, .0003   # the eye the lids are fitted to, and the tear film
EXPR = lambda n: sum(mh.target(f'expression/units/{a}/{n}') for a in mh.ANC) / 3


def surface(cosine, R=R, wide=CORNEA):   # same sum as nodes.eye_surface
    w = wide / 2; f = np.sqrt(R * R - w * w); sag = R + BULGE - f; rc = (w * w + sag * sag) / (2 * sag); k = R + BULGE - rc
    return np.where(cosine > f / R, k * cosine + np.sqrt(np.maximum(0, rc * rc - k * k * (1 - cosine ** 2))), R)


def margin(P, c, faces):   # the edge of the eye opening. Starts at its highest point and follows the row of edges round
    q = P - c; rho = np.hypot(q[:, 0], q[:, 2]); near = (np.linalg.norm(q, axis=1) < .022) & (q[:, 1] < -.004); up = np.where(near & (np.abs(q[:, 0]) < .003) & (q[:, 2] > 0))[0]; start = int(up[np.argmin(rho[up])])
    touch = collections.defaultdict(list); [touch[i].append(f) for f in faces for i in f]; link = lambda i: {f[(f.index(i) + d) % 4] for f in touch[i] for d in (1, -1)}
    onward = lambda a, b: [j for j in link(b) if j != a and not any(a in f and j in f for f in touch[b])]
    for first in sorted(link(start), key=lambda j: abs(P[j, 2] - P[start, 2])):
        loop = [start, first]
        while loop[-1] != start and len(loop) < 60:
            n = onward(loop[-2], loop[-1])
            if len(n) != 1: break
            loop.append(n[0])
        if loop[-1] == start and np.ptp(P[loop], 0)[2] < .02: return loop[:-1]
    raise SystemExit('No closed row of edges round the eye')


def inner(M, faces, start):   # the lining of the socket: everything on the inner side of the edge
    touch = collections.defaultdict(set); [touch[i].update(f) for f in faces for i in f]; seen, todo = {start}, [start]
    while todo:
        i = todo.pop(); new = {j for j in touch[i] if j not in seen and j not in M}; seen |= new; todo += new
    return seen


def near(P, rest, M, amounts, reach=.014):   # spreads what happens to the edge over the skin around it, less and less
    d = np.linalg.norm(rest[:, None] - rest[M][None], axis=2); w = 1 / np.maximum(d, 1e-5) ** 4; t = np.clip(1 - d.min(1) / reach, 0, 1); return (w @ amounts) / w.sum(1)[:, None] * (t * t * (3 - 2 * t))[:, None], d.min(1)


def stretch(P, M, x, z, along=0, down=0):   # makes the opening longer or taller, about its own middle, or shifts it
    e = P[M]; mid = (e.max(0) + e.min(0)) / 2; return near(P, P, M, (e - mid) * [x, 0, z] + [along, 0, -down])[0]


def fit(P, rest, c, M, lining, side, shut=False, R=R, wide=CORNEA):
    """Moves the edge of the lids back onto a round eye, seen from the front in the same place. The corners stay a little off it, as real ones do.
    The skin around follows, less and less, and the lining closes in round the eye. When shut, both edges are brought to one line."""
    e = (P - c)[M]; move = np.zeros((len(M), 3))
    if shut:
        i, j = sorted((int(np.argmin(rest[M][:, 0])), int(np.argmax(rest[M][:, 0])))); one, two = np.arange(i, j + 1), np.r_[np.arange(j, len(M)), np.arange(0, i + 1)]
        for mine, other in ((one, two), (two, one)):
            o = other[np.argsort(e[other, 0])]; z = np.interp(e[mine, 0], e[o, 0], e[o, 2]); move[mine, 2] = (z - e[mine, 2]) / 2
        move[[i, j], 2] = 0; upper = one if rest[M][one, 2].mean() > rest[M][two, 2].mean() else two; mids = np.setdiff1d(upper, [i, j]); move[mids, 2] -= .0006; e = e + move   # the upper lid comes down a touch further
    rho = np.hypot(e[:, 0], e[:, 2]); lim = .9 * R; n = np.minimum(rho, lim); y = np.zeros(len(M))
    for _ in range(12): r = np.hypot(n, y); s = surface(np.where(r > 0, -y / np.maximum(r, 1e-9), 0), R, wide) + GAP; y = -np.sqrt(np.maximum(s * s - n * n, 0))
    y += np.maximum(rho - lim, 0) * np.where(e[:, 0] * side < 0, .4, 1.1); move[:, 1] = y - e[:, 1]   # flatter towards the nose
    out, d = near(P, rest, M, move); L = np.array(sorted(lining)); x = (P - c)[L] + out[L]; r = np.linalg.norm(x, axis=1); k = np.clip(d[L] / .003, 0, 1); out[L] += x / r[:, None] * ((R + .0005 - r) * k)[:, None]; return out


LIPS = np.array([(-23.8, -62.4), (-17, -58.2), (-11, -54.4), (-5.5, -52.2), (-2.5, -52.7), (0, -53.4), (2.5, -52.7), (5.5, -52.2), (11, -54.4), (17, -58.2), (23.8, -62.4), (17, -67.6), (11, -71.1), (5.5, -72.6), (0, -73.), (-5.5, -72.6), (-11, -71.1), (-17, -67.6)], float)
def lip_edge(p):   # millimetres inside the border of the lips. Outside is negative
    a, b = LIPS, np.roll(LIPS, -1, 0); q = p[:, [0, 2]]; ab = b - a; ap = q[:, None] - a; t = np.clip((ap * ab).sum(2) / (ab * ab).sum(1), 0, 1); d = np.linalg.norm(ap - t[..., None] * ab, axis=2).min(1)
    cross = (a[:, 1] > q[:, None, 1]) != (b[:, 1] > q[:, None, 1]); hit = q[:, None, 0] < ab[:, 0] * (q[:, None, 1] - a[:, 1]) / np.where(ab[:, 1] == 0, 1e-9, ab[:, 1]) + a[:, 0]; into = (cross & hit).sum(1) % 2 == 1; d = np.where(into, d, -d); return np.where(p[:, 1] < 5, np.clip(d, -40, 40), -40)


def lips_shut(p):   # MakeHuman's lips are a little apart. Presses them together, a little further than touching, so they stay shut on other faces
    x, y, z = p.T; ax = np.abs(x); d = z - np.interp(ax, (0, 5, 10, 14, 18, 23), (-62.1, -61.65, -61.05, -61.8, -62.1, -62.)); drop = -EXPR('mouth-open')[:, 2] * 1000   # the lower lip is what an opening jaw carries down. Height can't tell, because the lips curve past each other
    out = np.zeros_like(p); out[:, 2] = np.clip((drop - 14) / 4, -1, 1) * PRESS * np.exp(-(d / 4.5) ** 2) * np.clip((24 - ax) / 4, 0, 1) * (y < -12); return out
PRESS = .0008


def inside(p, faces, nb, EYE):   # the mouth and the lining of the eyes: 1, everything else 0
    from mathutils.bvhtree import BVHTree
    out = np.zeros(len(p)); bvh = BVHTree.FromPolygons(p[:nb].tolist(), faces)
    for i in np.where((np.abs(p[:nb, 0]) < 32) & (p[:nb, 2] < -30) & (p[:nb, 2] > -92) & (p[:nb, 1] > -29) & (p[:nb, 1] < 75))[0]:
        hit = bvh.ray_cast((*p[i][:1], p[i][1] - .6, p[i][2]), (0, -1, 0))[0]
        if hit and p[i][1] - hit[1] > 2.5: out[i] = 1
    for side, g, ids, M, lining in EYE: out[ids[sorted(lining)]] = 1
    return out


def set_back(p, faces, nb, lining):   # moves the lining of the mouth away from the lips and cheeks, so an expression never pushes it out through the skin. Skin stays where it is
    lined = (lining[:len(p)] > 0) & (p[:, 2] < -28); lined[nb:] = False; E = np.array([(f[i], f[(i + 1) % 4]) for f in faces for i in range(4)])
    seen = np.zeros(len(p), bool); seen[int(np.argmax(np.where(lined & (np.abs(p[:, 0]) < 6), p[:, 1], -999)))] = True   # only what is joined to the throat. The skin under the nose is marked too, as the nose is in front of it
    while True:
        more = seen.copy(); more[E[seen[E[:, 0]], 1]] = True; more[E[seen[E[:, 1]], 0]] = True; more &= lined
        if (more == seen).all(): break
        seen = more
    lined = seen; steps = np.where(lined, 9, 0)
    for _ in range(4): low = steps.copy(); np.minimum.at(low, E[:, 0], steps[E[:, 1]] + 1); np.minimum.at(low, E[:, 1], steps[E[:, 0]] + 1); steps = np.where(lined, low, 0)
    ax = np.abs(p[:, 0]); deep = np.interp(steps, (0, 1, 2, 3), (0, 0, .6, 1.)) * (p[:, 1] < 45)
    upper = deep * np.clip((p[:, 2] + 59) / 5, 0, 1); corner = deep * np.clip((ax - 13) / 7, 0, 1) * np.clip((p[:, 2] + 84) / 8, 0, 1) * np.clip((25 - p[:, 1]) / 15, 0, 1)
    out = np.zeros_like(p); out[:, 1] = np.maximum(BACK[0] * upper, BACK[1] * corner); out[:, 0] = -np.sign(p[:, 0]) * BACK[2] * corner; return out


BACK = .005, .006, .006   # metres: back behind the upper lip, then back and inwards at the corners
EYES_APART = .005   # MakeHuman's pupils are 57 and 59 mm apart. Real averages are about 62 for women and 64 for men
GENTLER = {'Underbite': .5, 'Head width': .6, 'Head depth': .6, 'Forehead height': .35, 'Head height': .6}   # MakeHuman's go far beyond real people
def skull(p):   # how much wider to make it, as a share. MakeHuman's is about 15 mm too narrow, and tapers from the ears up instead of being widest above them. The face stays as it is
    x, y, z = p.T; soft = lambda v, a, b: (lambda s: s * s * (3 - 2 * s))(np.clip((v - a) / (b - a), 0, 1))
    return np.interp(z, (-50, -30, 0, 25, 51, 71, 87, 97, 110), (0, .01, .05, .08, .128, .135, .10, .055, .04)) * np.maximum(soft(y, 10, 60), .5 * soft(z, 22, 45))


ANCHORS = 15061, 15080, 15113, 15010, 15000, 15035   # front, left and right of the upper, then the lower, row of teeth. MakeHuman's helper points
def mesh():
    V, UV, F = mh.obj('3dobjs/base.obj'); groups = collections.defaultdict(set)
    for g, v, _ in F: groups[g] |= set(v)
    me = bpy.data.meshes.new('Human body'); me.from_pydata(V.tolist(), [], [f[1] for f in F]); assert len(me.polygons) == len(F)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV[[i for f in F for i in f[2]]].ravel().astype('f')); me.shade_smooth()
    def vec(n, a): me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.ravel().astype('f'))
    def flag(n, ids):
        x = np.zeros(len(V), bool); x[list(ids)] = True; me.attributes.new(n, 'BOOLEAN', 'POINT').data.foreach_set('value', x)
    flag('body', groups['body']); flag('eye socket', groups['helper-l-eye'])
    blink = EXPR('eye-left-closure') + EXPR('eye-right-closure'); mask = np.zeros(len(V)); nb = len(groups['body']); body = [f[1] for f in F if f[0] == 'body']; sides = ((1, sorted(groups['helper-l-eye'])), (-1, sorted(groups['helper-r-eye'])))
    corner = {(s, a): V + mh.macro(s, a) for s, a in CORNERS}
    for k, W in corner.items(): W[:, 2] -= W[:nb, 2].min()
    first = corner['female', 'young'].copy(); eyes = first[sides[0][1]].mean(0); rest = (first - [0, eyes[1], eyes[2]]) * 1000   # places on the face are named by MakeHuman's own shape
    wider = skull(rest)[:, None] * [1, 0, 0]
    for W in corner.values(): W += W * wider
    # the row of edges round each eye is the same vertices for everyone
    mean = sum(corner.values()) / 4; EYE = []
    for side, g in sides:
        c = mean[g].mean(0); ids = np.where((np.linalg.norm(mean[:nb] - c, axis=1) < .042) & (mean[:nb, 0] * side > 0))[0]; P = mean[ids]; at = {int(j): i for i, j in enumerate(ids)}; faces = [[at[i] for i in f] for f in body if all(i in at for i in f)]; M = margin(P, c, faces)
        lining = inner(set(M), faces, int(np.argmin(np.linalg.norm(P - c - [0, .0155, 0], axis=1)))); assert len(lining) < 700, len(lining); EYE.append((side, g, ids, M, lining))
        d = np.linalg.norm(P[:, None] - P[M][None], axis=2).min(1); mask[ids] = np.maximum(mask[ids], np.maximum(np.clip(1.6 - d / .008, 0, 1), np.linalg.norm(P - c, axis=1) < .021))
    seal = lips_shut((corner['female', 'young'] - [0, *corner['female', 'young'][sides[0][1]].mean(0)[1:]]) * 1000)
    def brows(apart):   # carries the brows along when the eyes move apart
        x, y, z = rest.T; near_ = np.clip((z - 5) / 8, 0, 1) * np.exp(-(np.maximum(z - 18, 0) / 14) ** 2) * np.exp(-((np.abs(x) - 32) / 24) ** 2) * np.clip(np.abs(x) / 12, 0, 1) * (y < 45); return np.outer(np.sign(x) * near_ * .8 * apart / 2 * (1 - np.clip(mask, 0, 1)) * (np.arange(len(V)) < nb), (1, 0, 0))
    out = mh.target('eyes/l-eye-trans-out') + mh.target('eyes/r-eye-trans-out')
    for W in corner.values(): W += EYES_APART / APART * out + brows(EYES_APART)
    def lids(W, R=R, wide_=CORNEA, k=1., press=1.):   # how far everything near the eyes has to move, open and shut
        op, cl = seal * press, seal * press
        for side, g, ids, M, lining in EYE:
            c = W[g].mean(0); P = W[ids]; wide = stretch(P, M, *WIDEN, -SHIFT[0] * side, SHIFT[1]); Q = P + wide; op[ids] = wide + fit(Q, Q, c, M, lining, side, R=R, wide=wide_); cl[ids] = wide + fit(Q + k * blink[ids], Q, c, M, lining, side, True, R, wide_) + (k - 1.) * blink[ids]
        return op, cl
    back = set_back(rest, body, nb, inside(rest, body, nb, EYE))
    for (s, a), W in corner.items(): op, cl = lids(W); vec(f'shape {s} {a}', W + back - V); vec(f'lids open {s} {a}', op); vec(f'lids shut {s} {a}', cl)
    spread = lambda gap: gap / APART * out + brows(gap); r0 = rest[:nb]; chin = np.where((np.abs(r0[:, 0]) < 3) & (r0[:, 2] < -85) & (r0[:, 2] > -125) & (r0[:, 1] < 20))[0]; chin = int(chin[np.argmin(r0[chin, 2])])
    cloth = [f[1] for f in F if f[0] in ('body', 'helper-tights', 'helper-skirt')]
    kids = {(s, a): growth.shape(s, a, V, corner[s, 'young'], nb, [g for _, g in sides], chin, rest, wider, spread, cloth) for s in ('female', 'male') for a in growth.STAGES}
    for (s, a), W in kids.items(): op, cl = lids(W, growth.EYE[a], growth.CORNEAS.get(a, CORNEA), growth.MOVE[a] if growth.AT[a] < 2 else 1., growth.PRESS.get(a, 1.)); vec(f'shape {s} {a}', W + back - V); vec(f'lids open {s} {a}', op); vec(f'lids shut {s} {a}', cl)
    vec('rest', rest)
    for n, a in (('lip edge', lip_edge(rest)), ('inside', np.r_[inside(rest, body, nb, EYE)[:nb], np.ones(len(V) - nb)])): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a.astype('f'))
    # marks for the parts that sit on the body, and the lining that closes in behind the lids
    tuck, skin = np.zeros(len(V)), np.zeros(len(V)); at = {tuple(sorted(e.vertices)): e.index for e in me.edges}; up, low = np.zeros(len(at), bool), np.zeros(len(at), bool)
    for side, g, ids, M, lining in EYE:
        L = np.array(sorted(lining)); tuck[ids[L]] = 1; d = np.linalg.norm(rest[ids][:, None] - rest[ids[M]][None], axis=2).min(1); near_ = np.clip(d / 3.5, 0, 1); near_[L] = 0; skin[ids] = np.maximum(skin[ids], near_)
        x = rest[ids[M], 0]; i, j = sorted((int(np.argmin(x)), int(np.argmax(x)))); n = len(M); runs = [[(k, k + 1) for k in range(i, j)], [(k % n, (k + 1) % n) for k in range(j, i + n)]]; runs.sort(key=lambda r: -np.mean([rest[ids[M[a]], 2] for a, b in r]))
        for flags, r in zip((up, low), runs):
            for a, b in r: flags[at[tuple(sorted((int(ids[M[a]]), int(ids[M[b]]))))]] = True
    for n, a in (('tuck', tuck), ('lid skin', skin)): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a.astype('f'))
    for n, a in (('lash upper', up), ('lash lower', low)): me.attributes.new(n, 'BOOLEAN', 'EDGE').data.foreach_set('value', a)
    a = np.zeros(len(V), 'i'); a[list(ANCHORS)] = range(1, 7); me.attributes.new('anchor', 'INT', 'POINT').data.foreach_set('value', a); assert a[:nb].max() == 0
    # expressions
    for n, a in poses(rest, [ids[M] for side, g, ids, M, lining in EYE]).items():
        if n != 'jaw': a[list(ANCHORS)] = 0   # only the jaw carries the teeth
        for _, g in sides: a[g] = 0   # the lids are fitted round the middle of these points, and an expression never moves the eyes
        vec('pose ' + n, a)
    for n, k in TUCK[1].items(): flag('pose ' + n, np.where(k)[0])
    me.attributes.new('pose tuck', 'FLOAT', 'POINT').data.foreach_set('value', TUCK[0].astype('f'))
    vec('blink', blink); me.attributes.new('lid', 'FLOAT', 'POINT').data.foreach_set('value', mask.astype('f'))
    # the face settings. Those that reach the lids also store how the lids have to be refitted
    BASE = (corner['female', 'young'] + corner['male', 'young']) / 2; op0, cl0 = lids(BASE); own = {'*narrow': (-.14, 0), '*wide': (.14, 0), '*low': (0, -.3), '*tall': (0, .3)}; INFO.clear()
    for name, _, lo, hi, _ in FACE + SPACING:
        for sign, shapes in (('-', lo), ('+', hi)):
            if not shapes: continue
            D = np.zeros_like(V)
            for q in shapes:
                if q in own:
                    for side, g, ids, M, lining in EYE: D[ids] += stretch(BASE[ids], M, *own[q])
                else: D += (mh.target(q) + (mh.target(q.replace('/l-', '/r-')) if '/l-' in q else 0)) * GENTLER.get(name, 1.)
            if name == 'Eye spacing':   # the brows go with the eyes
                D += brows(APART if sign == '+' else -TOGETHER)
            vec(f'face {name} {sign}', D); close = max(np.linalg.norm(D[ids[mask[ids] > 0]] - D[g].mean(0), axis=1).max() for side, g, ids, M, lining in EYE); fitted = close > 5e-5
            if fitted: op, cl = lids(BASE + D); vec(f'face {name} {sign} open', op - op0); vec(f'face {name} {sign} shut', cl - cl0)
            INFO[name, sign] = ([D[g].mean(0) for _, g in sides], fitted)
    # the body below the face
    def refit(B, D, R=R): (op, cl), (o, c) = lids(B + D, R), lids(B, R); return op - o, cl - c
    form, head, more = figure.shapes(V, nb, [g for _, g in sides], corner, rest, wider, mask, spread, APART, refit, kids, cloth); FORM.clear()
    flag('plain helper', groups['helper-genital']); flag('plain point', [int(np.argmin(np.where(np.abs(first[:nb, 0]) < .004, np.linalg.norm(first[:nb] - first[sorted(groups['helper-genital'])].mean(0), axis=1), 9)))])
    for n, (D, lid) in form.items():
        vec('form ' + n, D); FORM[n] = lid is not None
        if lid: vec(f'form {n} open', lid[0]); vec(f'form {n} shut', lid[1])
    me.attributes.new('form head', 'FLOAT', 'POINT').data.foreach_set('value', head.astype('f'))
    for (n, sign), q in {('Head height', '-'): 0, ('Head height', '+'): 0}.items(): D = mh.target('head/head-scale-vert-' + {'-': 'decr', '+': 'incr'}[sign]) * GENTLER[n]; more[f'Height, {n} {sign}'] = [(BASE + D)[:nb, 2].max() - BASE[:nb, 2].max()]
    # where an eye sits, and how far each face setting moves it, so that nothing has to copy the numbers. The other eye mirrors it
    C = {k: W[sides[0][1]].mean(0) for k, W in (corner | kids).items()}; info = {f'Eye, {s} {a}': v for (s, a), v in C.items()} | {f'Eye, {n} {end}': move[0] for (n, end), (move, _) in INFO.items() if n != 'Eye spacing' and np.abs(move).max() > 1e-6} | more
    assert all(np.allclose(move[0] * [-1, 1, 1], move[1], atol=1e-7) for move, _ in INFO.values()); assert abs(INFO['Eye spacing', '+'][0][0][0] * 2 - APART) < 1e-6 and abs(INFO['Eye spacing', '-'][0][0][0] * 2 + TOGETHER) < 1e-6
    return me, C, {k: [float(x) for x in v] for k, v in info.items()}


fade = lambda v, a, b: (lambda s: s * s * (3 - 2 * s))(np.clip((v - a) / (b - a), 0, 1))
def poses(rest, edges):
    """How far each expression moves every vertex. They start from MakeHuman's and are shaped further here. Millimetres, from the point between the eyes."""
    x, y, z = rest.T; ax, side = np.abs(x), np.sign(x); half = fade(x, -6, 6)[:, None]; move = lambda *a: np.stack([np.broadcast_to(np.asarray(k, float), x.shape) for k in a], 1) / 1000
    edge = np.min([np.linalg.norm(rest - p, axis=1) for e in edges for p in rest[e]], axis=0); away = fade(edge, 2, 13)[:, None]   # the skin at the very edge of the lids stays put, and what is round it follows more and more
    # smile: the corners go out and back as much as up, and the lips are drawn thin and flat over the teeth
    line = np.interp(ax, (0, 5, 10, 14, 18, 23), (-62.1, -61.65, -61.05, -61.8, -62.1, -62.)); d = z - line; front = fade(y, 25, 5)
    wide = np.where(ax < 25, np.sin(np.minimum(ax / 25, 1) * np.pi / 2), fade(ax, 62, 25)) * np.exp(-(d / 17) ** 2) * front; lips = np.exp(-(d / 11) ** 4) * fade(ax, 30, 20) * fade(y, 0, -10)
    cheek = sum(.55 * mh.target(f'cheek/{s}-cheek-trans-up') + .45 * mh.target(f'cheek/{s}-cheek-volume-incr') for s in 'lr')
    smile = SMILE[0] * EXPR('mouth-corner-puller') + SMILE[1] * EXPR('mouth-retraction') + cheek * fade(edge, 2, 22)[:, None] + move(side * (SMILE[2] * wide + 2.6 * lips * np.exp(-((ax - 18) / 6) ** 2)), 0, -SMILE[3] * d * lips)
    # brows
    brow = lambda n: EXPR(f'eyebrows-left-{n}') + EXPR(f'eyebrows-right-{n}')
    up = (brow('up') + .55 * brow('inner-up') + .5 * brow('extern-up')) * away; near_ = np.exp(-((z - 15) / 13) ** 2) * front; pull = near_ * np.exp(-((ax - 13) / 13) ** 2) * fade(ax, 0, 9)
    frown = (.75 * brow('down') - .3 * brow('up')) * away + move(-side * 2.6 * pull, 0, 0) * away; worry = (1.05 * brow('inner-up') - .25 * brow('extern-up')) * away + move(-side * 1.6 * pull, 0, 0) * away
    # speech. The lower lip is what an opening jaw carries down
    low = np.clip((-EXPR('mouth-open')[:, 2] * 1000 - 10) / 8, 0, 1) * (d < 3); near_lip = np.exp(-(d / 9) ** 2) * fade(ax, 30, 16) * front; wide_ = EXPR('mouth-retraction') * .45 + move(side * 4.2 * wide, 0, -.1 * d * lips)
    small = np.exp(-(ax / 7.5) ** 2) * np.exp(-(d / 10) ** 2) * front; pucker = 1.0 * EXPR('mouth-pursing') + move(0, -1.5 * small, small * np.where(low > .5, -1.6, 3.4)); funnel = .42 * EXPR('mouth-protusion') + .4 * EXPR('mouth-pursing') + .5 * EXPR('mouth-eversion') + .5 * EXPR('mouth-parling')
    press = move(0, 1.35 * near_lip, -.42 * d * lips) + .2 * EXPR('mouth-compression') * fade(ax, 34, 20)[:, None]
    tuck_ = np.exp(-((z + 63.5) / 7) ** 2) * low * fade(ax, 26, 8) * front; under = move(0, 0, 2.6 * (1 - low) * np.exp(-((z + 57) / 9) ** 2) * fade(ax, 24, 6) * front) + .7 * EXPR('mouth-parling') * (1 - low)[:, None]
    side_ = (np.abs(ax - 10) < 1) & (low > .5) & (np.abs(z + 61.7) < .75) & (y < -26)
    TUCK[:] = tuck_, {'lip edge': (ax < 2.5) & (low > .5) & (np.abs(z + 62.2) < .6) & (y < -26), 'lip left': side_ & (x > 0), 'lip right': side_ & (x < 0)}   # how much each vertex follows the lower lip, and the upper edge of that lip in the middle and on each side
    assert all(k.any() for k in TUCK[1].values()) and side_.sum() == 4, {n: int(k.sum()) for n, k in TUCK[1].items()}
    return {'pucker': pucker, 'funnel': funnel, 'wide': wide_, 'press': press, 'lip in': under, 'smile left': smile * half, 'smile right': smile * (1 - half), 'jaw': EXPR('mouth-open'), 'brow left': up * half, 'brow right': up * (1 - half), 'frown': frown, 'worry': worry,
            'apart': (EXPR('mouth-elevation') * .95 + EXPR('mouth-part-later') * .3) * (1 - .85 * fade(ax, 11, 21))[:, None]}   # the corners stay together
TUCK = [None, None]
SMILE = .42, .6, 4., .2   # MakeHuman's upward pull, its backward pull, extra width in mm, and how much thinner the lips get
POSES = {'Smile left': 'smile left', 'Smile right': 'smile right', 'Lips apart': 'apart', 'Jaw open': 'jaw', 'Brow up left': 'brow left', 'Brow up right': 'brow right', 'Frown': 'frown', 'Worry': 'worry', 'Pucker': 'pucker', 'Funnel': 'funnel', 'Wide lips': 'wide', 'Press lips': 'press', 'Lower lip in': 'lip in'}


SHIFT = .0008, .0005   # towards the nose, and down, so that a relaxed upper lid covers the top of the iris
WIDEN = .19, .17   # MakeHuman's openings are smaller than real ones
FORM = {}   # shapes of the body: whether the lids are refitted
INFO = {}   # setting and end: how far it moves each eye, and whether the lids are refitted
SPACING = [('Eye spacing', 'Eyes', ['eyes/l-eye-trans-in'], ['eyes/l-eye-trans-out'], 'Added to the distance between the eyes')]
APART, TOGETHER = .0092, .0068   # how far the two spacing shapes move the pair of eyes
TOOTH = 0, -.0224, -.0627   # just in front of the edge of the upper front teeth, in the rest position
TOOTH_SIDE = .0103, -.0214, -.0627   # and of the one beside them
def body():
    t = nodes.Tree('Human body'); S = t.setting; m, v = t.m, t.v
    S('Sex', 'Float', 0., 0, 1, 'FACTOR', '0 is female, 1 is male, by average proportions'); S('Age', 'Float', 30., 0, 100, tip='In years'); S('Eye spacing', 'Float', 0., -TOGETHER, APART, 'DISTANCE', 'Added to the distance between the eyes')
    S('Blink left', 'Float', 0., 0, 1, 'FACTOR', "On the person's own left"); S('Blink right', 'Float', 0., 0, 1, 'FACTOR')
    S('Smile left', 'Float', 0., 0, 1, 'FACTOR'); S('Smile right', 'Float', 0., 0, 1, 'FACTOR'); S('Lips apart', 'Float', 0., 0, 1, 'FACTOR'); S('Jaw open', 'Float', 0., 0, 1, 'FACTOR')
    S('Brow up left', 'Float', 0., 0, 1, 'FACTOR', 'Raises the whole brow'); S('Brow up right', 'Float', 0., 0, 1, 'FACTOR'); S('Frown', 'Float', 0., 0, 1, 'FACTOR', 'Lowers the brows and draws them together'); S('Worry', 'Float', 0., 0, 1, 'FACTOR', 'Raises the inner ends of the brows')
    S('Pucker', 'Float', 0., 0, 1, 'FACTOR', 'Rounds the lips, as for oo and w'); S('Funnel', 'Float', 0., 0, 1, 'FACTOR', 'Flares the lips forwards, as for sh and ch'); S('Wide lips', 'Float', 0., 0, 1, 'FACTOR', 'Stretches the mouth sideways, as for ee'); S('Press lips', 'Float', 0., 0, 1, 'FACTOR', 'As for m, b and p'); S('Lower lip in', 'Float', 0., 0, 1, 'FACTOR', 'Tucks the lower lip under the upper teeth, as for f and v')
    S('Look left', 'Float', 0., -.7, .7, 'ANGLE', "Where the eyes point, so that the lids ride over the cornea. Towards the person's own left"); S('Look up', 'Float', 0., -.6, .6, 'ANGLE')
    S('Eye diameter', 'Float', .024, .014, .028, 'DISTANCE'); S('Cornea width', 'Float', CORNEA, .009, .014, 'DISTANCE'); S('Cornea bulge', 'Float', BULGE, .0005, .002, 'DISTANCE'); S('Lid gap', 'Float', .0002, 0, .001, 'DISTANCE', 'Room for the tear film'); S('Lid thickness', 'Float', .0009, 0, .003, 'DISTANCE')
    S('Smoothness', 'Int', 4, 0, 5, tip='0 keeps the original vertices. At most 2 at Standard and 0 at Background'); t.detail(); S('Bust only', 'Bool', False, tip='Leaves out everything below the shoulders, for close-ups'); S('Fitting helpers', 'Bool', False, tip="Keeps MakeHuman's hidden helper shapes, for fitting clothes"); S('Skin', 'Material'); panels = {}
    for name, panel, lo, hi, tip in FACE:
        if panel not in panels: panels[panel] = t.g.interface.new_panel(panel, default_closed=True)
        S(name, 'Float', 0., -1 if lo else 0, 1, 'FACTOR', tip, panels[panel])
    figure.settings(t, S)
    old = m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', t['Age'], 25.), 65.)); male = t['Sex']; young, female = m('SUBTRACT', 1., old), m('SUBTRACT', 1., male)
    grown = growth.weights(t); sex = {'female': female, 'male': male}
    weight = {(s, a): m('MULTIPLY', m('MULTIPLY', sex[s], young if a == 'young' else old), grown[s]['adult']) for s, a in CORNERS} | {(s, a): m('MULTIPLY', sex[s], grown[s][a]) for s in sex for a in growth.STAGES}
    mix = lambda kind: t.add(*[t.scale(t.attr(f'{kind} {s} {a}'), w) for (s, a), w in weight.items()])
    every = lambda q: functools.reduce(lambda a, b: m('ADD', a, b), q)
    show = m('SUBTRACT', 1., every([m('MULTIPLY', 1. - growth.FACE[a], m('ADD', weight['female', a], weight['male', a])) for a in growth.STAGES]))   # the face settings are gentler on a small face
    moves_ = m('SUBTRACT', 1., every([m('MULTIPLY', 1. - growth.MOVE[a], m('ADD', weight['female', a], weight['male', a])) for a in growth.STAGES]))
    form, form_lids = figure.moves(t, weight, FORM, grown, sex); amount = {}
    for name, sign in INFO: x = t[name]; x = x if sign == '+' else m('MULTIPLY', x, -1.); amount[name, sign] = m('MULTIPLY', show, m('DIVIDE', m('MAXIMUM', x, 0.), {'+': APART, '-': TOGETHER}[sign]) if name == 'Eye spacing' else m('MAXIMUM', x, 0.))
    face = lambda kind: t.add(*[t.scale(t.attr(f'face {n} {s}{kind}'), a) for (n, s), a in amount.items() if not kind or INFO[n, s][1]])
    plain = t.move(t['Geometry'], t.add(t.node('GeometryNodeInputPosition'), mix('shape'), form, face(''), *[t.scale(t.attr('pose ' + a), m('MULTIPLY', t[n], moves_)) for n, a in POSES.items()]))
    spot = t.node('GeometryNodeAttributeStatistic', {'Geometry': plain, 'Selection': t.attr('plain point', 'BOOLEAN'), 'Attribute': t.node('GeometryNodeInputPosition')}, None, data_type='FLOAT_VECTOR').outputs['Mean']
    plain = t.move(plain, spot, m('MULTIPLY', m('LESS_THAN', t['Age'], 18.), t.attr('plain helper', 'BOOLEAN')))   # under 18 the helper shapes hold no anatomy. The points stay, all in one place
    # the lower lip goes exactly as far as the upper teeth are away, on any face and with the jaw anywhere
    q = Sums(t.g); q.tree = t; at = lambda sel: t.node('GeometryNodeAttributeStatistic', {'Geometry': plain, 'Selection': sel, 'Attribute': t.node('GeometryNodeInputPosition')}, None, data_type='FLOAT_VECTOR').outputs['Mean']
    age = X(q, t['Age']); small, kid = q.ramp(age, 17.5, 6.), q.ramp(age, 18., 16.5); to = lambda spot, name: t.split(v('SUBTRACT', carried(t, q, plain, t.xyz(*spot))[0], at(t.attr('pose ' + name, 'BOOLEAN'))))
    way = to(TOOTH, 'lip edge'); left, right = (X(q, to((k * TOOTH_SIDE[0], *TOOTH_SIDE[1:]), n)[1]) for k, n in ((1, 'lip left'), (-1, 'lip right')))
    across = X(q, t.split(t.attr('rest'))[0]); beside = q.ramp(q.math('ABSOLUTE', across), 3., 10.); there = left + (right - left) * q.math('LESS_THAN', across, 0.); mid_ = X(q, way[1])
    back = mid_ + .0004 * small + kid * (beside * (there - mid_) + .0014 * small - .0019 * q.ramp(q.math('ABSOLUTE', across), 10., 14.5))   # a child's teeth stand further back, and are a wider curve than the lip, so the lip has to follow them all the way round
    plain = t.move(plain, t.add(t.node('GeometryNodeInputPosition'), t.scale(t.xyz(0., back.s, way[2]), m('MULTIPLY', t['Lower lip in'], t.attr('pose tuck', 'FLOAT')))))
    centre = t.node('GeometryNodeAttributeStatistic', {'Geometry': plain, 'Selection': t.attr('eye socket', 'BOOLEAN'), 'Attribute': t.node('GeometryNodeInputPosition')}, None, data_type='FLOAT_VECTOR').outputs['Mean']
    def finish(geo):   # the stored shapes have done their work. Smoothing would carry every one of them along
        for q in ('face *', 'shape *', 'lids *', 'pose *', 'form *', 'plain *', 'blink', 'eye socket'): geo = t.node('GeometryNodeRemoveAttribute', {'Geometry': geo, 'Pattern Mode': 'Wildcard' if '*' in q else 'Exact', 'Name': q})
        return t.node('GeometryNodeSubdivisionSurface', {'Mesh': t.pick(m('MAXIMUM', t['Fitting helpers'], t['Fitting mesh']), t.node('GeometryNodeDeleteGeometry', {'Geometry': geo, 'Selection': m('MAXIMUM', m('SUBTRACT', 1., t.attr('body', 'BOOLEAN')), m('MULTIPLY', t['Bust only'], m('LESS_THAN', t.split(t.attr('rest'))[2], -235.)))}), geo, 'GEOMETRY'), 'Level': m('MULTIPLY', m('MINIMUM', t['Smoothness'], t.per(5, 2, 0)), m('SUBTRACT', 1., t['Fitting mesh']))})
    P = lambda: t.node('GeometryNodeInputPosition')
    opened = finish(t.move(plain, t.add(P(), mix('lids open'), form_lids['open'], face(' open')))); shut = finish(t.move(plain, t.add(P(), t.attr('blink'), mix('lids shut'), form_lids['shut'], face(' shut'))))
    there = t.node('GeometryNodeSampleIndex', {'Geometry': shut, 'Value': P(), 'Index': t.node('GeometryNodeInputIndex')}, data_type='FLOAT_VECTOR')
    # lids turn about the middle of the eye, so they slide over it
    left = m('GREATER_THAN', t.split(P())[0], 0.); c = t.split(centre); mid = t.xyz(m('MULTIPLY', c[0], m('SUBTRACT', m('MULTIPLY', left, 2.), 1.)), c[1], c[2]); amount = t.pick(left, t['Blink right'], t['Blink left'])
    a, b = v('SUBTRACT', P(), mid), v('SUBTRACT', there, mid); happy = m('MULTIPLY', t.pick(left, t['Smile right'], t['Smile left']), m('GREATER_THAN', t.split(b)[2], t.split(a)[2])); amount = m('ADD', amount, m('MULTIPLY', m('MULTIPLY', happy, .34), m('SUBTRACT', 1., amount)))   # a smile squeezes the lower lid up
    ra, rb = v('LENGTH', a), v('LENGTH', b); keep = m('SUBTRACT', 1., amount)
    way = v('NORMALIZE', t.add(t.scale(v('NORMALIZE', a), keep), t.scale(v('NORMALIZE', b), amount))); r = m('ADD', m('MULTIPLY', ra, keep), m('MULTIPLY', rb, amount))
    opened = t.node('GeometryNodeStoreNamedAttribute', {'Geometry': opened, 'Name': 'lid turn', 'Value': m('MULTIPLY', m('ARCCOSINE', m('MINIMUM', 1., v('DOT_PRODUCT', v('NORMALIZE', a), way))), m('SIGN', m('SUBTRACT', t.split(a)[2], t.split(b)[2])))}, data_type='FLOAT', domain='POINT')   # how far a lid has swung down, in radians. Lashes follow it
    slid = t.move(opened, t.add(mid, t.scale(way, r)), m('GREATER_THAN', v('DISTANCE', P(), there), 1e-7))
    # and are kept outside it, wherever it looks
    q = v('SUBTRACT', P(), mid); n = v('NORMALIZE', q); cu = m('COSINE', t['Look up']); look = t.xyz(m('MULTIPLY', m('SINE', t['Look left']), cu), m('MULTIPLY', m('MULTIPLY', m('COSINE', t['Look left']), cu), -1.), m('SINE', t['Look up']))
    least = m('ADD', nodes.eye_surface(t, v('DOT_PRODUCT', n, look), m('MULTIPLY', t['Eye diameter'], .5), t['Cornea width'], t['Cornea bulge'])[0], m('ADD', t['Lid gap'], m('MULTIPLY', t['Lid thickness'], t.attr('lid skin', 'FLOAT'))))
    out = t.move(slid, t.add(mid, t.scale(n, m('ADD', m('MULTIPLY', m('MAXIMUM', v('LENGTH', q), least), m('SUBTRACT', 1., t.attr('tuck', 'FLOAT'))), m('MULTIPLY', m('SUBTRACT', least, .0008), t.attr('tuck', 'FLOAT'))))), m('MAXIMUM', m('GREATER_THAN', t.attr('lid', 'FLOAT'), .001), m('GREATER_THAN', t.attr('tuck', 'FLOAT'), .001)))   # the lining dips under the eye, so nothing shows past it
    join = t.g.nodes.new('GeometryNodeJoinGeometry'); guides = plain   # the mouth's guide points come last, with no faces
    guides = t.node('GeometryNodeSeparateGeometry', {'Geometry': guides, 'Selection': m('MULTIPLY', m('GREATER_THAN', t.attr('anchor', 'INT'), .5), m('SUBTRACT', 1., t['Fitting mesh']))}, domain='POINT')
    for q_ in ('face *', 'shape *', 'lids *', 'pose *', 'form *', 'plain *', 'blink', 'eye socket'): guides = t.node('GeometryNodeRemoveAttribute', {'Geometry': guides, 'Pattern Mode': 'Wildcard' if '*' in q_ else 'Exact', 'Name': q_})
    t.g.links.new(guides, join.inputs[0]); t.g.links.new(t.node('GeometryNodeSetMaterial', {'Geometry': out, 'Material': t['Skin']}), join.inputs[0]); return t.done(join.outputs[0])


def build():
    me, _, info = mesh(); g = body(); o = bpy.data.objects.new(NAME, me); o.modifiers.new(NAME, 'NODES').node_group = g; plain(o, 'Skin', (.5, .5, .5))
    for k, v in info.items(): o[k] = v
    offer('An adjustable human body, from birth to old age, with a face that can blink, smile and open its jaw', g, o)
