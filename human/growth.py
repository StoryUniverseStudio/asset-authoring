"""How a person grows. Four stages are shaped here, a newborn, a one-year-old, a two-year-old and an eight-year-old, and Age moves between them and the adult. Heights follow the WHO medians. The other numbers are our own rounded estimates. Imported by human_body.py and figure.py."""
import numpy as np
from human import mh
STAGES = 'toddler', 'child', 'baby', 'newborn'; AT = {'newborn': 0, 'baby': 1, 'toddler': 2, 'child': 8}   # years
AGE = 2, 5, 8, 11, 13, 15, 18
TALL = {'female': (.53, .665, .785, .885, .963, .99, 1.), 'male': (.495, .62, .725, .81, .885, .962, 1.)}   # height as a share of the same person's adult height
HEAD = {'female': {'toddler': .825, 'child': .94, 'baby': .785, 'newborn': .585}, 'male': {'toddler': .765, 'child': .885, 'baby': .73, 'newborn': .54}}   # the head as a share of the adult's
PUPILS = {'toddler': .048, 'child': .0545, 'baby': .0455, 'newborn': .0395}; EYE = {'toddler': .0105, 'child': .0115, 'baby': .01, 'newborn': .0085}   # metres apart, and the radius of the eye
ROUND = {'toddler': .6, 'child': .9, 'baby': .5, 'newborn': .4}   # how much of the adult skull's extra width a child gets
FACE = {'toddler': .6, 'child': .85, 'baby': .45, 'newborn': .35}   # how strongly the face settings show
MOVE = {'toddler': .82, 'child': .94, 'baby': .74, 'newborn': .58}   # how far expressions move the face
BUILD = {'toddler': .65, 'child': 1., 'baby': .5, 'newborn': .3}


EARLY = (0, .25, .5, 1, 2); SMALL = {'female': (.3013, .3667, .403, .4539, .53), 'male': (.2832, .3488, .3839, .43, .495)}   # the same, before 2
PRESS = {}   # how firmly the lips are shut
CORNEAS = {'newborn': .010}   # how wide the clear front of the eye is. By 1 it has nearly its full width


def plain(W, nb, faces, rounds=400):
    """Smooths the chest, so that nobody under 18 has any anatomical detail there. The helper shapes for clothes over it are smoothed the same way. Returns the movement."""
    m = np.linalg.norm(mh.target('breast/female-young-averagemuscle-averageweight-maxcup-averagefirmness') - mh.target('breast/female-young-averagemuscle-averageweight-mincup-averagefirmness'), axis=1); m = np.clip(m / m[:nb].max() * 6, 0, 1); skin = np.where(m[:nb] > .02)[0]
    for i in range(nb, len(W)): d = np.linalg.norm(W[skin] - W[i], axis=1); m[i] = m[skin[d.argmin()]] * np.clip((.05 - d.min()) / .03, 0, 1)
    e = np.array(sorted({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in faces for i in range(len(f))})); n = np.zeros(len(W)); np.add.at(n, e[:, 0], 1); np.add.at(n, e[:, 1], 1); P = W.copy(); m[n == 0] = 0; n[n == 0] = 1
    for _ in range(rounds):
        a = np.zeros_like(P); np.add.at(a, e[:, 0], P[e[:, 1]]); np.add.at(a, e[:, 1], P[e[:, 0]]); P[:, 1] += (a[:, 1] / n - P[:, 1]) * .8 * m   # only from front to back, so the ribs keep their width
    return P - W


def small(k): return k * (mh.target('ears/l-ear-scale-decr') + mh.target('ears/r-ear-scale-decr'))   # smaller ears


def newborn(sex, W, nb):
    """MakeHuman stops at about 1 year. A newborn is leaner, with shorter legs, a flatter nose and a smaller chin."""
    lean = mh.target(f'macrodetails/universal-{sex}-baby-averagemuscle-minweight') - mh.target(f'macrodetails/universal-{sex}-baby-averagemuscle-averageweight'); W = W + .5 * lean; W[:, 2] -= W[:nb, 2].min(); H = np.ptp(W[:nb, 2]); fold = .37 * H
    z = W[:, 2]; W[:, 2] = np.where(z < fold, z * .86, z - .14 * fold)
    face = [('chin/chin-height-decr', .14), ('chin/chin-width-decr', .12), ('mouth/mouth-scale-horiz-decr', .2), ('nose/nose-scale-vert-decr', .2), ('nose/nose-point-up', .3), ('nose/nose-width1-incr', .15), ('head/head-fat-incr', .08), ('cheek/l-cheek-volume-incr', .12), ('eyes/l-eye-bag-incr', .3), ('eyes/l-eye-eyefold-convex', .5), ('eyebrows/eyebrows-trans-backward', .4)]
    return W + small(.6) + sum(k * (mh.target(n) + (mh.target(n.replace('/l-', '/r-')) if '/l-' in n else 0)) for n, k in face)


