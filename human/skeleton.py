"""The bones, joints and skin weights of a person, worked out on the fitting mesh. Used by Human rig.

It starts from MakeHuman's CC0 joints and weights, joined into fewer bones. The fingers, thumbs and toes are our own:
- Finger bone lengths follow Buryanov and Kotiuk, Proportions of Hand Segments, 2010.
- Knuckles sit under the skin of the palm's edge, not at the webs of the fingers, and each finger bends the way its nail faces.
- Toe joints sit at the usual share of the foot's length.
Only the left side is worked out. The right one mirrors it."""
import json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from human import mh
SKIN, ALL, SHOULDER = 13380, 19158, .5   # points of the skin, points of the fitting mesh, and how much of the arm's turn the shoulder takes
FINGERS, TOES = ('thumb', 'index', 'middle', 'ring', 'little'), ('big', 'second', 'third', 'fourth', 'little')
un = lambda a: a / np.linalg.norm(a); smooth = lambda a: np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1)); step = lambda x, w: smooth((x + w) / (2 * w))


def bones():   # {our bone: (parent, where it starts, where it ends, the MakeHuman bones it takes over)}, parents first, as Blender lists them
    B = {'hips': (None, ('head', 'root'), ('head', 'spine04'), ['root', 'pelvis.L', 'pelvis.R'])}; up = 'hips'
    for i, b in enumerate(('spine05', 'spine04', 'spine03', 'spine02', 'spine01'), 1): B[f'spine {i}'] = (up, ('head', b), ('tail', b), [b] + (['breast.L', 'breast.R'] if b == 'spine02' else [])); up = f'spine {i}'
    for i in (1, 2, 3): B[f'neck {i}'] = (up, ('head', f'neck0{i}'), ('tail', f'neck0{i}'), [f'neck0{i}']); up = f'neck {i}'
    B['head'] = (up, ('head', 'head'), ('tail', 'head'), ['head'])
    for s in 'LR':
        k = lambda n: f'{n}.{s}'; add = lambda name, parent, start, end, *takes: B.__setitem__(k(name), (parent, start, end, [k(t) for t in takes])); h, t = (lambda n: ('head', k(n))), (lambda n: ('tail', k(n)))
        add('collar', 'spine 5', h('clavicle'), h('upperarm01'), 'clavicle'); add('shoulder half', k('collar'), h('upperarm01'), h('lowerarm01'), 'shoulder01')
        add('upper arm', k('collar'), h('upperarm01'), h('lowerarm01'), 'upperarm02'); add('upper arm twist', k('collar'), h('upperarm01'), h('upperarm02'), 'upperarm01')
        add('forearm', k('upper arm'), h('lowerarm01'), h('wrist'), 'lowerarm01'); add('forearm twist', k('forearm'), h('lowerarm02'), h('wrist'), 'lowerarm02'); add('hand', k('forearm'), h('wrist'), h('finger3-1'), 'wrist')
        for f, n in enumerate(FINGERS, 1):
            up = k('hand')
            if f > 1: add(n + ' palm', up, h(f'metacarpal{f-1}'), h(f'finger{f}-1'), f'metacarpal{f-1}'); up = k(n + ' palm')
            for j in (1, 2, 3): add(f'{n} {j}', up, h(f'finger{f}-{j}'), t(f'finger{f}-{j}'), f'finger{f}-{j}'); up = k(f'{n} {j}')
        add('thigh', 'hips', h('upperleg01'), h('lowerleg01'), 'upperleg02'); add('thigh twist', 'hips', h('upperleg01'), h('upperleg02'), 'upperleg01')
        add('shin', k('thigh'), h('lowerleg01'), h('foot'), 'lowerleg01', 'lowerleg02'); add('foot', k('shin'), h('foot'), h('toe2-1'), 'foot'); add('toes', k('foot'), h('toe2-1'), t('toe2-3'))   # toes curls them all, and moves no skin itself
        for f, n in enumerate(TOES, 1):
            up = k('toes')
            for j in ((1, 2) if f == 1 else (1, 2, 3)): add(f'{n} toe {j}', up, h(f'toe{f}-{j}'), t(f'toe{f}-{j}'), f'toe{f}-{j}'); up = k(f'{n} toe {j}')
    out = {}
    def down(b): out[b] = B[b]; [down(c) for c in B if B[c][0] == b]
    down('hips'); return out


