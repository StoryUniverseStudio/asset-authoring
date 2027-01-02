"""A looping walk for Human figure, as one Action of bone angles.

It starts from average joint angles of healthy adults. Then it finds the smallest changes that keep a planted foot where it was put, on the default adult and inside everyone's joint limits. The arms, spine and head are worked out from the hips.
"""
import json, os
import bpy, numpy as np
import library
NAME = 'Human walk'
WHO = 'Human figure'
STRIDE = 1.18   # metres for two steps, by the default adult
WIDTH = .052    # from the middle to each foot, in metres
FRAMES, FPS = 26, 24
H, M = 7, 60    # how many waves make each curve, and at how many moments the feet are checked
TOP, LOW, FLEX, CLEAR = 17.5, 4.5, 9., .030   # the furthest back a thigh goes, the straightest a knee gets and the most an ankle bends, in degrees, and how high a swinging foot is lifted, in metres
OUT = 7.        # how much further out the arms are held than in the still pose, in degrees
HEEL, BALL, TOES = (0., .31), (.085, .55), (.13, .605)   # when each part of the foot is on the ground, as a share of the cycle
pi2 = 2 * np.pi; rad = np.radians; inv = np.linalg.inv


def rot(e):   # angles in the order YXZ into turns, as Blender does it
    x, y, z = np.moveaxis(np.asarray(e, float), -1, 0); c, s = np.cos, np.sin; o, i = np.zeros_like(x), np.ones_like(x)
    m = lambda *r: np.stack([np.stack(q, -1) for q in r], -2)
    return m((c(z), -s(z), o), (s(z), c(z), o), (o, o, i)) @ m((i, o, o), (o, c(x), -s(x)), (o, s(x), c(x))) @ m((c(y), o, s(y)), (o, i, o), (-s(y), o, c(y)))


def angles(m):   # and back
    return np.stack([np.arcsin(np.clip(m[..., 2, 1], -1, 1)), np.arctan2(-m[..., 2, 0], m[..., 2, 2]), np.arctan2(-m[..., 0, 1], m[..., 1, 1])], -1)


def four(r, at=None):
    m = np.zeros((len(r), 4, 4)); m[:, :3, :3] = r; m[:, 3, 3] = 1
    if at is not None: m[:, :3, 3] = at
    return m


def figure():   # where each bone is at rest in the default adult, the skin under the left foot with the bones that move it, and the still Walking pose
    home = os.path.join(library.FOLDER, 'human-figure'); bpy.ops.wm.open_mainfile(filepath=os.path.join(home, WHO + '.blend')); rig = bpy.data.objects[WHO + ', rig']; root = bpy.data.objects[WHO]
    if rig.animation_data: rig.animation_data.action = None
    for b in rig.pose.bones: b.rotation_euler = (0, 0, 0)
    root['Stand on the floor'] = 0; root.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = rig.evaluated_get(dg); names = [b.name for b in rig.data.bones]; rest = np.stack([np.array(e.pose.bones[n].matrix) for n in names])
    d = bpy.data.objects[WHO + ', floor'].evaluated_get(dg).data; n = len(d.vertices)
    def read(k, kind, c=1): v = np.empty(n * c, kind); d.attributes[k].data.foreach_get('vector' if c == 3 else 'value', v); return v.reshape(n, c) if c > 1 else v
    p = read('position', 'f', 3).astype(float); bone = np.stack([read(f'bone {i}', 'i') for i in range(1, 7)], 1); share = np.stack([read(f'bone share {i}', 'f') for i in range(1, 7)], 1); k = (p[:, 0] > 0) & (p[:, 2] < p[:, 2].min() + .1)
    with open(os.path.join(home, WHO + '.json'), encoding='utf-8') as f: pose = json.load(f)['rigs'][0]['poses']['Walking']
    return names, rest, p[k], bone[k], share[k], pose


