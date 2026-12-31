"""Close-up detail for the hands and feet of the Human body: nails, folds, creases, tendons and veins, as real shape. It works in the 'rest' position, in millimetres from the point between
the eyes, so it stays on the same skin whatever the body's shape or pose. Both sides are made from the left one."""
from human import nodes
from human.sums import Sums, X

# kind (0 knuckle, 1 middle joint, 2 end joint, 3 nail, 4 where a finger leaves the palm), finger or toe, place, along it, out of its back, size, and for a nail half its length
HAND = [
    (1, 1, [411.74, -108.21, -537.89], [-0.3556, -0.8727, -0.3345], [0.1531, -0.4075, 0.9003], 1.2, 1.0),
    (2, 1, [393.23, -132.67, -549.5], [-0.4162, -0.8046, -0.4236], [0.0144, -0.4716, 0.8817], 1.15, 1.0),
    (3, 1, [387.56, -147.04, -559.96], [-0.1778, -0.6233, -0.7615], [-0.4338, -0.6449, 0.6292], 11.39, 7.79),
    (0, 2, [436.0, -117.34, -548.23], [0.2219, -0.7747, -0.5921], [0.795, -0.2079, 0.5699], 1.0, 1.0),
    (1, 2, [444.98, -148.7, -572.2], [0.0982, -0.7483, -0.656], [0.8497, -0.2802, 0.4467], 1.0, 1.0),
    (2, 2, [444.33, -165.49, -588.99], [0.0113, -0.7204, -0.6934], [0.8812, -0.3205, 0.3474], 1.0, 1.0),
    (4, 2, [439.96, -131.14, -558.78], [0.2219, -0.7747, -0.5921], [0.795, -0.2079, 0.5699], 1.0, 1.0),
    (3, 2, [444.07, -174.4, -599.45], [-0.2381, -0.5089, -0.8272], [0.6757, -0.6986, 0.2353], 9.9, 7.03),
    (0, 3, [449.19, -103.06, -558.3], [0.2951, -0.6493, -0.7009], [0.8588, -0.1414, 0.4925], 1.0, 1.0),
    (1, 3, [462.64, -132.66, -590.25], [0.2061, -0.619, -0.7579], [0.8888, -0.2056, 0.4096], 1.06, 1.0),
    (2, 3, [465.65, -147.97, -611.48], [0.1972, -0.5893, -0.7835], [0.8983, -0.2114, 0.3852], 1.06, 1.0),
    (4, 3, [455.1, -116.09, -572.36], [0.2951, -0.6493, -0.7009], [0.8588, -0.1414, 0.4925], 1.06, 1.0),
    (3, 3, [467.71, -157.14, -623.46], [-0.1284, -0.3965, -0.909], [0.8422, -0.5276, 0.1112], 9.29, 6.6),
    (0, 4, [454.9, -88.34, -564.11], [0.4009, -0.5407, -0.7396], [0.8782, -0.0031, 0.4783], 1.0, 1.0),
    (1, 4, [471.7, -110.99, -595.09], [0.2968, -0.4997, -0.8137], [0.8965, -0.1478, 0.4177], 1.0, 1.0),
    (2, 4, [476.5, -122.53, -617.49], [0.2457, -0.4722, -0.8466], [0.8872, -0.2422, 0.3926], 1.0, 1.0),
    (4, 4, [462.29, -98.31, -577.74], [0.4009, -0.5407, -0.7396], [0.8782, -0.0031, 0.4783], 1.0, 1.0),
    (3, 4, [479.73, -128.78, -629.98], [-0.0588, -0.34, -0.9386], [0.8893, -0.445, 0.1055], 9.0, 6.39),
    (0, 5, [456.8, -72.39, -570.32], [0.42, -0.4573, -0.7839], [0.8994, 0.0944, 0.4268], 1.0, 1.0),
    (1, 5, [470.77, -87.6, -596.39], [0.2986, -0.3848, -0.8733], [0.9269, -0.1011, 0.3615], 0.82, 1.0),
    (2, 5, [473.4, -92.3, -611.0], [0.2159, -0.3498, -0.9116], [0.9225, -0.233, 0.3079], 0.82, 1.0),
    (4, 5, [463.5, -79.69, -582.83], [0.42, -0.4573, -0.7839], [0.8994, 0.0944, 0.4268], 0.82, 1.0),
    (3, 5, [473.97, -96.25, -621.9], [-0.0435, -0.3218, -0.9458], [0.9556, -0.2897, 0.0546], 7.29, 4.78),
]
FOOT = [
    (0, 1, [141.95, -33.35, -1465.6], [0.0643, -0.9715, -0.2282], [0.0151, -0.2277, 0.9736], 1.0, 1.0),
    (1, 1, [144.05, -65.06, -1473.05], [0.071, -0.9974, -0.0112], [0.0008, -0.0111, 0.9999], 1.4, 1.0),
    (3, 1, [146.8, -82.37, -1470.5], [0.1045, -0.9852, -0.1362], [-0.1026, -0.1469, 0.9838], 15.17, 7.03),
    (0, 2, [162.64, -35.49, -1466.65], [0.0842, -0.9818, -0.1702], [0.0145, -0.1696, 0.9854], 1.0, 1.0),
    (1, 2, [164.87, -61.48, -1471.15], [0.0813, -0.9808, -0.1773], [0.0146, -0.1767, 0.9842], 0.9, 1.0),
    (2, 2, [165.76, -72.66, -1473.26], [0.1113, -0.988, -0.1072], [0.012, -0.1065, 0.9942], 0.8, 1.0),
    (3, 2, [166.48, -83.8, -1475.15], [0.1464, -0.7861, -0.6006], [-0.0873, -0.615, 0.7837], 7.23, 3.5),
    (0, 3, [176.4, -31.32, -1466.66], [0.0994, -0.9793, -0.1764], [0.0178, -0.1755, 0.9843], 1.0, 1.0),
    (1, 3, [178.94, -56.36, -1471.17], [0.1168, -0.9645, -0.2367], [0.0285, -0.235, 0.9716], 0.9, 1.0),
    (2, 3, [180.57, -67.85, -1474.77], [0.0116, -0.9825, -0.1857], [0.0022, -0.1857, 0.9826], 0.8, 1.0),
    (3, 3, [178.87, -76.05, -1475.3], [-0.1283, -0.9445, -0.3024], [0.0791, -0.3137, 0.9462], 8.83, 4.28),
    (0, 4, [190.29, -22.91, -1466.96], [0.1404, -0.9748, -0.1733], [0.0247, -0.1716, 0.9849], 1.0, 1.0),
    (1, 4, [194.11, -49.39, -1471.67], [0.1124, -0.9829, -0.1461], [0.0166, -0.1452, 0.9893], 0.9, 1.0),
    (2, 4, [194.86, -58.3, -1472.74], [-0.0156, -0.995, 0.099], [0.0015, 0.099, 0.9951], 0.8, 1.0),
    (3, 4, [194.36, -64.66, -1471.53], [-0.046, -0.869, -0.4928], [-0.0206, -0.4923, 0.8702], 6.71, 3.25),
    (0, 5, [202.38, -12.45, -1466.58], [0.081, -0.9812, -0.1752], [0.0144, -0.1746, 0.9845], 1.0, 1.0),
    (1, 5, [203.97, -31.77, -1470.03], [0.1169, -0.9799, -0.1618], [0.0192, -0.1607, 0.9868], 0.9, 1.0),
    (2, 5, [205.47, -41.36, -1471.49], [0.0656, -0.9957, -0.0656], [0.0043, -0.0654, 0.9978], 0.8, 1.0),
    (3, 5, [204.9, -45.26, -1472.5], [0.0535, -0.8979, -0.4369], [-0.2395, -0.4363, 0.8674], 10.0, 4.84),
]
PALM = {'wrist': [419.78, -49.19, -515.43], 'across': [-0.3835, -0.8289, 0.4073], 'along': [0.4854, -0.5561, -0.6747], 'back': [0.7857, -0.061, 0.6156], 'knuckles': [[36.91, 67.9, -3.29], [15.92, 73.15, 0.0], [-0.84, 71.66, 0.02], [-17.31, 67.9, -3.29]], 'thumb': [42.86, 44.06], 'middle': [435.91, -72.44, -538.32]}
ANKLE = [163.4, 79.65, -1417.89]


