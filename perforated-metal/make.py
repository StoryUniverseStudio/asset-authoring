"""Makes the Perforated metal materials: thin sheet full of small round holes that you can see through. The holes are part of the material, not the shape."""
import bpy, math
from shades import make

NAME = 'Perforated metal'
#         name: colour, metallic, roughness, hole width, distance between holes
LOOKS = {'Black perforated metal': ((.012, .012, .012), 0., .45, .0013, .0018), 'White perforated metal': ((.72, .72, .70), 0., .40, .0013, .0018), 'Steel perforated metal': ((.56, .57, .58), 1., .32, .0030, .0045)}


def build():
    for name, (colour, metal, rough, hole, gap) in LOOKS.items():
        k = make(name); M = k.math; b = k.b; b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
        size, wide = k.n('Value', label='Distance between holes', name='Distance between holes'), k.n('Value', label='Hole width', name='Hole width'); size.outputs[0].default_value = gap; wide.outputs[0].default_value = hole
        s = k.n('SeparateXYZ'); k.put(k.uv, s.inputs[0]); u, v = M('DIVIDE', s.outputs[0], size.outputs[0]), M('DIVIDE', s.outputs[1], size.outputs[0]); t = math.sqrt(3)
        def near(du, dv):   # how far to the nearest hole in one of the two grids that make staggered rows
            a = M('SUBTRACT', M('FLOORED_MODULO', M('ADD', u, du), 1.), .5); c = M('SUBTRACT', M('FLOORED_MODULO', M('ADD', v, dv), t), t / 2); return M('SQRT', M('ADD', M('MULTIPLY', a, a), M('MULTIPLY', c, c)))
        open_ = M('LESS_THAN', M('MINIMUM', near(0., 0.), near(.5, t / 2)), M('MULTIPLY', M('DIVIDE', wide.outputs[0], size.outputs[0]), .5))
        clear = k.n('BsdfTransparent'); m = k.n('MixShader'); k.put(open_, m.inputs[0]); k.L(b.outputs[0], m.inputs[1]); k.L(clear.outputs[0], m.inputs[2]); k.L(m.outputs[0], k.N['Material Output'].inputs['Surface'])
        k.m.diffuse_color = (*colour, 1); k.m.asset_mark(); k.m.use_fake_user = True
