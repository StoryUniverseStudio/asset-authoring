"""Makes the LED display materials: glowing digits in three colours, digits that are off, and the dark window over them."""
import bpy
from shades import make

NAME = 'LED display'
#         name: glow colour, brightness, colour of the plain surface
LOOKS = {'Red digits': ((1., .004, .001), 1.05, (.16, .012, .008)), 'Green digits': ((.02, 1., .06), .62, (.02, .12, .03)), 'Blue digits': ((.010, .075, 1.), 1.35, (.012, .025, .14)), 'Unlit digits': (None, 0., (.020, .010, .010))}


def build():
    for name, (glow, bright, plain) in LOOKS.items():
        k = make(name); M = k.math; b = k.b; own = k.n('ObjectInfo').outputs['Random']; b.inputs['Base Color'].default_value = (*plain, 1); b.inputs['Roughness'].default_value = .09
        if glow:   # light spreads through each bar a little unevenly, and no two displays are quite as bright
            k.put((*glow,), b.inputs['Emission Color']); uneven = k.rng(k.noise(k.uv, 420, 2, .5), .3, .7, .86, 1.06); k.put(M('MULTIPLY', M('MULTIPLY', uneven, bright), k.rng(own, 0., 1., .92, 1.05)), b.inputs['Emission Strength'])
        k.m.diffuse_color = (*(glow or plain), 1)
    k = make('Display window'); p = k.uv; smear = k.rng(k.noise(k.mp(p, .5, (14., 60., 1.)), 1, 4, .6), .5, .75, 0., 1.); dust = k.math('GREATER_THAN', k.noise(p, 2400, 1, .4), .785)
    k.put(k.mix(k.math('MULTIPLY', dust, .22), (.012, .006, .006), (.32, .31, .29)), k.b.inputs['Base Color']); k.put(k.math('ADD', k.math('ADD', .055, k.math('MULTIPLY', smear, .09)), k.math('MULTIPLY', dust, .3)), k.b.inputs['Roughness']); k.m.diffuse_color = (.02, .01, .01, 1)
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