def closed(x, y):   # a smooth curve through points in one cycle, which joins up with itself
    x = np.array(x); v = np.interp(np.linspace(0, 1, 400, endpoint=False), np.concatenate([x - 1, x, x + 1]), np.tile(np.array(y, float), 3)); f = np.fft.rfft(v) / 400
    return lambda t: f[0].real + 2 * sum((f[k] * np.exp(1j * pi2 * k * np.asarray(t))).real for k in range(1, H + 1))


def waves(t, each=range(1, H + 1)): return np.concatenate([np.ones((len(t), 1))] + [f(pi2 * k * t)[:, None] for k in each for f in (np.cos, np.sin)], 1)


def even(t): return waves(t, (2, 4, 6))   # the same for both steps


def on(a, b, soft=.025): return lambda t: np.clip(np.minimum((t - a) / soft, (b - t) / soft) + .5, 0, 1)


# Degrees of bend as the left heel lands (0), flattens, passes under the body, pushes off (about 0.6) and swings through
HIP = closed([0, .1, .2, .3, .4, .5, .6, .7, .8, .87, .95], [27, 24, 14, 3, -6, -10, -3, 13, 25, 29, 28])
KNEE = closed([0, .07, .14, .25, .4, .5, .6, .72, .8, .9, .97], [4, 13, 19, 12, 4, 9, 36, 60, 51, 18, 3])
ANKLE = closed([0, .07, .2, .3, .45, .55, .62, .7, .8, .9], [0, -7, 4, 7, 10, 0, -18, -8, 0, 1])
TOE = closed([0, .08, .4, .5, .58, .63, .72, .85], [14, 0, 0, 14, 32, 26, 8, 12])


def pelvis(t):   # its tilt, list and turn, and its sway towards the foot that carries the weight
    return rad(np.stack([1. * np.cos(2 * pi2 * (t - .02)), -3.5 * np.sin(pi2 * (t + .10)), -4.5 * np.cos(pi2 * (t - .02))], -1)), .018 * np.sin(pi2 * (t - .05))


def turned(e): o = np.zeros(len(e)); f = lambda *v: rot(np.stack(v, -1)); return f(o, o, e[:, 2]) @ f(o, e[:, 1], o) @ f(e[:, 0], o, o)


