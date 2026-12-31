"""The shapes below the face: build, height, ancestry, torso, bust and limbs. All start from MakeHuman's CC0 shapes. Imported by human_body.py.
None of them moves the eyes, except Stature, Leg length and Torso length, which carry the whole head. That keeps a face and its lids as they were."""
import numpy as np, itertools
from human import growth, mh
WEIGHT = {-1: 'minweight', 0: 'averageweight', 1: 'maxweight'}; MUSCLE = {-1: 'minmuscle', 0: 'averagemuscle', 1: 'maxmuscle'}
CUP = {-1: 'mincup', 0: 'averagecup', 1: 'maxcup'}; FIRM = {-1: 'minfirmness', 0: 'averagefirmness', 1: 'maxfirmness'}
SEXES, AGES = ('female', 'male'), ('young', 'old')
# MakeHuman's heaviest person of average muscle is still slim, and its strongest man of average weight has a smaller chest than the average man. Those are mixed with a neighbour
MIXED = {(0, 1): (.6, (-1, 1)), (1, 0): (.6, (1, 1))}
HEAD_GROWS = .3   # how much of the body's growth the head shares. In MakeHuman it shares all of it
decr, incr = ([lambda k, e=e: [y for n in both('upperleg-scale-horiz-' + e) for y in (n, k)] for e in ('decr', 'incr')])   # the thighs follow the hips
both = lambda n: ['armslegs/l-' + n, 'armslegs/r-' + n]
# name, panel, shapes for the low end, shapes for the high end, what it does. A number scales the shape before it
PARTS = [
    ('Shoulder width', 'Torso', ['measure/measure-shoulder-dist-decr'], ['measure/measure-shoulder-dist-incr'], ''),
    ('Chest', 'Torso', ['measure/measure-bust-circ-decr'], ['measure/measure-bust-circ-incr'], 'Distance round it'),
    ('Underbust', 'Torso', ['measure/measure-underbust-circ-decr'], ['measure/measure-underbust-circ-incr'], 'Distance round the ribs'),
    ('Waist', 'Torso', ['measure/measure-waist-circ-decr'], ['measure/measure-waist-circ-incr'], 'Distance round it'),
    ('Belly', 'Torso', ['stomach/stomach-tone-incr'], ['stomach/stomach-pregnant-incr', .6], 'Toned to rounded'),
    ('Hips', 'Torso', ['measure/measure-hips-circ-decr', .45, 'hip/hip-scale-horiz-decr', .6, 'hip/hip-scale-depth-decr', .25, 'measure/measure-thigh-circ-decr', .5, *decr(.5)], ['measure/measure-hips-circ-incr', .45, 'hip/hip-scale-horiz-incr', .6, 'hip/hip-scale-depth-incr', .25, 'measure/measure-thigh-circ-incr', .5, *incr(.5)], 'Distance round them'),
    ('Bottom', 'Torso', ['buttocks/buttocks-volume-decr'], ['buttocks/buttocks-volume-incr'], ''),
    ('Torso length', 'Torso', ['torso/torso-scale-vert-decr'], ['torso/torso-scale-vert-incr', .42], ''),
    ('Bust height', 'Bust', ['breast/breast-trans-down'], ['breast/breast-trans-up'], ''),
    ('Arm length', 'Limbs', ['measure/measure-upperarm-length-decr', 1., 'measure/measure-lowerarm-length-decr', 1.], ['measure/measure-upperarm-length-incr', 1., 'measure/measure-lowerarm-length-incr', 1.], ''),
    ('Leg length', 'Limbs', ['armslegs/upperlegs-height-decr', 1., 'armslegs/lowerlegs-height-decr', 1.], ['armslegs/upperlegs-height-incr', 1., 'armslegs/lowerlegs-height-incr', 1.], ''),
    ('Upper arm', 'Limbs', ['measure/measure-upperarm-circ-decr'], ['measure/measure-upperarm-circ-incr'], 'Distance round it'),
    ('Forearm', 'Limbs', both('lowerarm-fat-decr'), both('lowerarm-fat-incr'), 'Distance round it'),
    ('Thigh', 'Limbs', ['measure/measure-thigh-circ-decr'], ['measure/measure-thigh-circ-incr'], 'Distance round it'),
    ('Calf', 'Limbs', ['measure/measure-calf-circ-decr'], ['measure/measure-calf-circ-incr'], 'Distance round it'),
    ('Hand size', 'Limbs', both('hand-scale-decr'), both('hand-scale-incr'), ''),
    ('Foot size', 'Limbs', both('foot-scale-decr'), both('foot-scale-incr'), '')]
