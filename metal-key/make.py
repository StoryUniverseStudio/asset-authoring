"""Builds the Metal key node group: Metal bars for the bow, shaft and collars, and a Metal sheet for the bit."""
import bpy, math
from shapes import setin

NAME = 'Metal key'
MATERIALS = {'Metal': ((.10, .10, .105), 1, .55)}   # socket: (base colour, metallic, roughness), plain placeholders only
LINKED = (('metal-bar', 'Metal bar'), ('metal-sheet', 'Metal sheet'))   # linked, and passed to build() in this order


def build(bar, sheet):
    g = bpy.data.node_groups.new('Metal key', 'GeometryNodeTree'); g.is_modifier = True; I = g.interface; N = g.nodes.new; L = g.links.new
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .11, .02, 2, 'DISTANCE', 'The whole key'); S(p, 'Reach', 'Float', .036, .004, 1, 'DISTANCE', 'From the first collar to the tip, which is how far it goes into the lock')
    p = I.new_panel('Fit'); S(p, 'Keyhole width', 'Float', .011, .002, .2, 'DISTANCE', 'Use the same three sizes as the lock, and the key will fit'); S(p, 'Keyhole height', 'Float', .026, .003, .5, 'DISTANCE'); S(p, 'Slot width', 'Float', .005, .001, .1, 'DISTANCE'); S(p, 'Room', 'Float', .0006, 0, .01, 'DISTANCE', 'The gap round the key when it is in the lock')
    p = I.new_panel('Bow'); S(p, 'Bow length', 'Float', .026, .004, 1, 'DISTANCE', 'Along the key'); S(p, 'Bow width', 'Float', .032, .004, 1, 'DISTANCE', 'Across the key. An oval when this is more than the length'); S(p, 'Bow thickness', 'Float', .0055, .001, .1, 'DISTANCE')
    p = I.new_panel('Shaft'); tip_ = S(p, 'Tip', 'Menu'); S(p, 'Collars', 'Int', 2, 0, 3, tip='Raised rings. The first one stops the key at the plate')
    p = I.new_panel('Bit'); S(p, 'Bit length', 'Float', .017, .002, .5, 'DISTANCE', 'Along the shaft'); S(p, 'Notches', 'Int', 2, 0, 10, tip='Cut into the edge of the bit'); S(p, 'Notch depth', 'Float', .007, .0005, .3, 'DISTANCE')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different handle for each number')
    cond = ('Unevenness', .5, 'Slightly wavy, from being forged by hand'), ('Hammer marks', .5, 'Shallow, overlapping dents'), ('Edge wear', .4, 'Rubbed, softened edges'), ('Pitting', .3, 'Small rust pits. Hero only')
    for n, d, tip in cond: S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    p = I.new_panel('Materials'); S(p, 'Metal', 'Material')
    detail = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    gi = N('NodeGroupInput').outputs
    def put(v, s):
        if isinstance(v, bpy.types.NodeSocket): L(v, s)
        else: s.default_value = v
    def m(op, *a):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(a): put(v, n.inputs[i])
        return n.outputs[0]
    add, sub, mul = (lambda a, b, op=op: m(op, a, b) for op in ('ADD', 'SUBTRACT', 'MULTIPLY'))
    def xyz(*v):
        n = N('ShaderNodeCombineXYZ'); [put(q, n.inputs[i]) for i, q in enumerate(v)]; return n.outputs[0]
    def number(socket, names):   # reads a menu as a number, so several parts can share it
        n = N('GeometryNodeMenuSwitch'); n.data_type = 'INT'; n.enum_items.clear(); L(gi[socket], n.inputs[0])
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        return n.outputs[0]
    def name(number_, target, names):   # and passes the choice on by name
        n = N('GeometryNodeIndexSwitch'); n.data_type = 'MENU'; [n.index_switch_items.new() for _ in names[2:]]; L(number_, n.inputs[0]); L(n.outputs[0], target)
        for i, q in enumerate(names): n.inputs[i + 1].default_value = q
    LEVELS = 'Hero', 'Standard', 'Background'; which = number('Detail', LEVELS); point = number('Tip', ('Cut', 'Rounded', 'Ball'))
    def part(group, **k):
        n = N('GeometryNodeGroup'); n.node_tree = group
        for q in [c[0] for c in cond] + ['Metal']: L(gi[q], n.inputs[q])
        for q, v in k.items(): put(v, n.inputs[q.replace('_', ' ')])
        name(which, n.inputs['Detail'], LEVELS); return n
    def place(geo, move, turn):
        n = N('GeometryNodeTransform'); L(geo, n.inputs['Geometry']); put(move, n.inputs['Translation']); put(turn, n.inputs['Rotation']); return n.outputs[0]
    out = N('GeometryNodeJoinGeometry'); room = gi['Room']; rad = mul(gi['Keyhole width'], .5); thick = mul(gi['Keyhole width'], .72); reach = gi['Reach']; BL = gi['Bow length']; bt = gi['Bow thickness']; seed = mul(gi['Seed'], 7); back = sub(sub(sub(gi['Length'], reach), BL), bt)
    # the shaft runs along X, from the middle of the bow's bar to the tip
    end = add(back, mul(bt, .5)); n = part(bar, Shape='Straight', Length=add(reach, end), Bar_width=thick, End_1='Cut', Ball_size=mul(thick, 1.25), Seed=seed); name(point, n.inputs['End 2'], ('Cut', 'Rounded', 'Ball')); L(place(n.outputs[0], xyz(mul(sub(reach, end), .5), 0, 0), (0, 0, 0)), out.inputs[0])
    # the bow is a ring laid flat
    n = part(bar, Shape='Ring', Length=BL, Height=gi['Bow width'], Bar_width=bt, Seed=add(seed, 1)); L(place(n.outputs[0], xyz(mul(add(end, mul(BL, .5)), -1), 0, 0), (math.pi / 2, 0, 0)), out.inputs[0])
    # collars are small rings round the shaft
    ring = mul(thick, .42)
    for k, x in enumerate((mul(ring, -.5), sub(mul(ring, 1.2), back), mul(ring, -1.55))):
        n = part(bar, Shape='Ring', Length=add(thick, mul(ring, .5)), Height=add(thick, mul(ring, .5)), Bar_width=ring if k < 2 else mul(ring, .7), Seed=add(seed, 2 + k)); q = N('GeometryNodeSwitch'); q.input_type = 'GEOMETRY'; L(m('GREATER_THAN', gi['Collars'], k + .5), q.inputs[0]); L(place(n.outputs[0], xyz(x, 0, 0), (0, 0, math.pi / 2)), q.inputs[2]); L(q.outputs[0], out.inputs[0])
    # the bit is a sheet, with notches where every second tab is left out
    high = sub(sub(gi['Keyhole height'], rad), room); flat = sub(gi['Slot width'], mul(room, 2)); some = m('GREATER_THAN', gi['Notches'], .5); BW = m('MINIMUM', gi['Bit length'], mul(reach, .8))
    n = part(sheet, Length=high, Width=BW, Thickness=flat, Edge_radius=.0004, Tabs=mul(some, add(mul(gi['Notches'], 2), 1)), Tab_length=m('MINIMUM', gi['Notch depth'], sub(high, mul(thick, .62))), Seed=add(seed, 6))
    for q in ('Hammer marks', 'Unevenness'): L(mul(gi[q], .3), n.inputs[q])
    L(place(n.outputs[0], xyz(sub(sub(reach, mul(thick, .35)), mul(BW, .5)), mul(high, -.5), mul(flat, -.5)), (0, 0, math.pi / 2)), out.inputs[0])
    L(out.outputs[0], N('NodeGroupOutput').inputs[0]); tip_.default_value = 'Rounded'; detail.default_value = 'Hero'; return g


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new('Metal key', 'NODES'); md.node_group = g; setin(md, **k); return o