class Skeleton:
    """points: the fitting mesh at rest, in metres. faces: its faces."""
    def __init__(self, points, faces):
        self.bones = bones(); self.names = list(self.bones); self.points = points; self.rig = json.loads(mh.text('rigs/default.mhskel')); self.places = {'head': {}, 'tail': {}}; self.hinges = {}
        self.weights = self.start(); self.faces = [f for f in faces if max(f) < SKIN]; self.look(); self.digits()
    def at(self, i): return self.points[i].mean(0)
    def where(self, r): return self.places[r[0]].get(r[1]) or self.rig['joints'][self.rig['bones'][r[1]][r[0]]]   # the points whose middle is one end of a bone
    def head(self, b): return self.at(self.where(self.bones[b][1]))
    def tail(self, b): return self.at(self.where(self.bones[b][2]))
    def along(self, b): return un(self.tail(b) - self.head(b))

    def start(self):   # MakeHuman's weights, given to the bones that take its bones over
        taken = {m: n for n, b in self.bones.items() for m in b[3]}; W = np.zeros((ALL, len(self.names)))
        for m, rows in json.loads(mh.text('rigs/default_weights.mhw'))['weights'].items():
            if not rows: continue
            while m not in taken: m = self.rig['bones'][m]['parent']
            i, v = np.array(rows).T; W[i.astype(int), self.names.index(taken[m])] += np.maximum(v, 0)
        return W / W.sum(1, keepdims=True)

    def look(self):   # which points and faces touch, and which points mirror each other
        P, self.edges = self.points, {}; self.tree = BVHTree.FromPolygons(P.tolist(), [t for f in self.faces for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))])
        for f in self.faces:
            a = P[list(f)]; n = un(np.cross(a[2] - a[0], a[3] - a[1]))
            for i, j in zip(f, f[1:] + f[:1]): self.edges.setdefault((min(i, j), max(i, j)), []).append((n, a.mean(0)))
        kd = KDTree(SKIN); [kd.insert(P[i], i) for i in range(SKIN)]; kd.balance(); self.near = kd; self.mirror = np.array([kd.find((-x, y, z))[1] for x, y, z in P[:SKIN]])

    def hit(self, p, d):   # where a line from inside meets the skin, and the share of each corner there
        q, _, i, _ = self.tree.ray_cast(Vector(p) + Vector(d) * 1e-5, Vector(d))
        if q is None: raise SystemExit('A line from a joint missed the skin')
        f = self.faces[i // 2]; t = (f[0], f[1], f[2]) if i % 2 == 0 else (f[0], f[2], f[3]); return np.array(q), dict(zip(t, np.clip(np.linalg.lstsq(self.points[list(t)].T, np.array(q), rcond=None)[0], 0, 1)))

    def centre(self, p, d):   # the middle of a finger there, as points to average
        a = un(np.cross(d, [.3, .5, .8])); b = np.cross(d, a)
        for r in range(4):
            parts = [(1, self.hit(p, s * (math.cos(t) * a + math.sin(t) * b))[1]) for t in np.arange(4) * math.pi / 4 for s in (1, -1)]; p = p * .5 + .5 * np.mean([self.at(mix([x])) for x in parts], 0) if r < 3 else p
        return mix(parts)

    def nail(self, b):   # the way a nail faces, from the groove round it
        P = self.points; mine = set(np.where(self.own == self.names.index(b))[0].tolist()); d = self.along(b); g = []
        for (i, j), fs in self.edges.items():
            if i in mine and j in mine and len(fs) == 2:
                (m, a), (n, c) = fs; turn = math.degrees(math.acos(np.clip(m @ n, -1, 1)))
                if (m - n) @ (a - c) < 0 and turn > 12: g.append((*((P[i] + P[j]) / 2), turn))
        g = np.array(g); o = (g[:, :3] * g[:, 3:]).sum(0) / g[:, 3].sum() - P[list(mine)].mean(0); return un(o - d * (o @ d))

    def ends(self, b, d, low=False):   # the six points at the tip of a finger or toe
        P = self.points; mine = np.where(self.own == self.names.index(b))[0].tolist(); tip = min(mine, key=lambda i: P[i][1]) if low else max(mine, key=lambda i: P[i] @ d); return sorted(mine, key=lambda i: np.linalg.norm(P[i] - P[tip]))[:6]

    def digits(self):
        self.own = self.weights.argmax(1); self.own[SKIN:] = -1; hd, at, H, I = self.head, self.at, {}, self.names.index; T = {}; web = {}; turn = {}
        length = {'thumb': (46.22, 31.57, 27.34), 'index': (39.78, 22.38, 19.66), 'middle': (44.63, 26.33, 21.35), 'ring': (41.37, 25.65, 21.25), 'little': (32.74, 18.11, 19.69)}   # mm
        lean = {'index': -.02, 'middle': .06, 'ring': .16, 'little': .27}   # a closing finger leans in towards the base of the thumb
        wrist = hd('hand.L'); up = un(hd('middle 1.L') - wrist); over = un(hd('index 1.L') - hd('little 1.L')); over = un(over - up * (over @ up)); back = np.cross(up, over); back *= np.sign(back @ self.nail('middle 3.L'))   # along the hand, across it to the thumb's side, and out of its back
        for n, f in enumerate(FINGERS, 1):
            o = self.nail(f'{f} 3.L'); c2 = self.centre(hd(f'{f} 2.L'), self.along(f'{f} 2.L')); d = self.along(f'{f} 3.L'); near = self.ends(f'{f} 3.L', d); tip = at(near); a, b, c = length[f]
            c3 = self.centre(at(self.centre(hd('thumb 3.L'), d)) if f == 'thumb' else at(c2) + (tip - at(c2)) * b / (b + c), un(tip - at(c2)))
            if f == 'thumb': u = un(wrist - at(c2)); p = at(c2) + u * .0462 * .95; side = un(o - u * (o @ u)); share = .5
            else:   # under its finger across the palm, and one bone's length back from the middle joint
                m = self.centre(hd(f'{f} 1.L'), self.along(f'{f} 1.L')); q = lambda p: np.array([(p - wrist) @ over, (p - wrist) @ up, (p - wrist) @ back]); a2, aw = q(at(c2)), q(hd(f'{f} 1.L')); x = aw[0] * .92
                p = wrist + over * x + up * (a2[1] - math.sqrt((a * .001) ** 2 - (a2[0] - x) ** 2)) + back * (a2[2] * .3); web[f] = np.linalg.norm(at(m) - at(c2)); side = back; share = .42
            c1 = mix([(1 - share, self.hit(p, side)[1]), (share, self.hit(p, -side)[1])]); H.update({f'finger{n}-{j}.L': c for j, c in ((1, c1), (2, c2), (3, c3))}); T[f'finger{n}-3.L'] = near; P = [at(c1), at(c2), at(c3), tip]
            for j in (1, 2, 3):
                d = un(P[j] - P[j-1]); h = un(np.cross(o, d))
                if f != 'thumb': g = np.cross(P[1] - P[0], -back + over * lean[f]); g = un(g - d * (g @ d)); g *= np.sign(g @ h); h = un(g * (.75 if j < 3 else .5) + h * (0, .25, .5)[j-1]); h = un(h - d * (h @ d))
                turn[f'{f} {j}.L'] = h
        J = lambda n, j: at(H[f'finger{n}-{j}.L']); across = un(J(2, 1) - J(5, 1)); across *= np.sign(across @ turn['middle 1.L']); turn.update({b: across for b in ['hand.L'] + [f'{f} palm.L' for f in FINGERS[1:]]})
        # toes
        V = self.points; foot = [i for i in range(SKIN) if self.names[self.own[i]].endswith('.L') and ('toe' in self.names[self.own[i]] or self.names[self.own[i]] == 'foot.L')]; heel, front, floor = V[foot][:, 1].max(), V[foot][:, 1].min(), V[foot][:, 2].min(); toes = []
        for n, (f, share) in enumerate(zip(TOES, (.73, .74, .72, .68, .63)), 1):
            last = 2 if f == 'big' else 3; o = hd(f'{f} toe 1.L'); k = hd('foot.L'); y = heel - share * (heel - front); p = np.array([o[0] + (k[0] - o[0]) * .35 * (y - o[1]) / (k[1] - o[1]), y, floor + .012])
            H[f'toe{n}-1.L'] = mix([(.6, self.hit(p, (0, 0, 1.))[1]), (.4, self.hit(p, (0, 0, -1.))[1])])
            for j in range(2, last + 1): H[f'toe{n}-{j}.L'] = self.centre(hd(f'{f} toe {j}.L') - np.array([0, 0, .003]), self.along(f'{f} toe {j}.L'))
            T[f'toe{n}-{last}.L'] = self.ends(f'{f} toe {last}.L', None, True); toes.append((f, [at(H[f'toe{n}-{j}.L']) for j in range(1, last + 1)] + [at(T[f'toe{n}-{last}.L'])], np.linalg.norm(o - at(H[f'toe{n}-1.L']))))
        fingers = [(f, [J(n, 1), J(n, 2), J(n, 3), at(T[f'finger{n}-3.L'])], (J(n, 2) - J(n, 1)) @ un(J(n, 2) - J(n, 1)) - web.get(f, 0)) for n, f in enumerate(FINGERS, 1)]
        self.share(fingers, toes, across); flip = lambda d: {**d, **{b[:-1] + 'R': [int(self.mirror[i]) for i in v] for b, v in d.items()}}
        self.places = {'head': flip(H), 'tail': flip(T)}; self.hinges = {**turn, **{b[:-1] + 'R': h * [1, -1, -1] for b, h in turn.items()}}

    def share(self, fingers, toes, across):   # how much of each bone's turn the skin of the hands and feet takes
        V = self.points[:SKIN]; first = self.weights[:SKIN]; I = self.names.index; many = lambda bs: [I(b) for b in bs]
        def chain(P, h1, h2):   # the shares past joints 1, 2 and 3
            t = [step((V - P[j]) @ (un(P[j+1] - P[j]) if j == 0 else un(un(P[j+1] - P[j]) + un(P[j] - P[j-1]))), h1 if j == 0 else h2) for j in range(len(P) - 1)]; out = []; left = np.ones(len(V))
            for x in t[::-1]: out.append(left * x); left = left * (1 - x)
            return out[::-1]
        def onto(rows, kind, spread, h1, h2, line):   # blends a row of fingers or toes into what they grow from
            names = [[b for b in self.names if b.endswith('.L') and b[:-3] == f + kind] for f, _, _ in rows]; mine = np.array([first[:, many(g)].sum(1) for g in names]); lat = []
            for _, P, _ in rows: d = un(P[1] - P[0]); r = V - P[0]; r = r - np.outer(r @ d, d); lat.append(np.abs(r @ line))
            soft = np.exp(-(np.array(lat) / spread) ** 2) + 1e-9; soft /= soft.sum(0); one = (mine == mine.max(0)) * 1.; past = np.array([(V - P[0]) @ un(P[1] - P[0]) for _, P, _ in rows]); best = mine.argmax(0)
            e = step(np.take_along_axis(past, best[None], 0)[0] - np.array([w for _, _, w in rows])[best], .005) * (mine.sum(0) > .3); cols = np.zeros_like(first)
            for g, (_, P, _), m in zip(names, rows, soft * (1 - e) + one * e):
                for b, s in zip(g, chain(P, h1, h2)): cols[:, I(b)] += m * s
            return cols, cols.sum(1), many([b for g in names for b in g])
        hand = first[:, [i for i, b in enumerate(self.names) if b.endswith('.L') and b.split()[0].split('.')[0] in ('hand',) + FINGERS and 'toe' not in b]].sum(1); cols, tot, all_ = onto(fingers[1:], ' ', .0065, .009, .0048, across); base = first.copy()
        for f, _, _ in fingers[1:]: base[:, I(f'{f} palm.L')] += base[:, many(f'{f} {j}.L' for j in (1, 2, 3))].sum(1)
        base[:, all_] = 0; P = fingers[0][1]; th = many(f'thumb {j}.L' for j in (1, 2, 3)); u = un(P[1] - P[0]); a = (V - P[0]) @ u; r = np.linalg.norm(V - P[0] - np.outer(np.clip(a, 0, np.linalg.norm(P[1] - P[0])), u), axis=1)
        grown = np.maximum(first[:, th].sum(1), smooth((.026 - r) / .014) * step(a, .012) * (hand > .5)); base[:, th] = 0; none = base.sum(1); base /= np.maximum(none, 1e-9)[:, None]; tc = np.zeros_like(base)
        for i, s in zip(th, chain(P, .012, .0055)): tc[:, i] = grown * s
        new = tc + (1 - tc.sum(1))[:, None] * (cols + (1 - tot)[:, None] * base); new[none < 1e-6] = tc[none < 1e-6]; new /= new.sum(1, keepdims=True); on_hand = (hand > .02)[:, None]; W = np.where(on_hand, new, first)
        cols, tot, all_ = onto(toes, ' toe ', .007, .010, .004, np.array([1., 0, 0])); base = first.copy(); base[:, I('foot.L')] += base[:, all_].sum(1); base[:, all_] = 0; on_foot = (first[:, all_ + [I('foot.L')]].sum(1) > .98)[:, None]
        W = np.where(on_foot, cols + (1 - tot)[:, None] * base, W); W = np.maximum(W, 0); W /= W.sum(1, keepdims=True); pairs = np.array(list(self.edges)); i, j = np.r_[pairs[:, 0], pairs[:, 1]], np.r_[pairs[:, 1], pairs[:, 0]]; count = np.bincount(i, minlength=SKIN)[:, None]; even = .5 * (on_hand | on_foot)
        for _ in range(4): s = np.zeros_like(W); np.add.at(s, i, W[j]); W = W * (1 - even) + even * s / count   # evens out the steps between neighbours
        other = many(b[:-1] + {'L': 'R', 'R': 'L'}[b[-1]] if b[-2:] in ('.L', '.R') else b for b in self.names); left = np.where(V[:, 0] > 1e-5)[0]; full = W.copy(); full[self.mirror[left]] = W[left][:, other]
        out = self.weights.copy(); out[:SKIN] = full; changed = np.abs(full - first).max(1) > .01
        for i in range(SKIN, ALL):   # the clothes surface and the other helpers copy the nearest skin there
            j = self.near.find(self.points[i])[1]
            if changed[j]: out[i] = full[j]
        self.weights = out.astype('f').astype(float); self.weights /= self.weights.sum(1, keepdims=True)


def mix(parts):   # weighted places on the skin, as a list of points to average
    w = {}
    for s, ps in parts:
        for i, v in ps.items(): w[i] = w.get(i, 0) + s * v
    total = sum(w.values()); return [int(i) for i, v in w.items() for _ in range(int(round(v / total * 96)))]
