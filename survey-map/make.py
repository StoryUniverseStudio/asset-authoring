"""Makes the Survey map materials, and six sheets of paper that use them, flat, folded and rolled.

draw_map.py draws the pictures in the maps folder. It only has to run again if you change a map.
"""
import bpy
import library
from shapes import new

NAME = 'Survey map'
WIDE, HIGH = .559, .457   # the same as SHEET in draw_map.py
FILES = {'': '16K', ' - 4K': '4K', ' - 1K': '1K'}   # one Blender file for each size of picture
AGE = {1: .22, 2: .30, 3: .45}   # how yellow each map is
SHEETS = [   # name, which map, settings of the paper
    ('Survey map 1, flat', 1, dict(Seed=4)),
    ('Survey map 2, curled', 2, dict(Seed=7, Right_roll=.15, Left_roll=.09, Roll_radius=.15, Looseness=0.)),
    ('Survey map 3, opened folds', 3, dict(Seed=3, Folds_across=3, Folds_up=1, Fold_lines=.8, Handling=.7)),
    ('Survey map 1, half rolled', 1, dict(Seed=8, Right_roll=.27, Roll_radius=.018)),
    ('Survey map 2, rolled', 2, dict(Seed=5, Right_roll=WIDE, Roll_radius=.014, Looseness=.2)),
    ('Survey map 3, rolled', 3, dict(Seed=6, Right_roll=WIDE, Roll_radius=.011, Looseness=.1)),
]


def material(n, size, paper, ink):
    m = bpy.data.materials.new(f'{NAME} {n}'); m.use_nodes = True; N = m.node_tree.nodes; link = m.node_tree.links.new; bsdf = N['Principled BSDF']; bsdf.inputs['Specular IOR Level'].default_value = .22
    def node(t, x, y, **k): q = N.new(t); q.location = (x, y); [setattr(q, a, b) for a, b in k.items()]; return q
    uv = node('ShaderNodeUVMap', -1500, 0, uv_map='UVMap'); fit = node('ShaderNodeMapping', -1300, 0); fit.inputs['Scale'].default_value = (1 / WIDE, 1 / HIGH, 1); link(uv.outputs[0], fit.inputs[0]); pics = []
    for i, what in enumerate(('Ink', 'Wash')):
        im = library.picture(f'survey-map/maps/{size}', f'plat_{n}_{what}.png'); im.name = f'plat_{n}_{what}'; im.colorspace_settings.name = 'Non-Color' if what == 'Ink' else 'sRGB'; t = node('ShaderNodeTexImage', -1050, 150 - i * 320, image=im, extension='EXTEND', interpolation='Cubic' if what == 'Ink' else 'Linear'); link(fit.outputs[0], t.inputs[0]); pics.append(t)
    sheet = node('ShaderNodeGroup', -1000, 480, name='Rag paper', label='Rag paper', node_tree=paper); sheet.inputs['Age'].default_value = AGE[n]; sheet.inputs['Mould lines'].default_value = .7
    back = node('ShaderNodeAttribute', -1050, -480, attribute_name='back'); front = node('ShaderNodeMath', -850, -480, operation='SUBTRACT'); front.inputs[0].default_value = 1.; link(back.outputs['Fac'], front.inputs[1])   # the drawing is on one side only
    pool = node('ShaderNodeTexNoise', -1050, -640); pool.inputs['Scale'].default_value = 190.; pool.inputs['Detail'].default_value = 5.; link(uv.outputs[0], pool.inputs['Vector']); uneven = node('ShaderNodeMapRange', -850, -640); uneven.inputs[1].default_value, uneven.inputs[2].default_value, uneven.inputs[3].default_value, uneven.inputs[4].default_value = .3, .7, .62, 1.; link(pool.outputs[0], uneven.inputs[0]); much = node('ShaderNodeMath', -680, -520, operation='MULTIPLY'); link(front.outputs[0], much.inputs[0]); link(uneven.outputs[0], much.inputs[1])   # thin colour dries in uneven patches
    wash = node('ShaderNodeMix', -500, 380, data_type='RGBA', blend_type='MULTIPLY', label='Colour washes', name='Colour washes'); link(much.outputs[0], wash.inputs[0]); link(sheet.outputs['Color'], wash.inputs[6]); link(pics[1].outputs[0], wash.inputs[7])
    show = node('ShaderNodeMapRange', -680, -250); show.inputs[3].default_value, show.inputs[4].default_value = .0, 1.; link(front.outputs[0], show.inputs[0]); on = node('ShaderNodeMath', -480, -120, operation='MULTIPLY'); link(pics[0].outputs[0], on.inputs[0]); link(show.outputs[0], on.inputs[1])
    pen = node('ShaderNodeGroup', -250, 250, name='Ink on paper', label='Ink on paper', node_tree=ink); link(wash.outputs[2], pen.inputs['Color']); link(sheet.outputs['Roughness'], pen.inputs['Roughness']); link(sheet.outputs['Normal'], pen.inputs['Normal']); link(on.outputs[0], pen.inputs['Ink']); [link(pen.outputs[a], bsdf.inputs[b]) for a, b in (('Color', 'Base Color'), ('Roughness', 'Roughness'), ('Normal', 'Normal'))]
    glow = node('ShaderNodeBsdfTranslucent', 0, -200); link(pen.outputs['Color'], glow.inputs[0]); both = node('ShaderNodeMixShader', 250, 100); both.inputs[0].default_value = .16; link(bsdf.outputs[0], both.inputs[1]); link(glow.outputs[0], both.inputs[2]); out = N['Material Output']; out.location = (450, 100); link(both.outputs[0], out.inputs['Surface']); m.asset_mark(); return m


def build(end):
    paper, ink = library.link('paper-rag/Rag paper', 'node_groups', ['Rag paper', 'Ink on paper']); mats = {n: material(n, FILES[end], paper, ink) for n in AGE}
    for m in mats.values(): m.use_fake_user = True
    if end: return   # the smaller sizes only hold the materials
    shape, = library.link('paper-sheet/Paper sheet', 'node_groups', ['Paper sheet']); col = bpy.data.collections.new('Survey maps'); bpy.context.scene.collection.children.link(col); y = 0
    for name, n, k in SHEETS:
        o = new(name, shape, col, Width=WIDE, Height=HIGH, Paper=mats[n], Detail='Standard', **k); bpy.context.view_layer.update(); o.location = (0, y, 0); y += max(o.dimensions.y, .3) + .04; o.asset_mark()
