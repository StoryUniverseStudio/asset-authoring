"""Makes the Rug yarn materials. A rug says where each of three colours goes. The materials use no pictures. Change the settings in LOOKS."""
from shades import family, lift

NAME = 'Rug yarn'
SETTINGS = (('First colour', 'Color', (.02, .035, .10, 1)), ('Second colour', 'Color', (.60, .54, .42, 1)), ('Third colour', 'Color', (.16, .02, .03, 1)), ('Shine', 'Float', .15), ('Dust', 'Float', .15))
LOOKS = {'Navy rug yarn': ((.018, .032, .095), (.580, .520, .400), (.150, .200, .330)),
         'Red rug yarn': ((.190, .018, .022), (.560, .440, .270), (.030, .030, .045)),
         'Green rug yarn': ((.045, .095, .045), (.560, .510, .360), (.230, .130, .050)),
         'Natural rug yarn': ((.520, .450, .335), (.230, .165, .105), (.700, .640, .520)),
         'Grey rug yarn': ((.170, .172, .180), (.480, .480, .475), (.045, .046, .050)),
         'Bright rug yarn': ((.020, .110, .330), (.760, .330, .030), (.520, .040, .070))}


def body(q, gi, at, p, uv):
    more = lambda a, b: q.m('GREATER_THAN', a, b); col = q.mix(more(at['pattern'], .5), gi['First colour'], gi['Second colour']); col = q.mix(more(at['pattern'], 1.5), col, gi['Third colour']); hsv = q.N('ShaderNodeHueSaturation'); hsv.inputs['Hue'].default_value = .5; q.put(q.add(.78, q.mul(at['tone'], .44)), hsv.inputs['Value']); q.put(col, hsv.inputs['Color']); col = hsv.outputs[0]   # no two tufts take the dye quite the same
    fibre = q.noise(p, (1400., 1400., 1.), 3.); wide = q.noise(p, 3., 3.); col = q.mix(q.mul(gi['Dust'], q.add(q.mul(wide, .5), q.mul(at['cavity'], .8), q.mul(at['grime'], .8)), .5), col, (.20, .18, .155))
    # Far away, a rug is one flat surface, and `shade` stands in for the light lost between its tufts. Light that bounces about in there is lost faster by dark yarn than by pale yarn
    def vec(op, a, b): n = q.N('ShaderNodeVectorMath', operation=op); q.put(a, n.inputs[0]); q.put(b, n.inputs[1]); return n.outputs[0]
    def each(v): n = q.N('ShaderNodeCombineXYZ'); [q.put(v, s) for s in n.inputs]; return n.outputs[0]
    left = q.add(1., q.mul(at['shade'], -1.)); col = vec('DIVIDE', vec('MULTIPLY', col, each(left)), vec('SUBTRACT', each(1.), vec('MULTIPLY', col, each(at['shade'])))); glint = q.cl(q.add(1., q.mul(at['shade'], -1.9))); return col, q.cl(q.add(.98, q.mul(gi['Shine'], -.45), q.mul(q.add(fibre, -.5), .1))), lift(q, q.mul(fibre, .00012)), q.mul(glint, .10), q.mul(glint, q.add(.08, q.mul(gi['Shine'], .5)))


def build(): family(NAME, SETTINGS, LOOKS, ('Base Color', 'Roughness', 'Normal', 'Sheen Weight', 'Specular IOR Level'), body, ('pattern', 'tone', 'cavity', 'grime', 'shade'))
