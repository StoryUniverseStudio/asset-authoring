# Human parts

What the human parts share: Human body, Human eye, Eyebrow, Eyelash, Short hair, Loose hair, Tied hair, Face detail, Hand detail, Foot detail, Nail, Human rig, Teeth, Tongue, Skin, Hair, Eye materials and Mouth tissue. There is no asset called `human`.

## Before you build

The body, skeleton, teeth and tongue start from [MakeHuman](https://github.com/makehumancommunity/makehuman)'s CC0 files, which aren't copied here. The other fourteen need nothing extra.

1. Download [MakeHuman's archive](https://github.com/makehumancommunity/makehuman/archive/a8bc2d54ff0ac92e78ff71431b1023eda42bf482.zip), about 45 MB. This is the version we used.
2. For teeth and tongue, also download its [CC0 system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html), about 280 MB.
3. Leave both zipped, and say where they are:

```
export MAKEHUMAN="path/to/the/archive.zip"
export MAKEHUMAN_ASSETS="path/to/makehuman_system_assets_cc0.zip"
```

Then use `build.py` as usual. We use only MakeHuman's CC0 data, never its program code, which has a different licence.

## Files

| File | What it is |
|---|---|
| `mh.py` | Reads the mesh and shapes from MakeHuman's archive |
| `growth.py`, `figure.py`, `face.py` | The settings and shapes for age, build and face |
| `nodes.py`, `sums.py` | Short names for making geometry nodes, and for sums in them |
| `on_body.py` | How parts sit on the body and follow it |
| `scalp.py` | Where hair grows, for Loose hair and Tied hair |
| `digits.py` | Nails, folds, tendons and veins, for Hand detail, Foot detail and Nail |
| `skeleton.py` | The bones, joints and skin weights of Human rig |
| `mouth.py` | What teeth and tongue share |
| `shading.py` | What the materials share |
| `files.py` | Marks what a file offers, and fills empty material slots |

`human-body/specification.py` writes the description of the fitting mesh. It needs Python with NumPy.

**A change here changes several parts.** Make all eighteen again and compare them with the published files.
