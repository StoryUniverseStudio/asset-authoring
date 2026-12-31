"""Gets things out of the other asset repositories. FOLDER is where they sit side by side, and build.py sets it."""
import os, sys
import bpy
FOLDER = ''


def load(where, kind, names, link):   # where is repository/File
    path = os.path.join(FOLDER, where + '.blend')
    if not os.path.exists(path): sys.exit(f'Missing {where}.blend. Get it with asset_tool.py, from asset-format.')
    with bpy.data.libraries.load(path, link=link) as (src, dst):
        lost = set(names) - set(getattr(src, kind))
        if lost: sys.exit(f'{where}.blend has no {sorted(lost)}')
        setattr(dst, kind, list(names))
    return getattr(dst, kind)


def link(where, kind, names): return load(where, kind, names, True)    # stays in its own file. This is the normal way


def copy(where, kind, names): return load(where, kind, names, False)   # only to make something different out of it


def picture(folder, name): return bpy.data.images.load(os.path.join(FOLDER, folder, name), check_existing=True)
