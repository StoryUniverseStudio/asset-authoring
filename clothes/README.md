# How clothes are made

What the clothes share: Clothes fit, T-shirt, Trousers and Trainers. There is no asset called `clothes`.

A garment is made once, on the standard body, which is Human body with its first settings. [Clothes fit](https://github.com/StoryUniverseStudio/clothes-fit) then puts it on people of any shape and pose.

## Files

| File | What it is |
|---|---|
| `sew.py` | Draws flat pattern pieces, sews them into one mesh, and lets the cloth settle |
| `garment.py` | Puts the sewn cloth on the standard body, with the attributes that Clothes fit reads, and makes the stitching, patches and buttons |
| `foot.py` | Where the standard left foot is, for shoes |

`clothes-fit/make.py` holds the node groups. They need nothing else. The T-shirt and Trousers need `human-body` in the library folder, because they're hung on it. The Trainers need their materials there, and not the body.

## Make a garment of cloth

Copy `t-shirt/make.py`, which is the shorter one.

1. **Draw the flat pieces** in metres, each as an outline of named edges. Edges with the same name are sewn together. A name that starts with `waist` is held in place, `rib` and `band` pieces are double cloth, `sleeve` pieces follow the arm, and `hem` and `cuff` edges are left open.
2. **Say where each piece starts** near the body, in `place`. It only has to be roughly right.
3. **Draw the details** on the same flat pieces: `stitching` as lines, and `patches` and `buttons` as outlines.
4. **Build it** with `build.py`, and check the "stretch" it prints. About 1 in the middle is right. Much more means the pattern is too small.
5. **Say how it's worn** in a file such as `T-shirt.garment.json`, beside the Blender file. Start from the T-shirt's. [RECIPES.md](https://github.com/StoryUniverseStudio/asset-format/blob/main/RECIPES.md#clothes) explains each entry.
6. **Look at it** on a child, a heavy adult and an older person, standing, sitting, kneeling and reaching up, from the front and the back.

## Make something firm

Copy `trainers/make.py`. Build the left shoe round the foot with `foot.home`, which turns a place along, across and up from the heel into a place on the standard body. Give it these attributes:

| Attribute | What it is |
|---|---|
| `face` | 1 on the faces that count as outside |
| `hem` | 1 round the opening |
| `deep` | 1 where skin is always out of sight |
| `far` | 1 on a light version in the same mesh, and 0 on the rest |

Add a simple form of it, for trousers to rest on.

**A change here changes every garment.** Make them all again and look at them.
