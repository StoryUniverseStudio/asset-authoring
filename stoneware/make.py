"""Makes the Stoneware materials."""
import bpy
from shades import make, tools


def stoneware(name,light,dark,iron,shine=.0):
    """Clay fired very hot and glazed with salt, which leaves a skin like orange peel. Reads wear, cavity, grime and soot. Soot is for ink and other black stains."""
    k=make(name); M,mul,add,sub=tools(k); p=k.ob; big=k.noise(p,13,5,.62); mid=k.noise(p,62,5,.6); fine=k.noise(p,900,3,.6); peel=k.n('TexVoronoi',feature='SMOOTH_F1'); k.put(k.mp(p,0,(720,720,720)),peel.inputs['Vector']); peel.inputs['Smoothness'].default_value=.6; pits=peel.outputs['Distance']
    c=k.mix(k.rng(big,.30,.70,0.,1.),light,dark); c=k.mix(k.rng(mid,.42,.72,0.,.45),c,iron); sp=k.n('TexVoronoi'); k.put(k.mp(p,0,(330,330,330)),sp.inputs['Vector']); cs=k.n('SeparateColor'); k.put(sp.outputs['Color'],cs.inputs[0]); spot=mul(M('LESS_THAN',cs.outputs[0],.075),k.rng(sp.outputs['Distance'],.12,.38,1.,0.)); c=k.mix(mul(spot,.8),c,(.060,.030,.016)); c=k.mix(k.rng(pits,.25,.6,.22,0.),c,k.mix(1.,c,(.62,.60,.58),'MULTIPLY'))
    c=k.mix(mul(k.att('wear'),k.rng(fine,.35,.6,.1,.5)),c,(.42,.375,.31)); c=k.mix(mul(k.att('cavity'),.55),c,(.050,.040,.030)); c=k.mix(mul(k.att('grime'),k.rng(mid,.35,.7,0.,.6)),c,(.10,.078,.055)); edge=k.rng(add(k.att('soot'),mul(sub(mid,.5),.9)),.42,.58,0.,1.); c=k.mix(edge,c,(.010,.009,.011)); k.put(c,k.b.inputs['Base Color'])
    rough=add(k.rng(big,.3,.7,.24-shine,.42-shine),mul(k.att('wear'),.22),mul(k.att('grime'),.20),mul(sub(fine,.5),.10)); k.put(add(mul(rough,sub(1.,edge)),mul(edge,.50)),k.b.inputs['Roughness']); k.b.inputs['Specular IOR Level'].default_value=.55; k.put(k.bump(add(mul(k.rng(pits,0.,.6,0.,1.),.8),mul(mid,1.2),mul(spot,-.5)),.00016,.7),k.b.inputs['Normal']); k.m.diffuse_color=(*light,1)


NAME = 'Stoneware'


def build():
    stoneware('Grey stoneware',(.335,.315,.275),(.225,.212,.190),(.270,.195,.125))
    stoneware('Brown stoneware',(.215,.115,.052),(.105,.050,.024),(.060,.028,.015),.06)
    stoneware('Buff stoneware',(.470,.385,.265),(.360,.275,.175),(.250,.150,.080))
    for m in bpy.data.materials: m.asset_mark(); m.use_fake_user = True
