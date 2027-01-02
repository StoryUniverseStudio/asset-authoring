# Asset authoring: notes for AI agents

The designs of our parts, materials and effects. `README.md` says how to run it. Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) too. It covers what every asset has in common.

## What a make.py holds

It has no command line, no saving and no file paths. `build.py` does all of that.

| Name | For | What it is |
|---|---|---|
| `NAME` | All | The Blender file's name, and normally the node group's |
| `build()` | All | A model returns its node group. A material makes its materials, marks them as assets and gives them a fake user |
| `MATERIALS` | Models | `{slot: (base colour, metallic, roughness)}`, plain placeholders |
| `new(name, group, collection, **settings)` | Models | Adds an object with the node group. Take it from `shapes` |
| `DEFAULT` | Optional | Settings of the object in the file, where they differ from the part's own. Spaces in names become `_` |
| `LINKED` | Optional | `[(repository, node group)]`. They are linked, and passed to `build()` in this order |
| `slots()` | Optional | Returns the materials itself, instead of `MATERIALS` |
| `lay_out(scene, group, slots)` | Optional | Places the objects itself, when one plain object isn't enough |
| `FILES` | Optional | One Blender file for each ending, such as `''`, `' - 4K'` and `' - 1K'`. Then it's `build(ending)` |

`mug` is a short model to copy from, `cotton-fabric` a material, `metal-handle` a model with linked parts, and `coin` one that uses pictures.

## Change a design

1. Change its `make.py`, then run `build.py`. Never change the Blender file by hand.
2. Keep names, settings, starting values, slots and origins the same, and add new settings switched off. Other files depend on them. **Make a new setting after all the others, then move it into place.** Otherwise files that link to the part read the wrong settings. [README.md](README.md#adding-a-setting-to-a-part) shows how, and `build.py` stops if a number has changed.
3. Make a few of its presets with `compile.py` from asset-format, at all three levels, and look at renders from close up and from a few metres away.
4. Release the asset's repository as the shared guide says. Then commit this repository too, and name the asset in the message.

**A change to `shapes.py`, `shades.py` or `library.py` changes many assets.** Make all of them again into a separate folder and compare the node groups with the published files before you commit. If only one asset needs something different, put it in that asset's `make.py`.

## Add a design

1. Search `shapes.py`, `shades.py` and the other folders first, and reuse what is there.
2. Name the folder after the asset's repository.
3. Common sizes go in the asset's `asset.json` as `presets`, never here.

## Things to know

- `human` isn't an asset. It holds what the parts of a person share, and its [README](human/README.md) says what to download first. The other shared files don't use it.
- `clothes` isn't an asset either. It holds what the clothes share, and its [README](clothes/README.md) says how to make a garment.
- If a long run of nodes repeats, build it with `Nodes.apart(name, count, make)`. It puts the run in its own inner group, because Blender rechecks a whole group each time a link is added. The backpack body went from over two minutes to 12 seconds.
- `PlainNodes` in `shapes.py` is for our first models. It repeats sums that `Nodes` only does once. Use `Nodes` for anything new.
- Blender 5.3 sets modifier inputs with `modifier.properties.inputs`. `setin` in `shapes.py` does this by name.
- Pictures stay in the repository they belong to. `build.py` corrects their paths, wherever the file is saved.

## Rules

- Keep everything CC0, and don't add other people's code or pictures here.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file.
- Tag each release, and add a line to **Versions** in the readme when the tools change.