def shape(sex, stage, V, adult, nb, eyes, chin, rest, wider, spread, faces):
    """The body at that stage, standing on the floor. MakeHuman's own proportions, brought to the right height, with the head and the eyes at the right size."""
    s = lambda a: V + mh.macro(sex, a); W = {'toddler': lambda: .59 * s('baby') + .41 * s('child'), 'child': lambda: s('child'), 'baby': lambda: .85 * s('baby') + .15 * s('child') + small(.35), 'newborn': lambda: newborn(sex, s('baby'), nb)}[stage](); W = W + W * wider * ROUND[stage]
    z = rest[:, 2]; soft = lambda v, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1)); head = soft(z, -190, -110)[:, None]; ring = np.where((z[:nb] > -165) & (z[:nb] < -140) & (np.abs(rest[:nb, 0]) < 80))[0]; size = lambda P: P[:nb, 2].max() - P[chin, 2]
    goal = (TALL[sex][AGE.index(AT[stage])] if AT[stage] > 1 else SMALL[sex][EARLY.index(AT[stage])]) * np.ptp(adult[:nb, 2]); big = HEAD[sex][stage] * size(adult)
    for _ in range(12):
        W = W * [1, 1, 1]; W[:, 2] -= W[:nb, 2].min(); W = W + head * (big / size(W) - 1) * (W - W[ring].mean(0)); W = W * (goal / np.ptp(W[:nb, 2]))
    W[:, 2] -= W[:nb, 2].min(); now = lambda: abs(W[eyes[0]].mean(0)[0] - W[eyes[1]].mean(0)[0]); assert abs(np.ptp(W[:nb, 2]) - goal) < 1e-3 and abs(size(W) - big) < 1e-3
    W = W + spread(PUPILS[stage] - now()); W = W + plain(W, nb, faces, 80 if AT[stage] > 1 else 10); mid = W[np.r_[tuple(eyes)]].mean(0); print('GROW', sex, stage, 'height', round(goal * 100, 1), 'heads', round(goal / big, 2), 'pupils mm', round(now() * 1000, 1)); return W


def weights(t, S=('female', 'male')):
    """For each sex: the shares of toddler, child and adult, and the height reached. All exactly adult from 18."""
    m = t.m; out = {}
    for s in S:
        f = TALL[s][0]
        for a, b, x, y in zip(AGE, AGE[1:], TALL[s], TALL[s][1:]): f = m('ADD', f, m('MULTIPLY', y - x, m('MINIMUM', 1., m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', t['Age'], float(a)), float(b - a))))))
        for a, b, x, y in zip(EARLY, EARLY[1:], SMALL[s], SMALL[s][1:]): f = m('SUBTRACT', f, m('MULTIPLY', y - x, m('MINIMUM', 1., m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', float(b), t['Age']), float(b - a))))))   # exactly nothing from 2
        f = t.pick(m('LESS_THAN', t['Age'], 18.), 1., f); low, mid = TALL[s][0], TALL[s][2]
        small = m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', mid, f), mid - low)); grown = m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', f, mid), 1. - mid)); kid = m('LESS_THAN', t['Age'], 18.); one = SMALL[s][3]; rise = m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', f, one), low - one)); new = m('MAXIMUM', 0., m('DIVIDE', m('SUBTRACT', one, f), one - SMALL[s][0])); infant = m('LESS_THAN', t['Age'], 2.); toddler = t.pick(infant, small, m('MINIMUM', 1., rise))
        out[s] = {'toddler': toddler, 'newborn': m('MULTIPLY', infant, new), 'baby': m('MULTIPLY', infant, m('MAXIMUM', 0., m('SUBTRACT', m('SUBTRACT', 1., toddler), new))), 'child': m('MULTIPLY', kid, m('MAXIMUM', 0., m('SUBTRACT', m('SUBTRACT', 1., small), grown))), 'adult': t.pick(m('LESS_THAN', t['Age'], 18.), 1., grown), 'height': f}
    return out
