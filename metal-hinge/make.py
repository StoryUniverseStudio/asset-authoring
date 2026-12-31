"""Builds the Metal hinge node group: two Metal straps with rolled ends, on a Metal fastener used as the pin."""
import bpy, math
from shapes import setin

NAME = 'Metal hinge'
MATERIALS = {'Metal': ((.10, .10, .105), 1, .55)}   # socket: (base colour, metallic, roughness), plain placeholders only
LINKED = (('metal-strap', 'Metal strap'), ('metal-fastener', 'Metal fastener'))   # linked, and passed to build() in this order


def build(strap, fastener):
    g = bpy.data.node_groups.new('Metal hinge', 'GeometryNodeTree'); g.is_modifier = True; I = g.interface; N = g.nodes.new; L = g.links.new
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    S(None, 'Angle', 'Float', math.pi, 0, 2 * math.pi, 'ANGLE', 'Between the leaves. 180 is flat, and 90 is wrapped over a corner, like a closed chest')
    p = I.new_panel('Size'); S(p, 'Width', 'Float', .032, .006, .4, 'DISTANCE', 'Along the pin'); S(p, 'Thickness', 'Float', .0025, .0008, .03, 'DISTANCE'); S(p, 'Edge radius', 'Float', .0005, .0001, .01, 'DISTANCE'); S(p, 'Knuckles', 'Int', 3, 2, 25, tip='How many interlocking loops the pin passes through')
    ends = {}
    for k in '12':
        p = I.new_panel(f'Leaf {k}'); S(p, f'Length {k}', 'Float', .13, .02, 5, 'DISTANCE', 'From the middle of the pin to the end'); ends[f'End {k}'] = S(p, f'End {k}', 'Menu'); S(p, f'Taper {k}', 'Float', .2, 0, .9, 'FACTOR', 'How much narrower it gets towards the end')
        S(p, f'Holes {k}', 'Int', 3, 0, 100, tip='Along the leaf'); S(p, f'Hole rows {k}', 'Int', 1, 1, 20, tip='Side by side, across the leaf')
    p = I.new_panel('Leaf details'); S(p, 'Tip length', 'Float', .04, .005, .5, 'DISTANCE', 'For pointed and leaf ends'); S(p, 'Hole size', 'Float', .005, .001, .05, 'DISTANCE', 'Diameter'); S(p, 'Hole margin', 'Float', .05, .002, .5, 'DISTANCE', 'From the end to the last hole')
    p = I.new_panel('Pin'); S(p, 'Pin width', 'Float', .005, .001, .05, 'DISTANCE')
    for k in '12': ends[f'Pin end {k}'] = S(p, f'Pin end {k}', 'Menu')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different hinge for each number')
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
    LEVELS = 'Hero', 'Standard', 'Background'; which = N('GeometryNodeMenuSwitch'); which.data_type = 'INT'; which.enum_items.clear(); L(gi['Detail'], which.inputs[0])
    for i, q in enumerate(LEVELS): which.enum_items.new(q); which.inputs[q].default_value = i
    def level(target):   # every part has its own Detail menu, so read the choice once and pass it on by name
        n = N('GeometryNodeIndexSwitch'); n.data_type = 'MENU'; n.index_switch_items.new(); L(which.outputs[0], n.inputs[0]); L(n.outputs[0], target)
        for i, q in enumerate(LEVELS): n.inputs[i + 1].default_value = q
    def part(group, **k):
        n = N('GeometryNodeGroup'); n.node_tree = group
        for q in [c[0] for c in cond] + ['Metal']: L(gi[q], n.inputs[q])
        for q, v in k.items(): put(v, n.inputs[q.replace('_', ' ')])
        level(n.inputs['Detail']); return n
    def place(geo, move, turn):
        n = N('GeometryNodeTransform'); L(geo, n.inputs['Geometry']); put(move, n.inputs['Translation']); put(turn, n.inputs['Rotation']); return n.outputs[0]
    outer = add(mul(gi['Pin width'], .535), gi['Thickness']); out = N('GeometryNodeJoinGeometry')
    for k in '12':
        n = part(strap, Length=gi[f'Length {k}'], Taper=gi[f'Taper {k}'], Holes_in_the_middle=gi[f'Holes {k}'], Hole_rows=gi[f'Hole rows {k}'], End_2=gi[f'End {k}'], Seed=add(mul(gi['Seed'], 3), int(k)), **{q.replace(' ', '_'): gi[q] for q in ('Width', 'Thickness', 'Edge radius', 'Tip length', 'Hole size', 'Hole margin', 'Pin width', 'Knuckles')})
        n.inputs['End 1'].default_value = 'Rolled'
        if k == '2': put(m('MODULO', gi['Knuckles'], 2), n.inputs['Other half'])
        geo = place(n.outputs[0], xyz(mul(gi[f'Length {k}'], .5), 0, mul(outer, -1)), (0, 0, 0))
        L(place(geo, (0, 0, 0), (0, 0, math.pi) if k == '1' else xyz(0, sub(math.pi, gi['Angle']), 0)), out.inputs[0])
    length = add(gi['Width'], .0006); n = part(fastener, Length=length, Shaft_width=gi['Pin width'], Taper=0., End_1=gi['Pin end 1'], End_2=gi['Pin end 2'], Seed=add(mul(gi['Seed'], 3), 3), **{f'{q}_{k}': mul(outer, f) for q, f in (('Size', 1.8), ('Height', .62)) for k in '12'})
    n.inputs['Shaft shape'].default_value = 'Round'
    L(place(n.outputs[0], xyz(0, mul(length, -.5), 0), (math.pi / 2, 0, 0)), out.inputs[0]); L(out.outputs[0], N('NodeGroupOutput').inputs[0])
    for q, s in ends.items(): s.default_value = 'Domed' if 'Pin' in q else 'Leaf'
    detail.default_value = 'Hero'; return g


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new('Metal hinge', 'NODES'); md.node_group = g; setin(md, **k); return o