LENGTHS = 'Leg length', 'Torso length'


def total(shapes):
    out, i = 0, 0
    while i < len(shapes):
        k = shapes[i + 1] if i + 1 < len(shapes) and not isinstance(shapes[i + 1], str) else None; out = out + mh.target(shapes[i]) * (1. if k is None else k); i += 1 if k is None else 2
    return out


def shapes(V, nb, eyes, corner, rest, widen, near_lids, apart, APART, lids, kids, faces):
    """Returns {name: (movement of every vertex, how the lids are refitted or None)}, and the numbers that say where the eyes and the top of the head go."""
    fade = lambda v, a, b: (lambda s: s * s * (3 - 2 * s))(np.clip((v - a) / (b - a), 0, 1)); z = rest[:, 2]; first = corner['female', 'young']; base = (first + corner['male', 'young']) / 2
    head = fade(z, -195, -120); high = first[:, 2]; upper = fade(z, -900, -150)[:, None]; low = 1 - fade(high, .05, .45); wide = 1 + widen; sole = np.where(first[:nb, 2] < .012)[0]
    eye = lambda D: np.array([D[g].mean(0) for g in eyes]); out, info = {}, {}
    def ground(D): D = D.copy(); D[:, 2] -= low * D[sole, 2].mean(); return D   # the feet stay on the floor
    def still(D):   # the eyes stay where they are
        r = eye(D).mean(0) * [0, 1, 1]; D = D - r * upper; e = eye(D); D = D + apart(-(e[0, 0] - e[1, 0])); left = eye(D); assert np.abs(left).max() < 2e-4, left
        for g, m in zip(eyes, left): D[g] -= m
        return D
    calm = lambda D: D * (1 - np.clip(near_lids, 0, 1))[:, None]   # leaves the lids alone
    def keep(name, D, refit=False, on=None, R=.012):
        out[name] = (D, lids(base if on is None else on, D, R) if refit else None); move = eye(D)[0]
        if np.abs(move).max() > 1e-6: info[f'Eye, {name}'] = move
        rise = (base + D)[:nb, 2].max() - base[:nb, 2].max()
        if name.split(' ')[0] in ('Stature', 'Leg', 'Torso'): info[f'Height, {name}'] = [rise]
    # height: MakeHuman's for the body, while the head keeps more of its own size
    ring = (z[:nb] > -165) & (z[:nb] < -140) & (np.abs(rest[:nb, 0]) < 80); mid = base[np.r_[tuple(eyes)]].mean(0); tall = {}
    for sign, end in (('-', 'min'), ('+', 'max')):
        D = ground(mh.target(f'macrodetails/height/female-young-averagemuscle-averageweight-{end}height')); grown = (first + D)[:nb, 2].max() / first[:nb, 2].max() - 1; k = HEAD_GROWS * grown; own = k * (base - mid); go = (D[:nb][ring] - own[:nb][ring]).mean(0) * [0, 1, 1]
        D = D * wide; D += head[:, None] * (own + go - D)
        for g in eyes: D[g] = own[g] + go
        tall[sign] = D; keep(f'Stature {sign}', D, True)
    def level(D):   # takes away any difference in height, which has its own control
        e = eye(D).mean(0)[2]; s = '-' if e > 0 else '+'; return D + tall[s] * (-e / eye(tall[s]).mean(0)[2])
    # ancestry
    for s, a in itertools.product(SEXES, AGES + ('child',)):
        on, R = (kids[s, a], growth.EYE[a]) if a == 'child' else (None, .012)
        one = {x: mh.target(f'macrodetails/{x}-{s}-{a}') for x in mh.ANC}; mean = sum(one.values()) / 3
        one = {x: still(level(ground((D - mean) * wide))) for x, D in one.items()}; mean = sum(one.values()) / 3; names = [f'{x} {s} {a}' for x in one]   # an even mix has to add up to nothing at all
        for n, D in zip(names, one.values()): keep(n, D - mean, True, on, R)
        for i in (0, 1):
            m = sum(out[n][1][i] for n in names) / 3
            for n in names: out[n][1][i][:] -= m
    # build: every mix of fat and muscle, because they can't simply be added together
        universal = lambda m, w: mh.target(f'macrodetails/universal-{s}-{a}-{MUSCLE[m]}-{WEIGHT[w]}'); plain = mh.target(f'macrodetails/universal-{s}-{a}-averagemuscle-averageweight')
        for m, w in itertools.product((-1, 0, 1), repeat=2):
            if m or w: keep(f'build {m} {w} {s} {a}', calm(still(level(ground(((universal(m, w) if (m, w) not in MIXED else (1 - MIXED[m, w][0]) * universal(m, w) + MIXED[m, w][0] * universal(*MIXED[m, w][1])) - plain) * wide)))))
    for s in SEXES:
        for sign, end in (('-', 'uncommon'), ('+', 'ideal')): keep(f'Proportions {sign} {s}', calm(still(level(ground(mh.target(f'macrodetails/proportions/{s}-young-averagemuscle-averageweight-{end}proportions'))))))
        keep(f'youth {s}', still((lambda D: (D - eye(D).mean(0)) * head[:, None])(mh.macro(s, 'child') - mh.macro(s, 'young'))), True)   # a younger face. MakeHuman's child is about 12
    for s in SEXES: keep(f'plain {s}', growth.plain(corner[s, 'young'], nb, faces))   # a plain chest for everyone under 18
    for a in AGES:
        for c, f in itertools.product((-1, 0, 1), repeat=2):
            if c or f: keep(f'bust {c} {f} {a}', calm(still(ground(mh.target(f'breast/female-{a}-averagemuscle-averageweight-{CUP[c]}-{FIRM[f]}')))))
    for name, _, lo, hi, _ in PARTS:
        for sign, q in (('-', lo), ('+', hi)):
            D = total(q)
            if name == 'Leg length': D = D - [0, 0, D[sole, 2].mean()]; D[:, 2] += (eye(D).mean(0)[2] - D[:, 2]) * fade(z, -300, -150)
            elif name == 'Torso length': D[:, :] = D + head[:, None] * (eye(D).mean(0) * [0, 0, 1] - D)
            else: D = calm(still(ground(D)))
            keep(f'{name} {sign}', D)
    for (s, a), W in (corner | kids).items(): info[f'Height, {s} {a}'] = [W[:nb, 2].max()]
    return out, head, info