def legs(names, rest, skin, bone, share):   # the left leg's eight angles at any time, and the hips' small movement forwards
    ix = {n: names.index(n) for n in ('hips', 'thigh.L', 'shin.L', 'foot.L', 'toes.L')}; line = list(ix); step = {c: inv(rest[ix[p]]) @ rest[ix[c]] for p, c in zip(line, line[1:])}; ph = np.arange(M) / M; w, v2 = waves(ph), even(ph); e, sway = pelvis(ph)
    start = np.stack([4.7 - HIP(ph), 0 * ph, 0 * ph, KNEE(ph) - 7.5, 2.8 - ANKLE(ph), 0 * ph, 0 * ph, -TOE(ph)], 1); firm = np.array([1/5, 1/4, 1/4, 1/5, 1/2.5, 1/3, 1/4, 1/8]) * .6   # at rest the joints are already a little bent
    own = {c: (share * np.isin(bone, [ix[c]] if c != 'toes.L' else [i for i, n in enumerate(names) if n.endswith('.L') and 'toe' in n])).sum(1) for c in line[1:]}; hips = four(turned(e)) @ four(np.tile(rest[ix['hips']][:3, :3], (M, 1, 1)))
    def bend(a, fore, up, k):
        h = hips.copy(); h[:, :3, 3] = rest[ix['hips']][:3, 3] + np.stack([sway, fore, up], -1); q = rad(a); o = np.zeros(M); at = np.concatenate([skin[k], np.ones((len(k), 1))], 1); out = 0
        for c, r in zip(line[1:], (q[:, :3], np.stack([q[:, 3], o, o], -1), q[:, 4:7], np.stack([q[:, 7], o, o], -1))): h = h @ step[c] @ four(rot(r)); out = out + own[c][k][None, :, None] * np.einsum('tij,kj->tki', h @ inv(rest[ix[c]]), at)[:, :, :3]
        return out
    sole = np.where(skin[:, 2] < .012)[0]; back, front = skin[sole][:, 1].max(), skin[sole][:, 1].min()
    def pick(lo, hi, n=8): k = sorted((i for i in sole if lo <= skin[i, 1] <= hi and skin[i, 2] < .01), key=lambda i: (skin[i, 1], skin[i, 0])); return np.array(k)[np.linspace(0, len(k) - 1, n).astype(int)]
    parts = [pick(back - .05, back - .008), pick(-.155, -.118), pick(front + .004, front + .03)]; down = [on(*HEEL)(ph) + on(*HEEL)(ph - 1), on(*BALL)(ph), on(*TOES)(ph)]; some = sole[::max(1, len(sole) // 60)]; swing = on(.66, .93, .05)(ph)
    K, E = w.shape[1], v2.shape[1]; n = 8 * K + 2 * E + 1; high = np.repeat([0] + [k for k in range(1, H + 1) for _ in (0, 1)], 1); middle = WIDTH - skin[parts[1]][:, 0].mean()
    take = lambda x: (x[:8 * K].reshape(K, 8), x[8 * K:8 * K + E], np.concatenate([[0], x[8 * K + E:-2]]), x[-2:])
    def wrong(x):   # everything that should be nothing, in millimetres or degrees
        c, u, f, o = take(x); a = w @ c; r = []
        for k, d in zip(parts, down): v = bend(a, v2 @ f, v2 @ u, k); m = v - skin[k][None]; r += [(d[:, None] * q / .001 * .35).ravel() for q in (m[..., 0] - o[0], m[..., 1] - o[1] - STRIDE * ph[:, None], v[..., 2] - skin[k][None, :, 2] * .5)]
        v = bend(a, v2 @ f, v2 @ u, some)[..., 2]; r += [np.minimum(0, v).ravel() / .001 * .3, swing * np.minimum(0, v.min(1) - CLEAR) / .001 * .7, ((a - start) * firm).ravel(), np.maximum(0, a[:, 0] - TOP) * 4, np.maximum(0, -a[:, 3] - LOW) * 4, np.maximum(0, -a[:, 4] - FLEX) * 4]
        return np.concatenate(r + [(c * (high[:, None] > 3) * high[:, None] * .12).ravel(), v2 @ f / .004 * .5, [(o[0] - middle) / .002]])
    x = np.zeros(n); x[:8 * K] = np.linalg.lstsq(w, start, rcond=None)[0].ravel(); x[-2:] = middle, -STRIDE * .3; r = wrong(x); best = r @ r; ease = 1.
    for _ in range(60):   # least squares, a little better each time
        J = np.stack([(wrong(x + np.eye(1, n, j)[0] * 1e-4) - r) / 1e-4 for j in range(n)], 1); A, g, was = J.T @ J, J.T @ r, best
        for _ in range(8):
            y = x - np.linalg.solve(A + ease * np.diag(np.diag(A) + 1e-9), g); q = wrong(y)
            if q @ q < best: x, r, best = y, q, q @ q; ease = max(ease / 4, 1e-7); break
            ease *= 4
        if was - best < was * 1e-5: break
    c, u, f, o = take(x); return lambda t: waves(t % 1) @ c, lambda t: even(t) @ f


def whole(names, rest, leg, fore, pose):   # every bone's angles in degrees at each frame, and where the hips are
    t = np.arange(FRAMES) / FRAMES; keys = {}; other = np.array([1, -1, -1]); hinge = lambda a: np.stack([a, 0 * a, 0 * a], -1); spin = {n: rest[i][:3, :3] for i, n in enumerate(names)}
    def both(b, f): keys[b + '.L'] = f(t); keys[b + '.R'] = f(t + .5) * other   # the right side does the same half a cycle later, mirrored
    both('thigh', lambda u: leg(u)[:, :3]); both('shin', lambda u: hinge(leg(u)[:, 3])); both('foot', lambda u: leg(u)[:, 4:7]); both('toes', lambda u: hinge(leg(u)[:, 7]))
    for b, late in (('collar', .02), ('upper arm', .03), ('forearm', .06), ('hand', .09)):   # in the still pose, the left arm is furthest forward and the right one furthest back
        f, k = np.array(pose[b + '.L']), np.array(pose[b + '.R']) * other
        if b == 'forearm': f, k = np.array([-20., 0, 0]), np.array([-35., 0, 0])
        if b == 'hand': f, k = f + [0, 12, 0], k + [0, 12, 0]   # the backs of relaxed hands face a little forwards
        if b == 'upper arm': f, k = f + [0, 0, OUT], k + [0, 0, OUT]   # so that hands pass wide hips and loose clothes
        both(b, lambda u: (f + k) / 2 - (f - k) / 2 * np.cos(pi2 * (u - late))[:, None])
    for b, v in pose.items():
        if b[:-2].rstrip(' 123') in ('index', 'middle', 'ring', 'little', 'thumb'): keys[b] = np.tile(np.array(v, float), (FRAMES, 1))
    e, sway = pelvis(t); q = turned(e); B = spin['hips']; keys['hips'] = np.degrees(angles(B.T @ q @ B))
    line = ['spine 1', 'spine 2', 'spine 3', 'spine 4', 'spine 5', 'neck 1', 'neck 2', 'neck 3', 'head']; mean = np.array([[pose[b][0], 0, 0] for b in line]); share = np.ones((9, 3)); share[:5, 1] = .35, .5, 1, 1.2, 1; share[4, 2] = .8; share[8, 1] = 1.2; step = [spin[p].T @ spin[c] for p, c in zip(['hips'] + line, line)]
    def up(a, m):   # how the chest and the head are turned in the room
        m = m @ B; out = []
        for b, s, v in zip(line, step, a):
            m = m @ s @ rot(rad(v))
            if b in ('spine 5', 'head'): out.append(np.degrees(angles(m @ spin[b].T)))
        return np.concatenate(out)
    still = up(mean, np.eye(3)); got = []
    for i in range(FRAMES):   # the chest turns against the hips, and the head stays nearly level and looks ahead
        _, list_, turn = np.degrees(e[i]); want = np.array([still[0], -.25 * list_, -.8 * turn, still[3], -.05 * list_, 0.]); x = np.zeros(27); f = lambda x: up(mean + x.reshape(9, 3) * share, q[i])
        for _ in range(6): r = f(x) - want; J = np.stack([(f(x + np.eye(1, 27, j)[0] * .01) - r - want) / .01 for j in range(27)], 1); x = x - J.T @ np.linalg.solve(J @ J.T + 1e-6 * np.eye(6), r)
        got.append(mean + x.reshape(9, 3) * share)
    for j, b in enumerate(line): keys[b] = np.array(got)[:, j]
    return {n: keys[n] for n in names if n in keys}, (B.T @ np.stack([sway, fore(t), 0 * t])).T


def build():
    names, rest, skin, bone, share, pose = figure(); keys, at = whole(names, rest, *legs(names, rest, skin, bone, share), pose)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0; s = bpy.context.scene; s.render.fps, s.render.fps_base = FPS, 1; s.frame_start, s.frame_end = 1, FRAMES
    a = bpy.data.actions.new(NAME); slot = a.slots.new('OBJECT', WHO + ', rig'); bag = a.layers.new('Walk').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
    def put(path, i, v, group):   # the last key is the first one again, and the curve repeats for ever
        c = bag.fcurves.new(path, index=i, group_name=group); c.keyframe_points.add(FRAMES + 1); c.keyframe_points.foreach_set('co', np.stack([np.arange(FRAMES + 1) + 1, np.append(v, v[0])], 1).ravel())
        for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO'
        c.modifiers.new('CYCLES'); c.update()
    for b, v in keys.items():
        for i in range(3): put(f'pose.bones["{b}"].rotation_euler', i, rad(v[:, i]), b)
    for i in range(3): put('pose.bones["hips"].location', i, at[:, i], 'hips')
    a.use_frame_range = True; a.frame_start, a.frame_end = 1, FRAMES + 1; a.use_cyclic = True; a.use_fake_user = True; a.asset_mark(); a.asset_data.description = 'Two steps of a relaxed walk, on the spot. Repeats after 26 frames'