def table(t, q, rows, at):   # the closest joint or nail, and where the skin is from it: along, across and out of its back
    line = t.node('GeometryNodeMeshLine', {'Count': len(rows)}, 0)
    def column(values, kind):
        n = t.g.nodes.new('GeometryNodeIndexSwitch'); n.data_type = kind; [n.index_switch_items.new() for _ in range(len(rows) - 2)]; t.put(t.node('GeometryNodeInputIndex'), n.inputs[0])
        for i, v in enumerate(values): n.inputs[i + 1].default_value = v
        return n.outputs[0]
    pts = t.move(line, column([[c - d * (.55 * r[6] if r[0] == 3 else 0.) for c, d in zip(r[2], r[3])] for r in rows], 'VECTOR')); near = t.node('GeometryNodeSampleNearest', {'Geometry': pts, 'Sample Position': at}, domain='POINT')
    def of(values, kind='VECTOR'): n = t.node('GeometryNodeSampleIndex', {'Geometry': pts, 'Value': None, 'Index': near}, None, data_type={'VECTOR': 'FLOAT_VECTOR'}.get(kind, kind)); t.put(column(values, kind), next(s for s in n.inputs if s.name == 'Value' and s.enabled)); return next(s for s in n.outputs if s.name == 'Value' and s.enabled)
    means = [[sum(s[4][i] for s in rows if s[1] == r[1] and s[0]) / sum(1 for s in rows if s[1] == r[1] and s[0]) for i in range(3)] for r in rows]   # which way a whole finger faces
    away = t.v('SUBTRACT', at, of([r[2] for r in rows])); d, o = of([r[3] for r in rows]), of([r[4] for r in rows]); dot = lambda a, b: X(q, t.v('DOT_PRODUCT', a, b))
    return X(q, of([float(r[0]) for r in rows], 'FLOAT')), X(q, of([float(r[1]) for r in rows], 'FLOAT')), X(q, of([r[5] for r in rows], 'FLOAT')), dot(away, d), dot(away, t.v('CROSS_PRODUCT', d, o)), dot(away, o), X(q, t.v('LENGTH', away)), X(q, d), X(q, of([float(r[6]) for r in rows], 'FLOAT')), X(q, o), X(q, of(means))


