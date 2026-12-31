"""Builds the Face detail node group: wrinkles, creases and lip lines as real shape, and the surface attributes a skin material reads. It works in the rest
position stored on the Human body mesh, in millimetres from the point between the eyes, so the detail stays on the same skin whatever the face's shape."""
from human import nodes
from human.sums import Sums, X
from human.files import offer

NAME = 'Face detail'
OUTPUTS = 'cavity', 'lips', 'flush', 'oil', 'shade', 'old', 'thin'   # creases, lip colour, blood near the surface, oily areas, dark skin round the eyes, age, thin skin of the lids


def detail():
    t = nodes.Tree('Face detail'); S = t.setting
    S('Age', 'Float', 30., 0, 100, tip='In years. Wrinkles grow with it'); S('Wrinkles', 'Float', 1., 0, 2, 'FACTOR', 'How lined the face is for its age'); S('Lip creases', 'Float', 1., 0, 2, 'FACTOR'); S('Unevenness', 'Float', 1., 0, 2, 'FACTOR', 'Slight lumps under the skin'); S('Smile left', 'Float', 0., 0, 1, 'FACTOR', 'Deepens the lines a smile makes'); S('Smile right', 'Float', 0., 0, 1, 'FACTOR'); S('Brow up left', 'Float', 0., 0, 1, 'FACTOR', 'Deepens the lines a raised brow makes'); S('Brow up right', 'Float', 0., 0, 1, 'FACTOR'); S('Frown', 'Float', 0., 0, 1, 'FACTOR', 'Deepens the lines between the brows'); S('Worry', 'Float', 0., 0, 1, 'FACTOR', 'Deepens the lines in the middle of the forehead'); S('Seed', 'Int', 1, 0, 1000, tip='Different lines for each person')
    t.detail(); q = Sums(t.g); at = X(q, t.attr('rest')); x, y, z = q.split(at); ax = q.abs(x); lip = X(q, t.attr('lip edge', 'FLOAT')); outside = 1. - X(q, t.attr('inside', 'FLOAT')); age = X(q, t['Age']); seed = X(q, t['Seed']) * 37.
    moved = X(q, t.v('ADD', at.s, q.xyz(seed, seed, seed).s)); wob = lambda size, k=0.: (q.noise(X(q, t.v('ADD', moved.s, (k, k * 2, k * 3))), 1. / size, 1.) - .5) * 2.   # -1 to 1
    grows = lambda a, b, start=0.: start + (1. - start) * q.ramp(age, a, b)
    def fold(d, w): return 1.3 * q.bell(d, w) - .38 * q.bell(d, 2.9 * w)   # a groove with the skin raised softly on either side
    def lines(p, s, w, along, gap=.34):   # a family of lines s apart, each broken up differently
        n = q.floor(p / s + .5); d = q.abs(p / s - n) * s; here = q.noise(q.xyz(along, n * 7.31 + seed, 3.), 1., 1.); return fold(d, w) * q.ramp(here, gap, gap + .3) * (.55 + .45 * q.ramp(q.noise(q.xyz(n * 3.7 + seed, 5., 1.), 1., 0.), .3, .7))
    front = q.ramp(y, 60., 30.); parts = []; smile = X(q, t['Smile left']) * q.ramp(x, -6., 6.) + X(q, t['Smile right']) * q.ramp(x, 6., -6.)
    # forehead: long lines that rise over the brows
    raised = X(q, t['Brow up left']) * q.ramp(x, -8., 8.) + X(q, t['Brow up right']) * q.ramp(x, 8., -8.); worry = X(q, t['Worry']) * q.ramp(ax, 34., 12.)
    parts.append(q.least(.62 * grows(33, 78, .06) + .4 * grows(22, 62, .4) * q.most(raised, .8 * worry), .85) * q.between(z, 17., 25., 52., 66.) * q.between(ax, -1., 0., 32., 54.) * lines(z + 2.6 * q.math('COSINE', ax / 8.5) + wob(24.) * 3.5, 8.8, .95 + .45 * grows(40, 85), x / 30.))
    # between the brows
    parts.append((.55 * grows(36, 78, .04) + .5 * grows(20, 60, .5) * X(q, t['Frown'])) * q.between(z, -2., 9., 15., 29.) * fold(ax - (7. + (z - 10.) * .12 + wob(11., 4.) * 1.6), 1.2) * (.7 + .5 * wob(15., 9.)))
    # crow's feet, fanning out from the outer corner
    dx, dz = ax - 35., z + 1.; r = q.sqrt(dx * dx + dz * dz); turn = q.math('ARCTAN2', dz, dx); step = .3; n = q.floor((turn + wob(16., 2.) * .13) / step + .5); d = q.abs((turn + wob(16., 2.) * .13) / step - n) * step * r
    parts.append((.42 * grows(32, 76, .05) + smile * .22 * grows(20, 60, .3)) * q.between(r, 8., 12., 17., 31.) * q.ramp(dx, 1., 5.) * q.between(turn, -1.15, -.8, .75, 1.05) * fold(d, .5 + .018 * r) * (.6 + .6 * q.noise(q.xyz(n * 5.1 + seed, r / 12., 7.), 1., 0.)))
    # under the eyes
    ex, ez = ax - 29.5, (z + 1.) * 1.55; e = q.sqrt(ex * ex + ez * ez); below = q.ramp(z, -4., -8.)
    parts.append(.2 * grows(28, 70, .12) * q.between(e, 13., 16., 22., 33.) * below * lines(e + wob(9., 5.) * 1.2, 3.1, .55, ex / 11., .3))
    # nose to mouth, and mouth to chin
    down = -z - 33.; side = 17.5 + down * .30 + wob(20., 6.) * 1.2; parts.append((1.05 * grows(27, 78, .09) + .35 * smile) * q.between(down, -5., 7., 17., 35.) * (fold((ax - side) * .95, 1.5 + .9 * grows(40, 85)) - .75 * q.bell(ax - side - 6., 4.5)))
    fall = -z - 64.; parts.append(.6 * grows(44, 84, .0) * q.between(fall, -3., 5., 8., 24.) * fold(ax - (23.5 + fall * .22 + wob(14., 7.) * 1.8), 1.9))
    # fine upright lines round the lips
    upper = q.ramp(z, -64., -60.); parts.append(.3 * grows(46, 82) * q.between(lip, -11., -6., -1.6, -.4) * q.between(ax, -1., 0., 15., 24.) * (.35 + .65 * upper) * lines(x * (1. - .018 * lip) + wob(7., 8.) * .9, 3.2, .48, z / 9., .33))
    # crossing lines on the cheeks, and rings round the neck
    cheek = q.between(ax, 27., 37., 58., 72.) * q.between(z, -74., -60., -24., -10.); diagonal = lambda k: lines(ax * .55 * k + z * .84 + wob(13., 11. * k) * 2.2, 5.4, .62, (ax - z * k) / 13., .4)
    parts.append(.15 * grows(46, 86) * cheek * (diagonal(1.) + diagonal(-1.)))
    parts.append(.45 * grows(28, 74, .16) * q.between(z, -175., -162., -118., -106.) * q.ramp(y, 45., 10.) * lines(z + ax * ax * .004 + wob(30., 12.) * 5., 17., 1.1 + .5 * grows(40, 80), x / 40., .32))
    creases = parts[0]
    for p in parts[1:]: creases = creases + p
    young = .15 + .85 * q.ramp(age, 6., 18.); creases = creases * X(q, t['Wrinkles']) * outside * front * young
    # lips: a slight rim, and lines running over them
    on = q.ramp(lip, .2, 1.8); fan = x * (1. + .02 * q.abs(z + 61.8)) + wob(5., 13.) * 1.1; mouth = on * outside * X(q, t['Lip creases']); creased = mouth * (.17 * grows(30, 85, .6) * lines(fan, 1.9, .33, z / 5. , .3) + .07 * lines(fan + wob(3., 15.) * .4, .85, .2, z / 3., .3))
    rim = .10 * q.bell(lip + .3, .9) * outside * q.ramp(ax, 24., 18.)
    lumps = X(q, t['Unevenness']) * outside * (.10 * wob(13., 17.) + .035 * wob(4.5, 19.)) * (1. - on) * (.6 + .9 * grows(40, 85)) * q.ramp(e, 13., 19.) * young
    relief = X(q, t.per(1., 1., 0., kind='FLOAT')); creases, creased = creases * relief, creased * relief   # too fine for a body with few faces
    height = (rim + lumps - creases - creased) * .001 * relief
    geo = t.move(t['Geometry'], t.add(t.node('GeometryNodeInputPosition'), t.scale(t.node('GeometryNodeInputNormal'), height.s)))
    # what the skin material reads
    nose = q.between(ax, -1., 0., 11., 21.) * q.between(z, -50., -42., -22., -6.) * q.ramp(y, -18., -26.); apple = q.bell(ax - 36., 14.) * q.bell(z + 27., 13.); ears = q.ramp(ax, 72., 78.) * q.between(z, -60., -48., 0., 8.); chin = q.bell(ax, 13.) * q.bell(z + 86., 9.)
    zone = q.most(nose, q.most(.75 * q.between(ax, -1., 0., 20., 45.) * q.between(z, 8., 20., 48., 70.), .7 * chin)); eyes = q.ramp(e, 27., 15.)
    soft = lambda k: k + (1. - k) * q.ramp(age, 5., 18.)   # children's lips are paler, and the skin round their eyes is clearer
    out = {'thin': q.ramp(e, 21., 15.) * q.ramp(z, 14., 9.), 'old': q.ramp(age, 38., 88.), 'cavity': q.least(q.most(creases, 0.) * 1.3 + q.most(creased, 0.) * 3., 1.), 'lips': on * q.ramp(ax, 27., 23.) * (1. - .45 * q.ramp(age, 40., 88.)) * soft(.5), 'flush': q.least(q.most(q.most(.75 * nose, .65 * apple), q.most(.7 * ears, .3 * chin)) + .06 * eyes, 1.), 'oil': q.least(zone + .25 * apple, 1.), 'shade': eyes * (.35 + .4 * q.ramp(z, 0., -5.)) * soft(.3)}
    for k in OUTPUTS: geo = t.node('GeometryNodeStoreNamedAttribute', {'Geometry': geo, 'Name': k, 'Value': out[k].s}, data_type='FLOAT', domain='POINT')
    return t.done(geo)


def build(): offer('Wrinkles, creases and lip lines for the Human body, and the surface values skin reads', detail())
