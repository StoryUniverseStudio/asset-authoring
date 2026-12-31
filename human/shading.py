"""What the skin, eye, hair and mouth materials share. They read values from the surface and from the object, so they don't know what they are on."""
import bpy
from human.sums import Sums, X


def start(name):
    m = bpy.data.materials.new(name); g = m.node_tree; q = Sums(g); b = g.nodes['Principled BSDF']; return m, q, b
def value(q, name): return X(q, q.node('ShaderNodeAttribute', (), None, attribute_name=name, attribute_type='OBJECT').outputs['Fac'])   # a custom property of the object, so people can share the material and still differ
def attr(q, name, out='Fac'): return q.node('ShaderNodeAttribute', (), None, attribute_name=name, attribute_type='GEOMETRY').outputs[out]
def colour(q, r, g, b): return q.node('ShaderNodeCombineColor', (r, g, b))
def wet(b, q, h): b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .09; b.inputs['Coat IOR'].default_value = 1.35; q.put(q.node('ShaderNodeBump', {'Strength': 1., 'Distance': .001, 'Height': h}), b.inputs['Normal'])
