"""Small helpers for building geometry node groups."""
import bpy
class Tree:
    def __init__(self, name):
        self.g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); self.g.is_modifier = True
        self.g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); self.g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); self.gi = None
    def setting(self, n, t, d=None, lo=None, hi=None, sub=None, tip='', panel=None):
        s = self.g.interface.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=panel); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
    def __getitem__(self, n):
        self.gi = self.gi or self.g.nodes.new('NodeGroupInput'); return self.gi.outputs[n]
    def node(self, kind, _inputs=(), _out=0, **props):
        n = self.g.nodes.new(kind); [setattr(n, k, v) for k, v in props.items()]
        for k, v in (_inputs.items() if isinstance(_inputs, dict) else enumerate(_inputs)):
            if v is not None: self.put(v, n.inputs[k])
        return n if _out is None else n.outputs[_out]
    def put(self, v, s):
        if isinstance(v, bpy.types.NodeSocket): self.g.links.new(v, s)
        else: s.default_value = v
    def m(self, op, *a): return self.node('ShaderNodeMath', a, operation=op)
    def v(self, op, *a):
        n = self.node('ShaderNodeVectorMath', a, None, operation=op); return n.outputs['Value' if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else 'Vector']
    def scale(self, a, f): return self.node('ShaderNodeVectorMath', {0: a, 'Scale': f}, operation='SCALE')
    def xyz(self, x=0., y=0., z=0.): return self.node('ShaderNodeCombineXYZ', (x, y, z))
    def split(self, a): return self.node('ShaderNodeSeparateXYZ', (a,), None).outputs
    def attr(self, name, kind='FLOAT_VECTOR'): return self.node('GeometryNodeInputNamedAttribute', {'Name': name}, data_type=kind)
    def add(self, *a):
        r = a[0]
        for b in a[1:]: r = self.v('ADD', r, b)
        return r
    def pick(self, sw, a, b, t='FLOAT'):   # b when sw is true
        n = self.node('GeometryNodeSwitch', {'Switch': sw, 'False': a, 'True': b}, input_type=t); return n
    def move(self, geo, pos, sel=None): return self.node('GeometryNodeSetPosition', {'Geometry': geo, 'Position': pos, **({'Selection': sel} if sel else {})})
    def detail(self):   # the menu every part has. Works on one switch, because Blender wants a menu to lead to only one
        self.g.interface.new_socket('Detail', in_out='INPUT', socket_type='NodeSocketMenu').description = 'Hero for close-ups, Standard for a few metres away, Background for filling a scene'
        n = self.g.nodes.new('GeometryNodeMenuSwitch'); n.data_type = 'INT'; n.enum_items.clear(); [n.enum_items.new(k) for k in ('Hero', 'Standard', 'Background')]
        for i in range(3): n.inputs[i + 1].default_value = i
        self.g.links.new(self['Detail'], n.inputs[0]); self.level = n.outputs[0]; next(s for s in self.g.interface.items_tree if s.name == 'Detail').default_value = 'Hero'
    def per(self, *values, kind='INT'):   # a number for each level
        n = self.g.nodes.new('GeometryNodeIndexSwitch'); n.data_type = kind; n.index_switch_items.new(); self.g.links.new(self.level, n.inputs[0])
        for i, v in enumerate(values): n.inputs[i + 1].default_value = v
        return n.outputs[0]
    def done(self, geo): self.put(geo, self.g.nodes.new('NodeGroupOutput').inputs[0]); return self.g
def set_in(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v
def path(md, name):
    s = next(s for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT' and s.name == name)
    return f'modifiers["{md.name}"].properties.inputs.{s.identifier}.value'
def eye_surface(t, cosine, R, cornea, bulge):
    """Distance from the middle of the eye to its surface, at an angle to where it looks. The cornea is a smaller ball set into the front."""
    m = t.m; w = m('MULTIPLY', cornea, .5); front = m('SQRT', m('SUBTRACT', m('MULTIPLY', R, R), m('MULTIPLY', w, w)))
    sag = m('SUBTRACT', m('ADD', R, bulge), front)                       # height of the cornea above its rim
    rc = m('DIVIDE', m('ADD', m('MULTIPLY', w, w), m('MULTIPLY', sag, sag)), m('MULTIPLY', sag, 2.)); k = m('SUBTRACT', m('ADD', R, bulge), rc)
    inside = m('MAXIMUM', 0., m('SUBTRACT', m('MULTIPLY', rc, rc), m('MULTIPLY', m('MULTIPLY', k, k), m('SUBTRACT', 1., m('MULTIPLY', cosine, cosine)))))
    r = m('ADD', m('MULTIPLY', k, cosine), m('SQRT', inside)); on = m('GREATER_THAN', cosine, m('DIVIDE', front, R))
    return m('ADD', m('MULTIPLY', on, r), m('MULTIPLY', m('SUBTRACT', 1., on), R)), on, front