def settings(t, S):
    """Added after the older settings, so that saved files still find those."""
    panel = {n: t.g.interface.new_panel(n, default_closed=True) for n in ('Build', 'Ancestry', 'Torso', 'Bust', 'Limbs')}; put = lambda n, d, lo, hi, tip, p: S(n, 'Float', d, lo, hi, 'FACTOR', tip, panel[p])
    put('Stature', 0., -1, 1, "Short to tall. 0 is the average for the sex. The head grows less than the body", 'Build'); put('Body fat', 0., -1, 1, 'Lean to heavy', 'Build'); put('Muscle', 0., -1, 1, 'Slight to strong', 'Build'); put('Proportions', 0., -1, 1, 'Uneven to classical', 'Build')
    for n in ('African', 'Asian', 'European'): put(n, 1 / 3, 0, 1, 'Its share, against the other two', 'Ancestry')
    put('Ancestry in the face', 1., 0, 1, '0 keeps the face as it is and changes only the body', 'Ancestry'); put('Bust size', 0., -1, 1, 'Women only', 'Bust'); put('Bust firmness', 0., -1, 1, 'Women only', 'Bust')
    for n, p, lo, hi, tip in PARTS: put(n, 0., -3 if n == 'Torso length' else -1, 1, tip, p)
    S('Fitting mesh', 'Bool', False, tip="Gives only MakeHuman's own 19,158 points in their order, for fitting clothes and finding joints. Smoothness, Detail and Bust only do nothing")


