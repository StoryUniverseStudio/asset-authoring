"""Flat pattern pieces, in metres, sewn into one mesh. Each piece is an outline of named edges. Edges with the same seam share their points."""
import numpy as np, math
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def curve(*p, n=40):   # a smooth line through a start, two handles and an end
    a, b, c, d = (np.array(q, float) for q in p); t = np.linspace(0, 1, n)[:, None]; return (1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d
def line(*p): return np.array(p, float)
def length(c): return float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
def along(c, n):   # n points evenly along it
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.c_[np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]

def piece(edges, h, counts):   # edges: [(seam name, points, turned round)]. Returns flat points, triangles, and which seam point each outline point is
    pts, tag = [], []
    for name, c, back in edges:
        n = counts[name]; q = along(c, n); k = [(name, (n-1-i) if back else i) for i in range(n)]
        if pts: assert np.linalg.norm(pts[-1] - q[0]) < 1e-4, (name, pts[-1], q[0]); tag[-1].append(k[0]); q, k = q[1:], k[1:]
        pts += list(q); tag += [[x] for x in k]
    assert np.linalg.norm(pts[0] - pts[-1]) < 1e-4, 'open outline'; tag[0] += tag[-1]; pts, tag = pts[:-1], tag[:-1]; P = np.array(pts); m = len(P)
    lo, hi = P.min(0), P.max(0); g = [(x + (j % 2) * h / 2, y) for j, y in enumerate(np.arange(lo[1] + h * .43, hi[1], h * .866)) for x in np.arange(lo[0] + h * .2, hi[0], h)]; g = np.array(g)
    d = np.min(np.linalg.norm(g[:, None] - P[None], axis=2), 1); nxt = np.roll(P, -1, 0); inside = np.zeros(len(g), bool)
    for a, b in zip(P, nxt): c = (a[1] > g[:, 1]) != (b[1] > g[:, 1]); inside ^= c & (g[:, 0] < (b[0]-a[0]) * (g[:, 1]-a[1]) / np.where(b[1] == a[1], 1e-9, b[1]-a[1]) + a[0])
    Q = np.r_[P, g[inside & (d > h * .62)]]; v, _, f, *_ = delaunay_2d_cdt([Vector(q) for q in Q], [(i, (i+1) % m) for i in range(m)], [], 1, 1e-7); assert len(v) == len(Q), (len(v), len(Q)); return np.array([tuple(x) for x in v]), np.array(f), tag

def sew(pieces, h, place):   # pieces: {name: edges}. place(name, flat) puts a piece near the body. Returns points, triangles, flat corner places, piece of each triangle, seam edges
    counts = {}
    for e in pieces.values():
        for n, c, _ in e: counts[n] = max(counts.get(n, 0), round(length(c) / h) + 1)
    at, tri, flat, which, seams = {}, [], [], [], {}; same = {}; pos = []; number = 0
    def find(a):
        while same.setdefault(a, a) != a: a = same[a]
        return a
    raw = []
    for name, e in pieces.items():
        P, f, tag = piece(e, h, counts); raw.append((name, P, f, tag))
        for i, t in enumerate(tag):
            for a in t: same[find((name, i))] = find(('seam', *a))
    for name, P, f, tag in raw:
        W = place(name, P); ids = []
        for i in range(len(P)):
            r = find((name, i))
            if r not in at: at[r] = len(pos); pos.append([])
            pos[at[r]].append(W[i]); ids.append(at[r])
        ids = np.array(ids); tri.append(ids[f]); flat.append(P[f]); which += [name] * len(f)
        for i, t in enumerate(tag):
            for a in t: seams.setdefault(a[0], {})[a[1]] = ids[i]
    return np.array([np.mean(p, 0) for p in pos]), np.concatenate(tri), np.concatenate(flat), which, {n: [d[i] for i in sorted(d)] for n, d in seams.items()}

def edges_of(tri, flat):   # each edge once, with its length in the flat cloth
    E = {}
    for t, p in zip(tri, flat):
        for a, b in ((0, 1), (1, 2), (2, 0)): k = tuple(sorted((int(t[a]), int(t[b])))); E.setdefault(k, []).append(np.linalg.norm(p[a] - p[b]))
    return np.array(list(E)), np.array([np.mean(v) for v in E.values()])

def settle(p, E, L, tree, steps, fall=.0006, gap=.003, rub=.7, bend=0., inner=6, squash=.3):   # the same sums the node group does. Cloth resists stretching, gives a little when squashed, falls, and grips what it rests on
    n = len(p); p = p.copy(); deg = np.bincount(E.ravel(), minlength=n).astype(float); w = (1.6 / deg)[:, None]; hit = np.zeros(n, bool)
    for k in range(steps):
        was = p.copy(); p[:, 2] -= fall * min(1, (steps - k) / (steps * .4))
        for _ in range(inner):
            d = p[E[:, 1]] - p[E[:, 0]]; l = np.linalg.norm(d, axis=1); over = (l - L) / np.maximum(l, 1e-9); over = np.where(over < 0, over * squash, over); c = d * (.5 * over)[:, None]; m = np.zeros_like(p); np.add.at(m, E[:, 0], c); np.add.at(m, E[:, 1], -c); p += m * w
        if bend: m = np.zeros_like(p); np.add.at(m, E[:, 0], p[E[:, 1]]); np.add.at(m, E[:, 1], p[E[:, 0]]); p += (m / deg[:, None] - p) * bend
        for i in range(n):
            c, no, _, di = tree.find_nearest(p[i]); c, no = np.array(c), np.array(no); hi = (p[i] - c) @ no
            if hi < gap:
                q = p[i] + no * (gap - hi); mv = q - was[i]; side = mv - no * (mv @ no); p[i] = q - side * rub * min(1., .0008 / (np.linalg.norm(side) + 1e-9))
    l = np.linalg.norm(p[E[:, 1]] - p[E[:, 0]], axis=1); return p, l / L

def soft(R, F, times=12):   # the body without its small details, which cloth doesn't follow
    E = np.array(list({tuple(sorted((f[i], f[(i+1) % 4]))) for f in F for i in range(4)})); deg = np.maximum(np.bincount(E.ravel(), minlength=len(R)), 1)[:, None]; p = R.copy(); z = np.clip((-.17 - R[:, 2]) / .05, 0, 1)[:, None] * (np.abs(R[:, 0]) < .2)[:, None]
    def blur(p):
        for _ in range(times): m = np.zeros_like(p); np.add.at(m, E[:, 0], p[E[:, 1]]); np.add.at(m, E[:, 1], p[E[:, 0]]); p = p + (m / deg - p) * .5 * z
        return p
    b = blur(R); p = b + blur(R - b); nn = np.zeros_like(p); fa = np.array(F); fn = np.cross(p[fa[:, 2]] - p[fa[:, 0]], p[fa[:, 3]] - p[fa[:, 1]]); [np.add.at(nn, fa[:, i], fn) for i in range(4)]; nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]; lack = np.maximum(((R - p) * nn).sum(1), 0)[:, None]; p = p + nn * np.minimum(blur(lack) * 1.5, .006)   # putting back what smoothing took away keeps the body its real size
    return BVHTree.FromPolygons(p.tolist(), F), p
