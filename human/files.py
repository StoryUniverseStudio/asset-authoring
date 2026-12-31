"""Marks what a finished file offers, so that people find it in the Asset Browser, and fills empty slots."""
import bpy


def offer(about, *things):
    for x in things: x.asset_mark(); x.asset_data.description = about; x.asset_data.license = 'CC0-1.0'; x.use_fake_user = True


def plain(o, slot, colour, clear=0.):   # a plain stand-in in a material slot. The real materials are assets of their own
    m = bpy.data.materials.new(slot); m.diffuse_color = (*colour, 1); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = .5
    if clear: b.inputs['Alpha'].default_value = 1 - clear; b.inputs['Roughness'].default_value = .05
    md = o.modifiers[0]; n = next(t.identifier for t in md.node_group.interface.items_tree if t.item_type == 'SOCKET' and t.name == slot); getattr(md.properties.inputs, n).value = m
