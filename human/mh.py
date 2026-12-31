"""Reads MakeHuman's CC0 base mesh, shapes, teeth and tongue straight from its two downloads. Metres, Z up, front to -Y. README.md in this folder says where to get them."""
import os, sys, zipfile
import numpy as np
ARCHIVE = os.environ.get('MAKEHUMAN', '')
P = '/makehuman/data/'
_z = None
def text(name):
    global _z
    if not os.path.isfile(ARCHIVE): sys.exit('Set MAKEHUMAN to the MakeHuman archive. See human/README.md')
    _z = _z or zipfile.ZipFile(ARCHIVE)
    return _z.read(_z.namelist()[0].split('/')[0] + P + name).decode()
def turn(a):
    a = np.asarray(a, float)
    return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) * .1
def obj(name):
    v, vt, f, g = [], [], [], ''
    for l in text(name).splitlines():
        a = l.split()
        if not a: continue
        if a[0] == 'v': v.append([float(x) for x in a[1:4]])
        elif a[0] == 'vt': vt.append([float(x) for x in a[1:3]])
        elif a[0] in ('g', 'o'): g = ' '.join(a[1:])
        elif a[0] == 'f':
            c = [x.split('/') for x in a[1:]]
            f.append((g, [int(x[0]) - 1 for x in c], [int(x[1]) - 1 for x in c]))
    return turn(v), np.array(vt), f
def target(name, n=19158):
    out = np.zeros((n, 3))
    for l in text('targets/' + name + '.target').splitlines():
        a = l.split()
        if len(a) == 4 and a[0].isdigit(): out[int(a[0])] = [float(x) for x in a[1:]]
    return turn(out)
ANC = ('african', 'asian', 'caucasian')
def macro(sex, age):
    return sum(target(f'macrodetails/{a}-{sex}-{age}') for a in ANC) / 3 + target(f'macrodetails/universal-{sex}-{age}-averagemuscle-averageweight')
