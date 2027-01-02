# Asset authoring

The scripts that make our Blender parts, materials and effects, all in one place.

**You don't need this to use an asset.** Each one is already a finished, adjustable Blender file in its own repository. This is only for changing a design.

It's made for the Blender assets by [StoryUniverseStudio](https://github.com/StoryUniverseStudio), but anyone can use it.

## Make a Blender file

You need Blender 5.3, and the [Asset format](https://github.com/StoryUniverseStudio/asset-format) tools to download what an asset uses.

```
git clone https://github.com/StoryUniverseStudio/asset-format.git
git clone https://github.com/StoryUniverseStudio/asset-authoring.git
git clone https://github.com/StoryUniverseStudio/mug.git
python3 asset-format/asset_tool.py fetch mug
blender -b --factory-startup --python-exit-code 1 -P asset-authoring/build.py -- mug --library .
```

This writes `mug/Mug.blend`. `--library` is the folder where the repositories sit side by side. Add `--out FOLDER` to put it somewhere else.

## What's here

| Path | What it is |
|---|---|
| `build.py` | The only builder. It runs a `make.py` and saves the Blender file |
| `shapes.py` | Short names for making shapes, which the models share |
| `shades.py` | Short names for making materials |
| `library.py` | Links things from the other repositories |
| `human/` | What the parts of a person share. [Read this first](human/README.md) to build one |
| `clothes/` | What the clothes share, and [how to make a garment](clothes/README.md) |
| `<asset>/make.py` | One design. The folder has the same name as the asset's repository |

`leather-tooled` and `survey-map` also have scripts that draw their pictures.

Materials made from photographs aren't here. Their Blender file is the original, and their readmes say where the pictures come from.

## Adding a setting to a part

Files that link to a part remember each setting by a number, not by its name. Blender gives out the numbers in the order that settings are made. A new setting in the middle would shift all the ones after it, and every file that uses the part would then read the wrong values.

So in `make.py`, **make new settings after all the others**, then put each one where it should appear:

```python
new = S(None, 'Across in the middle', 'Bool', False)
I.move_to_parent(new, panel, 2)   # the panel, and its place in it
```

Never remove a setting and give its place to another. `build.py` compares the numbers with the file it's about to replace, and stops if any have changed. `--renumber` turns that off, and is only for a part that nobody has yet.

## Where everything belongs

- **A design** is a `make.py` here.
- **The finished part** is one adjustable Blender file in its own repository.
- **Common sizes** are data, under `presets` in the part's `asset.json`. The shared compiler in Asset format makes them.
- **Things made of several parts,** such as a desk, are [recipes](https://github.com/StoryUniverseStudio/asset-format/blob/main/RECIPES.md) with no scripts at all.

Notes for AI agents are in [AGENTS.md](AGENTS.md).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code). The AI wrote the scripts and this readme. A person directed the work and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.21.2:** clothes worn over other clothes come to rest in Clothes fit, so they jump about far less in animation
- **1.21.1:** Clothes fit settles cloth much faster
- **1.21.0:** Clothes fit keeps shoes flat and follows the middle of the foot, and the tongue of Trainers rests on the shin
- **1.20.0:** added the script for Human walk, the first animation. Everything else is the same
- **1.19.0:** Clothes fit hides skin better at the armpit and collar and has a Materials group, and Human rig stands shoes on the lowest corner of their soles
- **1.18.0:** added the scripts for Clothes fit, T-shirt, Trousers and Trainers, with what they share in `clothes`. Cotton fabric has five fabrics for clothes, and Human rig has Raise by the sole and Room for cloth. What was there before comes out the same
- **1.17.0:** `build.py` stops if a part's settings would change number, which mixes up the saved settings of files that link to it. The readme says how to add a setting safely
- **1.16.0:** Loose hair can be tucked behind the ears and the shoulders
- **1.15.0:** Loose hair can rest on a collection of other things, such as a desk
- **1.14.0:** the Human rig's Body motion stores how far the floor is
- **1.13.0:** added the scripts for Foam rubber, Ink cartridge, Mouse mat, Paper clip, Printer body, Scissors, Speaker body, Speaker driver, Stapler, Sticky notes and Tape dispenser. Computer cable has two more plugs, and Modern paper has two note colours. `shapes.py` has `flow`, which draws smooth outlines through a few points. The other models come out the same as before
- **1.12.0:** added the scripts for Hand detail, Foot detail, Nail and Human rig, with `digits.py` and `skeleton.py` in `human`. Loose hair and Tied hair hang down on a posed body, and Skin has paler palms and soles. Without a posed body they come out the same as before
- **1.11.0:** at Background, rounded boxes have flat faces that look flat, posters keep their colour, and rugs match Hero. Hero and Standard come out the same as before
- **1.10.0:** Rug pile can make solid locks of yarn in place of strands
- **1.9.0:** Backpack body opens, has a lining and lies down. Zipper opens, Leather strap can twist in the middle, and Coated fabric has two linings. `shapes.py` has `apart`, which keeps large models quick to build. The other models come out the same as before; Human body was not rebuilt, because it needs a separate download
- **1.8.0:** added the scripts for Aluminium, Backpack body, Can print, Clear plastic, Compact disc, Disc surface, Drink can, Jewel case, Nylon webbing, Padded strap, Rug base, Rug pile, Rug yarn, Strap adjuster and Zipper. Poster art has square covers and Coated fabric has pack cloth. `shapes.py` and `shades.py` have a few new helpers, and what was there works as before
- **1.7.1:** in Human body, a child's lower lip meets the upper teeth on "f" and "v"
- **1.7.0:** added the script for Tied hair, and locs and box braids to Loose hair
- **1.6.0:** added Ceiling light body, Fluorescent glass, Fluorescent tube and Tube holder. Light cover also makes two diffusers. The script for the old one-piece Ceiling light is gone, because it's now a recipe
- **1.5.0:** added the script for Loose hair
- **1.4.0:** added the scripts for Digit display, Microwave body, Microwave keypad, Microwave turntable and Perforated metal. Alarm clock now links to Digit display
- **1.3.0:** scripts for the twelve parts of Human head, with what they share in `human`. The body, teeth and tongue need MakeHuman's CC0 files
- **1.2.0:** scripts for LED display and Alarm clock
- **1.1.0:** scripts for Mirror glass and Mirror pane
- **1.0.0:** first release. The scripts came from the assets' own repositories, and each one was checked to make the same Blender file as before
