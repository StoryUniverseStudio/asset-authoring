"""Builds the Metal buckle node group from two Metal bars: a frame and a tongue."""
from shapes import group, join, new, PlainNodes

NAME = 'Metal buckle'
MATERIALS = {'Metal': ((.10, .10, .105), 1, .55)}   # socket: (base colour, metallic, roughness), plain placeholders only
LINKED = (('metal-bar', 'Metal bar'),)   # linked, and passed to build() in this order


LEVELS = 'Hero', 'Standard', 'Background'
CONDITION = ('Unevenness', .5, 'Slightly wavy, from being forged by hand'), ('Hammer marks', .4, 'Shallow, overlapping dents'), ('Edge wear', .5, 'Rubbed, softened edges'), ('Pitting', .3, 'Small rust pits. Hero only')


def condition(I, S):   # the settings every metal part shares
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different one for each number')
    for n, d, tip in CONDITION: S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material'); return S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')


def level(q, which, target):   # every part has its own Detail menu, so pass the choice on by name
    n = q.N('GeometryNodeIndexSwitch', data_type='MENU'); n.index_switch_items.new(); q.L(which, n.inputs[0]); q.L(n.outputs[0], target)
    for i, name in enumerate(LEVELS): n.inputs[i + 1].default_value = name


def part(q, group_, which, menus, **k):   # one of our other models, used inside this one
    n = q.N('GeometryNodeGroup', node_tree=group_); [q.L(q.gi[c[0]], n.inputs[c[0]]) for c in CONDITION]; q.L(q.gi['Metal'], n.inputs['Metal']); [q.put(v, n.inputs[name.replace('_', ' ')]) for name, v in k.items()]; level(q, which, n.inputs['Detail'])
    for name, v in menus.items(): n.inputs[name.replace('_', ' ')].default_value = v
    return n.outputs[0]


def turn(q, geo, move=(0., 0., 0.), rot=(0., 0., 0.)):
    n = q.N('GeometryNodeTransform'); q.L(geo, n.inputs[0]); q.put(move, n.inputs['Translation']); q.put(rot, n.inputs['Rotation']); return n.outputs[0]


def build(bar):
    g, I, S = group('Metal buckle')
    p = I.new_panel('Frame'); S(p, 'Strap width', 'Float', .028, .004, 1, 'DISTANCE', 'The widest strap that fits through, along Y'); S(p, 'Length', 'Float', .032, .006, 1, 'DISTANCE', 'Along the strap, between the middles of the two bars'); S(p, 'Bar width', 'Float', .0045, .001, .1, 'DISTANCE'); S(p, 'Squareness', 'Float', .6, 0, 1, 'FACTOR', '0 is oval, 1 is almost a rectangle'); S(p, 'Flatness', 'Float', .15, 0, .8, 'FACTOR')
    p = I.new_panel('Tongue'); S(p, 'Tongue width', 'Float', .0036, .0008, .1, 'DISTANCE'); S(p, 'Overhang', 'Float', .002, 0, .1, 'DISTANCE', 'How far it reaches past the front bar'); S(p, 'Angle', 'Float', 0., 0, 3.1, 'ANGLE', 'Lifts the tongue. 0 rests it on the front bar'); detail = condition(I, S)
    q = PlainNodes(g); gi, m, add, mul, sub, div, mn, mx = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx; lvl = q.choose('Detail', LEVELS); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); B, t = gi['Bar width'], gi['Tongue width']; rb, rt = mul(B, .5), mul(t, .5); hx, hy = mul(gi['Length'], .5), mul(add(gi['Strap width'], B, .002), .5)
    # frame: a round ring, pushed out into a rounded rectangle. The bar keeps its thickness
    big = mul(add(hx, hy), .5); ring = part(q, bar, lvl, dict(Shape='Ring', Section='Round'), Length=mul(big, 2.), Height=mul(big, 2.), Bar_width=B, Flatness=0., Seed=gi['Seed'])
    k = add(2., mul(gi['Squareness'], 6.)); far = m('SQRT', add(mul(pos[0], pos[0]), mul(pos[2], pos[2]))); c, s = div(pos[0], far), div(pos[2], far); sg = lambda v: m('SIGN', v); f = q.pw(add(q.pw(q.ab(c), k), q.pw(q.ab(s), k)), div(-1., k)); bx, by = mul(c, f, hx), mul(s, f, hy)
    nx, ny = div(mul(sg(c), q.pw(mul(q.ab(c), f), sub(k, 1.))), hx), div(mul(sg(s), q.pw(mul(q.ab(s), f), sub(k, 1.))), hy); ln = m('SQRT', add(mul(nx, nx), mul(ny, ny), 1e-12)); out = sub(far, big); frame = q.move(ring, q.xyz(add(bx, mul(div(nx, ln), out)), add(by, mul(div(ny, ln), out)), mul(pos[1], sub(1., gi['Flatness'])))); fl = q.N('GeometryNodeFlipFaces'); q.L(frame, fl.inputs[0]); frame = fl.outputs[0]
    # tongue: a straight bar whose start is curled round the back bar
    R = add(rb, rt, .0002); roll = mul(R, 5.0); reach = add(gi['Length'], rb, gi['Overhang']); L_ = add(roll, reach); straight = part(q, bar, lvl, dict(Shape='Straight', Section='Round', End_1='Cut', End_2='Rounded'), Length=L_, Bar_width=t, Taper=.3, Seed=add(gi['Seed'], 7.))
    along = add(pos[0], mul(L_, .5)); psi = div(mx(sub(roll, along), 0.), R); r = add(R, pos[2]); past = mx(sub(along, roll), 0.); x, z = sub(past, mul(r, m('SINE', psi))), mul(r, m('COSINE', psi)); far_ = q.gt(lvl, 1.5); x, z = q.sw(far_, x, mul(along, div(reach, L_))), q.sw(far_, z, r)
    A = mul(gi['Angle'], -1.); ca, sa = m('COSINE', A), m('SINE', A); tongue = q.move(straight, q.xyz(sub(add(mul(x, ca), mul(z, sa)), hx), pos[1], sub(mul(z, ca), mul(x, sa))))
    q.L(join(q, frame, tongue), q.N('NodeGroupOutput').inputs[0]); detail.default_value = 'Hero'; return g