def outward(p, tri, flat, which, tree):   # every piece faces away from the body
    tri, flat, which = tri.copy(), flat.copy(), np.array(which); n = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]); mid = p[tri].mean(1); out = np.array([tuple(tree.find_nearest(Vector(m))[1]) for m in mid])
    for w in set(which): k = which == w; s = (n[k] * out[k]).sum(); k = np.where(k)[0]; (tri.__setitem__(k, tri[k][:, ::-1]), flat.__setitem__(k, flat[k][:, ::-1])) if s < 0 else None
    return tri, flat

def layout(which):   # where each piece lies on the pattern sheet, so that none overlap
    return {n: (i * 1.2, 0.) for i, n in enumerate(sorted(set(map(str, which))))}
def inset(c, d, a=0., b=1., n=60):   # a line beside an edge, d metres to its left, over part of its length
    q = along(c, n); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; q = q + np.c_[-t[:, 1], t[:, 0]] * d; i = np.arange(n) / (n - 1); return q[(i >= a - 1e-6) & (i <= b + 1e-6)]
def band(names, lengths, high, taper, back=False):   # a strip sewn to an edge. names: lower edge, one end, top edge, other end. Lower edge runs left to right
    L = lengths; lo = line((-L / 2, 0), (L / 2, 0)); t = L * taper / 2; return [(names[0], lo, back), (names[1], line((L / 2, 0), (t, high)), False), (names[2], line((t, high), (-t, high)), False), (names[3], line((-t, high), (-L / 2, 0)), True)]
def pack(lines):   # many lines in one array: piece name, which line, points
    return np.array([p for p, _ in lines]), np.array([len(q) for _, q in lines]), np.concatenate([q for _, q in lines])