def moves(t, corners, stored, grown, sex_):
    """Adds the shapes up. Returns the movement, and the movement of the lids for 'open' and 'shut'."""
    m = t.m; low = lambda n: m('MAXIMUM', m('MULTIPLY', t[n], -1.), 0.); up = lambda n: m('MAXIMUM', t[n], 0.); mid = lambda n: m('SUBTRACT', 1., m('ABSOLUTE', t[n])); step = lambda n: {-1: low(n), 0: mid(n), 1: up(n)}
    fat, muscle, size, firm = step('Body fat'), step('Muscle'), step('Bust size'), step('Bust firmness'); w = {}; sex = {'female': m('SUBTRACT', 1., t['Sex']), 'male': t['Sex']}; follow = t['Ancestry in the face']
    all_ = m('MAXIMUM', m('ADD', m('ADD', t['African'], t['Asian']), t['European']), 1e-6); share = {k: m('DIVIDE', t[n], all_) for k, n in zip(mh.ANC, ('African', 'Asian', 'European'))}
    old = m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', t['Age'], 25.), 65.)); age = {'young': m('SUBTRACT', 1., old), 'old': old}; youth = m('MULTIPLY', m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', 25., t['Age']), 7.)), .15)
    adult = m('SUBTRACT', 1., m('LESS_THAN', t['Age'], 18.)); size_ = m('ADD', *[m('MULTIPLY', sex_[s], grown[s]['height']) for s in SEXES])   # lengths and girths shrink along with the body
    for n in ['Stature'] + [p[0] for p in PARTS]: k = m('MULTIPLY', size_, adult) if n == 'Bust height' else size_; w[n + ' -'], w[n + ' +'] = m('MULTIPLY', low(n), k), m('MULTIPLY', up(n), k)
    of = {(s, a): c for (s, a), c in corners.items() if a in AGES} | {(s, 'child'): m('ADD', m('ADD', corners[s, 'child'], m('MULTIPLY', growth.BUILD['toddler'], corners[s, 'toddler'])), m('ADD', m('MULTIPLY', growth.BUILD['baby'], corners[s, 'baby']), m('MULTIPLY', growth.BUILD['newborn'], corners[s, 'newborn']))) for s in SEXES}
    for (s, a), c in of.items():
        for x in mh.ANC: w[f'{x} {s} {a}'] = m('MULTIPLY', c, share[x])
        for f, g in itertools.product((-1, 0, 1), repeat=2):
            if f or g: w[f'build {f} {g} {s} {a}'] = m('MULTIPLY', c, m('MULTIPLY', muscle[f], fat[g]))
    for s in SEXES: w[f'Proportions - {s}'], w[f'Proportions + {s}'], w[f'youth {s}'] = m('MULTIPLY', m('MULTIPLY', sex[s], size_), low('Proportions')), m('MULTIPLY', m('MULTIPLY', sex[s], size_), up('Proportions')), m('MULTIPLY', m('MULTIPLY', sex[s], grown[s]['adult']), youth); w[f'plain {s}'] = m('MULTIPLY', m('MULTIPLY', sex[s], grown[s]['adult']), m('SUBTRACT', 1., adult))
    for a in AGES:
        for c, f in itertools.product((-1, 0, 1), repeat=2):
            if c or f: w[f'bust {c} {f} {a}'] = m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', sex['female'], adult), age[a]), m('MULTIPLY', size[c], firm[f]))
    assert w.keys() == stored.keys(), w.keys() ^ stored.keys(); kin = lambda n: n.split(' ')[0] in mh.ANC; every = lambda names, end='': t.add(*[t.scale(t.attr(f'form {n}{end}'), w[n]) for n in names])
    where = m('SUBTRACT', 1., m('MULTIPLY', t.attr('form head', 'FLOAT'), m('SUBTRACT', 1., follow)))
    body = t.add(every([n for n in w if not kin(n)]), t.scale(every([n for n in w if kin(n)]), where)); fitted = [n for n in w if stored[n]]
    return body, {e: t.add(every([n for n in fitted if not kin(n)], ' ' + e), t.scale(every([n for n in fitted if kin(n)], ' ' + e), follow)) for e in ('open', 'shut')}
