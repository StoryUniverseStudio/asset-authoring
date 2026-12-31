"""Lets node trees be written as ordinary sums. Works for geometry and shader trees alike."""
import bpy
class X:
    def __init__(self, t, s): self.t, self.s = t, s
    def _m(self, op, *a): return self.t.math(op, self, *a)
    def __add__(self, o): return self._m('ADD', o)
    __radd__ = __add__
    def __sub__(self, o): return self._m('SUBTRACT', o)
    def __rsub__(self, o): return self.t.math('SUBTRACT', o, self)
    def __mul__(self, o): return self._m('MULTIPLY', o)
    __rmul__ = __mul__
    def __truediv__(self, o): return self._m('DIVIDE', o)
    def __rtruediv__(self, o): return self.t.math('DIVIDE', o, self)
    def __neg__(self): return self * -1.
    def __pow__(self, o): return self._m('POWER', o)
class Sums:
    def __init__(self, g): self.g = g
    def put(self, v, s):
        v = v.s if isinstance(v, X) else v
        if isinstance(v, bpy.types.NodeSocket): self.g.links.new(v, s)
        else: s.default_value = v
    def node(self, kind, inputs=(), out=0, **props):
        n = self.g.nodes.new(kind); [setattr(n, k, v) for k, v in props.items()]
        for k, v in (inputs.items() if isinstance(inputs, dict) else enumerate(inputs)): self.put(v, n.inputs[k])
        return n if out is None else X(self, n.outputs[out])
    def math(self, op, *a): return self.node('ShaderNodeMath', a, operation=op)
    def abs(self, a): return self.math('ABSOLUTE', a)
    def sqrt(self, a): return self.math('SQRT', a)
    def least(self, a, b): return self.math('MINIMUM', a, b)
    def most(self, a, b): return self.math('MAXIMUM', a, b)
    def floor(self, a): return self.math('FLOOR', a)
    def bell(self, d, w): q = d / w; return self.math('EXPONENT', -(q * q))   # 1 on the line, fading over w
    def ramp(self, v, a, b):   # smoothly from 0 at a to 1 at b. a may be the larger
        n = self.node('ShaderNodeMapRange', {'Value': v, 'From Min': a, 'From Max': b}, None, interpolation_type='SMOOTHSTEP'); return X(self, n.outputs[0])
    def between(self, v, a, b, c, d): return self.ramp(v, a, b) * self.ramp(v, d, c)
    def xyz(self, x=0., y=0., z=0.): return self.node('ShaderNodeCombineXYZ', (x, y, z))
    def split(self, v): n = self.node('ShaderNodeSeparateXYZ', (v,), None); return [X(self, o) for o in n.outputs]
    def noise(self, v, scale=1., detail=2., rough=.5): return self.node('ShaderNodeTexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough})
    def cells(self, v, scale=1., feature='F1', out=0, **k): return self.node('ShaderNodeTexVoronoi', {'Vector': v, 'Scale': scale, **k}, out, feature=feature)
