"""Builds the Metal stirrup node group from two Metal bars and a Metal sheet."""
from shapes import group, join, new, PlainNodes

NAME = 'Metal stirrup'
MATERIALS = {'Metal': ((.10, .10, .105), 1, .55)}   # socket: (base colour, metallic, roughness), plain placeholders only
LINKED = (('metal-bar', 'Metal bar'), ('metal-sheet', 'Metal sheet'))   # linked, and passed to build() in this order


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


def build(bar, sheet):
    g, I, S = group('Metal stirrup')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .118, .03, 1, 'DISTANCE', 'Inside, between the arms'); S(p, 'Height', 'Float', .125, .03, 1, 'DISTANCE', 'From the footplate to the top of the arch'); S(p, 'Bar width', 'Float', .0085, .002, .1, 'DISTANCE', 'Thickness of the arms'); S(p, 'Shoulder', 'Float', .85, .2, 1, 'FACTOR', '1 is a round arch, less gives straighter sides and a squarer top'); S(p, 'Arm spread', 'Float', 1.1, 0, 3, 'FACTOR', 'How much wider the arms get towards the footplate')
    p = I.new_panel('Footplate'); S(p, 'Plate width', 'Float', .052, .01, .5, 'DISTANCE', 'Front to back'); S(p, 'Plate thickness', 'Float', .0045, .001, .03, 'DISTANCE'); S(p, 'Plate opening', 'Float', .014, 0, .3, 'DISTANCE', 'Width of the slot in the middle')
    p = I.new_panel('Eye'); S(p, 'Strap width', 'Float', .03, .005, .3, 'DISTANCE', 'The widest strap that fits'); S(p, 'Eye height', 'Float', .012, .003, .1, 'DISTANCE'); detail = condition(I, S)
    q = PlainNodes(g); gi, add, mul, sub, div = q.gi, q.add, q.mul, q.sub, q.div; lvl = q.choose('Detail', LEVELS); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); B = gi['Bar width']; W = add(gi['Width'], B); T = gi['Plate thickness']; H = add(gi['Height'], mul(B, .5)); seed = lambda k: add(mul(gi['Seed'], 3.), k); E = mul(B, .74)
    arch = part(q, bar, lvl, dict(Shape='Bow', Section='Round', End_1='Cut', End_2='Cut'), Length=W, Height=H, Corner_radius=mul(W, .5, gi['Shoulder']), Bar_width=B, Flatness=.25, Seed=seed(1.)); arch = turn(q, arch, (0., 0., 0.), (3.14159265, 0., 0.))   # a Metal bar's bow hangs down, so turn it over
    low = sub(1., q.ease(pos[2], 0., mul(H, .75))); arch = q.move(arch, q.xyz(pos[0], mul(pos[1], add(1., mul(low, gi['Arm spread']))), pos[2]))
    eye = part(q, bar, lvl, dict(Shape='Ring', Section='Round'), Length=add(gi['Eye height'], E), Height=add(gi['Strap width'], .004, E), Bar_width=E, Seed=seed(2.)); eye = turn(q, eye, q.xyz(0., 0., add(H, mul(add(gi['Eye height'], E), .5))), (0., 1.5707963, 0.)); L_ = add(W, B, .008)
    plate = part(q, sheet, lvl, dict(End_1='Oval', End_2='Oval'), Length=L_, Width=gi['Plate width'], Thickness=T, Edge_radius=mul(T, .4), Opening=q.gt(gi['Plate opening'], .002), Opening_length=mul(L_, .56), Opening_width=q.mx(gi['Plate opening'], .002), Seed=seed(3.)); plate = turn(q, plate, q.xyz(0., 0., mul(T, -.6)))
    q.L(turn(q, join(q, arch, eye, plate), q.xyz(0., 0., mul(T, .6))), q.N('NodeGroupOutput').inputs[0]); detail.default_value = 'Hero'; return g
