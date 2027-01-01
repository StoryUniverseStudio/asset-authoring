"""Makes the adjustable Blender file of a part, material or effect from its make.py. The only builder: an asset never brings its own.

    blender -b --factory-startup --python-exit-code 1 -P build.py -- ASSET --library FOLDER [--out FOLDER]

--library is where the repositories sit side by side. Without --out, the file goes into the asset's own folder there. README.md says what a make.py holds.
"""
import argparse, importlib.util, os, sys
import bpy
sys.dont_write_bytecode = True   # the cache would hold folder paths
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import library
p = argparse.ArgumentParser(); p.add_argument('asset'); p.add_argument('--library', required=True); p.add_argument('--out'); p.add_argument('--renumber', action='store_true', help='only for a file that nobody has yet'); a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
library.FOLDER = os.path.abspath(a.library); home = os.path.join(library.FOLDER, a.asset); out = os.path.abspath(a.out or home); os.makedirs(out, exist_ok=True)
spec = importlib.util.spec_from_file_location('make', os.path.join(HERE, a.asset, 'make.py')); make = importlib.util.module_from_spec(spec); spec.loader.exec_module(make)


def numbers(path):   # files that link to a part remember each of its settings by a number, which Blender gives out in the order they're made
    if not os.path.exists(path): return {}
    with bpy.data.libraries.load(path) as (src, dst): dst.node_groups = list(src.node_groups)
    return {(g.name, s.identifier): s.name for g in dst.node_groups if g.bl_idname == 'GeometryNodeTree' and g.is_modifier for s in g.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}


def placeholder(name, colour, metal, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (*colour, 1); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; return m


def model(s):
    s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'
    slots = make.slots() if hasattr(make, 'slots') else {n: placeholder(n, *v) for n, v in make.MATERIALS.items()}
    g = make.build(*(library.link(f'{repo}/{name}', 'node_groups', [name])[0] for repo, name in getattr(make, 'LINKED', ()))); g.asset_mark()
    if hasattr(make, 'lay_out') and hasattr(make, 'slots'): make.lay_out(s, g, slots); return
    slots = {n.replace(' ', '_'): m for n, m in slots.items()}
    if hasattr(make, 'lay_out'): make.lay_out(s, g, slots)
    else: make.new(make.NAME, g, s.collection, Detail='Standard', **slots, **getattr(make, 'DEFAULT', {})).asset_mark()


def save(name):
    new = {(g.name, s.identifier): s.name for g in bpy.data.node_groups if g.bl_idname == 'GeometryNodeTree' and g.is_modifier and not g.library for s in g.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    moved = [f'{g}: {k} was {n}, and is now {new[g, k]}' for (g, k), n in before[name].items() if new.get((g, k), n) != n]
    if moved and not a.renumber: sys.exit('Settings have changed their numbers, so files that link to this would read the wrong ones. Make new settings after all the others, then put them in their place with move_to_parent. README.md says more.\n  ' + '\n  '.join(moved))
    path = os.path.join(out, name + '.blend'); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True); moved = False
    for i in bpy.data.images:   # a picture is always found from the asset's own folder, wherever the file is made, and stays in the repository it belongs to
        if i.source != 'FILE' or i.packed_file or not i.filepath: continue
        want = '//' + os.path.relpath(os.path.realpath(bpy.path.abspath(i.filepath)), os.path.realpath(home)).replace(os.sep, '/')
        if i.filepath != want: i.filepath = want; moved = True
    if moved: bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)
    print('MADE', a.asset, name)


before = {make.NAME + end: numbers(os.path.join(home, make.NAME + end + '.blend')) for end in getattr(make, 'FILES', ('',))}
for end in getattr(make, 'FILES', ('',)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0
    if hasattr(make, 'FILES'): make.build(end)
    elif hasattr(make, 'new'): model(bpy.context.scene)
    else: make.build()
    save(make.NAME + end)