def detail(name, hand):
    t = nodes.Tree(name); S = t.setting
    S('Age', 'Float', 30., 0, 100, tip='In years. Folds, tendons and veins grow with it'); S('Folds', 'Float', 1., 0, 2, 'FACTOR', 'Over the joints' + (' and across the palm' if hand else '')); S('Tendons', 'Float', .5, 0, 2, 'FACTOR'); S('Veins', 'Float', .5, 0, 2, 'FACTOR')
    S('Nail length', 'Float', .001 if hand else 0., 0, .012 if hand else .004, 'DISTANCE', 'Past the end of the ' + ('finger' if hand else 'toe')); S('Seed', 'Int', 1, 0, 1000); S('Nail', 'Material'); t.detail()
    q = Sums(t.g); rest = t.attr('rest'); x, y, z = q.split(rest); at = t.xyz(q.abs(x).s, y.s, z.s); age = X(q, t['Age']); seed = X(q, t['Seed']) * 41. + 13. * q.math('GREATER_THAN', x, 0.); rows = HAND if hand else FOOT
    kind, who, size, a, u, o, far, ahead, tall, own, outward = table(t, q, rows, at); is_ = lambda k: q.math('COMPARE', kind, float(k), .1); between, ramp, bell = q.between, q.ramp, q.bell; grows = lambda lo, hi, start=0.: start + (1. - start) * ramp(age, lo, hi); fine = X(q, t.per(1., 1., 0., kind='FLOAT'))
    moved = X(q, t.v('ADD', at, q.xyz(seed, seed, seed).s)); wob = lambda s, k=0.: (q.noise(X(q, t.v('ADD', moved.s, (k, k * 2, k * 3))), 1. / s, 1.) - .5) * 2.
    def fold(d, w): return 1.3 * bell(d, w) - .38 * bell(d, 2.9 * w)
    def lines(p, s, w, along, gap=.34): n = q.floor(p / s + .5); d = q.abs(p / s - n) * s; here = q.noise(q.xyz(along, n * 7.31 + seed, who * 5.), 1., 1.); return fold(d, w) * ramp(here, gap, gap + .3) * (.55 + .45 * ramp(q.noise(q.xyz(n * 3.7 + seed, 5., who), 1., 0.), .3, .7))
    if hand: gone = t.v('SUBTRACT', at, tuple(PALM['wrist'])); only = ramp(X(q, t.v('DOT_PRODUCT', gone, tuple(PALM['along']))), -22., -10.) * ramp(X(q, t.v('LENGTH', gone)), 215., 200.)   # nothing past the wrist
    else: only = ramp(z, -1405., -1430.)
    thumb = q.math('COMPARE', who, 1., .1); joint = lambda k: is_(k) * ramp(far, 24., 13.)   # only the skin close to a joint
    back, front = ramp(o, .5, 4.), ramp(o, -.5, -3.5); baby = ramp(age, 0., 6.); reach = 1. if hand else ramp(z, -1420., -1440.)
    # over the joints: folds that bow round the knuckle, deepest in the middle
    bow = a * (1. + .010 * u * u); creases = (.42 - (.20 * thumb if hand else 0.)) * is_(1) * back * bell(a, 5.6 * size) * between(u, -9. * size, -5. * size, 5. * size, 9. * size) * lines(bow + wob(5.) * .7, 2.1, .42, u / 5.) + .20 * is_(2) * back * bell(a + .5, 3.2 * size) * lines(bow + wob(4., 3.) * .5, 1.5, .32, u / 4.)
    creases = creases + .10 * grows(30, 85, .3) * (is_(1) + is_(0) + is_(4)) * back * (lines(a * .8 + u * .6 + wob(6., 5.) * 1.2, 2.3, .33, u / 5., .42) + lines(a * .8 - u * .6 + wob(6., 7.) * 1.2, 2.3, .33, u / 5., .42))
    if hand:
        w = PALM['wrist']; away = t.v('SUBTRACT', at, tuple(w)); dot = lambda v: X(q, t.v('DOT_PRODUCT', away, tuple(v))); px, py, pn = dot(PALM['across']), dot(PALM['along']), dot(PALM['back']); palm = ramp(pn, 1., -5.) * (1. - is_(3)) * (1. - joint(2))
        # under the joints, where a finger folds
        inner = front * ramp(q.abs(u) / size, 8.2, 4.5) * (.7 + .5 * wob(4., 8.)); creases = creases + inner * (is_(1) * (1. - .55 * thumb) * (.36 * fold(a - 1.1 + wob(6., 9.) * .8, .60) + .20 * fold(a + 1.5 + wob(6., 11.) * .9, .45)) + is_(2) * .30 * fold(a + wob(5., 13.) * .7, .52) + is_(4) * (.32 * fold(a + wob(6., 15.) * 1., .62) + .12 * fold(a + 2.6 + wob(5., 17.) * .9, .45)))
        # the lines of the palm, from the published knuckle places
        kn = PALM['knuckles']; ix, iy, lx, ly = kn[0][0], kn[0][1], kn[3][0], kn[3][1]; s = (px - lx) / (ix - lx); span = ix - lx; tx, ty = PALM['thumb']
        heart = ly - 2. + (iy - ly + 7.) * s * s * (1.4 - .4 * s); head = ly - 19. + (iy - ly + 5.) * s * (1.55 - .55 * s); on = palm * (1. - joint(1)) * (1. - is_(4) * ramp(a, -9., -4.))
        creases = creases + on * .42 * between(s, -.35, -.15, .78, .95) * fold(py - heart + wob(12., 19.) * 1.6, .85) + on * .38 * between(s, -.05, .15, 1.05, 1.25) * fold(py - head + wob(12., 21.) * 1.6, .8)
        bend = .0205 * (py - 15.) * (py - 15.); slope = .041 * (py - 15.); life = (px - (lx + 28. + bend)) / q.sqrt(1. + slope * slope); creases = creases + on * .46 * between(py, -3., 6., iy - 19., iy - 13.) * fold(life + wob(14., 23.) * 1.8, .9)   # round the base of the thumb, down to the wrist
        creases = creases + on * .14 * grows(10, 70, .5) * (lines(px * .5 + py * .87 + wob(9., 25.) * 2., 4.6, .4, px / 7., .45) + lines(px * .8 - py * .6 + wob(9., 27.) * 2., 5.2, .4, py / 7., .45))
        wrist = ramp(pn, 2., -4.) * between(px, -34., -26., 26., 34.); creases = creases + wrist * (.32 * fold(py - 3. + px * px * .004 + wob(12., 29.) * .8, .7) + .22 * fold(py + 5. + px * px * .003 + wob(12., 31.) * .8, .6))
        # tendons fan out from the wrist to the knuckles, and veins cross them
        dorsal = ramp(pn, 2., 8.) * (1. - joint(1)) * (1. - joint(2)) * (1. - is_(3)); strands = None
        for i, (kx, ky, _) in enumerate(kn):
            sx = (kx - 6.) * .28 + 3.; f = py / ky; d = px - (sx + (kx - sx) * f); one = bell(d, 1.7) * between(f, .12, .42, .88, 1.06); strands = one if strands is None else strands + one
        knob = is_(0) * back * bell(a, 7.) * bell(u, 6.5); area = dorsal * between(py, -10., 8., iy - 14., iy + 2.)
    else:
        sole = ramp(o, -1., -6.); dorsal = ramp(z, -1475., -1462.) * reach; strands = None; ak = ANKLE
        for i, r_ in enumerate([r for r in FOOT if r[0] == 0]):
            kx, ky = r_[2][0], r_[2][1]; f = (y - ak[1] + 25.) / (ky - ak[1] + 25.); sx = ak[0] - 4. + (i - 2) * 2.4; d = x_abs(q, x) - (sx + (kx - sx) * f); one = bell(d, 2.0 if i else 2.8) * between(f, .05, .35, .85, 1.05); strands = one if strands is None else strands + one
        knob = is_(0) * back * 0.; area = dorsal * between(y, -45., -25., 45., 70.); bx = x_abs(q, x)
        creases = creases + front * (is_(1) + is_(2)) * .28 * fold(a + wob(5., 13.) * .5, .6) + ramp(z, -1478., -1486.) * reach * .22 * grows(10, 60, .4) * (lines(y + wob(14., 25.) * 4., 9., .7, bx / 9., .4) + lines(bx * .8 + y * .4 + wob(14., 27.) * 4., 10., .7, y / 9., .45))
    vein_net = q.node('ShaderNodeTexVoronoi', {'Vector': t.v('ADD', t.v('MULTIPLY', moved.s, (1., .62, .8)), t.scale(q.node('ShaderNodeTexNoise', {'Vector': moved, 'Scale': .07}, 'Color').s, 16.)), 'Scale': .052 if hand else .044}, 'Distance', feature='DISTANCE_TO_EDGE'); veins = ramp(vein_net, .085, .012) * area * ramp(wob(30., 33.), -.75, -.15)
    lift = X(q, t['Tendons']) * strands * dorsal * .55 * grows(8, 80, .35) + X(q, t['Veins']) * veins * .80 * grows(12, 75, .3) + knob * .35 * grows(4, 60, .3)
    nx, ny, nz = q.split(t.node('GeometryNodeInputNormal')); nx = nx * q.math('SIGN', x); faces = lambda v: (lambda a_: nx * a_[0] + ny * a_[1] + nz * a_[2])(q.split(v) if isinstance(v, X) else v)   # which way the skin faces
    onto = q.most(ramp(o, 1., 2.3), ramp(o, -1., 0.) * ramp(a / tall, -.25, -.45)) * q.most(ramp(faces(own), -.05, .25), ramp(a / tall, .55, .35))
    # nails: a plate with rounded corners, sunk at its sides and root, with the end free
    wide = size * .5; big = thumb; soft = lambda v: X(q, t.node('GeometryNodeBlurAttribute', {'Value': v.s, 'Iterations': t.per(60, 4, 0), 'Weight': (is_(3) * only * between(a / tall, -1.38, -1.2, -.2, .2)).s}, data_type='FLOAT')); a, u = soft(a), soft(u); across = u / wide; along = a / tall; root = q.math('POWER', q.math('POWER', q.abs(across), 3.2) + q.math('POWER', q.most(-along, 0.), 2.6), 1. / 2.6)
    edge = (root - 1.) * wide * .9; plate = is_(3) * onto * ramp(edge, .12, -.12); tip = ramp(along + .10 * across * across, .70, .77); under_end = is_(3) * ramp(o, .2, 2.5) * bell(along - .97, .06) * ramp(q.abs(across), 1.05, .8); grooves = is_(3) * onto * (bell(edge - .1, .42) * (1. - ramp(along, .72, .98))); cuticle = is_(3) * onto * bell(edge - 1.0, .75) * (1. - ramp(along, .35, .75))
    plate = plate * ramp(along, .93, .88) * only; long = X(q, t['Nail length']) * 1000.; ridges = .012 * q.math('SINE', across * 26. + wob(3., 41.)) * grows(30, 85, .2)
    crepe = dorsal * grows(45, 90) * .085; cp, cq = (px * .9 + py * .45, py * .9 - px * .45) if hand else (y, x_abs(q, x)); creases = creases + crepe * (lines(cp + wob(7., 51.) * 1.6, 1.9, .3, cq / 5., .38) + .8 * lines(cq + wob(7., 53.) * 1.6, 2.4, .3, cp / 5., .42))
    creases = creases * X(q, t['Folds']) * (.25 + .75 * baby) * reach * (1. - plate) * fine * only
    height = only * (lift * fine * (1. - plate) + cuticle * .16 * fine - grooves * .30 * (fine * .7 + .3) - under_end * .10 * fine + plate * (.14 + (.12 if hand else .02) * ramp(along, .4, .9) + ridges * fine) - creases) * .001
    # the body's own nails are rough, so they are smoothed away before the real ones go on
    here = is_(3) * onto * ramp(edge, 2.6, 1.2) * ramp(along, 1.15, .95); flat = t.node('GeometryNodeBlurAttribute', {'Value': t.node('GeometryNodeInputPosition'), 'Iterations': t.per(90, 6, 0, kind='INT'), 'Weight': (here * only).s}, data_type='FLOAT_VECTOR')
    out = t.add(flat, t.scale(t.node('GeometryNodeInputNormal'), height.s))
    # the free end grows out along the finger, bending down a little as it gets long
    side = q.math('SIGN', x); fx, fy, fz = q.split(ahead); free = plate * ramp(along, .45, .86) * ramp(q.abs(across), 1.02, .72) * long * .001; geo = t.move(t['Geometry'], t.add(out, t.scale(q.xyz(fx * side, fy, fz).s, free.s)))
    was = lambda k: X(q, t.attr(k, 'FLOAT')); pads = front * (is_(3) + .5 * is_(2)); knuckle = back * (is_(1) * bell(a, 6.) + .5 * is_(2) * bell(a, 4.) + .6 * is_(0) * bell(a, 8.) * bell(u, 8.)); turned = faces(outward)
    if hand: digit = q.least(joint(1) + joint(2) + is_(3) + is_(4) * ramp(a, -8., 0.), 1.); under = ramp(turned * digit + faces(PALM['back']) * (1. - digit), .10, -.45) * between(py, -8., 4., 200., 300.)
    else: under = ramp(nz, -.10, -.6) * reach
    for k, v in {'cavity': q.least(q.most(was('cavity'), q.most(creases, 0.) * 1.1 + (grooves * .5 + under_end * .2) * only), 1.), 'flush': q.least(was('flush') + (.45 * knuckle + .38 * pads + (.10 * under)) * near(q, far) * only, 1.), 'pale': q.least(under * only, 1.), 'nail': plate, 'nail end': tip * plate, 'nail moon': plate * ramp(along + across * across * .35, -.42, -.55) * (.35 + .65 * big), 'nail across': across}.items():
        geo = t.node('GeometryNodeStoreNamedAttribute', {'Geometry': geo, 'Name': k, 'Value': v.s}, data_type='FLOAT', domain='POINT')
    geo = t.node('GeometryNodeSetMaterial', {'Geometry': geo, 'Selection': q.math('GREATER_THAN', X(q, t.attr('nail', 'FLOAT')), .5).s, 'Material': t['Nail']})
    return t.done(geo)


def near(q, far): return q.ramp(far, 45., 25.)   # leaves the rest of the body alone
def x_abs(q, x): return q.abs(x)
